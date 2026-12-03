"""Estação Kraken - Contagem Regressiva em Titã. Conteudo original (roteiro em ROTEIRO.md).

Salas bitmap: cada sala e pintada em cor real (tools/paint.py, 4x a resolucao da sala) e convertida
para Screen 2 pelo conversor do msx1-image (tools/screen2.mjs): 512 tiles unicos por sala.
Coordenadas de pintura = pixels da sala (256x128); rect dos objetos = tiles 8x8 (coluna, linha, larg, alt).
Dica de paleta: azuis, ciano, verde, magenta, laranja e cinza neutro convertem bem; cinza azulado nao.
"""
import random

from paint import mix

BLACK, GREEN, LGREEN, DBLUE, LBLUE, DRED, CYAN, RED, LRED, DYEL, LYEL, DGREEN, MAGENTA, GRAY, WHITE = range(1, 16)

NARRATOR_COLOR = CYAN                # a ARGO (IA da base) fala na cor do narrador
UI_COLOR = CYAN
CURSOR_HOT = (7, 5)
VERB_ROLES = dict(walk='ANDAR', use='USAR', give='DAR', switch='TROCAR')
ENGINE_SOUNDS = dict(pickup='PEGAR', door='PORTA')
UI = dict(pw_prompt='DIGITE A SENHA (RETURN/ESC):', pw_bad='SENHA INVÁLIDA.', pw_ok='JOGO CARREGADO.',
          pw_label='SENHA: ', to=' PARA', thanks='OBRIGADA!', title='E S T A Ç Ã O   K R A K E N',
          **{'with': ' COM'})

# ====================================================================== cores de pintura
WALL_T, WALL_B = '#1c1d60', '#3c3eb0'          # parede: azul (converte limpo para 4/5 + preto)
PANEL_HI, PANEL_LO = '#3a3cb4', '#2e3096'
FLOOR_T, FLOOR_B = '#40426a', '#0c0c18'
STEEL = '#c8cdd2'
HAZARD = '#e0b020'


def interior(c, lights=(40, 128, 216), panels=True):
    """parede de placas, luminarias de teto, rodape e piso refletindo a luz."""
    c.vgrad(0, 0, 256, 96, WALL_T, WALL_B)
    if panels:
        for x in range(0, 256, 32):
            c.panel(x + 1, 6, 30, 40, PANEL_HI, bevel=1)
            c.panel(x + 1, 48, 30, 46, PANEL_LO, bevel=1)
    c.rect(0, 0, 256, 6, '#0e0e24')
    for x in lights:
        c.rect(x - 14, 6, 28, 3, '#e8f4ff')
        c.cone(x, 9, 0.9, 90, '#9fc4e0', 0.35)
    c.rect(0, 94, 256, 3, '#14142a')
    c.vgrad(0, 97, 256, 31, FLOOR_T, FLOOR_B)
    c.rect(0, 108, 256, 1, '#1a1a30'); c.rect(0, 118, 256, 1, '#1a1a30')
    for x in lights:
        c.glow(x, 100, 30, '#6070c0', 0.25)


def slide_door(c, x, y, w, h, s, inside='#101030', light=None):
    """porta deslizante: s=0 fechada (faixas de perigo), s=1 aberta (vao com a sala ao lado)."""
    c.rect(x - 3, y - 3, w + 6, h + 3, '#16161e')
    if s == 0:
        c.panel(x, y, w, h, '#8a9096', bevel=2)
        c.rect(x + w // 2 - 1, y, 2, h, '#30343a')
        for k in range(3):
            yy = y + 10 + k * (h - 20) // 2
            c.rect(x + 3, yy, w - 6, 5, HAZARD)
            c.rect(x + 3, yy + 5, w - 6, 1, '#6a5010')
    else:
        c.vgrad(x, y, w, h, inside, '#000008')
        if light:
            c.glow(x + w / 2, y + h * 0.4, h * 0.6, light, 0.5)
        c.rect(x, y, 3, h, '#5a6066'); c.rect(x + w - 3, y, 3, h, '#5a6066')


def saturn_window(c, cx, cy, r):
    c.ellipse(cx, cy, r + 3, r + 3, '#10101a')
    c.ellipse(cx, cy, r, r, '#c87028')
    c.vgrad(cx - r, cy - r, 2 * r, 2 * r, '#5a2a0a', '#e09038', 0.85)
    c.ellipse(cx, cy, r + 30, r + 30, '#000000', 0)       # nada (mantem a API simetrica)
    c.sphere(cx + r * 0.3, cy - r * 0.25, r * 0.35, '#f0d8a0')
    c.line(cx - r * 0.35, cy - r * 0.05, cx + r * 0.95, cy - r * 0.55, '#fff0c8', 0.8)
    c.glow(cx, cy, r * 1.6, '#ff9040', 0.25)


# ====================================================================== 1 LAB (isolamento)
def paint_lab(c):
    interior(c)
    # estufa com as culturas da RAIZ
    c.shadow(128, 100, 34, 5, 0.6)
    c.panel(98, 86, 60, 12, '#2a2c40', bevel=1.5)
    c.vgrad(102, 24, 52, 62, '#0f3a2a', '#1d6a3a')
    for x, y, r in [(112, 70, 5), (124, 62, 6), (138, 72, 5), (146, 58, 4), (118, 48, 4), (132, 44, 5)]:
        c.sphere(x, y, r, '#7cf08a')
        c.glow(x, y, r * 3, '#40ff70', 0.35)
    c.rect(106, 26, 4, 56, '#ffffff', 0.25)
    c.panel(98, 18, 60, 7, '#50586a', bevel=1)
    # bancada + microscopio
    c.panel(176, 70, 72, 6, '#9aa2aa', bevel=1)
    c.panel(180, 76, 64, 20, '#3a3c5c', bevel=1.5)
    c.rect(192, 44, 6, 26, '#cfd6dc'); c.cylinder(188, 40, 10, 8, '#e4e9ee'); c.rect(194, 66, 14, 4, '#1c2228')
    c.cylinder(190, 50, 6, 14, '#b9c2ca')
    saturn_window(c, 226, 30, 16)
    # alarme vermelho sobre a porta
    c.rect(20, 3, 26, 5, '#100c0c'); c.rect(22, 4, 22, 3, '#ff3030'); c.glow(33, 6, 24, '#ff2020', 0.7)


def post_lab(c):
    c.vignette(0.3)


def paint_porta_lab(c, s):
    slide_door(c, 12, 14, 40, 81, s, light='#6070ff')


def paint_painel(c, s):
    c.panel(57, 50, 14, 20, '#2a2c3c', bevel=1)
    if s == 0:
        c.panel(59, 52, 10, 16, '#6a7078', bevel=1)
        c.rect(61, 55, 6, 3, '#ff3030'); c.glow(64, 56, 7, '#ff3030', 0.6)
    else:
        c.rect(59, 52, 10, 16, '#08080c')
        c.line(60, 54, 66, 64, '#ff4040', 1); c.line(62, 53, 68, 60, '#40ff60', 1); c.line(60, 60, 67, 55, '#f0d030', 1)
        c.rect(62, 62, 4, 5, STEEL)


def paint_gaveta(c, s):
    if s == 0:
        c.panel(212, 80, 28, 12, '#5a5c80', bevel=1); c.rect(222, 85, 8, 2, '#14141c')
    else:
        c.rect(212, 80, 28, 12, '#08080c')
        c.panel(208, 86, 36, 10, '#6a6c90', bevel=1); c.rect(210, 86, 32, 3, '#20202c')


def paint_bisturi(c, s):
    if s:
        c.rect(216, 86, 14, 2, STEEL); c.rect(230, 86, 6, 2, '#ff4040'); c.glow(233, 87, 5, '#ff4040', 0.6)


def post_corredor(c):
    c.vignette(0.3)


def paint_porta_iso(c, s):
    slide_door(c, 6, 16, 32, 79, s, light='#40ff70')


def paint_faisca_off(c, s):
    if s == 0:                                       # o robo tombado no chao
        c.shadow(128, 112, 26, 5, 0.7)
        c.poly([(104, 104), (148, 100), (152, 112), (108, 116)], '#9aa0a8', grad=('#d0d6dc', '#6a7078'))
        c.cylinder(110, 112, 40, 6, '#3a3c44', horizontal=True)
        c.sphere(148, 104, 7, '#c8ced4'); c.ellipse(150, 103, 2.5, 2, '#202020')
        c.line(118, 102, 112, 92, '#a0a6ac', 1.5); c.line(112, 92, 104, 96, '#a0a6ac', 1.5)
        c.rect(126, 104, 8, 4, '#101010')


# ====================================================================== 3 HIDROPONICA
def paint_hidro(c):
    c.vgrad(0, 0, 256, 96, '#3a1a6a', '#5a2a8a')
    for x in range(0, 256, 32):
        c.panel(x + 1, 6, 30, 88, '#4a2280', bevel=1)
    c.rect(0, 0, 256, 6, '#0e0614')
    c.cylinder(0, 8, 256, 6, '#8a8ab0', horizontal=True)          # tubulacao de agua no teto
    for x in (48, 128, 208):
        c.rect(x, 14, 3, 12, '#6a6a90')
    c.rect(0, 94, 256, 3, '#14081c')
    c.vgrad(0, 97, 256, 31, '#3a2450', '#0a0610')
    slide_door(c, 8, 34, 32, 61, 1, inside='#141444', light='#6070ff')
    for row, y in enumerate((30, 62)):
        c.panel(52, y + 18, 150, 5, '#5a5070', bevel=1)          # prateleira
        for k in range(9):
            x = 60 + k * 16
            c.ellipse(x, y + 12, 7, 7, '#1a8a2a')
            c.ellipse(x - 3, y + 9, 4, 4, '#3ad048')
            c.ellipse(x + 3, y + 13, 3, 3, '#60f070')
    c.panel(214, 46, 30, 48, '#4a4a66', bevel=1.5)               # bomba de irrigacao
    c.cylinder(219, 54, 20, 12, '#8a8aa0')
    c.rect(222, 72, 14, 10, '#101018')
    c.cylinder(208, 82, 6, 14, '#6a6a88')
    c.rect(52, 26, 150, 2, '#a070b0'); c.rect(52, 58, 150, 2, '#a070b0')


def post_hidro(c):
    c.vignette(0.2)


def paint_luzes(c, s):
    for y in (28, 60):
        c.rect(56, y, 142, 3, '#ff80ff' if s == 0 else '#302038')
        if s == 0:
            for k in range(5):
                c.cone(70 + k * 30, y + 3, 1.2, 26, '#ff40e0', 0.35)


def paint_celula(c, s):
    c.rect(224, 74, 10, 6, '#203020')
    c.panel(224, 73, 10, 7, '#f0c020', bevel=1); c.rect(227, 75, 4, 3, '#40ff40'); c.glow(229, 76, 6, '#40ff40', 0.5)


# ====================================================================== 2 CORREDOR (refeito: janelao, hidroponica e passagem leste)
def paint_corredor(c):
    interior(c, lights=(32, 224), panels=False)
    for x in (0, 32, 160, 192, 224):
        c.panel(x + 1, 6, 30, 88, PANEL_HI, bevel=1)
    c.rect(58, 8, 104, 70, '#0a0a14')                              # janelao para o Kraken Mare
    c.vgrad(62, 12, 96, 40, '#7a3a10', '#e8a048')
    c.vgrad(62, 52, 96, 22, '#201848', '#06060e')
    for i in range(5):
        c.rect(62, 52 + i * 4, 96, 1, '#3a3480', 0.6 - i * 0.1)
    c.poly([(62, 52), (84, 41), (104, 47), (128, 38), (158, 50), (158, 54), (62, 54)], '#3a1a08', 0.9)
    c.glow(110, 30, 44, '#ff9040', 0.2)
    c.rect(108, 12, 3, 62, '#0a0a14')
    c.panel(54, 74, 112, 6, '#5a5e7a', bevel=1)
    c.panel(38, 46, 12, 18, '#4a4c64', bevel=1); c.rect(41, 50, 6, 6, '#101018'); c.rect(42, 59, 4, 2, '#30ff60')
    c.glow(44, 60, 5, '#30ff60', 0.4)
    # passagem leste: arco com o corredor sumindo ao fundo
    c.rect(216, 22, 40, 74, '#0c0c22')
    c.poly([(220, 26), (256, 26), (256, 96), (220, 96)], '#141440', grad=('#22225a', '#0a0a1c'))
    c.poly([(226, 40), (250, 40), (250, 86), (226, 86)], '#2a2a70', grad=('#3a3a90', '#181840'))
    c.rect(232, 48, 12, 32, '#6060c0', 0.6); c.glow(238, 60, 22, '#8080ff', 0.35)
    c.rect(214, 20, 4, 76, '#5a6066')
    c.panel(214, 12, 42, 8, '#1e5a2a', bevel=1)
    c.rect(238, 15, 10, 2, '#e0ffe0'); c.poly([(248, 13), (252, 16), (248, 19)], '#e0ffe0')


def paint_porta_hidro(c, s):
    slide_door(c, 172, 34, 32, 61, s, light='#ff40ff')


# ====================================================================== 4 ANEL (corredor leste)
def door_sign(c, x, w, color):
    c.panel(x, 24, w, 7, '#20202c', bevel=1)
    c.rect(x + 2, 26, w - 4, 3, color); c.glow(x + w / 2, 27, w * 0.6, color, 0.35)


def paint_anel(c):
    interior(c, lights=(64, 192))
    c.rect(0, 22, 20, 74, '#0c0c22')                                 # arco para o corredor central
    c.poly([(0, 26), (16, 30), (16, 90), (0, 96)], '#202060', grad=('#2a2a70', '#0c0c22'))
    c.glow(8, 60, 20, '#8080ff', 0.3); c.rect(18, 20, 4, 76, '#5a6066')
    for x, col in ((28, '#ff3030'), (76, '#f0d040'), (124, '#ff8020')):
        slide_door(c, x, 34, 32, 61, 0)
        door_sign(c, x, 32, col)
    c.rect(37, 25, 14, 5, '#ffffff'); c.rect(42, 24, 4, 7, '#ff2020'); c.rect(39, 26, 10, 3, '#ff2020')
    door_sign(c, 172, 32, '#40e0ff')
    # reator: porta pesada com o simbolo de radiacao
    c.rect(217, 31, 38, 65, '#16161e')
    c.panel(220, 34, 34, 61, '#c0a020', bevel=2)
    for k in range(5):
        c.poly([(220, 40 + k * 12), (254, 34 + k * 12), (254, 40 + k * 12), (220, 46 + k * 12)], '#1a1a1a')
    c.ellipse(237, 64, 10, 10, '#f0d020'); c.ellipse(237, 64, 2.5, 2.5, '#101010')
    for ang in ((-20, 40), (100, 160), (220, 280)):
        import math
        pts = [(237, 64)] + [(237 + 9 * math.cos(math.radians(a)), 64 + 9 * math.sin(math.radians(a)))
                              for a in range(ang[0], ang[1] + 1, 10)]
        c.poly(pts, '#101010')
    c.ellipse(237, 64, 3.5, 3.5, '#f0d020'); c.ellipse(237, 64, 2, 2, '#101010')
    door_sign(c, 220, 34, '#ffe020')


def post_anel(c):
    c.vignette(0.25)


def paint_porta_cmd(c, s):
    slide_door(c, 172, 34, 32, 61, s, inside='#0a1830', light='#40e0ff')
    if s == 0:                                                         # cordao de solda incandescente
        c.rect(187, 34, 3, 61, '#401808')
        for y in range(36, 94, 6):
            c.ellipse(188.5, y, 2.5, 2, '#ff9030'); c.glow(188.5, y, 6, '#ff6010', 0.35)
        c.shade(172, 34, 32, 61, 0.35, 'right')


def paint_macaco_pos(c, s):
    if s:
        c.shadow(188, 95, 16, 2, 0.6)
        c.panel(176, 84, 24, 10, '#c02020', bevel=1.5)
        c.cylinder(184, 74, 8, 12, '#c8cdd2')
        c.rect(198, 88, 10, 2, '#303030')


# ====================================================================== 5 ENFERMARIA
def paint_enf(c):
    c.vgrad(0, 0, 256, 96, '#1a5a70', '#40a0b8')
    for x in range(0, 256, 32):
        c.panel(x + 1, 6, 30, 88, '#2a7a90', bevel=1)
    c.rect(0, 0, 256, 6, '#0a2028')
    for x in (64, 192):
        c.rect(x - 16, 6, 32, 3, '#ffffff'); c.cone(x, 9, 1.0, 90, '#c0f0ff', 0.35)
    c.rect(0, 94, 256, 3, '#0a2a30')
    c.vgrad(0, 97, 256, 31, '#5a8a98', '#10202a')
    slide_door(c, 8, 34, 32, 61, 1, inside='#141444', light='#6070ff')
    # maca
    c.shadow(118, 100, 44, 5, 0.6)
    c.panel(76, 74, 84, 8, '#e8f0f0', bevel=1.5)
    c.panel(80, 68, 24, 8, '#ffffff', bevel=1)
    c.rect(82, 82, 4, 16, '#8a9aa0'); c.rect(150, 82, 4, 16, '#8a9aa0')
    # monitor com batimentos
    c.panel(120, 26, 40, 26, '#202830', bevel=1.5)
    c.rect(124, 30, 32, 18, '#041008')
    pts = [(124, 40), (132, 40), (135, 34), (138, 46), (141, 40), (156, 40)]
    for a, b in zip(pts, pts[1:]):
        c.line(a[0], a[1], b[0], b[1], '#40ff60', 1)
    c.glow(140, 40, 18, '#40ff60', 0.3)
    # armario de suprimentos (a capsula fica nele)
    c.panel(184, 30, 56, 66, '#d8e4e8', bevel=2)
    c.rect(188, 34, 48, 58, '#20303a')
    c.rect(188, 58, 48, 2, '#a0b0b8'); c.rect(188, 76, 48, 2, '#a0b0b8')
    for x in (192, 200, 208):
        c.cylinder(x, 44, 6, 14, '#f0f0f0')
    c.rect(218, 48, 14, 10, '#ff4040', 0.8); c.rect(223, 46, 4, 14, '#ffffff', 0.9)
    c.glow(210, 70, 30, '#c0f0ff', 0.2)


def post_enf(c):
    c.vignette(0.25)


def paint_capsula(c, s):
    c.cylinder(196, 62, 10, 13, '#30c050'); c.rect(198, 60, 6, 3, '#e0e0e0'); c.rect(197, 67, 8, 2, '#f0f0f0')


# ====================================================================== 6 ALOJAMENTOS
def paint_aloj(c):
    c.vgrad(0, 0, 256, 96, '#401818', '#7a3020')
    for x in range(0, 256, 32):
        c.panel(x + 1, 6, 30, 88, '#5a2418', bevel=1)
    c.rect(0, 0, 256, 6, '#140808')
    c.rect(0, 94, 256, 3, '#200a08')
    c.vgrad(0, 97, 256, 31, '#5a3a30', '#140a08')
    slide_door(c, 8, 34, 32, 61, 1, inside='#141444', light='#6070ff')
    # luminaria quente
    c.glow(140, 20, 70, '#ffb060', 0.35); c.rect(132, 6, 16, 6, '#ffe0a0')
    # beliches
    for y in (40, 72):
        c.panel(52, y, 76, 8, '#5a6a8a', bevel=1)
        c.panel(56, y - 6, 20, 7, '#e0e0e0', bevel=1)
        c.rect(78, y - 3, 48, 4, '#3050a0')
    c.rect(52, 30, 4, 66, '#808890'); c.rect(124, 30, 4, 66, '#808890')
    # poster da Terra
    c.panel(146, 22, 34, 34, '#202020', bevel=1)
    c.rect(149, 25, 28, 28, '#040818')
    c.sphere(163, 39, 11, '#3070e0'); c.ellipse(160, 36, 5, 4, '#30b040', 0.85); c.ellipse(167, 44, 3, 3, '#30b040', 0.85)
    c.glow(163, 39, 16, '#60a0ff', 0.25)
    # armario do comandante
    c.panel(200, 22, 44, 74, '#6a7a8a', bevel=2)
    c.rect(221, 22, 2, 74, '#30363c')
    c.rect(214, 56, 4, 8, '#202020'); c.rect(226, 56, 4, 8, '#202020')
    c.rect(204, 26, 14, 6, '#d0d8e0')


def post_aloj(c):
    c.vignette(0.25)


def paint_aquecedor(c, s):
    c.shadow(160, 96, 14, 2, 0.6)
    c.panel(150, 76, 22, 20, '#3a3a3a', bevel=1.5)
    for k in range(3):
        c.rect(153, 80 + k * 5, 16, 2, '#ff6020' if s else '#602010')
    if s:
        c.glow(161, 86, 20, '#ff6020', 0.6)


# ====================================================================== 7 OFICINA (eclusa e duto)
def paint_oficina(c):
    c.vgrad(0, 0, 256, 96, '#2a2a3a', '#4a4a5a')
    for x in range(0, 256, 32):
        c.panel(x + 1, 6, 30, 88, '#3a3a4c', bevel=1)
    c.rect(0, 0, 256, 6, '#101014')
    for x in (72, 168):
        c.rect(x - 14, 6, 28, 3, '#fff0c0'); c.cone(x, 9, 0.9, 90, '#ffe0a0', 0.3)
    c.rect(0, 94, 256, 3, '#14141a')
    c.vgrad(0, 97, 256, 31, '#5a5a4a', '#141410')
    for x in range(0, 256, 16):
        c.poly([(x, 124), (x + 8, 124), (x + 12, 128), (x + 4, 128)], HAZARD, 0.8)
    slide_door(c, 8, 34, 32, 61, 1, inside='#141444', light='#6070ff')
    # duto de ventilacao (grade no alto)
    c.panel(50, 10, 30, 16, '#6a6a7a', bevel=1)
    for k in range(5):
        c.rect(53, 13 + k * 3, 24, 1.5, '#1a1a22')
    # bancada
    c.panel(56, 70, 92, 6, '#9a8a6a', bevel=1)
    c.panel(60, 76, 84, 20, '#4a4a5a', bevel=1.5)
    c.panel(60, 30, 84, 36, '#3a3a48', bevel=1)                     # painel de ferramentas
    for x in range(64, 140, 6):
        for y in range(34, 62, 6):
            c.rect(x, y, 1, 1, '#1a1a22')
    # traje EVA rasgado, pendurado
    c.rect(150, 8, 2, 14, '#808080')
    c.ellipse(166, 28, 10, 10, '#e8e8e8'); c.ellipse(166, 29, 7, 6, '#304060')
    c.panel(152, 38, 28, 34, '#e8e8e8', bevel=1.5)
    c.rect(146, 40, 6, 26, '#d8d8d8'); c.rect(180, 40, 6, 26, '#d8d8d8')
    c.line(158, 46, 172, 62, '#202020', 2); c.line(160, 50, 168, 54, '#ff4040', 1)
    # eclusa: escotilha redonda pesada com faixas
    c.ellipse(224, 58, 30, 36, '#16161e')
    c.ellipse(224, 58, 26, 32, '#8a8a94')
    c.ellipse(224, 58, 20, 26, '#a8a8b0')
    c.sphere(224, 58, 8, '#c8c8d0')
    c.rect(222, 32, 4, 52, '#606068')
    for y in (30, 86):
        c.rect(200, y, 48, 4, HAZARD)
    c.rect(246, 40, 6, 10, '#101010'); c.rect(247, 42, 4, 3, '#ff3030'); c.glow(249, 43, 6, '#ff3030', 0.5)


def post_oficina(c):
    c.vignette(0.25)


def paint_macarico(c, s):
    c.cylinder(70, 60, 6, 10, '#d04020'); c.rect(76, 63, 8, 2, '#c8c8c8'); c.rect(84, 62, 3, 4, '#404040')


def paint_chave(c, s):
    c.rect(100, 63, 16, 3, '#c8cdd2'); c.ellipse(118, 64.5, 4, 3, '#c8cdd2'); c.ellipse(119, 64.5, 2, 1.5, '#3a3a48')


def paint_macaco(c, s):
    c.shadow(110, 96, 14, 2, 0.6)
    c.panel(98, 84, 24, 12, '#c02020', bevel=1.5)
    c.cylinder(106, 72, 8, 14, '#c8cdd2')
    c.rect(120, 88, 12, 2, '#303030')


# ====================================================================== 8 MARGEM do Kraken Mare (lado de fora)
def titan_sky(c, haze=0.0):
    c.vgrad(0, 0, 256, 70, '#6a3008', '#e8a040')
    c.glow(150, 50, 120, '#ffb060', 0.25)
    c.sphere(196, 18, 9, '#f0d8a0', alpha=0.55)
    c.line(176, 24, 218, 10, '#fff0c8', 1, 0.5)


def paint_margem(c):
    titan_sky(c)
    c.poly([(0, 52), (40, 44), (80, 50), (130, 42), (170, 50), (256, 46), (256, 64), (0, 64)], '#5a2a10',
           grad=('#7a4018', '#3a1a08'))
    c.vgrad(0, 62, 256, 34, '#2a2050', '#0a0818')                     # o mar de metano
    for i in range(6):
        c.rect(0, 65 + i * 5, 256, 1, '#7a60b0', 0.5 - i * 0.07)
    c.glow(150, 66, 60, '#ffb060', 0.12)
    c.poly([(0, 92), (60, 90), (120, 94), (180, 89), (256, 92), (256, 128), (0, 128)], '#4a2a14',
           grad=('#7a4a24', '#1a0c04'))
    for x, y, r in ((176, 112, 9), (226, 104, 7), (246, 120, 10), (90, 120, 6)):
        c.sphere(x, y, r, '#7a4a2a')
        c.shadow(x + 4, y + r, r, 2, 0.5)
    # casco da estacao com a eclusa (esquerda)
    c.poly([(0, 14), (44, 20), (44, 104), (0, 108)], '#6a6a7a', grad=('#9a9aa8', '#3a3a48'))
    c.ellipse(24, 66, 13, 18, '#20202a'); c.ellipse(24, 66, 10, 15, '#8a8a94'); c.sphere(24, 66, 4, '#c8c8d0')
    c.rect(4, 44, 40, 3, HAZARD); c.rect(4, 88, 40, 3, HAZARD)
    c.glow(36, 26, 8, '#ff3030', 0.6)
    # bomba de metano na margem, cano descendo ate a agua
    c.shadow(110, 98, 26, 3, 0.6)
    c.panel(90, 52, 40, 44, '#7a7a88', bevel=1.5)
    c.rect(94, 56, 32, 6, '#202028'); c.rect(96, 66, 8, 4, '#ff3030'); c.glow(100, 68, 6, '#ff3030', 0.5)
    c.cylinder(130, 70, 24, 8, '#8a8a98', horizontal=True)
    c.cylinder(146, 70, 8, 24, '#8a8a98')
    # caminho para a torre (direita)
    c.poly([(196, 100), (256, 94), (256, 104), (206, 108)], '#9a6a3a', 0.6)


def paint_titulo(c):
    """Abertura: a estacao vista de fora, na margem do Kraken Mare (referencia de composicao)."""
    c.vgrad(0, 0, 256, 72, '#5a2806', '#f0a848')
    c.glow(120, 60, 130, '#ffc070', 0.25)
    c.sphere(206, 26, 18, '#f0d8a0', alpha=0.8)                      # Saturno e os aneis
    c.line(166, 38, 248, 12, '#fff0c8', 2, 0.6)
    c.poly([(0, 60), (50, 50), (100, 56), (150, 48), (200, 56), (256, 50), (256, 70), (0, 70)], '#5a2a10',
           grad=('#7a4018', '#3a1a08'))
    c.vgrad(0, 68, 256, 22, '#2a2050', '#0a0818')                     # o mar de metano
    for i in range(4):
        c.rect(0, 71 + i * 5, 256, 1, '#7a60b0', 0.45 - i * 0.08)
    c.poly([(0, 86), (256, 82), (256, 128), (0, 128)], '#4a2a14', grad=('#7a4a24', '#1a0c04'))
    # modulos da estacao: cupula central, dois blocos, tubos, janelas acesas
    c.shadow(128, 104, 100, 6, 0.6)
    c.panel(40, 74, 58, 28, '#8a8a98', bevel=1.5)
    c.panel(158, 70, 64, 32, '#8a8a98', bevel=1.5)
    c.ellipse(128, 88, 36, 26, '#9a9aa8'); c.rect(92, 88, 72, 14, '#7a7a88')
    c.cylinder(96, 92, 64, 6, '#6a6a78', horizontal=True)
    for x in range(46, 96, 10):
        c.rect(x, 82, 6, 4, '#ffd060'); c.glow(x + 3, 84, 6, '#ffb040', 0.3)
    for x in range(164, 220, 10):
        c.rect(x, 78, 6, 4, '#60e0ff'); c.glow(x + 3, 80, 6, '#40c0ff', 0.3)
    c.ellipse(128, 76, 16, 8, '#40e080', 0.8); c.glow(128, 76, 22, '#60ff90', 0.35)   # estufa da RAIZ
    c.rect(26, 40, 3, 62, '#5a5a68')                                   # torre de antena
    c.line(20, 42, 34, 36, '#c8c8d0', 2)
    c.glow(27, 38, 6, '#ff3030', 0.8)
    c.glow(222, 70, 5, '#ff3030', 0.7)
    c.rect(0, 100, 256, 2, HAZARD, 0.5)


def post_titulo(c):
    c.vignette(0.25)


def post_margem(c):
    c.vignette(0.2)


def paint_lacre(c, s):
    if s == 0:                                         # lacre de cristal sobre a entrada da bomba
        c.poly([(140, 92), (146, 78), (154, 82), (158, 94), (154, 102), (142, 102)], '#40e0ff',
               grad=('#c0ffff', '#2080c0'))
        c.poly([(145, 84), (148, 76), (151, 86)], '#ffffff', 0.7)
        c.poly([(152, 90), (162, 84), (164, 96), (156, 100)], '#e040ff', 0.8)
        c.glow(152, 90, 22, '#60e0ff', 0.55)


# ====================================================================== 9 TORRE de antena
def paint_torre(c):
    titan_sky(c)
    c.poly([(0, 70), (256, 64), (256, 128), (0, 128)], '#4a2a14', grad=('#6a3a1a', '#1a0c04'))
    c.poly([(0, 60), (60, 52), (120, 58), (120, 72), (0, 76)], '#5a2a10', 0.8)
    # mastro trelicado
    for x0, x1 in ((120, 136), (168, 152)):
        c.line(x0, 100, x1, 30, '#b0b0b8', 2)
    for y in range(36, 100, 10):
        t = (100 - y) / 70
        xl, xr = 120 + 16 * t, 168 - 16 * t
        c.line(xl, y, xr, y, '#909098', 1)
        c.line(xl, y, xr, y + 10, '#808088', 0.8)
    c.panel(112, 98, 64, 6, '#6a6a74', bevel=1)
    # registrador de sinais (caixa com tela)
    c.shadow(214, 104, 22, 3, 0.6)
    c.panel(194, 70, 40, 32, '#5a6a7a', bevel=2)
    c.rect(199, 75, 30, 14, '#041008')
    pts = [(199, 82), (205, 82), (207, 77), (210, 86), (213, 79), (216, 84), (219, 82), (229, 82)]
    for a, b in zip(pts, pts[1:]):
        c.line(a[0], a[1], b[0], b[1], '#e040ff', 1)
    c.glow(214, 82, 16, '#e040ff', 0.35)
    c.rect(200, 92, 6, 4, '#ff3030'); c.rect(210, 92, 6, 4, '#30ff60')
    c.line(40, 104, 0, 112, '#8a5a30', 4, 0.6)


def post_torre(c):
    c.vignette(0.2)


def paint_antena(c, s):
    import math
    cx, cy = 144, 26
    ang = -35 if s else 40                       # 0: desalinhada, virada para o chao; 1: apontada para o ceu
    a = math.radians(ang)
    dx, dy = math.cos(a), math.sin(a)
    px, py = -dy, dx
    pts = [(cx + px * 16 - dx * 2, cy + py * 16 - dy * 2), (cx + px * 16 + dx * 5, cy + py * 16 + dy * 5),
           (cx - px * 16 + dx * 5, cy - py * 16 + dy * 5), (cx - px * 16 - dx * 2, cy - py * 16 - dy * 2)]
    c.poly(pts, '#d8d8e0', grad=('#f0f0f8', '#8a8a98'))
    c.line(cx + dx * 4, cy + dy * 4, cx + dx * 16, cy + dy * 16, '#c0c0c8', 1.5)
    c.ellipse(cx + dx * 16, cy + dy * 16, 2, 2, '#ff4040')
    if s:
        c.glow(cx + dx * 16, cy + dy * 16, 10, '#ff4040', 0.5)


# ====================================================================== 10 COMANDO
def paint_comando(c):
    c.vgrad(0, 0, 256, 96, '#0a1030', '#1a2460')
    c.rect(0, 0, 256, 6, '#04060c')
    c.rect(0, 94, 256, 3, '#060814')
    c.vgrad(0, 97, 256, 31, '#2a3050', '#06080e')
    # janela panoramica com Saturno
    c.rect(60, 8, 136, 40, '#04040a')
    c.vgrad(64, 12, 128, 32, '#3a1a08', '#a05820')
    c.sphere(150, 26, 10, '#f0d8a0'); c.line(126, 32, 176, 18, '#fff0c8', 1)
    c.glow(150, 26, 30, '#ffb060', 0.25)
    c.rect(126, 12, 3, 32, '#04040a')
    # consoles com telas
    for x, col in ((64, '#40e0ff'), (112, '#40ff60'), (160, '#f0d040')):
        c.panel(x, 58, 40, 30, '#2a3048', bevel=1.5)
        c.rect(x + 4, 62, 32, 14, '#020408')
        for k in range(3):
            c.rect(x + 7, 65 + k * 4, 14 + (k * 7) % 12, 1.5, col)
        c.glow(x + 20, 69, 20, col, 0.25)
        c.rect(x + 6, 80, 28, 3, '#5a6078')
    # grade do duto (alto, direita)
    c.panel(206, 10, 30, 16, '#4a4a5a', bevel=1)
    for k in range(5):
        c.rect(209, 13 + k * 3, 24, 1.5, '#101018')
    # porta para a central de dados (direita)
    slide_door(c, 214, 34, 32, 61, 1, inside='#0a2040', light='#80c0ff')
    c.glow(230, 60, 26, '#80c0ff', 0.2)


def post_comando(c):
    c.vignette(0.25)


def paint_porta_cmd_in(c, s):
    slide_door(c, 8, 34, 32, 61, s, inside='#141444', light='#6070ff')
    if s == 0:
        c.rect(23, 34, 3, 61, '#401808')
        for y in range(36, 94, 6):
            c.ellipse(24.5, y, 2.5, 2, '#ff9030')


# ====================================================================== 11 CENTRAL DE DADOS
def paint_dados(c):
    c.vgrad(0, 0, 256, 96, '#0a1a40', '#1a3a70')
    c.rect(0, 0, 256, 6, '#04080c')
    c.rect(0, 94, 256, 3, '#060a14')
    c.vgrad(0, 97, 256, 31, '#4a6a90', '#0a1424')
    slide_door(c, 8, 34, 32, 61, 1, inside='#0a1030', light='#40e0ff')
    import random
    rnd = random.Random(7)
    for x in (50, 80, 180):                                     # racks de servidores
        c.panel(x, 16, 28, 80, '#1a2030', bevel=1.5)
        for y in range(20, 92, 6):
            c.rect(x + 3, y, 22, 4, '#0a0e16')
            col = rnd.choice(('#40e0ff', '#40ff60', '#40e0ff', '#ff4040'))
            c.rect(x + 5, y + 1, 2, 2, col); c.glow(x + 6, y + 2, 4, col, 0.3)
    # terminal + leitor de mao
    c.panel(118, 54, 48, 34, '#2a3448', bevel=1.5)
    c.rect(122, 58, 40, 18, '#021018')
    c.rect(126, 62, 26, 2, '#ff4040'); c.rect(126, 67, 18, 2, '#40e0ff'); c.rect(126, 72, 22, 2, '#40e0ff')
    c.glow(142, 66, 24, '#40c0ff', 0.25)
    c.panel(146, 78, 16, 8, '#5a6478', bevel=1); c.rect(149, 80, 10, 4, '#40ff80', 0.7)
    # gelo: o frio da sala (-40 graus)
    c.rect(0, 6, 256, 3, '#e0f0ff', 0.6)
    for x in range(10, 256, 23):
        c.poly([(x, 9), (x + 3, 9), (x + 1.5, 15)], '#e0f0ff', 0.7)


def post_dados(c):
    c.vignette(0.25)


def paint_escotilha(c, s):
    c.ellipse(238, 60, 13, 20, '#16161e')
    if s == 0:
        c.ellipse(238, 60, 10, 17, '#9a9aa8'); c.sphere(238, 60, 4, '#c8c8d0')
        c.rect(226, 38, 24, 3, HAZARD)
    else:
        c.ellipse(238, 60, 10, 17, '#200a04')
        c.glow(238, 64, 16, '#ff6020', 0.5)
        c.rect(226, 38, 24, 3, HAZARD)


# ====================================================================== 12 CONTROLE DO REATOR
def radiation_door(c, x):
    import math
    c.rect(x - 3, 31, 38, 65, '#16161e')
    c.panel(x, 34, 34, 61, '#c0a020', bevel=2)
    for k in range(5):
        c.poly([(x, 40 + k * 12), (x + 34, 34 + k * 12), (x + 34, 40 + k * 12), (x, 46 + k * 12)], '#1a1a1a')
    cx = x + 17
    c.ellipse(cx, 64, 10, 10, '#f0d020'); c.ellipse(cx, 64, 2.5, 2.5, '#101010')
    for a0, a1 in ((-20, 40), (100, 160), (220, 280)):
        pts = [(cx, 64)] + [(cx + 9 * math.cos(math.radians(a)), 64 + 9 * math.sin(math.radians(a)))
                            for a in range(a0, a1 + 1, 10)]
        c.poly(pts, '#101010')
    c.ellipse(cx, 64, 3.5, 3.5, '#f0d020'); c.ellipse(cx, 64, 2, 2, '#101010')


def core(c, cx, top, bottom, r, hot=True):
    """nucleo do reator: coluna de vidro com o plasma ciano."""
    c.cylinder(cx - r - 4, top, 2 * r + 8, bottom - top, '#5a6066')
    c.vgrad(cx - r, top + 4, 2 * r, bottom - top - 8, '#a0ffff' if hot else '#406080', '#2080c0')
    c.cylinder(cx - r, top + 4, 2 * r, bottom - top - 8, '#40c0e0', alpha=0.45)
    if hot:
        c.glow(cx, (top + bottom) / 2, r * 3, '#40e0ff', 0.45)
    for y in (top + 2, bottom - 6):
        c.rect(cx - r - 6, y, 2 * r + 12, 4, '#8a9096')


def paint_controle(c):
    interior(c, lights=(40, 216))
    slide_door(c, 8, 34, 32, 61, 1, inside='#141444', light='#6070ff')   # volta para o anel
    # visor blindado com o nucleo ao fundo
    c.rect(66, 10, 92, 58, '#0a0a14')
    c.vgrad(70, 14, 84, 50, '#040814', '#0a1830')
    core(c, 112, 16, 62, 9)
    c.rect(70, 38, 84, 1, '#40e0ff', 0.25)
    c.rect(69, 13, 86, 2, '#c8cdd2', 0.5)
    radiation_door(c, 166)                                               # porta do nucleo
    door_sign(c, 166, 34, '#ffe020')
    slide_door(c, 214, 34, 32, 61, 1, inside='#201008', light='#ff9040') # doca de evacuacao
    door_sign(c, 214, 32, '#30ff60')


def post_controle(c):
    c.vignette(0.25)


def paint_painel_chave(c, s):
    c.panel(88, 70, 48, 24, '#2a3048', bevel=1.5)
    c.rect(92, 73, 40, 8, '#020408')
    c.rect(95, 75, 34 if s else 12, 3, '#30ff60' if s else '#ff3030')
    c.glow(112, 77, 18, '#30ff60' if s else '#ff3030', 0.3)
    c.ellipse(112, 87, 4, 4, '#c8cdd2'); c.ellipse(112, 87, 2.5, 2.5, '#303030')
    if s:                                                                # chave reserva girada
        c.line(112, 87, 118, 83, '#f0d040', 2)
        c.ellipse(119, 82, 2.5, 2.5, '#f0d040')


# ====================================================================== 13 REATOR (nucleo)
def paint_reator(c):
    c.vgrad(0, 0, 256, 96, '#040410', '#101030')
    for x in range(0, 256, 32):                                           # costelas da camara
        c.cylinder(x + 2, 0, 10, 96, '#3a3c50')
    c.rect(0, 94, 256, 3, '#0a0a18')
    c.vgrad(0, 97, 256, 31, '#30304a', '#06060c')
    core(c, 128, 0, 98, 22)
    slide_door(c, 8, 34, 32, 61, 1, inside='#141444', light='#6070ff')
    c.glow(128, 110, 60, '#40e0ff', 0.25)


def post_reator(c):
    c.vignette(0.3)


def paint_campo(c, s):
    if s == 0:                                         # campo de forca dos Silenciosos: anel magenta
        for k, a in ((0, 0.9), (3, 0.6), (6, 0.35)):
            c.ellipse(128, 44, 34 + k, 34 + k, '#ff40ff', 0)
            c.line(94 - k, 44, 128, 8 - k, '#ff60ff', 1.5, a)
            c.line(128, 8 - k, 162 + k, 44, '#ff60ff', 1.5, a)
            c.line(162 + k, 44, 128, 80 + k, '#ff60ff', 1.5, a)
            c.line(128, 80 + k, 94 - k, 44, '#ff60ff', 1.5, a)
        c.glow(128, 44, 40, '#ff40ff', 0.3)


def paint_espinho(c, s):
    if s == 0:                                         # cristal negro cravado no nucleo
        c.poly([(128, 28), (134, 44), (131, 62), (125, 62), (122, 44)], '#101018',
               grad=('#3a2a4a', '#050508'))
        c.line(128, 30, 129, 58, '#ff60ff', 1, 0.6)
        c.glow(128, 46, 10, '#ff40ff', 0.3)


# ====================================================================== 14 DOCA de evacuacao
def paint_doca(c):
    c.vgrad(0, 0, 256, 96, '#2a1608', '#5a3014')
    for x in range(0, 256, 40):
        c.cylinder(x + 4, 0, 8, 96, '#6a6a70')
    c.rect(0, 0, 256, 8, '#100804')
    c.rect(0, 94, 256, 3, '#100804')
    c.vgrad(0, 97, 256, 31, '#5a4a40', '#0c0806')
    for x in range(20, 256, 24):
        c.rect(x, 100, 12, 2, HAZARD, 0.7)
    slide_door(c, 8, 34, 32, 61, 1, inside='#141444', light='#6070ff')
    # tubo de lancamento (direita, para cima)
    c.rect(150, 0, 90, 30, '#0a0604')
    c.vgrad(156, 0, 78, 26, '#e8a040', '#6a3008')
    c.glow(196, 10, 40, '#ffb060', 0.3)
    for x in (150, 236):
        c.rect(x, 0, 4, 96, '#8a8a90')
    c.panel(60, 50, 40, 40, '#4a4a58', bevel=1.5)                         # painel da doca
    c.rect(64, 54, 32, 14, '#041008'); c.rect(67, 58, 20, 2, '#30ff60'); c.rect(67, 62, 14, 2, '#30ff60')
    c.glow(80, 61, 18, '#30ff60', 0.25)
    paint_capsula_fuga(c)


def post_doca(c):
    c.vignette(0.25)


def paint_capsula_fuga(c):
    c.shadow(196, 98, 44, 4, 0.6)
    c.panel(166, 86, 60, 8, '#5a5a60', bevel=1)                         # berco
    c.poly([(176, 84), (176, 40), (186, 28), (206, 28), (216, 40), (216, 84)], '#d8d8e0',
           grad=('#f0f0f8', '#8a8a98'))                                 # capsula em pe, bico para o tubo
    c.cylinder(176, 40, 40, 44, '#e0e0e8')
    c.poly([(176, 40), (186, 28), (206, 28), (216, 40)], '#c0c0c8', grad=('#f0f0f8', '#a0a0a8'))
    c.rect(176, 62, 40, 3, '#c02020')
    c.rect(186, 44, 20, 12, '#0a1830'); c.rect(188, 46, 8, 3, '#80c0ff', 0.6)
    c.line(196, 28, 196, 2, '#8a8a90', 2)


# ====================================================================== 15 EPILOGO (a Terra)
def paint_epilogo(c):
    c.vgrad(0, 0, 256, 64, '#686868', '#b0b0a8')                         # ceu ainda cinzento
    c.glow(196, 22, 40, '#fff0c0', 0.3)
    c.sphere(196, 22, 8, '#fff4d0', light=(0, 0))
    c.poly([(0, 58), (50, 50), (110, 56), (170, 48), (256, 54), (256, 70), (0, 70)], '#2a6a2a',
           grad=('#3a8a3a', '#1a4a1a'))
    c.vgrad(0, 66, 256, 62, '#40b040', '#104010')                         # o campo verde
    for i, y in enumerate(range(70, 128, 6)):                             # fileiras de brotos
        c.rect(0, y, 256, 2, '#80e060', 0.3 + i * 0.05)
    c.glow(60, 90, 50, '#a0ff80', 0.2)
    # nave de suprimentos subindo
    c.line(30, 60, 92, 22, '#ffffff', 2, 0.5)
    c.poly([(92, 22), (108, 14), (104, 26)], '#e8e8f0')
    c.glow(92, 22, 8, '#ffffff', 0.5)


def post_epilogo(c):
    c.vignette(0.2)


# ====================================================================== nave e espinho na TORRE
def paint_nave(c, s):
    if s:                                              # a nave de cristal dos Silenciosos descendo
        c.glow(56, 18, 50, '#ff40ff', 0.35)
        c.poly([(20, 22), (56, 6), (92, 22), (56, 34)], '#c040ff', grad=('#ff80ff', '#6020a0'))
        c.poly([(44, 18), (56, 10), (68, 18), (56, 26)], '#40e0ff', grad=('#c0ffff', '#2080c0'))
        c.line(20, 22, 92, 22, '#ffffff', 1, 0.6)


def paint_espinho_ant(c, s):
    if s:                                              # o Espinho amarrado ao mastro
        c.line(136, 64, 152, 64, '#909098', 1.5)
        c.poly([(144, 58), (149, 70), (146, 82), (142, 82), (139, 70)], '#101018', grad=('#3a2a4a', '#050508'))
        c.glow(144, 70, 12, '#ff40ff', 0.35)


FLOOR = [(16, 100, 247, 124)]
ROOMS = [
    dict(name='LAB', width=32, paint=paint_lab, post=post_lab, boxes=FLOOR, spawn=(64, 108)),
    dict(name='CORREDOR', width=32, paint=paint_corredor, post=post_corredor, boxes=[(8, 100, 247, 124)],
         spawn=(32, 108)),
    dict(name='HIDRO', width=32, paint=paint_hidro, post=post_hidro, boxes=FLOOR, spawn=(32, 108)),
    dict(name='ANEL', width=32, paint=paint_anel, post=post_anel, boxes=[(8, 100, 247, 124)], spawn=(24, 108)),
    dict(name='ENFERMARIA', width=32, paint=paint_enf, post=post_enf, boxes=FLOOR, spawn=(32, 108)),
    dict(name='ALOJAMENTOS', width=32, paint=paint_aloj, post=post_aloj, boxes=FLOOR, spawn=(32, 108)),
    dict(name='OFICINA', width=32, paint=paint_oficina, post=post_oficina, boxes=FLOOR, spawn=(32, 108)),
    dict(name='MARGEM', width=32, paint=paint_margem, post=post_margem, boxes=[(40, 102, 247, 124)],
         spawn=(48, 110)),
    dict(name='TORRE', width=32, paint=paint_torre, post=post_torre, boxes=[(8, 106, 247, 124)], spawn=(24, 112)),
    dict(name='COMANDO', width=32, paint=paint_comando, post=post_comando, boxes=FLOOR, spawn=(200, 108)),
    dict(name='DADOS', width=32, paint=paint_dados, post=post_dados, boxes=FLOOR, spawn=(32, 108)),
    dict(name='CONTROLE', width=32, paint=paint_controle, post=post_controle, boxes=FLOOR, spawn=(32, 108)),
    dict(name='REATOR', width=32, paint=paint_reator, post=post_reator, boxes=FLOOR, spawn=(32, 108)),
    dict(name='DOCA', width=32, paint=paint_doca, post=post_doca, boxes=FLOOR, spawn=(32, 108)),
    dict(name='EPILOGO', width=32, paint=paint_epilogo, post=post_epilogo, boxes=FLOOR, spawn=(64, 112)),
    # tela de abertura (menu do engine): sempre a ultima sala, fica fora da senha
    dict(name='TITULO', width=32, paint=paint_titulo, post=post_titulo, boxes=FLOOR, title=True, music='INTRO'),
]

# paginas da ajuda (menu da abertura): '|' separa linhas, ate 21 linhas de 31 caracteres
HELP = [
    'A HISTÓRIA|'
    '|'
    '2134. A TERRA ESTÁ PERDENDO O|'
    'AR RESPIRÁVEL. EM TITÃ, LUA DE|'
    'SATURNO, A ESTAÇÃO KRAKEN|'
    'CULTIVA A RAIZ: UM MICRÓBIO|'
    'QUE TRANSFORMA CARBONO EM|'
    'OXIGÊNIO.|'
    '|'
    'UMA NAVE DE CRISTAL POUSOU. OS|'
    'SILENCIOSOS SABOTARAM O|'
    'REATOR, CORTARAM O RÁDIO E|'
    'DEIXARAM O ESPINHO NO NÚCLEO.|'
    '|'
    'A TRIPULAÇÃO FUGIU. FICARAM A|'
    'DRA. IARA, SELADA NO|'
    'LABORATÓRIO, FAÍSCA, O ROBÔ|'
    'DESLIGADO, E O COMANDANTE|'
    'BENTO, PRESO NO COMANDO.|'
    'SALVE A RAIZ E OS DADOS ANTES|'
    'QUE A ESTAÇÃO EXPLODA.',

    'COMANDOS|'
    '|'
    'SETAS OU JOYSTICK: MOVEM A MIRA|'
    'ESPAÇO OU BOTÃO: CLICA|'
    '|'
    'CLIQUE NUM VERBO E DEPOIS NUM|'
    'OBJETO OU PERSONAGEM. NO CHÃO,|'
    'O PERSONAGEM ANDA ATÉ LÁ.|'
    '|'
    'A LETRA ACESA DE CADA VERBO É|'
    'O SEU ATALHO NO TECLADO.|'
    '1 A 6: ITENS DO INVENTÁRIO|'
    'T: TROCA DE PERSONAGEM (A SETA|'
    'MOSTRA QUEM ESTÁ NO CONTROLE)|'
    '|'
    'ESPAÇO: PULA UMA FALA|'
    'F1: MOSTRA A SENHA DO PONTO|'
    'F2: DIGITA UMA SENHA|'
    '|'
    'ANOTE A SENHA PARA CONTINUAR|'
    'DE ONDE PAROU.',
]

# rect = (coluna, linha, largura, altura) em tiles; item=True -> inventario (rotulo <= 9)
OBJECTS = [
    # ---- LAB
    dict(name='PORTA_LAB', label='PORTA', room='LAB', rect=(1, 1, 6, 11), walk=(36, 104),
         paint=paint_porta_lab, images=(0, 1)),
    dict(name='PAINEL', label='PAINEL DA TRAVA', room='LAB', rect=(7, 6, 2, 3), walk=(64, 104),
         paint=paint_painel, images=(0, 1)),
    dict(name='CULTURAS', label='CULTURAS DA RAIZ', room='LAB', rect=(12, 2, 8, 10), walk=(128, 104)),
    dict(name='MICROSCOPIO', label='MICROSCÓPIO', room='LAB', rect=(23, 5, 3, 4), walk=(194, 104)),
    dict(name='GAVETA', label='GAVETA', room='LAB', rect=(26, 10, 5, 2), walk=(224, 104),
         paint=paint_gaveta, images=(0, 1)),
    dict(name='BISTURI', label='BISTURI', room='LAB', rect=(27, 10, 3, 2), walk=(224, 104), item=True,
         paint=paint_bisturi, images=(1,), hidden=True, context={'GAVETA': 1}),
    dict(name='JANELA_LAB', label='JANELA', room='LAB', rect=(26, 1, 5, 5), walk=(224, 104)),
    dict(name='ALARME', label='ALARME', room='LAB', rect=(2, 0, 5, 1), walk=(36, 104)),
    # ---- CORREDOR
    dict(name='PORTA_ISO', label='LABORATÓRIO', room='CORREDOR', rect=(0, 2, 5, 10), walk=(24, 104),
         paint=paint_porta_iso, images=(1,), state=1),
    dict(name='INTERFONE', label='INTERFONE', room='CORREDOR', rect=(4, 5, 3, 3), walk=(44, 104)),
    dict(name='JANELAO', label='JANELA', room='CORREDOR', rect=(7, 1, 13, 9), walk=(110, 104)),
    dict(name='PORTA_HIDRO', label='HIDROPÔNICA', room='CORREDOR', rect=(21, 3, 5, 9), walk=(188, 104),
         paint=paint_porta_hidro, images=(1,), state=1),
    dict(name='PASSAGEM', label='ANEL LESTE', room='CORREDOR', rect=(27, 1, 5, 11), walk=(240, 104)),
    dict(name='FAISCA_OFF', label='ROBÔ', room='CORREDOR', rect=(12, 11, 8, 4), walk=(100, 112),
         paint=paint_faisca_off, images=(0,)),
    # ---- HIDRO
    dict(name='SAIDA_HIDRO', label='CORREDOR', room='HIDRO', rect=(1, 4, 4, 8), walk=(24, 104)),
    dict(name='PLANTAS', label='ALFACES', room='HIDRO', rect=(6, 3, 19, 8), walk=(128, 104)),
    dict(name='LUZES', label='LUZES', room='HIDRO', rect=(6, 2, 20, 10), walk=(128, 104),
         paint=paint_luzes, images=(0, 1)),
    dict(name='BOMBA', label='BOMBA', room='HIDRO', rect=(26, 5, 5, 7), walk=(226, 104)),
    dict(name='CELULA', label='CÉLULA', room='HIDRO', rect=(28, 9, 2, 1), walk=(226, 104), item=True,
         paint=paint_celula, images=(0,)),
    # ---- ANEL (corredor leste)
    dict(name='SAIDA_ANEL', label='CORREDOR CENTRAL', room='ANEL', rect=(0, 3, 3, 9), walk=(12, 108)),
    dict(name='PORTA_ENF', label='ENFERMARIA', room='ANEL', rect=(3, 3, 5, 9), walk=(44, 104)),
    dict(name='PORTA_ALOJ', label='ALOJAMENTOS', room='ANEL', rect=(9, 3, 5, 9), walk=(92, 104)),
    dict(name='PORTA_OFIC', label='OFICINA', room='ANEL', rect=(15, 3, 5, 9), walk=(140, 104)),
    dict(name='PORTA_CMD', label='COMANDO', room='ANEL', rect=(21, 3, 5, 9), walk=(188, 104),
         paint=paint_porta_cmd, images=(0, 1)),
    dict(name='MACACO_POS', label='MACACO', room='ANEL', rect=(21, 10, 5, 2), walk=(188, 104),
         paint=paint_macaco_pos, images=(1,), hidden=True),
    dict(name='PORTA_REATOR', label='REATOR', room='ANEL', rect=(27, 3, 5, 9), walk=(236, 104)),
    # ---- ENFERMARIA
    dict(name='SAIDA_ENF', label='ANEL LESTE', room='ENFERMARIA', rect=(1, 4, 4, 8), walk=(24, 104)),
    dict(name='MACA', label='MACA', room='ENFERMARIA', rect=(9, 8, 12, 4), walk=(118, 104)),
    dict(name='MONITOR', label='MONITOR', room='ENFERMARIA', rect=(15, 3, 5, 4), walk=(140, 104)),
    dict(name='ARMARIO_ENF', label='ARMÁRIO', room='ENFERMARIA', rect=(23, 3, 7, 4), walk=(212, 104)),
    dict(name='CAPSULA', label='CÁPSULA', room='ENFERMARIA', rect=(24, 7, 2, 3), walk=(204, 104), item=True,
         paint=paint_capsula, images=(0,)),
    # ---- ALOJAMENTOS
    dict(name='SAIDA_ALOJ', label='ANEL LESTE', room='ALOJAMENTOS', rect=(1, 4, 4, 8), walk=(24, 104)),
    dict(name='BELICHES', label='BELICHES', room='ALOJAMENTOS', rect=(6, 3, 11, 9), walk=(90, 104)),
    dict(name='POSTER', label='PÔSTER', room='ALOJAMENTOS', rect=(18, 2, 5, 5), walk=(162, 104)),
    dict(name='ARMARIO_B', label='ARMÁRIO DO BENTO', room='ALOJAMENTOS', rect=(25, 2, 6, 10), walk=(220, 104)),
    dict(name='AQUECEDOR', label='AQUECEDOR', room='ALOJAMENTOS', rect=(18, 9, 4, 3), walk=(160, 104), item=True,
         paint=paint_aquecedor, images=(0, 1)),
    # ---- OFICINA
    dict(name='SAIDA_OFIC', label='ANEL LESTE', room='OFICINA', rect=(1, 4, 4, 8), walk=(24, 104)),
    dict(name='DUTO', label='DUTO DE VENTILAÇÃO', room='OFICINA', rect=(6, 1, 4, 3), walk=(64, 104)),
    dict(name='FERRAMENTAS', label='FERRAMENTAS', room='OFICINA', rect=(7, 3, 11, 3), walk=(100, 104)),
    dict(name='MACARICO', label='MAÇARICO', room='OFICINA', rect=(8, 7, 3, 2), walk=(78, 104), item=True,
         paint=paint_macarico, images=(0,)),
    dict(name='CHAVE', label='CHAVE', room='OFICINA', rect=(12, 7, 4, 2), walk=(110, 104), item=True,
         paint=paint_chave, images=(0,)),
    dict(name='MACACO', label='MACACO', room='OFICINA', rect=(12, 9, 5, 3), walk=(112, 104), item=True,
         paint=paint_macaco, images=(0,)),
    dict(name='TRAJE', label='TRAJE EVA', room='OFICINA', rect=(18, 1, 6, 8), walk=(166, 104)),
    dict(name='ECLUSA', label='ECLUSA', room='OFICINA', rect=(25, 3, 7, 9), walk=(222, 104)),
    # ---- MARGEM (fora)
    dict(name='ECLUSA_EXT', label='ECLUSA', room='MARGEM', rect=(0, 2, 6, 11), walk=(44, 108)),
    dict(name='BOMBA_MET', label='BOMBA DE METANO', room='MARGEM', rect=(11, 6, 6, 6), walk=(110, 106)),
    dict(name='LACRE', label='CRISTAL', room='MARGEM', rect=(17, 9, 4, 4), walk=(150, 106),
         paint=paint_lacre, images=(0,)),
    dict(name='MAR', label='KRAKEN MARE', room='MARGEM', rect=(21, 8, 11, 3), walk=(200, 106)),
    dict(name='CAMINHO', label='TORRE DE ANTENA', room='MARGEM', rect=(27, 11, 5, 3), walk=(244, 110)),
    # ---- TORRE
    dict(name='VOLTA_TORRE', label='MARGEM', room='TORRE', rect=(0, 9, 3, 6), walk=(12, 112)),
    dict(name='ANTENA', label='ANTENA', room='TORRE', rect=(15, 0, 6, 6), walk=(144, 110),
         paint=paint_antena, images=(0, 1)),
    dict(name='MASTRO', label='MASTRO', room='TORRE', rect=(15, 6, 6, 7), walk=(144, 110)),
    dict(name='REGISTRADOR', label='REGISTRADOR', room='TORRE', rect=(24, 8, 6, 5), walk=(206, 112)),
    # ---- COMANDO
    dict(name='PORTA_CMD_IN', label='PORTA', room='COMANDO', rect=(0, 3, 6, 9), walk=(28, 104),
         paint=paint_porta_cmd_in, images=(0, 1)),
    dict(name='JANELA_CMD', label='JANELA', room='COMANDO', rect=(8, 1, 16, 5), walk=(128, 104)),
    dict(name='CONSOLE', label='CONSOLE', room='COMANDO', rect=(8, 7, 18, 5), walk=(140, 104)),
    dict(name='DUTO_CMD', label='DUTO', room='COMANDO', rect=(25, 1, 5, 3), walk=(220, 104)),
    dict(name='PORTA_DADOS', label='CENTRAL DE DADOS', room='COMANDO', rect=(26, 4, 6, 8), walk=(230, 104)),
    # ---- DADOS
    dict(name='SAIDA_DADOS', label='COMANDO', room='DADOS', rect=(0, 3, 6, 9), walk=(28, 104)),
    dict(name='SERVIDORES', label='SERVIDORES', room='DADOS', rect=(6, 2, 8, 10), walk=(84, 104)),
    dict(name='TERMINAL', label='TERMINAL', room='DADOS', rect=(15, 7, 3, 3), walk=(132, 104)),
    dict(name='LEITOR', label='LEITOR DE MÃO', room='DADOS', rect=(18, 9, 3, 2), walk=(154, 104)),
    dict(name='ESCOTILHA', label='ESCOTILHA', room='DADOS', rect=(27, 4, 5, 6), walk=(228, 104),
         paint=paint_escotilha, images=(0, 1)),
    # ---- CONTROLE DO REATOR
    dict(name='SAIDA_CTRL', label='ANEL LESTE', room='CONTROLE', rect=(0, 3, 6, 9), walk=(28, 104)),
    dict(name='VISOR', label='VISOR DO NÚCLEO', room='CONTROLE', rect=(8, 1, 12, 7), walk=(112, 104)),
    dict(name='PAINEL_CHAVE', label='PAINEL DE DESLIGAMENTO', room='CONTROLE', rect=(11, 8, 6, 4),
         walk=(112, 104), paint=paint_painel_chave, images=(0, 1)),
    dict(name='PORTA_NUCLEO', label='NÚCLEO', room='CONTROLE', rect=(20, 3, 6, 9), walk=(182, 104)),
    dict(name='PORTA_DOCA', label='DOCA DE EVACUAÇÃO', room='CONTROLE', rect=(26, 3, 6, 9), walk=(230, 104)),
    # ---- REATOR
    dict(name='SAIDA_REATOR', label='CONTROLE', room='REATOR', rect=(0, 3, 6, 9), walk=(28, 104)),
    dict(name='NUCLEO', label='NÚCLEO', room='REATOR', rect=(12, 0, 8, 12), walk=(128, 104)),
    dict(name='CAMPO', label='CAMPO DE FORÇA', room='REATOR', rect=(11, 0, 10, 11), walk=(128, 104),
         paint=paint_campo, images=(0,)),
    dict(name='ESPINHO', label='ESPINHO', room='REATOR', rect=(15, 3, 2, 5), walk=(128, 104), item=True,
         paint=paint_espinho, images=(0,), context={'CAMPO': 1}),
    # ---- DOCA
    dict(name='SAIDA_DOCA', label='CONTROLE', room='DOCA', rect=(0, 3, 6, 9), walk=(28, 104)),
    dict(name='PAINEL_DOCA', label='PAINEL', room='DOCA', rect=(7, 6, 6, 5), walk=(80, 104)),
    dict(name='CAPSULA_FUGA', label='CÁPSULA DE FUGA', room='DOCA', rect=(20, 3, 10, 9), walk=(160, 106)),
    dict(name='TUBO', label='TUBO DE LANÇAMENTO', room='DOCA', rect=(19, 0, 11, 3), walk=(196, 104)),
    # ---- TORRE (ato 3)
    dict(name='NAVE', label='NAVE DE CRISTAL', room='TORRE', rect=(2, 0, 11, 5), walk=(60, 112),
         paint=paint_nave, images=(1,), hidden=True),
    dict(name='ESPINHO_ANT', label='ESPINHO', room='TORRE', rect=(17, 7, 2, 4), walk=(144, 110),
         paint=paint_espinho_ant, images=(1,), hidden=True),
    # ---- itens sem lugar no cenario
    dict(name='RESERVA', label='RESERVA', room=None, item=True, rect=(0, 0, 1, 1)),
    dict(name='FRAGMENTO', label='FRAGMENTO', room=None, item=True, rect=(0, 0, 1, 1)),
    dict(name='SINAL', label='SINAL', room=None, item=True, rect=(0, 0, 1, 1)),
    # ---- atores
    dict(name='IARA', label='IARA', room=None, actor='IARA'),
    dict(name='FAISCA', label='FAÍSCA', room=None, actor='FAISCA'),
    dict(name='BENTO', label='BENTO', room=None, actor='BENTO'),
    dict(name='BENTO_PRESO', label='BENTO', room=None, actor='BENTO_PRESO'),
    dict(name='SENTINELA', label='SENTINELA', room=None, actor='SENTINELA'),
]

VERB_LAYOUT = [
    ('ANDAR', 19, 1, 'A'), ('OLHAR', 19, 9, 'O'), ('PEGAR', 19, 17, 'P'),
    ('ABRIR', 20, 1, 'B'), ('FECHAR', 20, 9, 'C'), ('USAR', 20, 17, 'U'),
    ('MOVER', 21, 1, 'M'), ('FALAR', 21, 9, 'F'), ('LIGAR', 21, 17, 'L'),
    ('TROCAR', 19, 25, 'T'), ('DAR', 20, 25, 'D'), ('TOCAR', 21, 25, 'R'),
]

# atores 1-3 jogaveis (o dono de um item cabe em 2 bits na senha). BENTO entra em cena no resgate;
# BENTO_PRESO e o mesmo comandante, preso no comando (NPC) ate la.
ACTORS = [
    dict(name='IARA', costume='IARA', room='LAB', x=140, y=112, color=WHITE, playable=True),
    dict(name='FAISCA', costume='FAISCA', room=None, x=0, y=0, color=LYEL, playable=True),
    dict(name='BENTO', costume='BENTO', room=None, x=0, y=0, color=DYEL, playable=True),
    dict(name='BENTO_PRESO', costume='BENTO', room='COMANDO', x=120, y=112, color=DYEL, dir='left'),
    dict(name='SENTINELA', costume='SENTINELA', room='DADOS', x=150, y=96, color=MAGENTA),
]

# ====================================================================== costumes
_LEGS = [
    ['....AAAAAA......', '....AAAAAA......', '....AAAAAA......', '....AAAAAA......',
     '....AA..AA......', '....AA..AA......', '....AA..AA......', '....AA..AA......',
     '....AA..AA......', '....AA..AA......', '....AA..AA......', '....AA..AA......',
     '....AA..AA......', '...BBB.BBB......', '...BBB.BBB......', '................'],
    ['....AAAAAA......', '....AAAAAA......', '....AAAAAA......', '....AA..AA......',
     '...AA....AA.....', '...AA....AA.....', '..AA......AA....', '..AA......AA....',
     '.AA........AA...', '.AA........AA...', '.AA........AA...', 'AA..........AA..',
     'AA..........AA..', 'BBB.........BBB.', 'BBB.........BBB.', '................'],
    ['....AAAAAA......', '....AAAAAA......', '....AAAAAA......', '.....AAAA.......',
     '.....AAAA.......', '.....AAA........', '....AAAA........', '....AA.AA.......',
     '....AA.AA.......', '...AA..AA.......', '...AA...AA......', '...AA...AA......',
     '...AA...AA......', '..BBB...BBB.....', '..BBB...BBBB....', '................'],
]

COSTUMES = {
    # Iara: macacao branco com capuz (A), rosto e maos (B); botas ciano
    'IARA': dict(halves=2, colors=(WHITE, LRED, WHITE, CYAN), top=[
        '................',
        '....AAAAAA......',
        '...AAAAAAAA.....',
        '..AAABBBBBBA....',
        '..AABBBBBBBB....',
        '..AABBB.BB.B....',
        '..AABBBBBBBBB...',
        '..AAABBBBBBB....',
        '...AA.BB.BB.....',
        '....A..BBB......',
        '....AAAAAAAA....',
        '...AAAAAAAAAA...',
        '..AA.AAAAAA.AA..',
        '..AA.AAAAAA.AA..',
        '..AA.AAAAAA.AA..',
        '..BB.AAAAAA.BB..',
    ], bottom=_LEGS),
    # Bento: comandante, quepe e farda caqui (A), pele (B); calca cinza e botas pretas
    'BENTO': dict(halves=2, colors=(DYEL, DRED, GRAY, BLACK), top=[
        '................',
        '...AAAAAAAA.....',
        '..AAAAAAAAAAA...',
        '...BBBBBBBB.....',
        '...BBBBBBBBB....',
        '...BB.BBB.BB....',
        '...BBBBBBBBB....',
        '...BBBBBBBBB....',
        '....BB...BB.....',
        '.....BBBBB......',
        '...AAAAAAAAAA...',
        '..AAAAAAAAAAAA..',
        '..AA.AAAAAA.AA..',
        '..AA.AAAAAA.AA..',
        '..AA.AAAAAA.AA..',
        '..BB.AAAAAA.BB..',
    ], bottom=_LEGS),
    # Sentinela: drone de cristal (A = facetas, B = nucleo brilhante); flutua
    'SENTINELA': dict(halves=1, colors=(MAGENTA, CYAN), frames=[
        ['.......A........', '......AAA.......', '.....AAAAA......', '....AAABAAA.....',
         '...AAABBBAAA....', '..AAABBBBBAAA...', '.AAABBBBBBBAAA..', '..AAABBBBBAAA...',
         '...AAABBBAAA....', '....AAABAAA.....', '.....AAAAA......', '......AAA.......',
         '.......A........', '................', '.......A........', '................'],
        ['................', '.......A........', '......AAA.......', '.....AAAAA......',
         '....AAABAAA.....', '...AAABBBAAA....', '..AAABBBBBAAA...', '...AAABBBAAA....',
         '....AAABAAA.....', '.....AAAAA......', '......AAA.......', '.......A........',
         '................', '.......A........', '................', '......A.A.......'],
        ['.......A........', '......AAA.......', '.....AAAAA......', '....AAAAAAA.....',
         '...AAABBBAAA....', '..AAABBBBBAAA...', '.AAABBBBBBBAAA..', '..AAABBBBBAAA...',
         '...AAABBBAAA....', '....AAAAAAA.....', '.....AAAAA......', '......AAA.......',
         '.......A........', '................', '......A.A.......', '................'],
    ]),
    # FAISCA: robo baixinho sobre esteiras (A = carcaca, B = olho e luzes)
    'FAISCA': dict(halves=1, colors=(GRAY, LYEL), frames=[
        ['................', '......AAAA......', '.....AAAAAA.....', '.....AABBBA.....',
         '.....AAAAAA.....', '...A..AAAA..A...', '...AAAAAAAAAA...', '....AAAAAAAA....',
         '....AABAABAA....', '....AAAAAAAA....', '...AAAAAAAAAA...', '..AA.A.A.A.AA...',
         '..AAAAAAAAAAA...', '..A.A.A.A.A.A...', '...AAAAAAAAA....', '................'],
        ['................', '......AAAA......', '.....AAAAAA.....', '.....AABBBA.....',
         '.....AAAAAA.....', '...A..AAAA..A...', '...AAAAAAAAAA...', '....AAAAAAAA....',
         '....AAABBAAA....', '....AAAAAAAA....', '...AAAAAAAAAA...', '..A.A.A.A.AA....',
         '..AAAAAAAAAAA...', '..AA.A.A.A.AA...', '...AAAAAAAAA....', '................'],
        ['................', '.......AAAA.....', '......AAAAAA....', '......AABBBA....',
         '......AAAAAA....', '...A...AAAA..A..', '...AAAAAAAAAA...', '....AAAAAAAA....',
         '....AABAABAA....', '....AAAAAAAA....', '...AAAAAAAAAA...', '..AA.A.A.A.AA...',
         '..AAAAAAAAAAA...', '..A.A.A.A.A.A...', '...AAAAAAAAA....', '................'],
    ]),
}

# ====================================================================== som (PSG)
# efeito: passos (periodo de tom | None, ruido 0-31 | None, volume 0-15), 1 por frame
_rnd = random.Random(2134)
SOUNDS = {
    'PEGAR': [(p, None, 12) for p in (224, 190, 160, 134, 112)] + [(112, None, v) for v in (9, 6, 3)],
    'PORTA': [(None, 2 + i, 12 - i // 2) for i in range(14)] + [(400, None, v) for v in (8, 6, 4, 2)],
    'SIRENE': [(140 + abs(10 - i % 20) * 14, None, 13) for i in range(60)] + [(None, None, 0)],
    'TRAVA': [(60, 6, 14), (60, 6, 12), (None, 3, 10), (90, None, 12), (90, None, 8), (120, None, 5)],
    'GAVETA': [(None, 20, 8), (None, 18, 9), (None, 16, 8), (None, 14, 6), (None, 12, 4)],
    'ROBO': [(800 - i * 22, None, 10) for i in range(30)] + [(140, None, 13)] * 4 + [(70, None, 13)] * 6 +
            [(70, None, v) for v in (10, 7, 4)],
    'APAGA': [(200 + i * 30, 10, 12 - i // 2) for i in range(20)],
    # o motivo de 4 notas dos Silenciosos (Mi, Si, Do, Fa#): a frequencia do cristal deles
    'SINAL': sum(([(p, None, 13)] * 9 + [(p, None, v) for v in (10, 7, 4)] + [(None, None, 0)] * 3
                  for p in (170, 113, 107, 151)), []),
    'CRISTAL': [(40 + i * 3, 1 + i % 3, 15 - i // 2) for i in range(24)] + [(None, 1, v) for v in (6, 4, 2)],
    'CHOQUE': [(None, 0, 15), (30, 0, 15), (None, 2, 14), (25, 0, 14)] * 3 + [(None, 4, v) for v in (10, 6, 3)],
    'ECLUSA': [(None, 8 + i // 4, 12) for i in range(30)] + [(None, 16, v) for v in range(11, 0, -2)],
    'MACACO': [(300 - i * 8, None, 11) for i in range(20)] + [(60, 3, 14), (60, 3, 10), (None, 2, 6)],
    'BIP': [(56, None, 12)] * 4 + [(None, None, 0)] * 2 + [(42, None, 12)] * 6,
    'CHAVE': [(None, 6, 12), (90, None, 13), (90, None, 10), (None, None, 0), (70, None, 12), (70, None, 6)],
    'DESLIGA': [(100 + i * 18, None, 14 - i // 4) for i in range(40)] + [(None, None, 0)],
    'EXPLOSAO': [(None, 31 - i // 3, 15 - i // 6) for i in range(80)] + [(None, None, 0)],
}

MUSIC = {
    # abertura: tensa, Mi menor, baixo pulsante
    'INTRO': dict(unit=8, loop=True,
                  a='e5:6 g5:2 fs5:4 b4:4 e5:6 g5:2 a5:4 fs5:4 g5:6 fs5:2 e5:4 d5:4 b4:16 '
                    'e5:6 g5:2 fs5:4 b4:4 c6:6 b5:2 a5:4 fs5:4 g5:4 e5:4 ds5:4 fs5:4 e5:16',
                  b='e2:4 e3:4 e2:4 e3:4 c2:4 c3:4 c2:4 c3:4 d2:4 d3:4 d2:4 d3:4 b1:4 b2:4 b1:4 b2:4 '
                    'e2:4 e3:4 e2:4 e3:4 a1:4 a2:4 a1:4 a2:4 b1:4 b2:4 b1:4 b2:4 e2:4 e3:4 e2:4 e3:4'),
    # final: o motivo de 4 notas em Mi maior, devagar e luminoso
    'FINAL': dict(unit=8, loop=False,
                  a='e5:8 b5:8 cs6:8 fs5:8 gs5:12 a5:4 b5:16 e5:8 b5:8 cs6:8 ds6:8 e6:24 r:8',
                  b='e3:8 gs3:8 a3:8 fs3:8 e3:8 cs3:8 b2:16 a2:8 gs2:8 fs2:8 b2:8 e3:24 r:8'),
}

# ====================================================================== senha
SAVE = [
    ('var', 'ATO', 2), ('var', 'FAISCA_ON', 1), ('var', 'ANALISE', 1), ('var', 'REFRIG', 1),
    ('var', 'BENTO_OXI', 1), ('var', 'BENTO_LIVRE', 1), ('var', 'ESC_LIB', 1), ('var', 'SENTINELA_FORA', 1),
    ('var', 'CODIGO', 1), ('var', 'DADOS_OK', 1), ('var', 'DADOS_ENV', 1), ('var', 'FEITOS', 2),
    ('state', 'PORTA_LAB', 1), ('state', 'PAINEL', 1), ('state', 'GAVETA', 1), ('state', 'BISTURI', 1),
    ('state', 'LUZES', 1), ('state', 'LACRE', 1), ('state', 'ANTENA', 1), ('state', 'PORTA_CMD', 1),
    ('state', 'AQUECEDOR', 1),
    ('owner', 'BISTURI', 3), ('owner', 'CELULA', 3), ('owner', 'FAISCA_OFF', 2), ('owner', 'MACARICO', 3),
    ('owner', 'FRAGMENTO', 3), ('owner', 'SINAL', 3), ('owner', 'CAPSULA', 3), ('owner', 'MACACO', 3),
    ('owner', 'AQUECEDOR', 3), ('owner', 'CHAVE', 3), ('owner', 'MACACO_POS', 2),
    ('room', 'IARA', 4), ('room', 'FAISCA', 4), ('room', 'BENTO', 4), ('ego', '', 2),
    # ato 3
    ('var', 'RES_PEGA', 1), ('var', 'CHAVE1', 1), ('var', 'CHAVE2', 1), ('var', 'RACHADO', 1), ('var', 'MIRA', 1),
    ('state', 'PAINEL_CHAVE', 1), ('state', 'CAMPO', 1), ('state', 'NAVE', 1), ('state', 'ESPINHO_ANT', 1),
    ('owner', 'RESERVA', 3), ('owner', 'ESPINHO', 3),
]

CURSOR = [
    '.......A........',
    '.......A........',
    '.......A........',
    '................',
    '................',
    'AAA.........AAA.',
    '................',
    '................',
    '.......A........',
    '.......A........',
    '.......A........',
] + ['................'] * 5

FONT = {}
# ====================================================================== fonte retro-futurista 5x7
# Formas quadradas com o canto superior esquerdo e o inferior direito chanfrados (como painel de nave
# dos anos 80); o 0 e cortado para nao confundir com o O. Os acentos sao gerados a partir das letras.
_F = r"""
!  ..#.. ..#.. ..#.. ..#.. ..#.. ..... ..#..
"  .#.#. .#.#. ..... ..... ..... ..... .....
'  ..#.. ..#.. .#... ..... ..... ..... .....
(  ...#. ..#.. .#... .#... .#... ..#.. ...#.
)  .#... ..#.. ...#. ...#. ...#. ..#.. .#...
,  ..... ..... ..... ..... ..... ..#.. .#...
-  ..... ..... ..... .###. ..... ..... .....
.  ..... ..... ..... ..... ..... ..... ..#..
/  ....# ...#. ...#. ..#.. .#... .#... #....
0  .#### #..## #.#.# #.#.# #.#.# ##..# ####.
1  ..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.
2  ####. ....# ....# ##### #.... #.... #####
3  ####. ....# ....# .#### ....# ....# ####.
4  #...# #...# #...# ##### ....# ....# ....#
5  ##### #.... #.... ####. ....# ....# ####.
6  .#### #.... #.... ####. #...# #...# ####.
7  ##### ....# ....# ...#. ..#.. ..#.. ..#..
8  .#### #...# #...# .###. #...# #...# ####.
9  .#### #...# #...# .#### ....# ....# ####.
:  ..... ..#.. ..... ..... ..#.. ..... .....
?  ####. ....# ....# ..##. ..#.. ..... ..#..
A  .#### #...# #...# ##### #...# #...# #...#
B  ####. #...# #...# ##### #...# #...# ####.
C  .#### #.... #.... #.... #.... #.... #####
D  ####. #...# #...# #...# #...# #...# ####.
E  .#### #.... #.... ####. #.... #.... #####
F  .#### #.... #.... ####. #.... #.... #....
G  .#### #.... #.... #..## #...# #...# ####.
H  #...# #...# #...# ##### #...# #...# #...#
I  .###. ..#.. ..#.. ..#.. ..#.. ..#.. .###.
J  ....# ....# ....# ....# ....# #...# ####.
K  #...# #..#. #.#.. ####. #...# #...# #...#
L  #.... #.... #.... #.... #.... #.... #####
M  .#### #.#.# #.#.# #.#.# #.#.# #...# #...#
N  #...# ##..# #.#.# #..## #...# #...# #...#
O  .#### #...# #...# #...# #...# #...# ####.
P  .#### #...# #...# ##### #.... #.... #....
Q  .#### #...# #...# #...# #.#.# #..#. ###.#
R  .#### #...# #...# ####. #..#. #...# #...#
S  .#### #.... #.... ##### ....# ....# ####.
T  ##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..
U  #...# #...# #...# #...# #...# #...# ####.
V  #...# #...# #...# #...# #...# .#.#. ..#..
W  #...# #...# #...# #.#.# #.#.# #.#.# .#.#.
X  #...# #...# .#.#. ..#.. .#.#. #...# #...#
Y  #...# #...# .#.#. ..#.. ..#.. ..#.. ..#..
Z  ##### ....# ...#. ..#.. .#... #.... #####
"""
for _line in _F.strip('\n').splitlines():
    _p = _line.split()
    FONT[_p[0]] = _p[1:]


def _accent(base, marks, extra=None):
    """Letra acentuada: marca em cima e a letra encolhida (somem linhas repetidas do meio)."""
    rows = list(FONT[base])
    if len(marks) == 1:                       # agudo/crase: uma linha de folga sobre o topo chanfrado
        marks = marks + ['.....']
    for _ in range(len(marks) + (1 if extra else 0)):
        k = next((i for i in range(1, len(rows) - 1) if rows[i] == rows[i + 1]), 1)
        del rows[k]
    return list(marks) + rows + ([extra] if extra else [])


# simbolo da fonte -> (letra, marca): mesma tabela ACCENTS do tools/sfc.py
for _sym, _base, _marks in (('#', 'A', ['...#.']), ('$', 'A', ['.#.##', '#.#..']), ('%', 'A', ['..#..', '.#.#.']),
                             ('&', 'A', ['.#...']), ('*', 'E', ['...#.']), ('+', 'E', ['..#..', '.#.#.']),
                             (';', 'I', ['...#.']), ('<', 'O', ['...#.']), ('=', 'O', ['.#.##', '#.#..']),
                             ('>', 'O', ['..#..', '.#.#.']), ('@', 'U', ['...#.'])):
    FONT[_sym] = _accent(_base, _marks)
FONT['['] = _accent('C', [], '..##.')

