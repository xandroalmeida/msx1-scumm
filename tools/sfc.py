#!/usr/bin/env python3
"""sfc - compilador de recursos do MSX1-SCUMM (engine v2, MegaROM ASCII16), comum a todos os jogos.

Entrada : games/<jogo>/game.py (arte, salas, objetos, atores, costumes, fonte, verbos, som, senha, textos)
          e games/<jogo>/script.scu
Saida   : build/bank01.bin..bankNN.bin (bancos de dados de 16 KB, mapeados em 0x8000)
          build/layout.json (para o teste), build/preview_*.png e build/clash_*.png

Banco 1 = GLOBAL (cabecalho, fonte, sprites, objetos, atores, verbos, scripts).
Bancos 2+ = salas (tiles, mapa, imagens de objeto, walkboxes).
"""
import importlib.util
import json
import os
import shlex
import struct
import sys
import zlib
from collections import Counter, deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # tools/bitmap.py, tools/paint.py

PALETTE = [(0, 0, 0), (0, 0, 0), (33, 200, 66), (94, 220, 120), (84, 85, 237), (125, 118, 252),
           (212, 82, 77), (66, 235, 245), (252, 85, 84), (255, 121, 120), (212, 193, 84),
           (230, 206, 128), (33, 176, 59), (201, 91, 186), (204, 204, 204), (255, 255, 255)]

VERBS = []                               # preenchida por build() a partir de game.VERB_LAYOUT
VERB_ROLES = ('walk', 'use', 'give', 'switch')     # papeis que o engine conhece (game.VERB_ROLES)
ENGINE_SOUNDS = ('pickup', 'door')       # ids 1 e 2, tocados pelo proprio engine (game.ENGINE_SOUNDS)
UI_KEYS = ('pw_prompt', 'pw_bad', 'pw_ok', 'pw_label', 'with', 'to', 'thanks', 'alone',
           'title', 'start', 'help', 'menu_keys', 'help_keys')         # 5 ultimos: tela de abertura
UI_DEFAULT = dict(pw_prompt='DIGITE A SENHA (RETURN/ESC):', pw_bad='SENHA INVÁLIDA.', pw_ok='JOGO CARREGADO.',
                  pw_label='SENHA: ', with_=' COM', to=' PARA', thanks='VALEU!',
                  alone='NÃO HÁ OUTRO PERSONAGEM AINDA.', title='', start='INICIAR JOGO',
                  help='AJUDA E HISTÓRIA', menu_keys='SETAS E ESPAÇO ESCOLHEM',
                  help_keys='ESPAÇO: SEGUE    ESC: VOLTA')
BANK_SIZE = 0x4000
BASE = 0x8000
MAX_ROOM_TILES = 172            # 172-191 no banco 2: letras destacadas dos atalhos
ROOM_ROWS = 16
MAX_OBJ = 128
MAX_ACT = 6
MAX_BOX = 8
MAX_VARS = 63
LINE = 32
NARRATOR = 0xFE
CURSOR_PAT = 63
MARKER_PAT = 62                         # seta sobre o personagem selecionado
MARKER = ['................'] * 8 + ['..AAAAAAAAAAA...', '...AAAAAAAAA....', '....AAAAAAA.....',
                                    '.....AAAAA......', '......AAA.......', '.......A........'] + ['................'] * 2
OF_HIDDEN0, OF_DARKOK, OF_ACTOR = 1, 2, 4

# acentos -> codigos livres da fonte (32..95)
ACCENTS = {'Á': '#', 'Ã': '$', 'Â': '%', 'À': '&', 'É': '*', 'Ê': '+', 'Í': ';', 'Ó': '<', 'Õ': '=',
           'Ô': '>', 'Ú': '@', 'Ç': '['}

OP = dict(END=0, BREAK=1, DELAY=2, SAY=3, WAITMSG=4, WALK=5, WAITWALK=6, SETSTATE=7, IFSTATENE=8,
          PICKUP=9, IFNOTOWNED=10, DESTROY=11, SETVAR=12, IFVARNE=13, JUMP=14, CUTSCENE=15, FACE=16,
          START=17, PUT=18, INCVAR=19, IFOWNED=20, IFSTATEEQ=21, IFVAREQ=22, IFNOTEGO=23, IFNOTNEAR=24,
          LIGHTS=25, IFNOTINROOM=26, SETEGO=27, STARTGLOBAL=28, IFEGO=29, IFINROOM=30, IFNEAR=31, GIVE=32,
          SOUND=33, MUSIC=34, SAYB=35)
SAVE_KINDS = {'var': 0, 'state': 1, 'owner': 2, 'room': 3, 'ego': 4}
PSG_CLOCK = 1789772.5
NOTE_NAMES = {'c': 0, 'cs': 1, 'd': 2, 'ds': 3, 'e': 4, 'f': 5, 'fs': 6, 'g': 7, 'gs': 8, 'a': 9, 'as': 10, 'b': 11}
NNOTES = 72                              # C1..B6


class BuildError(Exception):
    pass


# ------------------------------------------------------------------ texto
def encode(s, wrap=True):
    s = s.upper()
    out = ''.join(ACCENTS.get(ch, ch) for ch in s)
    for ch in out:
        if ch != '|' and not 32 <= ord(ch) <= 95:
            raise BuildError(f'caractere sem glifo: {ch!r} em {s!r}')
    if not wrap:
        return out
    lines = []
    for part in out.split('|'):
        cur = ''
        for word in part.split(' '):
            if not cur:
                cur = word
            elif len(cur) + 1 + len(word) <= LINE:
                cur += ' ' + word
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    if len(lines) > 2 or any(len(l) > LINE for l in lines):
        raise BuildError(f'fala nao cabe em 2 linhas de {LINE}: {s!r}')
    return '|'.join(lines)


# ------------------------------------------------------------------ canvas / png
class Canvas:
    def __init__(self, w, h, c=1):
        self.w, self.h = w, h
        self.p = [[c] * w for _ in range(h)]

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.p[y][x] = c

    def get(self, x, y):
        return self.p[y][x] if 0 <= x < self.w and 0 <= y < self.h else 0

    def rect(self, x, y, w, h, c):
        for yy in range(max(0, y), min(self.h, y + h)):
            row = self.p[yy]
            for xx in range(max(0, x), min(self.w, x + w)):
                row[xx] = c

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r + r:
                    self.px(xx, yy, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(n + 1):
            x = round(x0 + (x1 - x0) * i / n)
            y = round(y0 + (y1 - y0) * i / n)
            self.rect(x, y, t, t, c)

    def dither(self, x, y, w, h, c, phase=0):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                if (xx + yy + phase) % 2 == 0:
                    self.px(xx, yy, c)

    def text(self, x, y, s, c, font):
        for ch in encode(s, wrap=False):
            g = font.get(ch)
            if g:
                for gy, row in enumerate(g):
                    for gx, bit in enumerate(row):
                        if bit == '#':
                            self.px(x + gx, y + gy, c)
            x += 6


def nearest(rgb, choices=range(1, 16)):
    r, g, b = rgb
    return min(choices, key=lambda k: (PALETTE[k][0] - r) ** 2 + (PALETTE[k][1] - g) ** 2 + (PALETTE[k][2] - b) ** 2)


def read_png(path):
    """PNG 8 bits (tipos 2, 3 e 6, sem interlace) -> Canvas com cores TMS mais proximas."""
    data = open(path, 'rb').read()
    if data[:8] != b'\x89PNG\r\n\x1a\n':
        raise BuildError(f'{path}: nao e PNG')
    pos, idat, plte, trns = 8, b'', None, None
    while pos < len(data):
        n, typ = struct.unpack('>I4s', data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + n]
        if typ == b'IHDR':
            w, h, depth, ctype, _, _, interlace = struct.unpack('>IIBBBBB', body)
        elif typ == b'PLTE':
            plte = [tuple(body[i:i + 3]) for i in range(0, len(body), 3)]
        elif typ == b'tRNS':
            trns = body
        elif typ == b'IDAT':
            idat += body
        pos += 12 + n
    if depth != 8 or interlace or ctype not in (2, 3, 6):
        raise BuildError(f'{path}: so PNG 8 bits RGB/RGBA/indexado sem interlace')
    bpp = {2: 3, 3: 1, 6: 4}[ctype]
    raw = zlib.decompress(idat)
    stride = w * bpp
    prev = bytearray(stride)
    cv = Canvas(w, h)
    cache = {}
    i = 0
    for y in range(h):
        f = raw[i]; i += 1
        line = bytearray(raw[i:i + stride]); i += stride
        for x in range(stride):
            a = line[x - bpp] if x >= bpp else 0
            b = prev[x]
            c = prev[x - bpp] if x >= bpp else 0
            if f == 1: line[x] = (line[x] + a) & 255
            elif f == 2: line[x] = (line[x] + b) & 255
            elif f == 3: line[x] = (line[x] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        prev = line
        for x in range(w):
            if ctype == 3:
                k = line[x]
                rgb, alpha = plte[k], (trns[k] if trns and k < len(trns) else 255)
            else:
                rgb = tuple(line[x * bpp:x * bpp + 3])
                alpha = line[x * bpp + 3] if ctype == 6 else 255
            if alpha < 128:
                cv.p[y][x] = 1
            else:
                if rgb not in cache:
                    cache[rgb] = nearest(rgb)
                cv.p[y][x] = cache[rgb]
    return cv


def write_png(path, cv, scale=2, mark=None):
    w, h = cv.w * scale, cv.h * scale
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        for x in range(w):
            c = PALETTE[cv.p[y // scale][x // scale]]
            if mark and (x // scale // 8, y // scale) in mark and (x + y) % 4 < 2:
                c = (255, 0, 255)
            raw += bytes(c)
    def chunk(t, d):
        c = t + d
        return struct.pack('>I', len(d)) + c + struct.pack('>I', zlib.crc32(c) & 0xFFFFFFFF)
    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(bytes(raw), 9)) + chunk(b'IEND', b'')
    open(path, 'wb').write(png)


# ------------------------------------------------------------------ tiles Screen 2
class TileSet:
    def __init__(self, room):
        self.room = room
        self.tiles = [bytes(8) + bytes([0x11] * 8)]
        self.index = {self.tiles[0]: 0}
        self.clash = set()     # (coluna de tile, linha de pixel)

    def cell(self, cv, cx, cy):
        pat, col = [], []
        for line in range(8):
            y = cy * 8 + line
            px = [cv.p[y][cx * 8 + i] or 1 for i in range(8)]
            cs = [c for c, _ in Counter(px).most_common()]
            if len(cs) == 1:
                pat.append(0); col.append(cs[0] * 17)
                continue
            a, b = cs[0], cs[1]
            if len(cs) > 2:
                self.clash.add((cx, y))
            fg, bg = max(a, b), min(a, b)
            bits = 0
            for i, p in enumerate(px):
                if nearest(PALETTE[p], (fg, bg)) == fg:
                    bits |= 0x80 >> i
            pat.append(bits); col.append(fg << 4 | bg)
        key = bytes(pat + col)
        if key not in self.index:
            if len(self.tiles) >= MAX_ROOM_TILES:
                raise BuildError(f'sala {self.room}: mais de {MAX_ROOM_TILES} tiles unicos')
            self.index[key] = len(self.tiles)
            self.tiles.append(key)
        return self.index[key]

    def render(self, cmap, w):
        cv = Canvas(w * 8, ROOM_ROWS * 8)
        for i, t in enumerate(cmap):
            cx, cy = i % w, i // w
            tile = self.tiles[t]
            for line in range(8):
                fg, bg = tile[8 + line] >> 4, tile[8 + line] & 15
                for x in range(8):
                    cv.p[cy * 8 + line][cx * 8 + x] = fg if tile[line] & (0x80 >> x) else bg
        return cv


# ------------------------------------------------------------------ blobs com bancos
class Linker:
    def __init__(self):
        self.syms = {}       # sym -> (bank, addr)
        self.fix = []        # (blob, pos, sym, kind)

    def resolve(self):
        for blob, pos, sym, kind in self.fix:
            if sym is None:
                continue
            if sym not in self.syms:
                raise BuildError(f'simbolo indefinido: {sym}')
            bank, addr = self.syms[sym]
            if kind == 'a':
                struct.pack_into('<H', blob.b, pos, addr)
            else:
                blob.b[pos] = bank


class Blob:
    def __init__(self, linker, bank=None):
        self.L, self.bank, self.b = linker, bank, bytearray()
        self.local = {}

    def here(self):
        return len(self.b)

    def u8(self, v):
        if not 0 <= v < 256:
            raise BuildError(f'byte fora da faixa: {v}')
        self.b.append(v)

    def u16(self, v):
        self.b += struct.pack('<H', v)

    def ref(self, sym):
        self.L.fix.append((self, len(self.b), sym, 'a')); self.u16(0)

    def refbank(self, sym):
        self.L.fix.append((self, len(self.b), sym, 'b')); self.u8(0)

    def label(self, sym):
        if sym in self.local:
            raise BuildError(f'simbolo duplicado {sym}')
        self.local[sym] = len(self.b)

    def raw(self, data):
        self.b += data

    def text(self, s, wrap=True):
        self.b += encode(s, wrap).encode('ascii') + b'\0'

    def place(self, bank):
        """Fixa o banco e publica os simbolos com endereco absoluto (0x8000 + offset)."""
        self.bank = bank
        for sym, off in self.local.items():
            self.L.syms[sym] = (bank, BASE + off)


# ------------------------------------------------------------------ sprites
def sprite16(rows, chars):
    if len(rows) != 16 or any(len(r) != 16 for r in rows):
        raise BuildError(f'sprite precisa ser 16x16: {rows}')
    def q(x0, y0):
        return bytes(sum(0x80 >> i for i in range(8) if rows[y0 + y][x0 + i] in chars) for y in range(8))
    return q(0, 0) + q(0, 8) + q(8, 0) + q(8, 8)


def mirror(rows):
    return [r[::-1] for r in rows]


# ------------------------------------------------------------------ walkboxes
def compile_boxes(room):
    boxes = room['boxes']
    n = len(boxes)
    if not 1 <= n <= MAX_BOX:
        raise BuildError(f'sala {room["name"]}: 1..{MAX_BOX} walkboxes')
    def inter(a, b):
        x1, y1 = max(a[0], b[0]), max(a[1], b[1])
        x2, y2 = min(a[2], b[2]), min(a[3], b[3])
        return (x1, y1, x2, y2) if x1 <= x2 and y1 <= y2 else None
    adj = {i: [j for j in range(n) if j != i and inter(boxes[i], boxes[j])] for i in range(n)}
    nexthop = [[0xFF] * n for _ in range(n)]
    for src in range(n):
        nexthop[src][src] = src
        first = {src: None}
        q = deque([src])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if v not in first:
                    first[v] = v if u == src else first[u]
                    q.append(v)
        for dst, f in first.items():
            if dst != src:
                nexthop[src][dst] = f
    gates = [[(0, 0)] * n for _ in range(n)]
    for i in range(n):
        for j in adj[i]:
            x1, y1, x2, y2 = inter(boxes[i], boxes[j])
            gates[i][j] = ((x1 + x2) // 2, (y1 + y2) // 2)
    return boxes, nexthop, gates


# ------------------------------------------------------------------ scripts
class ScriptCompiler:
    def __init__(self, blob, objs, rooms, actors, sounds=(), music=()):
        self.b, self.obj, self.rooms, self.actors = blob, objs, rooms, actors
        self.sounds, self.music = list(sounds), list(music)
        self.vars = {}
        self.n = 0
        self.texts, self.textsym = [], {}
        self.alias = {}

    def say(self, b, who, s):
        """falas vao para bancos de texto (fora do banco GLOBAL): SAYB quem, banco, ponteiro"""
        if s not in self.textsym:
            sym = f'txt:{len(self.texts)}'
            T = Blob(b.L)
            T.label(sym); T.text(s)
            self.texts.append(T)
            self.textsym[s] = sym
        sym = self.textsym[s]
        b.u8(OP['SAYB']); b.u8(who); b.refbank(sym); b.ref(sym)

    def oid(self, name):
        if name not in self.obj:
            raise BuildError(f'objeto desconhecido {name}')
        return self.obj[name]

    def aid(self, name):
        if name == 'ego':
            return 0
        if name not in self.actors:
            raise BuildError(f'ator desconhecido {name}')
        return self.actors[name]

    def rid(self, name):
        if name == 'NENHUMA':                     # put ATOR NENHUMA 0 0: tira o ator de cena
            return 0
        if name not in self.rooms:
            raise BuildError(f'sala desconhecida {name}')
        return self.rooms[name]

    def var(self, name):
        name = self.alias.get(name, name)      # VAR_ALIAS: variavel de um ato reaproveita a de outro
        if name not in self.vars:
            if len(self.vars) >= MAX_VARS:
                raise BuildError('variaveis demais')
            self.vars[name] = len(self.vars) + 1
        return self.vars[name]

    def compile_block(self, sym, body):
        self.b.label(sym)
        self.n += 1
        stack = []
        for ln, toks in body:
            try:
                self.stmt(toks, stack)
            except (BuildError, ValueError, IndexError) as e:
                raise BuildError(f'script.scu:{ln}: {e} -> {" ".join(toks)}')
        if stack:
            raise BuildError(f'{sym}: if/loop sem fechamento')
        self.b.u8(OP['END'])

    def cond(self, t):
        neg = t[0] == 'not'
        if neg:
            t = t[1:]
        b, k = self.b, t[0]
        pick = lambda pos, negop: OP[negop if neg else pos]
        if k == 'state':
            b.u8(pick('IFSTATENE', 'IFSTATEEQ')); b.u8(self.oid(t[1])); b.u8(int(t[2]))
        elif k == 'var':
            b.u8(pick('IFVARNE', 'IFVAREQ')); b.u8(self.var(t[1])); b.u8(int(t[2]))
        elif k == 'owned':
            b.u8(pick('IFNOTOWNED', 'IFOWNED')); b.u8(self.oid(t[1]))
        elif k == 'ego':
            b.u8(pick('IFNOTEGO', 'IFEGO')); b.u8(self.aid(t[1]))
        elif k == 'near':
            b.u8(pick('IFNOTNEAR', 'IFNEAR')); b.u8(self.aid(t[1])); b.u8(self.aid(t[2])); b.u8(int(t[3]))
        elif k == 'inroom':
            b.u8(pick('IFNOTINROOM', 'IFINROOM')); b.u8(self.aid(t[1])); b.u8(self.rid(t[2]))
        else:
            raise BuildError('condicao invalida')
        pos = b.here()
        b.u16(0)
        return pos

    def patch(self, pos, off):
        self.b.L.fix.append((self.b, pos, ('@', off), 'rel'))

    def stmt(self, t, stack):
        b, op = self.b, t[0]
        if op in ('say', 'sayas', 'narrate'):
            who, s = {'say': (0, t[-1]), 'sayas': (self.aid(t[1]) if op == 'sayas' else 0, t[-1]),
                      'narrate': (NARRATOR, t[-1])}[op]
            self.say(b, who, s)
        elif op == 'waitmsg':
            b.u8(OP['WAITMSG'])
        elif op == 'walk':
            b.u8(OP['WALK']); b.u8(self.aid(t[1])); b.u16(int(t[2])); b.u8(int(t[3]))
        elif op == 'waitwalk':
            b.u8(OP['WAITWALK']); b.u8(self.aid(t[1]))
        elif op == 'put':
            b.u8(OP['PUT']); b.u8(self.aid(t[1])); b.u8(self.rid(t[2])); b.u16(int(t[3])); b.u8(int(t[4]))
        elif op == 'face':
            b.u8(OP['FACE']); b.u8(self.aid(t[1])); b.u8(0 if t[2] == 'right' else 1)
        elif op == 'state':
            b.u8(OP['SETSTATE']); b.u8(self.oid(t[1])); b.u8(int(t[2]))
        elif op in ('pickup', 'destroy'):
            b.u8(OP[op.upper()]); b.u8(self.oid(t[1]))
        elif op == 'give':
            b.u8(OP['GIVE']); b.u8(self.oid(t[1])); b.u8(self.aid(t[2]))
        elif op == 'setvar':
            b.u8(OP['SETVAR']); b.u8(self.var(t[1])); b.u8(int(t[2]))
        elif op == 'incvar':
            b.u8(OP['INCVAR']); b.u8(self.var(t[1]))
        elif op == 'delay':
            b.u8(OP['DELAY']); b.u8(int(t[1]))
        elif op == 'break':
            b.u8(OP['BREAK'])
        elif op == 'stop':
            b.u8(OP['END'])
        elif op == 'cutscene':
            b.u8(OP['CUTSCENE']); b.u8(1 if t[1] == 'on' else 0)
        elif op == 'lights':
            b.u8(OP['LIGHTS']); b.u8(1 if t[1] == 'on' else 0)
        elif op == 'setego':
            b.u8(OP['SETEGO']); b.u8(self.aid(t[1]))
        elif op == 'sound':
            if t[1] not in self.sounds:
                raise BuildError(f'som desconhecido {t[1]}')
            b.u8(OP['SOUND']); b.u8(self.sounds.index(t[1]) + 1)
        elif op == 'music':
            if t[1] != 'off' and t[1] not in self.music:
                raise BuildError(f'musica desconhecida {t[1]}')
            b.u8(OP['MUSIC']); b.u8(0 if t[1] == 'off' else self.music.index(t[1]) + 1)
        elif op in ('start', 'startglobal'):
            b.u8(OP[op.upper()]); b.ref('script:' + t[1])
        elif op == 'if':
            stack.append(('if', self.cond(t[1:])))
        elif op == 'else':
            kind, pos = stack.pop()
            if kind != 'if':
                raise BuildError('else sem if')
            b.u8(OP['JUMP'])
            j = b.here(); b.u16(0)
            self.patch(pos, b.here())
            stack.append(('else', j))
        elif op == 'endif':
            kind, pos = stack.pop()
            if kind not in ('if', 'else'):
                raise BuildError('endif sem if')
            self.patch(pos, b.here())
        elif op == 'loop':
            stack.append(('loop', b.here()))
        elif op == 'endloop':
            kind, pos = stack.pop()
            if kind != 'loop':
                raise BuildError('endloop sem loop')
            b.u8(OP['JUMP'])
            self.patch(b.here(), pos)
            b.u16(0)
        else:
            raise BuildError('instrucao desconhecida')


def compile_music(name, spec):
    """spec = dict(unit=frames por unidade, a='e4:4 r:2 ...', b='...', loop=True[, vol=(a, b)])
    -> 2 fluxos (nota, frames). vol opcional: volume de ataque por voz (0xFD,vol no inicio do fluxo)."""
    out = []
    vol = spec.get('vol')
    for i, ch in enumerate(('a', 'b')):
        data = bytearray()
        if vol is not None:
            v = vol[i] if isinstance(vol, (tuple, list)) else vol
            if not 1 <= v <= 15:
                raise BuildError(f'musica {name}: volume invalido {v}')
            data += bytes([0xFD, v])
        for tok in spec[ch].split():
            note, dur = tok.split(':')
            frames = int(dur) * spec['unit']
            if not 2 <= frames <= 255:
                raise BuildError(f'musica {name}: duracao invalida em {tok}')
            if note == 'r':
                n = 0
            else:
                pitch, octv = note[:-1], int(note[-1])
                if pitch not in NOTE_NAMES:
                    raise BuildError(f'musica {name}: nota invalida {tok}')
                n = 12 * (octv + 1) + NOTE_NAMES[pitch] - 23
                if not 1 <= n <= NNOTES:
                    raise BuildError(f'musica {name}: nota fora da faixa {tok}')
            data += bytes([n, frames])
        data.append(0xFF if spec.get('loop', True) else 0xFE)
        data.append(0)
        out.append(bytes(data))
    return out


def compile_sfx(name, steps):
    """steps = [(periodo_tom|None, periodo_ruido|None, volume)], 1 por frame."""
    data = bytearray()
    for tone, noise, vol in steps:
        if not 0 <= vol <= 15 or (tone is not None and not 1 <= tone <= 4095) or \
                (noise is not None and not 0 <= noise <= 31):
            raise BuildError(f'som {name}: passo invalido {(tone, noise, vol)}')
        f = vol | (0x40 if tone is not None else 0) | (0x80 if noise is not None else 0)
        t = tone or 0
        data += bytes([f, t & 0xFF, t >> 8, noise or 0])
    return bytes(data) + b'\xFF'


def parse_scu(path):
    blocks, cur = [], None
    for ln, line in enumerate(open(path, encoding='utf-8'), 1):
        try:
            toks = shlex.split(line, comments=True)
        except ValueError as e:
            raise BuildError(f'script.scu:{ln}: {e}')
        if not toks:
            continue
        if cur is None:
            cur = (ln, toks, [])
        elif toks == ['end']:
            blocks.append(cur)
            cur = None
        else:
            cur[2].append((ln, toks))
    if cur:
        raise BuildError(f'script.scu:{cur[0]}: bloco sem end')
    return blocks


# ------------------------------------------------------------------ build
def bitmap_room(gamedir, outdir, ri, room, robjs, init, L, report, layout, obj_imgs):
    """Sala pintada/fotografica: cada celula 8x8 tem padrao proprio (conversor do msx1-image).
    room['paint'](cv) pinta o fundo num tools/paint.Canvas (coordenadas 256x128, pintado 4x maior);
    room['image'] = PNG fotografico (pode ter 'paint' por cima). Objetos com 'images' sao pintados por
    o['paint'](cv, estado) so nas imagens deles; objetos sem 'images' fazem parte do fundo."""
    import bitmap
    from PIL import Image
    if room['width'] != 32:
        raise BuildError(f'sala bitmap {room["name"]}: largura precisa ser 32 (sem rolagem)')
    import paint

    def render(states, only=None):
        if room.get('image'):
            cv = paint.Canvas.from_image(os.path.join(gamedir, room['image']))
        else:
            cv = paint.Canvas()
        if room.get('paint'):
            room['paint'](cv)
        for o in robjs:
            if o.get('art') and o['name'] in (only or ()):       # imagem de estado vinda de um arquivo
                x, y, ow, oh = o['rect']
                if states[o['name']] in o['art']:                # estado sem imagem = a base
                    cv.paste_from(os.path.join(gamedir, o['art'][states[o['name']]]),
                                  x * 8, y * 8, ow * 8, oh * 8)
            elif o.get('paint') and (not o.get('images') or o['name'] in (only or ())):
                o['paint'](cv, states[o['name']])
        if room.get('post'):
            room['post'](cv)                # luz/vinheta finais, por cima de tudo
        return bitmap.snap(cv.image(), room['snap'], room.get('faces', ())) if room.get('snap') else cv.image()

    jobs = [render(init)]
    jstates = [init]
    keys = []
    for o in robjs:
        x, y, ow, oh = o['rect']
        if x + ow > 32 or y + oh > ROOM_ROWS:
            raise BuildError(f'{o["name"]}: retangulo fora da sala')
        for s in o.get('images', ()):
            st = dict(init); st.update(o.get('context', {})); st[o['name']] = s
            ctx = [n for n in o.get('context', {})] + [o['name']]
            jobs.append(render(st, ctx))
            jstates.append(st)
            keys.append((o, s))
    vrams = bitmap.encode_many(jobs, room.get('method', 'spatial'), os.path.join(outdir, 'sc2cache'))
    # pessoas e retoques feitos a mao: carimbados na VRAM ja convertida (sem pontilhado em cima deles)
    vrams = [bitmap.stamp(v, room.get('fills', ()), room.get('sprites', ()), st) for v, st in zip(vrams, jstates)]
    pat, col = bitmap.cells(vrams[0])
    B = Blob(L)
    B.label(f'roompat:{ri}'); B.raw(pat)
    B.label(f'roomcol:{ri}'); B.raw(col)
    B.label(f'roommap:{ri}'); B.raw(bytes(bitmap.names()))
    shot = bitmap.decode(pat, col, PALETTE)
    for (o, s), vram in zip(keys, vrams[1:]):
        x, y, ow, oh = o['rect']
        p2, c2 = bitmap.cells(vram)
        ts = [(yy * 32 + xx) * 8 for yy in range(y, y + oh) for xx in range(x, x + ow)]
        B.label(f'img:{o["name"]}:{s}')
        ip, ic = b''.join(p2[t:t + 8] for t in ts), b''.join(c2[t:t + 8] for t in ts)
        B.raw(ip); B.raw(ic)
        obj_imgs[(o['name'], s)] = None
        layout.setdefault('bmimg', {}).setdefault(o['name'], {})[s] = [ip.hex(), ic.hex()]
        if s == init[o['name']]:
            part = bitmap.decode(p2, c2, PALETTE).crop((x * 8, y * 8, (x + ow) * 8, (y + oh) * 8))
            shot.paste(part, (x * 8, y * 8))
    name = room['name'].lower()
    jobs[0].resize((512, 256), Image.LANCZOS).save(os.path.join(outdir, f'source_{name}.png'))
    shot.resize((512, 256), Image.NEAREST).save(os.path.join(outdir, f'preview_{name}.png'))
    boxes, nexthop, gates = compile_boxes(room)
    B.label(f'boxes:{ri}')
    for x1, y1, x2, y2 in boxes:
        B.u16(x1); B.u16(x2); B.u8(y1); B.u8(y2)
    B.label(f'nexthop:{ri}')
    for row in nexthop:
        for v in row: B.u8(v)
    B.label(f'gates:{ri}')
    for row in gates:
        for gxx, gyy in row: B.u16(gxx); B.u8(gyy)
    B.label(f'room:{ri}')
    B.u8(32); B.u8(0); B.ref(f'roompat:{ri}'); B.ref(f'roomcol:{ri}'); B.ref(f'roommap:{ri}')
    B.u8(len(boxes)); B.ref(f'boxes:{ri}'); B.ref(f'nexthop:{ri}'); B.ref(f'gates:{ri}')
    B.ref(f'enter:{ri}' if room.get('enter') else None)
    layout['rooms'][ri] = {'name': room['name'], 'w': 32, 'map': bitmap.names(), 'bitmap': True,
                           'pat': pat.hex(), 'col': col.hex()}
    report.append(f'sala {ri:d} {room["name"]:<12} 32x{ROOM_ROWS}  bitmap 512 tiles  boxes {len(boxes)}  '
                  f'{len(B.b)} bytes')
    return B


def build(gamedir, outdir):
    spec = importlib.util.spec_from_file_location('game', os.path.join(gamedir, 'game.py'))
    game = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(game)
    import codex_art
    codex_art.apply(game, gamedir)          # arte gerada e versionada em art/ (se o jogo tiver manifest)
    game.encode = encode
    os.makedirs(outdir, exist_ok=True)
    # opcionais com padrao
    for name, val in (('SOUNDS', {}), ('MUSIC', {}), ('SAVE', []), ('ENGINE_SOUNDS', {}), ('UI', {}), ('HELP', []),
                      ('CURSOR_HOT', (0, 0)), ('NARRATOR_COLOR', 14), ('UI_COLOR', 11)):
        if not hasattr(game, name):
            setattr(game, name, val)
    # verbos: (nome nos scripts, linha, coluna, tecla[, rotulo na tela])
    game.VERB_LAYOUT = [tuple(v) + ((v[0],) if len(v) == 4 else ()) for v in game.VERB_LAYOUT]
    VERBS[:] = [v[0] for v in game.VERB_LAYOUT]
    roles = getattr(game, 'VERB_ROLES', {})
    if 'walk' not in roles:
        raise BuildError("VERB_ROLES precisa de 'walk'")
    for r, v in roles.items():
        if r not in VERB_ROLES or v not in VERBS:
            raise BuildError(f'VERB_ROLES: {r}={v} invalido')

    rooms = {r['name']: i + 1 for i, r in enumerate(game.ROOMS)}
    actors = {a['name']: i + 1 for i, a in enumerate(game.ACTORS)}
    objs = {o['name']: i + 1 for i, o in enumerate(game.OBJECTS)}
    if len(objs) > MAX_OBJ or len(actors) > MAX_ACT:
        raise BuildError('objetos/atores demais')
    for o in game.OBJECTS:
        if o['room'] not in rooms and o['room'] not in (None, 'NENHUMA') and not o.get('actor'):
            raise BuildError(f'{o["name"]}: sala desconhecida {o["room"]}')
    L = Linker()
    report = []
    layout = {'rooms': {}, 'objects': {}, 'actors': actors, 'vars': None}

    # ---------------- salas (cada uma num blob, empacotadas nos bancos 2+)
    room_blobs, obj_imgs = [], {}
    for ri, room in enumerate(game.ROOMS, 1):
        w = room['width']
        robjs = [o for o in game.OBJECTS if o['room'] == room['name'] and not o.get('actor')]
        init = {o['name']: o.get('state', 0) for o in robjs}

        def render(states, room=room, robjs=robjs, w=w):
            if room.get('png'):
                cv = read_png(os.path.join(gamedir, room['png']))
                if (cv.w, cv.h) != (w * 8, ROOM_ROWS * 8):
                    raise BuildError(f'{room["png"]}: precisa ter {w * 8}x{ROOM_ROWS * 8}')
            else:
                cv = Canvas(w * 8, ROOM_ROWS * 8)
                room['draw'](cv)
            for o in robjs:
                if o.get('draw'):
                    o['draw'](cv, states[o['name']])
            return cv

        if room.get('paint') or room.get('image'):
            room_blobs.append(bitmap_room(gamedir, outdir, ri, room, robjs, init, L, report, layout, obj_imgs))
            continue
        ts = TileSet(room['name'])
        base = render(init)
        cmap = [ts.cell(base, x, y) for y in range(ROOM_ROWS) for x in range(w)]
        for o in robjs:
            x, y, ow, oh = o['rect']
            if x + ow > w or y + oh > ROOM_ROWS:
                raise BuildError(f'{o["name"]}: retangulo fora da sala')
            for s in o.get('images', ()):
                st = dict(init); st.update(o.get('context', {})); st[o['name']] = s
                cv = render(st)
                obj_imgs[(o['name'], s)] = [ts.cell(cv, xx, yy) for yy in range(y, y + oh) for xx in range(x, x + ow)]
        boxes, nexthop, gates = compile_boxes(room)

        name = room['name'].lower()
        write_png(os.path.join(outdir, f'preview_{name}.png'), ts.render(cmap, w))
        if ts.clash:
            write_png(os.path.join(outdir, f'clash_{name}.png'), base, mark=ts.clash)
        report.append(f'sala {ri:d} {room["name"]:<12} {w}x{ROOM_ROWS}  tiles {len(ts.tiles):3d}/{MAX_ROOM_TILES}  '
                      f'boxes {len(boxes)}  linhas c/ clash {len(ts.clash)}')
        layout['rooms'][ri] = {'name': room['name'], 'w': w, 'map': cmap}

        B = Blob(L)
        B.label(f'roompat:{ri}')
        for t in ts.tiles: B.raw(t[:8])
        B.label(f'roomcol:{ri}')
        for t in ts.tiles: B.raw(t[8:])
        B.label(f'roommap:{ri}')
        B.raw(bytes(cmap))
        for o in robjs:
            for s in o.get('images', ()):
                B.label(f'img:{o["name"]}:{s}')
                B.raw(bytes(obj_imgs[(o['name'], s)]))
        B.label(f'boxes:{ri}')
        for x1, y1, x2, y2 in boxes:
            B.u16(x1); B.u16(x2); B.u8(y1); B.u8(y2)
        B.label(f'nexthop:{ri}')
        for row in nexthop:
            for v in row: B.u8(v)
        B.label(f'gates:{ri}')
        for row in gates:
            for gxx, gyy in row: B.u16(gxx); B.u8(gyy)
        B.label(f'room:{ri}')
        B.u8(w); B.u8(len(ts.tiles)); B.ref(f'roompat:{ri}'); B.ref(f'roomcol:{ri}'); B.ref(f'roommap:{ri}')
        B.u8(len(boxes)); B.ref(f'boxes:{ri}'); B.ref(f'nexthop:{ri}'); B.ref(f'gates:{ri}')
        B.ref(f'enter:{ri}' if room.get('enter') else None)
        room_blobs.append(B)

    # empacota salas nos bancos (first fit); a MegaROM cresce ate 512 KB conforme precisar
    NB = 30
    banks = [[] for _ in range(NB)]
    used = [0] * NB
    for B in room_blobs:
        if len(B.b) > BANK_SIZE:
            raise BuildError('sala maior que um banco de 16 KB')
        for i in range(NB):
            if used[i] + len(B.b) <= BANK_SIZE:
                B.offset = used[i]
                used[i] += len(B.b)
                banks[i].append(B)
                break
        else:
            raise BuildError('salas nao cabem na MegaROM de 512 KB')
    for i, bl in enumerate(banks):
        for B in bl:
            B.bank = i + 2
            for sym, off in B.local.items():
                L.syms[sym] = (i + 2, BASE + B.offset + off)

    # ---------------- banco GLOBAL
    G = Blob(L)
    G.ref('script:boot'); G.ref('verbs'); G.ref('defaults'); G.ref('objects'); G.u8(len(objs))
    G.ref('rooms'); G.ref('font'); G.ref('sprites'); nspr_at = len(G.b); G.u8(0)
    G.ref('actors'); G.u8(len(actors)); G.u8(len(VERBS)); G.ref('costumes')
    G.u8(game.NARRATOR_COLOR); G.u8(game.UI_COLOR << 4 | 1)
    G.ref('sfx'); G.ref('music'); G.ref('notes'); G.ref('save'); G.u8(len(game.SAVE))
    for r in VERB_ROLES:
        G.u8(VERBS.index(roles[r]) + 1 if r in roles else 0)
    G.u8(game.CURSOR_HOT[0]); G.u8(game.CURSOR_HOT[1])
    G.ref('ui')
    # tela de abertura: sala com title=True (a ultima, fora da senha), musica e paginas de ajuda
    titles = [ri for ri, r in enumerate(game.ROOMS, 1) if r.get('title')]
    if titles and (len(titles) > 1 or titles[0] != len(game.ROOMS)):
        raise BuildError('a sala de abertura (title=True) tem de ser uma so e a ultima de ROOMS')
    title = game.ROOMS[-1] if titles else {}
    G.u8(titles[0] if titles else 0)
    G.u8(list(game.MUSIC).index(title['music']) + 1 if title.get('music') else 0)
    G.ref('help')
    G.label('help')
    for i in range(len(game.HELP)):
        G.ref(f'help:{i}')
    G.u16(0)
    for i, page in enumerate(game.HELP):
        bad = set(page) & set(ACCENTS.values())
        if bad:
            raise BuildError(f'HELP pagina {i + 1}: {"".join(sorted(bad))} sao acentos na fonte; use outro sinal')
        lines = page.split('|')
        if len(lines) > 21 or any(len(encode(l, wrap=False)) > 31 for l in lines):
            raise BuildError(f'HELP pagina {i + 1}: maximo 21 linhas de 31 caracteres')
        G.label(f'help:{i}'); G.text(page, wrap=False)

    ui = dict(UI_DEFAULT)
    for k, v in game.UI.items():
        ui['with_' if k == 'with' else k] = v
    for k in UI_KEYS:
        G.label('ui:' + k); G.text(ui['with_' if k == 'with' else k], wrap=False)
    G.label('ui')
    for k in UI_KEYS:
        G.ref('ui:' + k)

    # ---------------- som: ids 1 e 2 = sons do engine (podem faltar), depois o resto na ordem de SOUNDS
    for r, name in game.ENGINE_SOUNDS.items():
        if r not in ENGINE_SOUNDS or name not in game.SOUNDS:
            raise BuildError(f'ENGINE_SOUNDS: {r}={name} invalido')
    sounds = [game.ENGINE_SOUNDS.get(r) for r in ENGINE_SOUNDS]
    sounds += [n for n in game.SOUNDS if n not in sounds]
    G.label('notes')
    G.u16(0)
    for n in range(1, NNOTES + 1):
        f = 440 * 2 ** ((n + 23 - 69) / 12)
        G.u16(min(4095, round(PSG_CLOCK / (16 * f))))
    for name in game.SOUNDS:
        G.label('sfxdata:' + name); G.raw(compile_sfx(name, game.SOUNDS[name]))
    G.label('sfx')
    G.u16(0)
    for name in sounds:
        G.ref('sfxdata:' + name if name else None)
    music = list(game.MUSIC)
    for name in music:
        a, b = compile_music(name, game.MUSIC[name])
        G.label(f'mus:{name}:a'); G.raw(a)
        G.label(f'mus:{name}:b'); G.raw(b)
    G.label('music')
    for name in music:
        G.ref(f'mus:{name}:a'); G.ref(f'mus:{name}:b')

    G.label('font')
    for code in range(32, 96):
        rows = [0] * 8
        for y, r in enumerate(game.FONT.get(chr(code), [])):
            rows[y] = sum(0x80 >> (x + 1) for x, ch in enumerate(r) if ch == '#')
        G.raw(bytes(rows))

    # sprites: costumes empacotados a partir do padrao 0; cursor no 63
    G.label('sprites')
    pats, cos_base, cos_legs, blocks = [], {}, {}, {}

    def block(frames):
        """Padroes A/B de cada frame, direita e depois espelhado; blocos identicos sao compartilhados."""
        key = tuple(tuple(fr) for fr in frames)
        if key not in blocks:
            blocks[key] = len(pats)
            for flip in (False, True):
                for fr in frames:
                    fr = mirror(fr) if flip else fr
                    pats.extend([sprite16(fr, 'A'), sprite16(fr, 'B')])
        return blocks[key]

    for cname, cos in game.COSTUMES.items():
        if cos['halves'] == 2:
            cos_base[cname] = block([cos['top']])
            cos_legs[cname] = block(cos['bottom'])
            if len(cos['bottom']) != 3:
                raise BuildError(f'costume {cname}: precisa de 3 frames de pernas')
        else:
            cos_base[cname] = block(cos['frames'])
            cos_legs[cname] = 0
    npats = len(pats)
    if npats > MARKER_PAT:
        raise BuildError(f'padroes de sprite demais: {npats} (max {MARKER_PAT})')
    # so os padroes usados; seta e cursor vao logo depois (o engine os copia para 62 e 63)
    G.b[nspr_at] = npats
    pats += [sprite16(getattr(game, 'MARKER', MARKER), 'A'), sprite16(game.CURSOR, 'A')]
    for p in pats:
        G.raw(p)

    G.label('costumes')
    cos_ids = {}
    for i, (cname, cos) in enumerate(game.COSTUMES.items()):
        cos_ids[cname] = i
        G.u8(cos_base[cname]); G.u8(cos['halves'])
        for c in (list(cos['colors']) + [0, 0, 0, 0])[:4]:
            G.u8(c)
        G.u8(cos_legs[cname]); G.u8(0)

    G.label('actors')
    for a in game.ACTORS:
        G.u8(cos_ids[a['costume']]); G.u8(rooms.get(a['room'], 0)); G.u16(a['x']); G.u8(a['y'])
        G.u8(1 if a.get('dir') == 'left' else 0); G.u8(a['color'])
        G.u8((1 if a.get('playable') else 0) | (2 if a.get('slow') else 0))

    G.label('rooms')
    for ri, room in enumerate(game.ROOMS, 1):
        x1, y1, x2, y2 = room['boxes'][0]
        sx, sy = room.get('spawn', ((x1 + x2) // 2, (y1 + y2) // 2))
        G.refbank(f'room:{ri}'); G.ref(f'room:{ri}'); G.u16(sx); G.u8(sy)

    for o in game.OBJECTS:
        G.label('name:' + o['name']); G.text(o['label'], wrap=False)
        if len(o['label']) > (9 if o.get('item') else 24):
            raise BuildError(f'nome longo demais: {o["label"]}')
    keys = [v[3] for v in game.VERB_LAYOUT]
    if len(set(keys)) != len(keys):
        raise BuildError(f'teclas de verbo repetidas: {keys}')
    for i, (_, row, col, key, label) in enumerate(game.VERB_LAYOUT):
        if key not in label or not key.isalpha():
            raise BuildError(f'verbo {label}: tecla {key} precisa ser uma letra do rotulo')
        G.label(f'verbname:{i}'); G.text(label, wrap=False)

    sc = ScriptCompiler(G, objs, rooms, actors, sounds, music)
    sc.alias = dict(getattr(game, 'VAR_ALIAS', {}))
    for k, v in sc.alias.items():
        if k == v or v in sc.alias:
            raise BuildError(f'VAR_ALIAS: {k} -> {v} invalido')
    entries = {o['name']: [] for o in game.OBJECTS}
    defaults = {}
    for ln, head, body in parse_scu(os.path.join(gamedir, 'script.scu')):
        k = head[0]
        if k == 'script':
            sc.compile_block('script:' + head[1], body)
        elif k == 'room':
            ri = rooms[head[1]]
            game.ROOMS[ri - 1]['enter'] = True
            sc.compile_block(f'enter:{ri}', body)
        elif k == 'on':
            verb, target = head[1], head[2]
            if verb not in VERBS or target not in objs:
                raise BuildError(f'script.scu:{ln}: verbo/objeto invalido em {head}')
            wo = objs[head[4]] if len(head) > 4 and head[3] == 'with' else 0
            sym = f'on:{verb}:{target}:{wo}'
            sc.compile_block(sym, body)
            entries[target].append((VERBS.index(verb) + 1, wo, sym))
        elif k == 'default':
            sym = 'default:' + '_'.join(head[1:])
            sc.compile_block(sym, body)
            for v in head[1:]:
                defaults[VERBS.index(v) + 1] = sym
        else:
            raise BuildError(f'script.scu:{ln}: bloco desconhecido {head}')
    # salas com script de entrada: corrige a referencia (o blob da sala ja foi montado)
    for ri, room in enumerate(game.ROOMS, 1):
        if room.get('enter'):
            B = room_blobs[ri - 1]
            L.fix.append((B, B.local[f'room:{ri}'] + 15, f'enter:{ri}', 'a'))

    for o in game.OBJECTS:
        G.label('verbs:' + o['name'])
        for v, wo, sym in entries[o['name']]:
            G.u8(v); G.u8(wo); G.ref(sym)
        G.u8(0xFF)

    G.label('objects')
    for o in game.OBJECTS:
        flags = (OF_HIDDEN0 if o.get('hidden') else 0) | (OF_DARKOK if o.get('darkok') else 0)
        if o.get('actor'):
            flags |= OF_ACTOR
            G.u8(0); G.u8(0); G.u8(0); G.u8(0); G.u8(0); G.u8(flags); G.u16(0); G.u8(0); G.u8(0)
            G.u16(0); G.u16(0)
        else:
            x, y, ow, oh = o['rect']
            wx, wy = o.get('walk', (x * 8 + ow * 4, 108))
            G.u8(rooms.get(o['room'], 0)); G.u8(x); G.u8(y); G.u8(ow); G.u8(oh); G.u8(flags)
            G.u16(wx); G.u8(wy); G.u8(o.get('state', 0))
            for s in (0, 1):
                G.ref(f'img:{o["name"]}:{s}' if (o['name'], s) in obj_imgs else None)
        G.ref('name:' + o['name']); G.ref('verbs:' + o['name'])
        G.u8(actors[o['actor']] if o.get('actor') else 0); G.u8(0)

    G.label('save')
    save_bits = 8
    for kind, name, bits in game.SAVE:
        if kind == 'var':
            if name not in sc.vars:
                raise BuildError(f'SAVE: variavel {name} nao usada nos scripts')
            idx = sc.vars[name]
        elif kind in ('state', 'owner'):
            idx = objs[name]
        elif kind == 'room':
            idx = actors[name]
        elif kind == 'ego':
            idx = 0
        else:
            raise BuildError(f'SAVE: tipo invalido {kind}')
        G.u8(SAVE_KINDS[kind]); G.u8(idx); G.u8(bits)
        save_bits += bits
    if save_bits > 96:
        raise BuildError(f'senha grande demais: {save_bits} bits')
    # campo de sala com poucos bits: o jogo declara em SAVE_ROOMS as salas por onde o ator anda
    allowed = getattr(game, 'SAVE_ROOMS', {})
    for k, name, b in game.SAVE:
        if k != 'room':
            continue
        if name in allowed:
            bad = [r for r in allowed[name] if rooms[r] >= 1 << b]
            if bad:
                raise BuildError(f'SAVE: sala de {name} em {b} bits nao comporta {bad}')
        elif len(rooms) - bool(titles) >= 1 << b:
            raise BuildError(f'salas demais para {b} bits (declare SAVE_ROOMS[{name!r}])')

    G.label('verbs')
    for i, (_, row, col, key, label) in enumerate(game.VERB_LAYOUT):
        G.u8(row); G.u8(col); G.ref(f'verbname:{i}'); G.u8(ord(key)); G.u8(label.index(key))
    G.label('defaults')
    G.u16(0)
    for v in range(1, len(VERBS) + 1):
        G.ref(defaults.get(v))

    if len(G.b) > BANK_SIZE:
        raise BuildError(f'banco GLOBAL estourou: {len(G.b)} bytes')
    # falas: no espaco que sobrou nos bancos das salas (first fit), depois em bancos novos
    ntext = sum(len(T.b) for T in sc.texts)
    for T in sc.texts:
        for i in range(NB):
            if used[i] + len(T.b) <= BANK_SIZE:
                T.offset = used[i]
                used[i] += len(T.b)
                banks[i].append(T)
                T.bank = i + 2
                for sym, off in T.local.items():
                    L.syms[sym] = (i + 2, BASE + T.offset + off)
                break
        else:
            raise BuildError('falas nao cabem na MegaROM de 512 KB')
    G.place(1)
    # fixups relativos ('@', offset dentro do proprio blob global)
    for blob, pos, sym, kind in list(L.fix):
        if kind == 'rel':
            struct.pack_into('<H', blob.b, pos, BASE + sym[1])
    L.fix = [f for f in L.fix if f[3] != 'rel']
    L.resolve()

    # ---------------- saida
    out = [bytes(G.b) + bytes([0xFF] * (BANK_SIZE - len(G.b)))]
    for bl in banks:
        if not bl:
            continue
        data = bytearray([0xFF] * BANK_SIZE)
        for B in bl:
            data[B.offset:B.offset + len(B.b)] = B.b
        out.append(bytes(data))
    for f in os.listdir(outdir):
        if f.startswith('bank') and f.endswith('.bin'):
            os.remove(os.path.join(outdir, f))
    for i, data in enumerate(out, 1):
        open(os.path.join(outdir, f'bank{i:02d}.bin'), 'wb').write(data)

    for o in game.OBJECTS:
        layout['objects'][objs[o['name']]] = {
            'name': o['name'], 'room': rooms.get(o['room'], 0), 'rect': o.get('rect'),
            'actor': actors.get(o.get('actor'), 0),
            'img': [obj_imgs.get((o['name'], s)) for s in (0, 1)]}
    layout['vars'] = dict(sc.vars, **{k: sc.vars[v] for k, v in sc.alias.items() if v in sc.vars})
    layout['objids'] = objs
    layout['rooms_ids'] = rooms
    layout['verbs'] = {v: list(game.VERB_LAYOUT[i][1:3]) for i, v in enumerate(VERBS)}
    layout['verbkeys'] = {v: game.VERB_LAYOUT[i][3] for i, v in enumerate(VERBS)}
    layout['roles'] = roles
    layout['verblabels'] = {v: game.VERB_LAYOUT[i][4] for i, v in enumerate(VERBS)}
    layout['save'] = [list(e) for e in game.SAVE]
    layout['sounds'] = sounds
    layout['spawn'] = {ri: list(r.get('spawn', ((r['boxes'][0][0] + r['boxes'][0][2]) // 2,
                                                (r['boxes'][0][1] + r['boxes'][0][3]) // 2)))
                       for ri, r in enumerate(game.ROOMS, 1)}
    json.dump(layout, open(os.path.join(outdir, 'layout.json'), 'w'))

    for r in report:
        print(r)
    print(f'banco 1 GLOBAL: {len(G.b)} de {BANK_SIZE} bytes (scripts: {sc.n}, vars: {len(sc.vars)}, '
          f'objetos: {len(objs)}, sprites: {len(blocks)} blocos, {npats} de {MARKER_PAT} padroes, '
          f'senha: {save_bits} bits = {(save_bits + 4) // 5} caracteres)')
    print(f'falas: {len(sc.texts)} ({ntext} bytes) nos bancos de dados')
    for i, bl in enumerate(banks):
        if bl:
            names = [game.ROOMS[room_blobs.index(B)]['name'] for B in bl if B in room_blobs]
            print(f'banco {i + 2}: salas {names} + {sum(1 for B in bl if B not in room_blobs)} falas, '
                  f'{sum(len(B.b) for B in bl)} bytes')


if __name__ == '__main__':
    try:
        build(sys.argv[1], sys.argv[2])
    except BuildError as e:
        sys.exit(f'sfc: erro: {e}')
