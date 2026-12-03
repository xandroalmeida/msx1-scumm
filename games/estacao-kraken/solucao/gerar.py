"""Gera as imagens da pagina de solucao (solucao/index.html): as salas pintadas em cor real, ANTES da
conversao para o MSX (tools/paint.py, 4x a resolucao da sala), as previas do MSX1 e os personagens.

Uso (da raiz do projeto, depois de `make GAME=estacao-kraken`, que gera as previas):
  .venv/bin/python games/estacao-kraken/solucao/gerar.py
"""
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, os.path.dirname(HERE))
from PIL import Image  # noqa: E402

import paint  # noqa: E402
import game  # noqa: E402
import codex_art  # noqa: E402
from sfc import PALETTE  # noqa: E402

OUT = os.path.join(HERE, 'img')
codex_art.apply(game, os.path.dirname(HERE))       # salas com arte gerada pelo Codex
BUILD = os.path.join(ROOT, 'build', 'estacao-kraken')

# cenas extras: (arquivo, sala, estados diferentes do inicial)
EXTRAS = [
    ('lab_aberto', 'LAB', {'GAVETA': 1, 'BISTURI': 1, 'PAINEL': 1, 'PORTA_LAB': 1}),
    ('margem_lacre_quebrado', 'MARGEM', {'LACRE': 1}),
    ('anel_porta_aberta', 'ANEL', {'PORTA_CMD': 1}),
    ('torre_nave', 'TORRE', {'NAVE': 1, 'ANTENA': 1, 'ESPINHO_ANT': 1}),
    ('reator_sem_campo', 'REATOR', {'CAMPO': 1}),
    ('controle_desligado', 'CONTROLE', {'PAINEL_CHAVE': 1}),
]


# arte gerada pelo Codex (games/estacao-kraken/art/): cena de cada imagem da pagina
CODEX = {'lab_aberto': 'lab_alt', 'margem_lacre_quebrado': 'margem_base', 'anel_porta_aberta': 'anel_aberta',
         'torre_nave': 'torre_alt', 'reator_sem_campo': 'reator_sem_campo', 'controle_desligado': 'controle_girada'}


def codex_art(fname, room):
    art = os.path.join(os.path.dirname(HERE), 'art')
    if not room.get('image'):
        return None
    name = CODEX.get(fname)
    if name is None:                                 # sala no estado inicial: a variacao 'ini' ou a base
        r = room['name'].lower()
        name = f'{r}_ini' if os.path.exists(os.path.join(art, f'{r}_ini.jpg')) else f'{r}_base'
    return os.path.join(art, name + '.jpg')


def render(room, states):
    cv = paint.Canvas()
    room['paint'](cv)
    for o in game.OBJECTS:
        if o.get('room') == room['name'] and o.get('paint'):
            s = states.get(o['name'], o.get('state', 0))
            if o.get('hidden') and s == 0:
                continue
            o['paint'](cv, s)
    if room.get('post'):
        room['post'](cv)
    return cv.image()


def costume(name):
    c = game.COSTUMES[name]
    cols = c['colors']
    if c.get('halves', 2) == 2:
        rows = [(r, cols[0], cols[1]) for r in c['top']] + [(r, cols[2], cols[3]) for r in c['bottom'][0]]
    else:
        rows = [(r, cols[0], cols[1]) for r in c['frames'][0]]
    img = Image.new('RGBA', (16, len(rows)), (0, 0, 0, 0))
    for y, (r, a, b) in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in 'AB':
                img.putpixel((x, y), PALETTE[a if ch == 'A' else b] + (255,))
    return img.resize((16 * 8, len(rows) * 8), Image.NEAREST)


def main():
    os.makedirs(OUT, exist_ok=True)
    jobs = [(r['name'].lower(), r, {}) for r in game.ROOMS]
    jobs += [(f, next(r for r in game.ROOMS if r['name'] == rn), st) for f, rn, st in EXTRAS]
    t0 = time.time()
    for i, (fname, room, st) in enumerate(jobs, 1):
        art = codex_art(fname, room)
        img = Image.open(art).resize((1024, 512), Image.LANCZOS) if art else render(room, st)
        img.convert('RGB').save(os.path.join(OUT, fname + '.jpg'), quality=84, optimize=True)
        el = time.time() - t0
        print(f'[{i}/{len(jobs)}] {fname}  {el:.1f}s  ETA {el / i * (len(jobs) - i):.0f}s', flush=True)
    for r in game.ROOMS:
        src = os.path.join(BUILD, f'preview_{r["name"].lower()}.png')
        if not os.path.exists(src):
            sys.exit(f'falta {src}: rode `make GAME=estacao-kraken` antes')
        shutil.copy(src, os.path.join(OUT, f'msx_{r["name"].lower()}.png'))
    for name in ('IARA', 'FAISCA', 'BENTO', 'SENTINELA'):
        costume(name).save(os.path.join(OUT, f'sprite_{name.lower()}.png'))
    print(f'pronto em {time.time() - t0:.1f}s -> {OUT}', flush=True)


if __name__ == '__main__':
    main()
