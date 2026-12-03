"""Gera as imagens da pagina de solucao (solucao/index.html): cada cena como pintura (a arte do Codex
com as pessoas em pixel art ampliadas por cima) e como o MSX1 mostra (conversao + carimbo das pessoas),
mais os sprites dos jogaveis (Dalva, Lia menina e adulta, TATU) e as pessoas pintadas (pessoas.py).

Uso (da raiz do projeto):
  .venv/bin/python games/rios-do-ceu/solucao/gerar.py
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
    ('quarto', 'QUARTO', 'quarto_base', {}),
    ('antena', 'QUARTO', 'quarto_alt', {'JANELA': 1, 'CAIXINHA': 0, 'ARMARIO': 1, 'VARA': 1}),
    ('hangar', 'HANGAR', 'hangar_ini', {'CILINDRO': 0}),
    ('vila', 'VILA', 'vila_base', {}),
    ('plataforma', 'PLATAFORMA', 'plataforma_base', {}),
    ('cabine', 'CABINE', 'cabine_base', {}),
    ('porao', 'PORAO', 'porao_ini', {'TANQUE': 0, 'FRASCO': 0}),
    ('tatu', 'PORAO', 'porao_tatu', {'TATU_BOLA': 1}),
    ('boia', 'BOIA', 'boia_base', {}),
    ('boitata', 'CABINE', 'cabine_boitata', {'JANELA_C': 1}),
    ('maira', 'MAIRA', 'maira_broca', {'BROCA': 0}),
    ('gruta', 'GRUTA', 'gruta_base', {}),
    ('clareira', 'CLAREIRA', 'clareira_base', {}),
    ('rio', 'RIO', 'rio_base', {}),
    ('rio_corda', 'RIO', 'rio_corda', {'CORDA': 1}),
    ('orvalheira', 'ORVALHEIRA', 'orvalheira_base', {}),
    ('flores', 'ORVALHEIRA', 'orvalheira_sombra', {'COPA': 1}),
    ('camarinha', 'CAMARINHA', 'camarinha_base', {}),
    ('quarto2', 'QUARTO2', 'quarto2_varal', {'VARAL': 0}),
    ('antena2', 'QUARTO2', 'quarto2_antena', {'JANELA2': 1}),
    ('vila2', 'VILA2', 'vila2_cracha', {'CRACHA': 0}),
    ('controle', 'CONTROLE', 'controle_base', {}),
    ('controle_livre', 'CONTROLE', 'controle_sem', {'ZE2': 1}),
    ('porao_apagado', 'PORAO', 'porao_apagado', {'MODULO': 1}),
    ('hangar2', 'HANGAR2', 'hangar2_base', {}),
    ('epilogo', 'EPILOGO', 'epilogo_base', {}),
]

PESSOAS = ['ZEFA', 'ZE', 'CELESTE', 'FERRAO_HOLO', 'RUI', 'ZE_VELHO', 'TATU_BOLA']
ATORES = ['DALVA', 'LIA', 'LIA2', 'TATU']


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
    v = bitmap.encode_many([img.convert('RGB').resize((256, 128), Image.LANCZOS)], getattr(MAN, 'METHOD', 'spatial'),
                           os.path.join(ROOT, 'build', 'arte-cache'))[0]
    v = bitmap.stamp(v, m.get('fills') or (), m.get('sprites') or (), estados)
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
        pintura(src, m.get('sprites') or (), estados).save(os.path.join(OUT, fname + '.jpg'), quality=84, optimize=True)
        msx(src, m, estados).save(os.path.join(OUT, f'msx_{fname}.png'))
        el = time.time() - t0
        print(f'[{i}/{len(CENAS)}] {fname}  {el:.1f}s  ETA {el / i * (len(CENAS) - i):.0f}s', flush=True)
    import pessoas
    for n in PESSOAS:
        retrato(getattr(pessoas, n)).save(os.path.join(OUT, f'npc_{n.lower()}.png'))
    for n in ATORES:
        costume(n).save(os.path.join(OUT, f'sprite_{n.lower()}.png'))
    print(f'pronto em {time.time() - t0:.1f}s -> {OUT}', flush=True)


if __name__ == '__main__':
    main()
