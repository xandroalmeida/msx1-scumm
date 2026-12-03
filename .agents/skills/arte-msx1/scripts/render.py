"""Renderiza uma cena pintada (ou uma imagem) no estilo das salas bitmap e converte para Screen 2.

Uso (da raiz do projeto, com o Python do .venv):
  .venv/bin/python .agents/skills/arte-msx1/scripts/render.py CENA.py|IMAGEM.png SAIDA/ [opcoes]
    --tela              256x192 (tela cheia, gera .SC2 para BLOAD) em vez de sala 256x128
    --metodos m1,m2     spatial,detail,gradients,closeTones (padrao: os quatro)
    --zoom N            ampliacao das previas (padrao 3)

CENA.py define paint(c) e, opcional, post(c). No namespace ja estao: Canvas, mix, W, H e kraken
(o games/estacao-kraken/game.py: interior, slide_door, saturn_window, titan_sky, door_sign, cores...).

Saidas em SAIDA/: fonte.png (pintura reduzida), <metodo>.png (previa MSX ampliada),
<metodo>.sc2 (so --tela), comparacao.png (fonte + metodos lado a lado) e o resumo no terminal.
"""
import argparse
import importlib.util
import os
import runpy
import sys
import time

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.realpath(__file__)), '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import bitmap                                                # noqa: E402
from paint import Canvas, mix                                # noqa: E402
from sfc import PALETTE                                      # noqa: E402

METHODS = ['spatial', 'detail', 'gradients', 'closeTones']
LABEL = dict(spatial='Equilibrado', detail='Detalhes', gradients='Degrades', closeTones='Tons proximos')


def load_kraken():
    path = os.path.join(ROOT, 'games', 'estacao-kraken', 'game.py')
    spec = importlib.util.spec_from_file_location('kraken', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def source(arg, w, h):
    if arg.lower().endswith('.py'):
        cv = Canvas(w, h)
        ns = runpy.run_path(arg, init_globals=dict(Canvas=Canvas, mix=mix, W=w, H=h, kraken=load_kraken()))
        if 'paint' not in ns:
            sys.exit(f'render: {arg} nao define paint(c)')
        ns['paint'](cv)
        if 'post' in ns:
            ns['post'](cv)
        return cv.image().resize((w, h), Image.LANCZOS)
    img = Image.open(arg).convert('RGB')                     # imagem: preenche e recorta o centro
    s = max(w / img.width, h / img.height)
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x, y = (img.width - w) // 2, (img.height - h) // 2
    return img.crop((x, y, x + w, y + h))


def decode_screen(vram):
    img = Image.new('RGB', (256, 192))
    px = img.load()
    for r in range(24):
        bank = (r // 8) * 0x800
        for c in range(32):
            a = bank + vram[0x1800 + r * 32 + c] * 8
            for y in range(8):
                p, k = vram[a + y], vram[0x2000 + a + y]
                for x in range(8):
                    px[c * 8 + x, r * 8 + y] = PALETTE[(k >> 4) if p & (0x80 >> x) else (k & 15)]
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('entrada'); ap.add_argument('saida')
    ap.add_argument('--tela', action='store_true')
    ap.add_argument('--metodos', default=','.join(METHODS))
    ap.add_argument('--zoom', type=int, default=3)
    a = ap.parse_args()
    methods = [m for m in a.metodos.split(',') if m]
    for m in methods:
        if m not in METHODS:
            sys.exit(f'render: metodo desconhecido {m} (use {",".join(METHODS)})')
    w, h = (256, 192) if a.tela else (256, 128)
    os.makedirs(a.saida, exist_ok=True)
    cache = os.path.join(ROOT, 'build', 'arte-cache')

    t0 = time.time()
    print(f'[1/{len(methods) + 2}] pintando {a.entrada} ({w}x{h})...', flush=True)
    src = source(a.entrada, w, h)
    src.save(os.path.join(a.saida, 'fonte.png'))

    previews = []
    for i, m in enumerate(methods, 2):
        el = time.time() - t0
        eta = el / (i - 1) * (len(methods) + 2 - i) if i > 2 else 0
        print(f'[{i}/{len(methods) + 2}] {LABEL[m]} ({m})  decorrido {el:.1f}s  ETA {eta:.0f}s', flush=True)
        if a.tela:
            rgba = src.convert('RGBA').tobytes()
            import hashlib, subprocess
            key = hashlib.sha1(rgba + m.encode() + bitmap._ENC_HASH.encode()).hexdigest()
            os.makedirs(cache, exist_ok=True)
            out = os.path.join(cache, key + '.vram')
            if not os.path.exists(out):
                tmp = os.path.join(cache, key + '.rgba')
                open(tmp, 'wb').write(rgba)
                subprocess.run(['node', os.path.join(ROOT, 'tools', 'sc2enc.mjs'), m, tmp, out], check=True)
                os.remove(tmp)
            vram = open(out, 'rb').read()
            prev = decode_screen(vram)
            open(os.path.join(a.saida, m + '.sc2'), 'wb').write(
                bytes([0xFE, 0, 0, 0xFF, 0x37, 0, 0]) + vram)
        else:
            vram = bitmap.encode_many([src], m, cache)[0]
            pat, col = bitmap.cells(vram)
            prev = bitmap.decode(pat, col, PALETTE)
        err = float(np.abs(np.asarray(prev, np.float32) - np.asarray(src, np.float32)).mean())
        prev.resize((w * a.zoom, h * a.zoom), Image.NEAREST).save(os.path.join(a.saida, m + '.png'))
        previews.append((m, prev, err))

    print(f'[{len(methods) + 2}/{len(methods) + 2}] folha de comparacao', flush=True)
    cols = 2 if len(previews) >= 2 else 1
    tiles = [('FONTE (cor real)', src, None)] + [(f'{LABEL[m]} - erro {e:.1f}', p, e) for m, p, e in previews]
    z, pad = a.zoom, 14
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * w * z, rows * (h * z + pad)), (24, 24, 24))
    d = ImageDraw.Draw(sheet)
    for i, (t, im, _) in enumerate(tiles):
        x, y = (i % cols) * w * z, (i // cols) * (h * z + pad)
        d.text((x + 4, y + 1), t, fill=(230, 230, 230))
        sheet.paste(im.resize((w * z, h * z), Image.NEAREST), (x, y + pad))
    sheet.save(os.path.join(a.saida, 'comparacao.png'))

    best = min(previews, key=lambda p: p[2])
    print(f'pronto em {time.time() - t0:.1f}s -> {os.path.abspath(a.saida)}', flush=True)
    for m, _, e in previews:
        print(f'  {m:11s} erro medio {e:5.1f}{"  <- menor erro" if m == best[0] else ""}')


if __name__ == '__main__':
    main()
