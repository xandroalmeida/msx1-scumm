"""Gera as imagens da pagina de solucao (solucao/index.html): cada cena como pintura (a arte do Codex
com as pessoas em pixel art ampliadas por cima) e como o MSX1 mostra (conversao + carimbo das pessoas),
mais os sprites do Arthur e do Loper e os retratos dos amigos.

Uso (da raiz do projeto):
  .venv/bin/python games/festa-do-arthur/solucao/gerar.py
"""
import importlib.util
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
GAMEDIR = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(GAMEDIR, '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools'), GAMEDIR]
from PIL import Image  # noqa: E402

import bitmap  # noqa: E402
import game  # noqa: E402
from sfc import PALETTE  # noqa: E402

OUT = os.path.join(HERE, 'img')
ART = os.path.join(GAMEDIR, 'art')
spec = importlib.util.spec_from_file_location('man', os.path.join(ART, 'manifest.py'))
MAN = importlib.util.module_from_spec(spec)
spec.loader.exec_module(MAN)

# cenas da pagina: (arquivo, sala, imagem do Codex, estados dos objetos)
CENAS = [
    ('titulo', 'TITULO', 'titulo_base', {}),
    ('quarto', 'QUARTO', 'quarto_alt', {'LOPER_CAMA': 0, 'GAVETA': 1, 'CONVITES': 1, 'MOEDA': 1}),
    ('garagem', 'GARAGEM', 'garagem_base', {}),
    ('garagem_aberto', 'GARAGEM', 'garagem_aberto', {'ARMARIO_G': 1}),
    ('mapa', 'MAPA', 'mapa_base', {}),
    ('praca', 'PRACA', 'praca_base', {}),
    ('praca_solta', 'PRACA', 'praca_solta', {'PIPA': 1, 'ANNE': 1}),
    ('republicano', 'REPUBLICANO', 'republicano_base', {}),
    ('energia', 'ENERGIA', 'energia_base', {}),
    ('energia_acesa', 'ENERGIA', 'energia_acesa', {'LAMPADA': 1}),
    ('bomjesus', 'BOMJESUS', 'bomjesus_base', {}),
    ('mercado', 'MERCADO', 'mercado_base', {'VARA': 0}),
    ('varvito', 'VARVITO', 'varvito_base', {}),
    ('estacao', 'ESTACAO', 'estacao_base', {}),
    ('exageros', 'EXAGEROS', 'exageros_base', {}),
    ('exageros_achada', 'EXAGEROS', 'exageros_base', {'SBRISSA': 1}),
    ('estadio', 'ESTADIO', 'estadio_base', {'BOLA': 0}),
    ('festa', 'FESTA', 'festa_base', {}),
]

AMIGOS = ['ANNE', 'HELENA', 'GUSTAVO', 'LORENA', 'RODRIGUES', 'DANIEL', 'RAUL', 'SBRISSA', 'BERNARDES', 'MAE', 'TIO']


def sprites_para(sala, st):
    m = MAN.ROOMS[sala]
    estados = dict(m['base'])
    estados.update(st)
    return m, estados


def pintura(img, sprites, estados):
    """arte do Codex 1024x512 com as pessoas em pixel art ampliadas 4x (o que o jogo carimba)."""
    img = img.convert('RGB').resize((1024, 512), Image.LANCZOS)
    px = img.load()
    for item in sprites:
        if not bitmap._cond(item, 3, estados):
            continue
        x, y, rows = item[:3]
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != '.':
                    c = bitmap._PAL[bitmap.PIXCOR[ch] - 1]
                    for dy in range(4):
                        for dx in range(4):
                            px[(x + i) * 4 + dx, (y + j) * 4 + dy] = c
    return img


def msx(img, m, estados):
    v = bitmap.encode_many([img.convert('RGB').resize((256, 128), Image.LANCZOS)], 'spatial',
                           os.path.join(ROOT, 'build', 'arte-cache'))[0]
    v = bitmap.stamp(v, m.get('fills', ()), m.get('sprites', ()), estados)
    return bitmap.decode(*bitmap.cells(v), PALETTE).resize((512, 256), Image.NEAREST)


def retrato(rows):
    w = max(len(r) for r in rows)
    img = Image.new('RGBA', (w, len(rows)), (0, 0, 0, 0))
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != '.':
                img.putpixel((i, j), bitmap._PAL[bitmap.PIXCOR[ch] - 1] + (255,))
    return img.resize((w * 6, len(rows) * 6), Image.NEAREST)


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
    return img.resize((16 * 6, len(rows) * 6), Image.NEAREST)


def main():
    os.makedirs(OUT, exist_ok=True)
    t0 = time.time()
    for i, (fname, sala, arte, st) in enumerate(CENAS, 1):
        m, estados = sprites_para(sala, st)
        src = Image.open(os.path.join(ART, arte + '.jpg'))
        pintura(src, m.get('sprites', ()), estados).save(os.path.join(OUT, fname + '.jpg'), quality=84, optimize=True)
        msx(src, m, estados).save(os.path.join(OUT, f'msx_{fname}.png'))
        el = time.time() - t0
        print(f'[{i}/{len(CENAS)}] {fname}  {el:.1f}s  ETA {el / i * (len(CENAS) - i):.0f}s', flush=True)
    for n in AMIGOS:
        retrato(getattr(MAN, n)).save(os.path.join(OUT, f'amigo_{n.lower()}.png'))
    for n in ('ARTHUR', 'LOPER'):
        costume(n).save(os.path.join(OUT, f'sprite_{n.lower()}.png'))
    print(f'pronto em {time.time() - t0:.1f}s -> {OUT}', flush=True)


if __name__ == '__main__':
    main()
