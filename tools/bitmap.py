"""Salas bitmap: imagem "real" 256x128 -> 512 tiles unicos de Screen 2, pelo conversor do msx1-image
(tools/screen2.mjs, rodado pelo Node em tools/sc2enc.mjs).

A sala ocupa as linhas de tile 2-17 da tela. Para a conversao ver os vizinhos certos, a imagem e
colada em y=16 de uma tela 256x192 preta (mensagens em cima, interface embaixo) e depois as celulas
das linhas 2-17 sao recortadas. Tile linear t = linha*32 + coluna (linha 0-15 da sala).
"""
import hashlib
import os
import subprocess
import sys

from PIL import Image

W, H = 256, 128
TOP = 16                       # y da sala na tela
HERE = os.path.dirname(os.path.abspath(__file__))
_ENC_HASH = hashlib.sha1(open(os.path.join(HERE, 'screen2.mjs'), 'rb').read()).hexdigest()[:12]


def screen_rgba(img):
    full = Image.new('RGB', (256, 192), (0, 0, 0))
    full.paste(img.convert('RGB').resize((W, H), Image.LANCZOS) if img.size != (W, H) else img.convert('RGB'),
               (0, TOP))
    return full.convert('RGBA').tobytes()


def encode_many(images, method, cachedir):
    """images: lista de PIL.Image (qualquer tamanho com proporcao 2:1). Devolve a VRAM (14336 B) de cada."""
    os.makedirs(cachedir, exist_ok=True)
    jobs, paths = [], []
    for img in images:
        rgba = screen_rgba(img)
        key = hashlib.sha1(rgba + method.encode() + _ENC_HASH.encode()).hexdigest()
        out = os.path.join(cachedir, key + '.vram')
        paths.append(out)
        if not os.path.exists(out) and out not in jobs:      # renders iguais convertem uma vez so
            src = os.path.join(cachedir, key + '.rgba')
            open(src, 'wb').write(rgba)
            jobs += [src, out]
    if jobs:
        print(f'  convertendo {len(jobs) // 2} imagem(ns) para Screen 2 ({method})...', flush=True)
        try:
            subprocess.run(['node', os.path.join(HERE, 'sc2enc.mjs'), method] + jobs, check=True)
        except FileNotFoundError:
            sys.exit('sfc: erro: salas bitmap precisam do Node.js (node) no PATH')
        for src in jobs[::2]:
            os.remove(src)
    return [open(p, 'rb').read() for p in paths]


def cells(vram):
    """VRAM da tela inteira -> (padroes, cores) lineares das 512 celulas da sala (8 bytes cada)."""
    pat, col = bytearray(), bytearray()
    for r in range(16):
        sr = r + TOP // 8
        bank = (sr // 8) * 0x800
        for c in range(32):
            name = vram[0x1800 + sr * 32 + c]
            a = bank + name * 8
            pat += vram[a:a + 8]
            col += bytes(((k >> 4 or 1) << 4) | (k & 15 or 1) for k in vram[0x2000 + a:0x2000 + a + 8])
    return bytes(pat), bytes(col)       # cor 0 (transparente) vira 1 (preto)


def names():
    """Tabela de nomes fixa da sala bitmap (linhas 0-15 da sala)."""
    return [t if t < 192 else t - 192 if t < 448 else t - 448 for t in range(512)]


def decode(pat, col, palette):
    """Padroes/cores lineares -> PIL.Image 256x128 (previa do que o MSX mostra)."""
    img = Image.new('RGB', (W, H))
    px = img.load()
    for t in range(512):
        r, c = divmod(t, 32)
        for y in range(8):
            p, k = pat[t * 8 + y], col[t * 8 + y]
            for x in range(8):
                px[c * 8 + x, r * 8 + y] = palette[(k >> 4) if p & (0x80 >> x) else (k & 15)]
    return img
