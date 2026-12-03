"""Demo do POC (conteudo original), portada para o engine v2 comum.

Duas salas: HALL (48 colunas, rola) e GARDEN (32 colunas).
Puzzle: empurrar o capacho -> achar a chave -> usar chave na porta -> sair.
Paleta TMS9918: 1 preto, 2 verde, 3 verde claro, 4 azul escuro, 5 azul claro, 6 vermelho escuro,
7 ciano, 8 vermelho, 9 vermelho claro, 10 amarelo escuro, 11 amarelo claro, 12 verde escuro,
13 magenta, 14 cinza, 15 branco.
"""
import math

# ------------------------------------------------------------------ salas
def draw_hall(c):
    W = c.w
    c.rect(0, 0, W, 80, 6)                       # papel de parede
    for x in range(0, W, 16):
        if not 328 <= x < 368:
            c.rect(x, 0, 2, 80, 8)               # listras
    c.rect(0, 0, W, 6, 10)                       # moldura do teto
    c.rect(0, 6, W, 2, 1)
    c.rect(0, 80, W, 1, 1)                       # rodape
    c.rect(0, 81, W, 7, 10)
    for y in range(88, 128, 8):                  # piso xadrez
        for x in range(0, W, 16):
            c.rect(x, y, 16, 8, 14 if (x // 16 + y // 8) % 2 == 0 else 15)


def draw_painting(c, s):
    c.rect(208, 16, 48, 40, 10)
    c.rect(216, 24, 32, 16, 7)
    c.rect(216, 40, 32, 8, 2)
    c.disc(238, 31, 3, 11)


def draw_plant(c, s):
    for cx, cy, r in ((348, 58, 9), (339, 68, 6), (357, 68, 6), (348, 72, 6)):
        c.disc(cx, cy, r, 12)
    c.rect(340, 80, 16, 16, 6)
    c.rect(340, 80, 16, 2, 9)


def draw_door(c, s):
    c.rect(40, 24, 32, 64, 1)
    if s == 0:
        c.rect(42, 26, 28, 62, 10)
        for py, ph in ((32, 22), (60, 24)):
            c.rect(49, py, 6, ph, 11)
            c.rect(57, py, 6, ph, 11)
        c.rect(66, 56, 2, 3, 1)
    else:
        c.rect(44, 28, 24, 36, 4)                # noite la fora
        c.rect(44, 64, 24, 24, 12)
        c.px(50, 34, 15); c.px(60, 44, 15); c.px(53, 50, 15)


def draw_mat(c, s):
    if s == 0:
        c.rect(32, 89, 48, 6, 13); c.rect(32, 91, 48, 1, 9)
    else:
        c.rect(64, 89, 16, 6, 13); c.rect(64, 91, 16, 1, 9)


def draw_key(c, s):
    if s == 1:
        c.rect(41, 91, 3, 3, 11); c.rect(44, 92, 3, 1, 11); c.px(46, 93, 11)


def draw_lamp(c, s):
    c.rect(190, 8, 2, 6, 1)
    c.rect(184, 14, 16, 5, 11 if s else 10)
    c.rect(188, 19, 8, 2, 15 if s else 14)


def draw_garden(c):
    W = c.w
    c.rect(0, 0, W, 72, 4)
    for x, y in ((120, 10), (150, 30), (170, 6), (240, 50), (110, 44), (230, 8), (135, 60), (190, 40)):
        c.px(x, y, 15)
    for x in range(W):
        h = 64 + int(4 * math.sin(x / 18))
        c.rect(x, h, 1, 80 - h, 12)
    c.rect(0, 80, W, 48, 2)
    for y in range(88, 128):
        k = (y - 88) // 3
        c.rect(52 - k, y, 16 + 2 * k, 1, 14)
    c.rect(0, 8, 96, 8, 1)                       # telhado
    c.rect(0, 16, 96, 72, 6)                     # casa
    c.rect(16, 32, 16, 16, 11); c.rect(23, 32, 2, 16, 1); c.rect(16, 39, 16, 2, 1)


def draw_housedoor(c, s):
    c.rect(48, 40, 24, 48, 1)
    c.rect(50, 42, 20, 46, 10)


def draw_moon(c, s):
    c.disc(208, 24, 10, 11)


ROOMS = [
    dict(name='HALL', width=48, draw=draw_hall, boxes=[(16, 98, 368, 124)]),
    dict(name='GARDEN', width=32, draw=draw_garden, boxes=[(16, 98, 240, 124)]),
]

# rect = (coluna, linha, largura, altura) em tiles, relativo a sala (linha 0 = topo da sala)
OBJECTS = [
    dict(name='DOOR', label='FRONT DOOR', room='HALL', rect=(5, 3, 4, 8), walk=(56, 100),
         draw=draw_door, images=(0, 1)),
    dict(name='MAT', label='DOORMAT', room='HALL', rect=(4, 11, 6, 1), walk=(72, 108),
         draw=draw_mat, images=(0, 1)),
    dict(name='KEY', label='KEY', room='HALL', rect=(5, 11, 1, 1), walk=(56, 106),
         draw=draw_key, images=(1,), hidden=True, context={'MAT': 1}, item=True),
    dict(name='LAMP', label='LAMP', room='HALL', rect=(23, 1, 2, 2), walk=(192, 100),
         draw=draw_lamp, images=(0, 1)),
    dict(name='PAINTING', label='PAINTING', room='HALL', rect=(26, 2, 6, 5), walk=(232, 100),
         draw=draw_painting),
    dict(name='PLANT', label='PLANT', room='HALL', rect=(41, 6, 4, 6), walk=(324, 104),
         draw=draw_plant),
    dict(name='HOUSEDOOR', label='DOOR', room='GARDEN', rect=(6, 5, 3, 6), walk=(60, 100),
         draw=draw_housedoor),
    dict(name='MOON', label='MOON', room='GARDEN', rect=(24, 1, 4, 4), walk=(200, 100),
         draw=draw_moon),
    dict(name='HERO', label='ME', room=None, actor='HERO'),
]

# (nome nos scripts, linha, coluna, tecla de atalho, rotulo na tela)
VERB_LAYOUT = [
    ('WALK', 19, 1, 'W', 'WALK TO'), ('LOOK', 20, 1, 'K', 'LOOK AT'), ('PICKUP', 21, 1, 'I', 'PICK UP'),
    ('OPEN', 19, 11, 'O'), ('CLOSE', 20, 11, 'C'), ('USE', 21, 11, 'U'),
    ('PUSH', 19, 21, 'P'), ('PULL', 20, 21, 'L'), ('TALK', 21, 21, 'T', 'TALK TO'),
]
VERB_ROLES = dict(walk='WALK', use='USE')
NARRATOR_COLOR = 14
UI_COLOR = 11
CURSOR_HOT = (0, 0)                  # seta: ponta no canto
UI = {'with': ' WITH', 'to': ' TO', 'alone': 'NOBODY ELSE TO SWITCH TO.'}

ACTORS = [dict(name='HERO', costume='HERO', room='HALL', x=120, y=106, color=7, playable=True)]

# ------------------------------------------------------------------ costume (16x32, 2 camadas)
# metade de cima: A = camisa/olhos (ciano), B = pele.  metade de baixo: A = calca, B = camisa.
COSTUMES = {'HERO': dict(halves=2,
    colors=(7, 9, 4, 7),     # topA, topB, botA, botB
    top=[
        '................',
        '.....BBBBBB.....',
        '....BBBBBBBB....',
        '....BBBBBBBB....',
        '....BBBBABBA....',
        '....BBBBBBBBB...',
        '....BBBBBBBB....',
        '.....BBBBAAB....',
        '......BBBB......',
        '....AAAAAAAA....',
        '...AAAAAAAAAA...',
        '..AAAAAAAAAAAA..',
        '..AA.AAAAAA.AA..',
        '..AA.AAAAAA.AA..',
        '..AA.AAAAAA.AA..',
        '..BB.AAAAAA.BB..',
    ],
    bottom=[
        ['.....BBBBBB.....',
         '.....BBBBBB.....',
         '.....AAAAAA.....',
         '.....AAAAAA.....',
         '.....AA..AA.....',
         '.....AA..AA.....',
         '.....AA..AA.....',
         '.....AA..AA.....',
         '.....AA..AA.....',
         '.....AA..AA.....',
         '.....AA..AA.....',
         '.....AA..AA.....',
         '.....AA..AA.....',
         '.....AAA.AAA....',
         '.....AAA.AAA....',
         '................'],
        ['.....BBBBBB.....',
         '.....BBBBBB.....',
         '.....AAAAAA.....',
         '.....AAAAAA.....',
         '.....AA..AA.....',
         '....AA....AA....',
         '....AA....AA....',
         '...AA......AA...',
         '...AA......AA...',
         '..AA........AA..',
         '..AA........AA..',
         '.AA..........AA.',
         '.AA..........AA.',
         '.AAA.........AAA',
         '.AAA.........AAA',
         '................'],
        ['.....BBBBBB.....',
         '.....BBBBBB.....',
         '.....AAAAAA.....',
         '.....AAAAAA.....',
         '......AAAA......',
         '......AAAA......',
         '......AAA.......',
         '.....AAAA.......',
         '.....AA.AA......',
         '.....AA.AA......',
         '....AA..AA......',
         '....AA...AA.....',
         '....AA...AA.....',
         '...AAA...AAA....',
         '...AAA...AAAA...',
         '................'],
    ],
)}

CURSOR = [
    'A...............',
    'AA..............',
    'AAA.............',
    'AAAA............',
    'AAAAA...........',
    'AAAAAA..........',
    'AAAAAAA.........',
    'AAAA............',
    'A..AA...........',
    '....AA..........',
] + ['................'] * 6

# ------------------------------------------------------------------ fonte 5x7 (original)
_F = """
!  ..#.. ..#.. ..#.. ..#.. ..#.. ..... ..#..
"  .#.#. .#.#. ..... ..... ..... ..... .....
'  ..#.. ..#.. .#... ..... ..... ..... .....
(  ...#. ..#.. .#... .#... .#... ..#.. ...#.
)  .#... ..#.. ...#. ...#. ...#. ..#.. .#...
,  ..... ..... ..... ..... ..... ..#.. .#...
-  ..... ..... ..... .###. ..... ..... .....
.  ..... ..... ..... ..... ..... ..... ..#..
/  ....# ...#. ...#. ..#.. .#... .#... #....
0  .###. #...# #..## #.#.# ##..# #...# .###.
1  ..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.
2  .###. #...# ....# ...#. ..#.. .#... #####
3  ##### ...#. ..#.. ...#. ....# #...# .###.
4  ...#. ..##. .#.#. #..#. ##### ...#. ...#.
5  ##### #.... ####. ....# ....# #...# .###.
6  ..##. .#... #.... ####. #...# #...# .###.
7  ##### ....# ...#. ..#.. .#... .#... .#...
8  .###. #...# #...# .###. #...# #...# .###.
9  .###. #...# #...# .#### ....# ...#. .##..
:  ..... ..#.. ..... ..... ..#.. ..... .....
?  .###. #...# ....# ...#. ..#.. ..... ..#..
A  .###. #...# #...# ##### #...# #...# #...#
B  ####. #...# #...# ####. #...# #...# ####.
C  .###. #...# #.... #.... #.... #...# .###.
D  ####. #...# #...# #...# #...# #...# ####.
E  ##### #.... #.... ####. #.... #.... #####
F  ##### #.... #.... ####. #.... #.... #....
G  .###. #...# #.... #.### #...# #...# .####
H  #...# #...# #...# ##### #...# #...# #...#
I  .###. ..#.. ..#.. ..#.. ..#.. ..#.. .###.
J  ..### ...#. ...#. ...#. ...#. #..#. .##..
K  #...# #..#. #.#.. ##... #.#.. #..#. #...#
L  #.... #.... #.... #.... #.... #.... #####
M  #...# ##.## #.#.# #.#.# #...# #...# #...#
N  #...# #...# ##..# #.#.# #..## #...# #...#
O  .###. #...# #...# #...# #...# #...# .###.
P  ####. #...# #...# ####. #.... #.... #....
Q  .###. #...# #...# #...# #.#.# #..#. .##.#
R  ####. #...# #...# ####. #.#.. #..#. #...#
S  .#### #.... #.... .###. ....# ....# ####.
T  ##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..
U  #...# #...# #...# #...# #...# #...# .###.
V  #...# #...# #...# #...# #...# .#.#. ..#..
W  #...# #...# #...# #.#.# #.#.# #.#.# .#.#.
X  #...# #...# .#.#. ..#.. .#.#. #...# #...#
Y  #...# #...# .#.#. ..#.. ..#.. ..#.. ..#..
Z  ##### ....# ...#. ..#.. .#... #.... #####
"""
FONT = {}
for _line in _F.strip('\n').splitlines():
    _parts = _line.split()
    FONT[_parts[0]] = _parts[1:]
