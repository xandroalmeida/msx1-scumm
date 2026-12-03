"""Arte das salas bitmap gerada pelo Codex (geracao de imagem) e versionada no jogo.

Um jogo opta por isso tendo games/<jogo>/art/manifest.py (STYLE + ROOMS: descricao, estados da base e
variacoes). Cada sala tem uma imagem BASE (o que aparece onde nenhum objeto desenha a sua imagem) e
VARIACOES (a mesma sala com objetos em outro estado); o build usa a base como fundo e recorta de cada
variacao so o retangulo do objeto. A pintura por codigo do game.py vira a referencia de composicao.

Gerar (da raiz, precisa do `codex` logado):
  .venv/bin/python tools/codex_art.py JOGO [NOMES...] [--force] [-j 3] [--nota "..."] [--refs]
    NOMES = lab_base, lab_alt... (padrao: as que faltam; variacao so depois da base)
SNAP no manifesto (True ou distancia RGB maxima, ex. 60): a arte e pedida nas cores da paleta do MSX1 e,
no build, cada pixel perto de uma cor da paleta e encaixado nela antes da conversao (bitmap.snap).
METHOD = 'paleta': conversor sem dithering (bitmap.encode_flat), para arte ja encaixada na paleta.
ROOMS[sala]['faces'] = [(x, y, w, h), ...] em pixels da sala: no snap, so pele e preto ali (rostos limpos).
ROOMS[sala]['fills'] = [(x, y, w, h, cor TMS[, {obj: estado}]), ...]: retoques lisos, carimbados na VRAM
  depois da conversao (bitmap.stamp).
ROOMS[sala]['sprites'] = [(x, y, linhas[, {obj: estado}]), ...]: pixel art a mao (pessoas), carimbada na VRAM
  depois da conversao, sem pontilhado (letras de bitmap.PIXCOR, '.' = fundo).
Fotos reais (opcional): ROOMS[sala]['photos'] = ['fotos/x.jpg', ...] (relativo a art/) entram como
imagens extras so na geracao da BASE, para a sala lembrar o lugar real.
Saidas: games/JOGO/art/<nome>.jpg (1024x512, versionado), art/ref/ (referencias, fora do Git),
build/JOGO/codex/raw/<nome>.png (original) e build/JOGO/codex/cmp_<nome>.png (referencia | gerada | MSX1).

ARTE_CODIGO=1 desliga a arte gerada (build e ferramentas voltam a pintura por codigo).
"""
import argparse
import importlib.util
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def manifest(gamedir):
    p = os.path.join(gamedir, 'art', 'manifest.py')
    return load(p, 'art_manifest') if os.path.exists(p) else None


# ------------------------------------------------------------------ uso no build
def apply(game, gamedir):
    """Troca a pintura por codigo pelas imagens de art/ nas salas que ja tem base gerada."""
    man = manifest(gamedir)
    if not man or os.environ.get('ARTE_CODIGO') or getattr(game, 'ARTE', '') == 'codigo':
        return

    def overlap(a, b):
        return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]

    for room in game.ROOMS:
        m = man.ROOMS.get(room['name'])
        base = f'art/{room["name"].lower()}_base.jpg'
        if not m or not os.path.exists(os.path.join(gamedir, base)):
            continue
        pics = [(base, m['base'])]
        for vname, _, st in m['variants']:
            f = f'art/{room["name"].lower()}_{vname}.jpg'
            if os.path.exists(os.path.join(gamedir, f)):
                s = dict(m['base']); s.update(st)
                pics.append((f, s))
        room['image'] = base
        room['snap'] = getattr(man, 'SNAP', False)       # arte chapada na paleta: encaixa antes de converter
        room['faces'] = m.get('faces', ())               # caixas de rosto: so pele e preto
        room['fills'] = m.get('fills', ())               # retoques lisos por cima
        room['sprites'] = m.get('sprites', ())           # pixel art feita a mao por cima
        if getattr(man, 'METHOD', None):
            room['method'] = man.METHOD
        room.pop('paint', None); room.pop('post', None)
        objs = [o for o in game.OBJECTS if o.get('room') == room['name']]
        for o in objs:
            o.pop('paint', None)
            if not o.get('images'):
                continue
            o['art'] = {}
            for s in o['images']:
                # a imagem em que o objeto esta nesse estado com menos outros objetos por cima
                cands = [(sum(1 for q in objs if q is not o and q.get('images') and st.get(q['name']) is not None
                              and overlap(q['rect'], o['rect'])), i, f)
                         for i, (f, st) in enumerate(pics) if st.get(o['name'], 'x') == s]
                if not cands:
                    raise ValueError(f'arte gerada: falta imagem de {o["name"]} no estado {s} '
                                     f'(acrescente uma variacao em art/manifest.py)')
                o['art'][s] = min(cands)[2]


# ------------------------------------------------------------------ geracao
def jobs(man):
    out = []
    for room, m in man.ROOMS.items():
        out.append(dict(name=f'{room.lower()}_base', room=room, states=m['base'], change=None))
        for vname, change, st in m['variants']:
            s = dict(m['base']); s.update(st)
            out.append(dict(name=f'{room.lower()}_{vname}', room=room, states=s, change=change))
    return out


def render_ref(game, room, states):
    import paint
    from PIL import Image
    r = next(x for x in game.ROOMS if x['name'] == room)
    cv = paint.Canvas()
    r['paint'](cv)
    for o in game.OBJECTS:
        if o.get('room') != room or not o.get('paint'):
            continue
        s = 0
        if o.get('images'):
            s = states.get(o['name'], o.get('state', 0))
            if s is None or s not in o['images']:
                continue
        o['paint'](cv, s)
    if r.get('post'):
        r['post'](cv)
    return cv.image().resize((1024, 512), Image.LANCZOS)


def prompt(man, job, nota):
    m = man.ROOMS[job['room']]
    if job['change'] is None:
        p = (f'{man.STYLE}\n\nScene: {m["desc"]}\n\nThe attached image is a rough COMPOSITION REFERENCE '
             'painted by code: keep exactly the same framing, horizon, object positions and sizes (it maps to '
             'clickable areas of the game), but repaint everything as a rich, believable painting.')
        if m.get('photos'):
            p += ('\n\nThe other attached images are REAL PHOTOS of this place: make the architecture, colors, '
                  'materials and landmarks clearly recognizable as this real place (painted, not photographic; '
                  'ignore cars, wires, people, signs and logos in the photos), but keep the framing and object '
                  'positions of the composition reference.')
    else:
        p = (f'{man.STYLE}\n\nImage 1 is the APPROVED painting of this room. Produce the same painting '
             '(identical framing, perspective, colors and lighting; everything outside the changed object '
             f'must stay as identical as possible) with ONLY this change: {job["change"]}\n'
             'Image 2 is a rough code-painted reference showing where the change is; keep the object inside '
             'that area and in the style of image 1.')
    if nota:
        p += f'\n\nExtra direction: {nota}'
    return p


def run_codex(ctx, job, nota):
    from PIL import Image
    art, raw_dir = ctx['art'], ctx['raw']
    raw = os.path.join(raw_dir, job['name'] + '.png')
    refp = os.path.join(art, 'ref', job['name'] + '.png')
    imgs = [refp] if job['change'] is None else [os.path.join(art, f'{job["room"].lower()}_base.jpg'), refp]
    if job['change'] is None:
        imgs += [os.path.join(art, f) for f in ctx['man'].ROOMS[job['room']].get('photos', ())]
    task = (f'Use your image generation tool to create ONE image from the description below and the attached '
            f'image(s), then copy the generated PNG to exactly {raw} (overwrite). Do not create or modify '
            'any other file. Reply only with the path and pixel size.\n\n' + prompt(ctx['man'], job, nota))
    cmd = ['codex', 'exec', '-s', 'workspace-write', '--skip-git-repo-check']
    for i in imgs:
        cmd += ['-i', i]
    cmd += ['-']
    t0 = os.path.getmtime(raw) if os.path.exists(raw) else 0
    res = subprocess.run(cmd, input=task, text=True, capture_output=True, cwd=ROOT)
    if not os.path.exists(raw) or os.path.getmtime(raw) <= t0:
        raise RuntimeError(f'o Codex nao salvou a imagem\n{res.stdout[-600:]}{res.stderr[-600:]}')
    Image.open(raw).convert('RGB').resize((1024, 512), Image.LANCZOS).save(
        os.path.join(art, job['name'] + '.jpg'), quality=90, optimize=True)
    compare(ctx, job['name'])


def compare(ctx, name):
    import bitmap
    from PIL import Image
    from sfc import PALETTE
    ref = Image.open(os.path.join(ctx['art'], 'ref', name + '.png')).convert('RGB')
    gen = Image.open(os.path.join(ctx['art'], name + '.jpg')).convert('RGB')
    snp, room = getattr(ctx['man'], 'SNAP', False), ctx['man'].ROOMS[name.split('_')[0].upper()]
    small = bitmap.snap(gen, snp, room.get('faces', ())) if snp else gen.resize((256, 128), Image.LANCZOS)
    vram = bitmap.encode_many([small], getattr(ctx['man'], 'METHOD', 'spatial'), os.path.join(ROOT, 'build', 'arte-cache'))[0]
    st = dict(room['base'])
    for v in room['variants']:
        if name.endswith('_' + v[0]):
            st.update(v[2])
    pat, col = bitmap.cells(bitmap.stamp(vram, room.get('fills', ()), room.get('sprites', ()), st))
    msx = bitmap.decode(pat, col, PALETTE)
    w, h = 512, 256
    sheet = Image.new('RGB', (w, h * 3))
    sheet.paste(ref.resize((w, h)), (0, 0))
    sheet.paste(gen.resize((w, h), Image.LANCZOS), (0, h))
    sheet.paste(msx.resize((w, h), Image.NEAREST), (0, 2 * h))
    sheet.save(os.path.join(ctx['cmp'], f'cmp_{name}.png'))


def main():
    ap = argparse.ArgumentParser(description='Gera a arte das salas com o Codex (ver o topo do arquivo).')
    ap.add_argument('jogo')
    ap.add_argument('nomes', nargs='*')
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--refs', action='store_true', help='so gera as referencias de composicao')
    ap.add_argument('-j', type=int, default=3)
    ap.add_argument('--nota', default='', help='instrucao extra para as imagens pedidas')
    a = ap.parse_args()
    gamedir = os.path.join(ROOT, 'games', a.jogo)
    sys.path[:0] = [HERE, gamedir]
    os.environ['ARTE_CODIGO'] = '1'                  # referencias = pintura por codigo
    man = manifest(gamedir)
    if not man:
        sys.exit(f'falta games/{a.jogo}/art/manifest.py')
    game = load(os.path.join(gamedir, 'game.py'), 'game')
    art = os.path.join(gamedir, 'art')
    ctx = dict(man=man, art=art, raw=os.path.join(ROOT, 'build', a.jogo, 'codex', 'raw'),
               cmp=os.path.join(ROOT, 'build', a.jogo, 'codex'))
    for d in (os.path.join(art, 'ref'), ctx['raw']):
        os.makedirs(d, exist_ok=True)
    allj = jobs(man)
    for j in allj:
        render_ref(game, j['room'], j['states']).save(os.path.join(art, 'ref', j['name'] + '.png'))
    if a.refs:
        print(f'{len(allj)} referencias em {art}/ref', flush=True)
        return
    exists = lambda n: os.path.exists(os.path.join(art, n + '.jpg'))  # noqa: E731
    sel = [j for j in allj if (j['name'] in a.nomes if a.nomes else a.force or not exists(j['name']))]
    sel = [j for j in sel if j['change'] is None or exists(f'{j["room"].lower()}_base')]
    total, done, errs, t0 = len(sel), 0, 0, time.time()
    print(f'gerando {total} imagem(ns) com o Codex, {a.j} em paralelo', flush=True)
    with ThreadPoolExecutor(max(1, a.j)) as ex:
        futs = {ex.submit(run_codex, ctx, j, a.nota): j for j in sel}
        for f in as_completed(futs):
            done += 1
            try:
                f.result(); st = 'ok'
            except Exception as e:  # noqa: BLE001
                errs += 1; st = f'ERRO {e}'
            el = time.time() - t0
            print(f'[{done}/{total}] {100 * done // total}% {futs[f]["name"]}: {st} | {el:.0f}s, '
                  f'ETA {el / done * (total - done):.0f}s, erros {errs}', flush=True)
    if sel:
        print(f'avalie: build/{a.jogo}/codex/cmp_<nome>.png', flush=True)


if __name__ == '__main__':
    main()
