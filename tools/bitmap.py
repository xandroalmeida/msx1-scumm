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


# paleta TMS9918 (cores 1-15), igual a sfc.PALETTE
_PAL = [(0, 0, 0), (33, 200, 66), (94, 220, 120), (84, 85, 237), (125, 118, 252), (212, 82, 77), (66, 235, 245),
        (252, 85, 84), (255, 121, 120), (212, 193, 84), (230, 206, 128), (33, 176, 59), (201, 91, 186),
        (204, 204, 204), (255, 255, 255)]


# letras das pixel arts (sprites=) -> cor TMS
PIXCOR = dict(K=1, G=2, g=3, B=4, L=5, r=6, C=7, R=8, S=9, Y=10, y=11, d=12, M=13, A=14, W=15)


def snap(img, limit=None, faces=()):
    """Reduz para 256x128 e troca cada pixel pela cor mais proxima da paleta do MSX1, sem dithering.
    Para arte ja pintada nas cores da paleta: tira o ruido do JPEG e os tons quase-paleta, e o conversor
    so precisa resolver o limite de 2 cores por 8 px (bem menos granulacao). limit = distancia RGB maxima:
    pixels mais longe que isso ficam como estao (o conversor faz o dithering so ali)."""
    import numpy as np
    a = np.asarray(img.convert('RGB').resize((W, H), Image.LANCZOS), np.float32)
    pal = np.array(_PAL, np.float32)
    d = ((a[:, :, None, :] - pal[None, None]) ** 2).sum(-1)
    near = pal[d.argmin(-1)]
    # cinza neutro (pneu, metal, sombra) so vira preto, cinza ou branco: senao o cinza medio cai no magenta
    gray = (a.max(-1) - a.min(-1)) < 24
    g3 = pal[[0, 13, 14]]
    dg = ((a[gray][:, None, :] - g3[None]) ** 2).sum(-1)
    near[gray] = g3[dg.argmin(-1)]
    if limit is not None and limit is not True:
        far = np.sqrt(d.min(-1)) > limit
        near[far] = a[far]
    # rostos: dentro de cada caixa (x, y, w, h[, cores TMS]) so essas cores (padrao pele e preto) - olhos, boca e cabelo
    # pretos sobre pele lisa, sem as manchas de bochecha/sombra que viram borrao em 2 cores por 8 px
    # cols ausente: tons de pele (vermelho-escuro, vermelho, pele) viram pele lisa e o que ficou escuro vira
    # preto; o resto (cabelo, fundo) fica como esta - bochecha e sombra nao viram mancha
    skin = np.array(_PAL[8], np.float32)
    fam = np.array([_PAL[5], _PAL[7], _PAL[8], _PAL[11]], np.float32)   # vermelho-escuro, vermelho, pele, magenta
    for fx, fy, fw, fh, *cols in faces:
        box = a[fy:fy + fh, fx:fx + fw]
        if cols:
            cand = np.array([_PAL[k - 1] for k in cols[0]], np.float32)
            dd = ((box[:, :, None, :] - cand[None, None]) ** 2).sum(-1)
            near[fy:fy + fh, fx:fx + fw] = cand[dd.argmin(-1)]
            continue
        sub = near[fy:fy + fh, fx:fx + fw]
        isfam = (((sub[:, :, None, :] - fam[None, None]) ** 2).sum(-1) < 1).any(-1)
        sub[isfam] = skin
        sub[box.sum(-1) < 300] = 0                                # olho castanho tambem vira preto
    return Image.fromarray(near.astype(np.uint8))


def _cond(item, n, states):
    """item de fills/sprites: os n primeiros campos + condicao opcional {objeto: estado}."""
    cond = item[n] if len(item) > n else {}
    return all(states.get(k) == v for k, v in cond.items())


def stamp(vram, fills=(), sprites=(), states=None):
    """Carimba retoques e pixel art feita a mao (pessoas) DEPOIS da conversao, direto na VRAM da tela.
    fills: (x, y, w, h, cor TMS[, cond]); sprites: (x, y, linhas[, cond]) com letras de PIXCOR, '.' = fundo.
    cond = {objeto: estado}: so carimba quando a imagem tem esses estados. Coordenadas da sala (256x128).
    Em cada faixa de 8x1 tocada, os pixels carimbados valem 1000x o fundo na escolha das 2 cores: a pessoa
    sai exata e so o fundo vizinho na mesma faixa se ajusta (sem o pontilhado do conversor no rosto)."""
    import itertools
    import numpy as np
    states = states or {}
    ov = np.zeros((192, 256), np.int16)
    for item in fills:
        if _cond(item, 5, states):
            x, y, w, h, col = item[:5]
            ov[TOP + y:TOP + y + h, x:x + w] = col
    for item in sprites:
        if _cond(item, 3, states):
            x, y, rows = item[:3]
            for j, row in enumerate(rows):
                for i, ch in enumerate(row):
                    if ch != '.':
                        ov[TOP + y + j, x + i] = PIXCOR[ch]
    if not ov.any():
        return vram
    v = bytearray(vram)
    pal = np.array([(0, 0, 0)] + _PAL, np.float32)
    for row, c in sorted({(r, x // 8) for r, x in zip(*np.nonzero(ov))}):
        sr = row // 8
        base = (sr // 8) * 0x800 + v[0x1800 + sr * 32 + c] * 8 + row % 8
        bits, cb = v[base], v[0x2000 + base]
        fg, bg = (cb >> 4) or 1, (cb & 15) or 1
        cur = [fg if bits & (0x80 >> x) else bg for x in range(8)]
        o = ov[row, c * 8:c * 8 + 8]
        px = [int(o[x]) or cur[x] for x in range(8)]
        sc = sorted({int(k) for k in o if k})                 # cores da pessoa nesta faixa
        bgc = sorted({cur[x] for x in range(8) if not o[x]})   # cores do fundo que sobram
        if len(sc) == 1 and bgc:
            # 1 cor da pessoa: o fundo da faixa vira a SUA cor mais proxima (uma so), sem halo de pele
            bgpx = [cur[x] for x in range(8) if not o[x]]
            f2 = sc[0]
            b2 = min(bgc, key=lambda k: sum(((pal[q] - pal[k]) ** 2).sum() for q in bgpx))
            nb = sum(0x80 >> x for x in range(8) if o[x]) if f2 != b2 else 0xFF
            v[base] = nb
            v[0x2000 + base] = (f2 << 4) | b2
            continue
        w = np.where(o > 0, 1000.0, 1.0)
        cols = sorted(set(px))
        if len(cols) == 1:
            f2, b2 = cols[0], cols[0]
        else:
            rgb = pal[px]
            f2, b2 = min(itertools.combinations(cols, 2), key=lambda pr: (w * np.minimum(
                ((rgb - pal[pr[0]]) ** 2).sum(-1), ((rgb - pal[pr[1]]) ** 2).sum(-1))).sum())
        nb = 0
        for x in range(8):
            if ((pal[px[x]] - pal[f2]) ** 2).sum() < ((pal[px[x]] - pal[b2]) ** 2).sum():
                nb |= 0x80 >> x
        v[base] = nb
        v[0x2000 + base] = (f2 << 4) | b2
    return bytes(v)


def screen_rgba(img):
    full = Image.new('RGB', (256, 192), (0, 0, 0))
    full.paste(img.convert('RGB').resize((W, H), Image.LANCZOS) if img.size != (W, H) else img.convert('RGB'),
               (0, TOP))
    return full.convert('RGBA').tobytes()


def encode_flat(rgba):
    """Conversor proprio para arte JA na paleta (depois de snap): em cada faixa de 8x1 px escolhe as 2 cores
    da paleta que dao o menor erro e troca as outras pela mais proxima delas. Sem dithering: contornos e
    rostos ficam limpos. Mesma VRAM do screen2.mjs (padroes 0x0000, nomes 0x1800, cores 0x2000)."""
    import itertools
    import numpy as np
    pal = np.array([(0, 0, 0)] + _PAL, np.float32)                 # indice = cor do TMS9918 (1-15)
    a = np.frombuffer(rgba, np.uint8).reshape(192, 256, 4)[:, :, :3].astype(np.float32)
    dist = ((a[:, :, None, :] - pal[None, None, 1:]) ** 2).sum(-1)   # 192x256x15
    idx = dist.argmin(-1) + 1
    # o preto (contorno, olho, boca) vale 3x: um olho de 1 px nao some numa faixa com 3 cores
    wgt = np.where(idx == 1, 3.0, 1.0)
    vram = bytearray(14336)
    for sr in range(24):
        bank = (sr // 8) * 0x800
        for c in range(32):
            vram[0x1800 + sr * 32 + c] = (sr % 8) * 32 + c
            base = bank + ((sr % 8) * 32 + c) * 8
            for y in range(8):
                row = sr * 8 + y
                d = dist[row, c * 8:c * 8 + 8]                       # 8x15
                w = wgt[row, c * 8:c * 8 + 8]
                cols = sorted(set(idx[row, c * 8:c * 8 + 8].tolist()))
                if len(cols) == 1:
                    fg, bg = cols[0], cols[0]
                else:
                    fg, bg = min(itertools.combinations(cols, 2),
                                 key=lambda pr: (w * np.minimum(d[:, pr[0] - 1], d[:, pr[1] - 1])).sum())
                bits = 0
                for x in range(8):
                    if d[x, fg - 1] < d[x, bg - 1]:
                        bits |= 0x80 >> x
                vram[base + y] = bits
                vram[0x2000 + base + y] = (fg << 4) | bg
    return bytes(vram)


def encode_many(images, method, cachedir):
    """images: lista de PIL.Image (qualquer tamanho com proporcao 2:1). Devolve a VRAM (14336 B) de cada.
    method 'paleta': conversor proprio sem dithering (encode_flat), para arte ja encaixada na paleta."""
    if method == 'paleta':
        return [encode_flat(screen_rgba(img)) for img in images]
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
