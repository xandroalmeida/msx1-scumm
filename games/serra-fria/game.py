"""Serra Fria - Radio Fantasma. Conteudo original (arte, personagens, salas).

Paleta TMS9918: 1 preto, 2 verde, 3 verde claro, 4 azul escuro, 5 azul claro, 6 vermelho escuro,
7 ciano, 8 vermelho, 9 vermelho claro, 10 amarelo escuro, 11 amarelo claro, 12 verde escuro,
13 magenta, 14 cinza, 15 branco.
Regra do Screen 2: no maximo 2 cores em cada linha de 8 pixels de um tile. Arte alinhada a 8 px.
"""
import math
import random

BLACK, GREEN, LGREEN, DBLUE, LBLUE, DRED, CYAN, RED, LRED, DYEL, LYEL, DGREEN, MAGENTA, GRAY, WHITE = range(1, 16)

NARRATOR_COLOR = GRAY
UI_COLOR = LYEL
CURSOR_HOT = (7, 5)                  # mira em cruz: centro do sprite
VERB_ROLES = dict(walk='ANDAR', use='USAR', give='DAR', switch='TROCAR')
ENGINE_SOUNDS = dict(pickup='PEGAR', door='PORTA')
UI = dict(pw_prompt='DIGITE A SENHA (RETURN/ESC):', pw_bad='SENHA INVÁLIDA.', pw_ok='JOGO CARREGADO.',
          pw_label='SENHA: ', to=' PARA', thanks='VALEU!', **{'with': ' COM'})

# ====================================================================== helpers de arte
FONT = {}   # preenchida no fim do arquivo


def bricks(c, x, y, w, h, brick, mortar, bw=16, bh=8):
    c.rect(x, y, w, h, brick)
    for yy in range(y, y + h, bh):
        c.rect(x, yy, w, 1, mortar)
        off = 0 if ((yy - y) // bh) % 2 == 0 else bw // 2
        for xx in range(x + off, x + w, bw):
            c.rect(xx, yy, 1, bh, mortar)


def planks_v(c, x, y, w, h, wood, line):
    c.rect(x, y, w, h, wood)
    for xx in range(x, x + w, 8):
        c.rect(xx, y, 1, h, line)


def floor_boards(c, y, w, h, a, b):
    for yy in range(y, y + h):
        c.rect(0, yy, w, 1, b if (yy - y) % 8 == 7 else a)


def stars(c, pts):
    for x, y in pts:
        c.px(x, y, WHITE)


def door(c, x, y, w, h, wood, frame=BLACK, knob_left=False):
    c.rect(x, y, w, h, frame)
    c.rect(x + 2, y + 2, w - 4, h - 2, wood)
    for py, ph in ((y + 6, h // 2 - 10), (y + h // 2 + 2, h // 2 - 8)):
        c.rect(x + 6, py, w - 12, 1, frame)
        c.rect(x + 6, py + ph, w - 12, 1, frame)
    kx = x + 4 if knob_left else x + w - 6
    c.rect(kx, y + h // 2, 2, 2, frame)


def dither_safe(c, x, y, w, h, col, phase=0):
    """Pontilhado que so entra nos trechos de tile (8 px de uma linha) que ainda tem uma cor so:
    assim a neblina nunca cria uma 3a cor onde o desenho ja usa duas (color clash)."""
    for yy in range(y, y + h):
        for tx in range(x // 8 * 8, x + w, 8):
            if len({c.get(xx, yy) for xx in range(tx, tx + 8)}) > 1:
                continue
            for xx in range(max(tx, x), min(tx + 8, x + w)):
                if (xx + yy + phase) % 2 == 0:
                    c.px(xx, yy, col)


def doorway_dark(c, x, y, w, h):
    c.rect(x, y, w, h, BLACK)


# ====================================================================== 1. PORTAO
def hill_top(x):
    return max(40, 78 - x // 5)


def draw_portao(c):
    c.rect(0, 0, c.w, 72, DBLUE)
    stars(c, [(12, 6), (70, 14), (98, 4), (130, 18), (150, 8), (236, 10), (250, 26), (84, 30)])
    c.disc(40, 24, 9, LYEL)
    for x in range(c.w):                       # morro
        c.rect(x, hill_top(x), 1, 72 - hill_top(x), DGREEN)
    c.rect(168, 24, 72, 18, BLACK)             # estacao no alto do morro
    for yy in range(10, 25):                   # cupula
        half = int(math.sqrt(max(0, 15 ** 2 - (24 - yy) ** 2)))
        c.rect(208 - half, yy, half * 2, 1, BLACK)
    c.rect(184, 32, 2, 3, LYEL)                # janela acesa
    dither_safe(c, 0, 56, 168, 8, GRAY)        # neblina sobre o morro
    dither_safe(c, 0, 64, c.w, 8, GRAY, 1)
    bricks(c, 0, 72, c.w, 24, GRAY, BLACK)     # muro de pedra
    for yy in range(96, 128):                  # estrada de terra (pontilhado)
        for xx in range(c.w):
            if (xx * 7 + yy * 13) % 11 < 3:
                c.px(xx, yy, GRAY)
            else:
                c.px(xx, yy, BLACK)
    c.rect(72, 64, 64, 16, DYEL)               # placa
    c.text(74, 68, 'SERRA FRIA', BLACK, FONT)


def draw_portao_gate(c, s):
    c.rect(176, 48, 48, 48, DGREEN)            # o que se ve atras do portao (morro)
    c.rect(176, 48, 4, 48, BLACK); c.rect(220, 48, 4, 48, BLACK)    # pilares
    if s == 0:
        for xx in range(182, 220, 5):
            c.rect(xx, 52, 2, 44, BLACK)
        c.rect(176, 52, 48, 2, BLACK); c.rect(176, 88, 48, 2, BLACK)
        c.rect(192, 66, 16, 12, BLACK)                                 # corrente + cadeado
        c.rect(196, 68, 8, 8, GRAY)
        c.rect(198, 70, 4, 2, BLACK)
    else:
        for xx in (182, 186, 214, 218):
            c.rect(xx, 52, 2, 44, BLACK)
        c.rect(196, 88, 8, 8, BLACK)                                   # caminho subindo
        c.dither(188, 64, 24, 32, BLACK)


def draw_mailbox(c, s):
    c.rect(44, 88, 8, 8, BLACK)                # poste (no muro)
    c.rect(40, 72, 16, 16, RED)
    if s == 0:
        c.rect(42, 78, 12, 2, BLACK)
    else:
        c.rect(40, 76, 16, 6, BLACK)
        c.rect(44, 77, 8, 3, WHITE)


# ====================================================================== 2. PATIO
def draw_patio(c):
    W = c.w
    c.rect(0, 0, W, 96, DBLUE)
    stars(c, [(10, 8), (60, 20), (100, 6), (140, 14), (20, 30), (120, 26)])
    dither_safe(c, 0, 40, 160, 8, GRAY)
    dither_safe(c, 0, 48, 160, 8, GRAY, 1)
    c.rect(0, 56, 160, 40, DGREEN)              # mato no fundo
    dither_safe(c, 0, 56, 160, 8, GRAY)
    # paiol
    for yy in range(16, 32):
        k = (yy - 16) // 2
        c.rect(24 - k + 8, yy, 64 + 2 * k - 16, 1, DRED)
    c.rect(16, 32, 88, 64, DYEL)
    planks_v(c, 16, 32, 88, 64, DYEL, DRED)
    # poco
    c.rect(120, 72, 24, 24, GRAY)
    bricks(c, 120, 72, 24, 24, GRAY, BLACK, bw=8)
    c.rect(120, 64, 24, 8, BLACK)
    # casa da estacao
    c.rect(160, 16, W - 160, 16, DRED)          # telhado
    for xx in range(160, W, 8):
        c.rect(xx, 16, 1, 16, BLACK)
    c.rect(160, 32, W - 160, 64, GRAY)          # reboco
    for xx in range(160, W, 16):
        c.rect(xx, 32, 1, 64, WHITE) if False else None
    for wx in (184, 232, 352):                  # janelas escuras com cruz
        c.rect(wx, 48, 24, 24, BLACK)
        c.rect(wx + 11, 48, 2, 24, GRAY)
        c.rect(wx, 59, 24, 2, GRAY)
    c.rect(280, 32, 80, 8, GRAY)
    c.text(298, 33, 'ESTAÇÃO', BLACK, FONT)
    c.rect(312, 40, 8, 8, LYEL)                 # lampiao sobre a porta
    # chao
    c.rect(0, 96, W, 32, DGREEN)
    for yy in range(96, 128):                   # caminho de pedra ate a porta
        k = (yy - 96) // 4
        c.rect(304 - k * 4, yy, 32 + k * 8, 1, GRAY)
    for yy in range(96, 128):                   # capim: so onde o trecho do tile e so grama
        for xx in range(0, W):
            if (xx * 5 + yy * 3) % 13 == 0 and c.get(xx // 8 * 8, yy) == DGREEN and \
                    all(c.get(xx // 8 * 8 + i, yy) in (DGREEN, GREEN) for i in range(8)):
                c.px(xx, yy, GREEN)


def draw_paiol_door(c, s):
    if s == 0:
        planks_v(c, 40, 56, 32, 40, DYEL, DRED)
        c.line(40, 56, 71, 95, DRED)
    else:
        c.rect(40, 56, 32, 40, BLACK)
        c.rect(48, 80, 16, 16, LYEL)            # saco de milho
        c.rect(48, 80, 16, 2, DYEL)


def draw_station_door(c, s):
    door(c, 312, 48, 32, 48, DYEL)


# ====================================================================== 3. SAGUAO
def draw_saguao(c):
    W = c.w
    c.rect(0, 0, W, 64, DGREEN)
    for xx in range(0, W, 16):
        c.rect(xx, 0, 2, 64, GREEN)
    c.rect(0, 0, W, 4, DYEL); c.rect(0, 4, W, 1, BLACK)
    c.rect(0, 64, W, 24, DYEL)                  # lambri
    for xx in range(0, W, 16):
        c.rect(xx, 64, 1, 24, DRED)
    c.rect(0, 64, W, 1, BLACK); c.rect(0, 87, W, 1, BLACK)
    floor_boards(c, 88, W, 40, DYEL, DRED)
    door(c, 8, 32, 24, 56, DYEL)                # porta da frente
    door(c, 48, 32, 24, 56, DYEL)               # cozinha
    door(c, 216, 32, 24, 56, DYEL, knob_left=True)   # corredor
    # balcao
    c.rect(96, 72, 64, 24, DRED)
    c.rect(96, 72, 64, 2, LYEL)
    for xx in range(104, 160, 16):
        c.rect(xx, 78, 8, 12, DYEL)
    # buraco da escada para o porao
    c.rect(176, 96, 32, 32, BLACK)
    for yy in range(100, 128, 6):
        c.rect(176, yy, 32, 2, DRED)


def draw_quadro(c, s):
    c.rect(168, 16, 32, 40, BLACK)
    c.rect(176, 24, 16, 24, DYEL)
    c.disc(184, 33, 5, DRED)                    # retrato em sepia
    c.rect(178, 40, 12, 8, DRED)


def draw_radio(c, s):
    c.rect(136, 56, 16, 8, DRED)
    c.rect(138, 58, 6, 4, LYEL)
    c.rect(146, 58, 4, 4, BLACK)


def draw_livro(c, s):
    c.rect(112, 59, 8, 5, RED)
    c.rect(112, 61, 8, 1, WHITE)


# ====================================================================== 4. COZINHA
def draw_cozinha(c):
    W = c.w
    c.rect(0, 0, W, 24, GRAY)
    for yy in range(24, 88, 8):
        for xx in range(0, W, 8):
            c.rect(xx, yy, 8, 8, WHITE if (xx // 8 + yy // 8) % 2 else LBLUE)
    c.rect(0, 23, W, 1, BLACK)
    for yy in range(88, 128, 8):
        for xx in range(0, W, 8):
            c.rect(xx, yy, 8, 8, RED if (xx // 8 + yy // 8) % 2 else WHITE)
    # janela
    c.rect(120, 16, 32, 32, GRAY)
    c.rect(124, 20, 24, 24, DBLUE)
    c.px(130, 26, GRAY); c.px(141, 33, GRAY)    # estrelas (cinza: o caixilho ja usa a 2a cor)
    c.rect(135, 20, 2, 24, GRAY)
    # fogao a lenha + chamine
    c.rect(32, 0, 8, 56, BLACK)
    c.rect(16, 56, 48, 40, BLACK)
    c.rect(16, 56, 48, 2, GRAY)
    c.rect(24, 72, 16, 8, RED)
    # mesa
    c.rect(96, 72, 72, 8, DYEL)
    c.rect(100, 80, 4, 16, DRED); c.rect(160, 80, 4, 16, DRED)
    # armario
    c.rect(184, 24, 32, 40, DRED)
    c.rect(199, 24, 2, 40, BLACK)
    c.rect(184, 72, 32, 16, DRED)
    # geladeira
    c.rect(224, 32, 24, 64, WHITE)
    c.rect(224, 56, 24, 1, GRAY)
    c.rect(242, 40, 2, 12, GRAY)


def draw_gaveta(c, s):
    c.rect(184, 64, 32, 8, DRED)
    if s == 0:
        c.rect(198, 67, 4, 2, LYEL)
    else:
        c.rect(186, 64, 28, 8, BLACK)


def draw_fusivel(c, s):
    if s == 1:
        c.rect(193, 66, 6, 3, LYEL)


def draw_porta_cozinha(c, s):
    door(c, 72, 32, 24, 56, DYEL)


# ====================================================================== 5. PORAO
def draw_porao(c):
    W = c.w
    bricks(c, 0, 0, W, 88, GRAY, BLACK)
    c.rect(0, 88, W, 40, BLACK)
    c.dither(0, 88, W, 40, GRAY)
    # escada subindo
    for i in range(8):
        c.rect(8, 23 + i * 9, 40 - i * 4 + 8, 2, DYEL)
        c.rect(8, 25 + i * 9, 40 - i * 4 + 8, 7, BLACK)
    # bancada
    c.rect(192, 64, 56, 8, DYEL)
    for lx in (192, 240):                       # pes: tile proprio, fundo escuro (sem 3a cor)
        c.rect(lx, 72, 8, 24, BLACK)
        c.rect(lx + 2, 72, 4, 24, DYEL)


def draw_gerador(c, s):
    c.rect(104, 48, 64, 48, GREEN)
    for yy in range(52, 92, 6):
        c.rect(104, yy, 64, 1, BLACK)
    c.rect(112, 40, 8, 8, BLACK)                # escapamento
    c.rect(168, 56, 16, 16, BLACK)              # painel
    c.rect(172, 60, 8, 8, LGREEN if s else DRED)


def draw_lampada(c, s):
    c.rect(139, 0, 2, 16, BLACK)
    c.rect(136, 16, 8, 8, LYEL if s else GRAY)


# ====================================================================== 6. TRANSMISSAO
def draw_transmissao(c):
    W = c.w
    c.rect(0, 0, W, 88, DBLUE)
    for yy in range(0, 88, 16):
        c.rect(0, yy, W, 1, LBLUE)
    for xx in range(0, W, 16):
        c.rect(xx, 0, 1, 88, LBLUE)
    for yy in range(88, 128, 8):
        for xx in range(0, W, 8):
            c.rect(xx, yy, 8, 8, GRAY if (xx // 8 + yy // 8) % 2 else BLACK)
    c.rect(104, 72, 96, 8, DYEL)                # mesa
    c.rect(108, 80, 4, 16, DRED); c.rect(192, 80, 4, 16, DRED)


def draw_transmissor(c, s):
    c.rect(24, 24, 64, 72, GRAY)
    for yy in range(32, 88, 16):
        c.rect(24, yy, 64, 1, BLACK)
    for xx in (32, 48, 64):
        c.rect(xx + 2, 42, 4, 4, BLACK)
    c.rect(32, 64, 48, 8, BLACK)
    for xx in range(34, 80, 8):
        c.rect(xx, 66, 4, 4, RED if s else DRED)


def draw_gravador(c, s):
    c.rect(112, 48, 48, 24, GRAY)
    for cx in (124, 148):
        c.disc(cx, 58, 7, BLACK)
        if s:
            c.rect(cx - 5, 57, 10, 2, GRAY)
        else:
            c.rect(cx - 1, 53, 2, 10, GRAY)


def draw_microfone(c, s):
    c.rect(170, 56, 4, 8, BLACK)
    c.rect(171, 64, 2, 8, BLACK)


def draw_caderno(c, s):
    c.rect(176, 72, 16, 7, WHITE)
    c.rect(176, 75, 16, 1, BLACK)


def draw_porta_transm(c, s):
    door(c, 216, 32, 24, 56, DYEL)


# ====================================================================== 7. CORREDOR
def draw_corredor(c):
    W = c.w
    c.rect(0, 0, W, 64, DRED)
    for xx in range(0, W, 16):
        c.rect(xx, 0, 2, 64, RED)
    c.rect(0, 0, W, 4, DYEL); c.rect(0, 4, W, 1, BLACK)
    c.rect(0, 64, W, 24, DYEL)
    for xx in range(0, W, 16):
        c.rect(xx, 64, 1, 24, DRED)
    c.rect(0, 64, W, 1, BLACK); c.rect(0, 87, W, 1, BLACK)
    floor_boards(c, 88, W, 40, DYEL, DRED)
    c.rect(0, 100, W, 20, RED)                  # passadeira
    c.rect(0, 102, W, 1, DRED); c.rect(0, 117, W, 1, DRED)
    door(c, 8, 32, 24, 56, DYEL)                # volta ao saguao
    for qx, col in ((160, DBLUE), (208, DGREEN)):   # quadros
        c.rect(qx, 16, 32, 32, DYEL)
        c.rect(qx + 8, 24, 16, 16, col)
    c.rect(96, 16, 32, 8, DYEL)
    c.text(98, 16, 'RÁDIO', BLACK, FONT)


def draw_duto(c, s):
    c.rect(248, 16, 24, 16, BLACK)
    if s == 0:
        for xx in range(250, 272, 4):
            c.rect(xx, 16, 2, 16, GRAY)


def draw_interfone(c, s):
    c.rect(320, 48, 8, 16, GRAY)
    c.rect(322, 52, 4, 4, BLACK)
    c.rect(322, 58, 4, 2, BLACK)


def draw_porta_cupula(c, s):
    c.rect(336, 16, 32, 72, BLACK)
    if s == 0:
        c.rect(338, 18, 28, 70, GRAY)
        for yy in range(24, 88, 16):
            c.rect(340, yy, 2, 2, BLACK); c.rect(362, yy, 2, 2, BLACK)
    else:
        c.rect(340, 20, 24, 68, DBLUE)
        c.px(348, 30, WHITE); c.px(356, 44, WHITE)


def draw_porta_radio(c, s):
    door(c, 96, 32, 32, 56, DYEL)


# ====================================================================== 8. CUPULA
def draw_cupula(c):
    W = c.w
    c.rect(0, 0, W, 96, BLACK)
    for r in (120, 104, 88):                    # costelas da cupula
        for x in range(W):
            dx = x - 128
            if abs(dx) < r:
                y = 96 - int(math.sqrt(r * r - dx * dx))
                if (x < 64 or x > 192) and 0 <= y < 96:
                    c.rect(x, y, 1, 2, GRAY)
    c.rect(112, 0, 32, 48, DBLUE)               # fenda aberta
    stars(c, [(118, 6), (130, 20), (138, 12), (122, 34), (136, 40)])
    c.rect(0, 96, W, 32, DRED)
    for yy in range(96, 128, 8):
        c.rect(0, yy, W, 1, DYEL)
    door(c, 8, 40, 24, 56, GRAY)


def draw_telescopio(c, s):
    c.line(80, 88, 136, 40, WHITE, t=8)
    c.rect(88, 88, 16, 8, WHITE)
    c.rect(92, 64, 8, 24, WHITE)
    c.rect(88, 87, 16, 1, BLACK)


def draw_receptor(c, s):
    c.rect(176, 64, 64, 32, GRAY)
    for xx in range(184, 232, 8):
        c.rect(xx + 2, 70, 4, 4, RED if s else BLACK)
    c.rect(184, 80, 48, 8, BLACK)


# ====================================================================== salas
# walk boxes: (x1, y1, x2, y2) em pixels da sala; y = linha dos pes (0..127)
ROOMS = [
    dict(name='PORTAO', width=32, draw=draw_portao, boxes=[(8, 100, 247, 124)]),
    dict(name='PATIO', width=48, draw=draw_patio, boxes=[(8, 100, 375, 124)], spawn=(40, 110)),
    dict(name='SAGUAO', width=32, draw=draw_saguao,
         boxes=[(8, 92, 175, 124), (160, 92, 247, 95), (208, 92, 247, 124)]),
    dict(name='COZINHA', width=32, draw=draw_cozinha, boxes=[(8, 100, 247, 124)]),
    dict(name='PORAO', width=32, draw=draw_porao, boxes=[(16, 100, 247, 124)]),
    dict(name='TRANSMISSAO', width=32, draw=draw_transmissao, boxes=[(8, 100, 247, 124)]),
    dict(name='CORREDOR', width=48, draw=draw_corredor, boxes=[(8, 100, 375, 124)], spawn=(24, 108)),
    dict(name='CUPULA', width=32, draw=draw_cupula, boxes=[(16, 104, 247, 124)]),
]

# rect = (coluna, linha, largura, altura) em tiles; item=True -> pode ir pro inventario (nome <= 10)
OBJECTS = [
    # --- PORTAO
    dict(name='PORTAO', label='PORTÃO', room='PORTAO', rect=(22, 6, 6, 6), walk=(200, 104),
         draw=draw_portao_gate, images=(0, 1)),
    dict(name='CAIXA', label='CAIXA DE CORREIO', room='PORTAO', rect=(5, 9, 2, 3), walk=(48, 104),
         draw=draw_mailbox, images=(0, 1)),
    dict(name='CARTA', label='CARTA', room='PORTAO', rect=(5, 9, 2, 2), walk=(48, 104), hidden=True,
         item=True),
    dict(name='PLACA', label='PLACA', room='PORTAO', rect=(9, 8, 8, 2), walk=(104, 104)),
    dict(name='ESTRADA', label='ESTRADA', room='PORTAO', rect=(0, 12, 2, 4), walk=(10, 112)),
    dict(name='ALICATE', label='ALICATE', room='NENHUMA', rect=(0, 0, 1, 1), item=True),
    dict(name='LANTERNA', label='LANTERNA', room='NENHUMA', rect=(0, 0, 1, 1), item=True),
    # --- PATIO
    dict(name='SAIDA', label='PORTÃO', room='PATIO', rect=(0, 6, 2, 10), walk=(12, 110)),
    dict(name='PAIOL', label='PAIOL', room='PATIO', rect=(5, 7, 4, 5), walk=(56, 104),
         draw=draw_paiol_door, images=(0, 1)),
    dict(name='SACO', label='SACO DE MILHO', room='PATIO', rect=(6, 10, 2, 2), walk=(56, 104), hidden=True),
    dict(name='MILHO', label='MILHO', room='NENHUMA', rect=(0, 0, 1, 1), item=True),
    dict(name='POCO', label='POÇO', room='PATIO', rect=(15, 8, 3, 4), walk=(132, 104)),
    dict(name='PORTA_EST', label='PORTA', room='PATIO', rect=(39, 6, 4, 6), walk=(328, 104),
         draw=draw_station_door),
    # --- SAGUAO
    dict(name='PORTA_FRENTE', label='PORTA', room='SAGUAO', rect=(1, 4, 3, 7), walk=(24, 104)),
    dict(name='PORTA_COZ', label='COZINHA', room='SAGUAO', rect=(6, 4, 3, 7), walk=(60, 100)),
    dict(name='BALCAO', label='BALCÃO', room='SAGUAO', rect=(12, 9, 8, 3), walk=(128, 100)),
    dict(name='LIVRO', label='LIVRO', room='SAGUAO', rect=(14, 7, 1, 1), walk=(116, 100), draw=draw_livro),
    dict(name='RADIO', label='RÁDIO', room='SAGUAO', rect=(17, 7, 2, 1), walk=(144, 100), draw=draw_radio),
    dict(name='QUADRO', label='RETRATO', room='SAGUAO', rect=(21, 2, 4, 5), walk=(184, 94), draw=draw_quadro),
    dict(name='ESCADA', label='ESCADA', room='SAGUAO', rect=(22, 12, 4, 4), walk=(192, 94)),
    dict(name='PORTA_CORR', label='CORREDOR', room='SAGUAO', rect=(27, 4, 3, 7), walk=(228, 100)),
    # --- COZINHA
    dict(name='PORTA_SAG', label='PORTA', room='COZINHA', rect=(9, 4, 3, 7), walk=(84, 104),
         draw=draw_porta_cozinha),
    dict(name='FOGAO', label='FOGÃO', room='COZINHA', rect=(2, 7, 6, 5), walk=(48, 104)),
    dict(name='MESA', label='MESA', room='COZINHA', rect=(12, 9, 9, 3), walk=(132, 104)),
    dict(name='ARMARIO', label='ARMÁRIO', room='COZINHA', rect=(23, 3, 4, 5), walk=(200, 104)),
    dict(name='GAVETA', label='GAVETA', room='COZINHA', rect=(23, 8, 4, 1), walk=(200, 104),
         draw=draw_gaveta, images=(0, 1)),
    dict(name='FUSIVEL', label='FUSÍVEL', room='COZINHA', rect=(24, 8, 1, 1), walk=(200, 104), hidden=True,
         item=True, draw=draw_fusivel, images=(1,), context={'GAVETA': 1}),
    dict(name='GELADEIRA', label='GELADEIRA', room='COZINHA', rect=(28, 4, 3, 8), walk=(228, 104)),
    dict(name='JANELA', label='JANELA', room='COZINHA', rect=(15, 2, 4, 4), walk=(136, 104)),
    # --- PORAO
    dict(name='ESCADA_SOBE', label='ESCADA', room='PORAO', rect=(1, 3, 5, 9), walk=(28, 104), darkok=True),
    dict(name='GERADOR', label='GERADOR', room='PORAO', rect=(13, 5, 10, 7), walk=(140, 104),
         draw=draw_gerador, images=(0, 1)),
    dict(name='LAMPADA', label='LÂMPADA', room='PORAO', rect=(17, 0, 1, 3), walk=(140, 104),
         draw=draw_lampada, images=(0, 1)),
    dict(name='BANCADA', label='BANCADA', room='PORAO', rect=(24, 8, 7, 4), walk=(216, 104)),
    # --- TRANSMISSAO
    dict(name='PORTA_T', label='PORTA', room='TRANSMISSAO', rect=(27, 4, 3, 7), walk=(228, 104),
         draw=draw_porta_transm),
    dict(name='TRANSMISSOR', label='TRANSMISSOR', room='TRANSMISSAO', rect=(3, 3, 8, 9), walk=(60, 104),
         draw=draw_transmissor, images=(0, 1)),
    dict(name='GRAVADOR', label='GRAVADOR', room='TRANSMISSAO', rect=(14, 6, 6, 3), walk=(136, 104),
         draw=draw_gravador, images=(0, 1)),
    dict(name='MICROFONE', label='MICROFONE', room='TRANSMISSAO', rect=(21, 7, 1, 2), walk=(172, 104),
         draw=draw_microfone),
    dict(name='CADERNO', label='CADERNO', room='TRANSMISSAO', rect=(22, 9, 2, 1), walk=(184, 104),
         draw=draw_caderno),
    # --- CORREDOR
    dict(name='PORTA_SAG2', label='SAGUÃO', room='CORREDOR', rect=(1, 4, 3, 7), walk=(24, 104)),
    dict(name='PORTA_RADIO', label='SALA DO RÁDIO', room='CORREDOR', rect=(12, 4, 4, 7), walk=(112, 104),
         draw=draw_porta_radio),
    dict(name='QUADROS', label='QUADROS', room='CORREDOR', rect=(20, 2, 10, 4), walk=(200, 104)),
    dict(name='DUTO', label='DUTO', room='CORREDOR', rect=(31, 2, 3, 2), walk=(260, 104),
         draw=draw_duto, images=(0, 1)),
    dict(name='INTERFONE', label='INTERFONE', room='CORREDOR', rect=(40, 6, 1, 2), walk=(324, 104),
         draw=draw_interfone),
    dict(name='PORTA_CUP', label='PORTA DA CÚPULA', room='CORREDOR', rect=(42, 2, 4, 9), walk=(352, 104),
         draw=draw_porta_cupula, images=(0, 1)),
    # --- CUPULA
    dict(name='PORTA_SAI', label='PORTA', room='CUPULA', rect=(1, 5, 3, 7), walk=(28, 108)),
    dict(name='TELESCOPIO', label='TELESCÓPIO', room='CUPULA', rect=(10, 5, 8, 7), walk=(110, 108),
         draw=draw_telescopio),
    dict(name='RECEPTOR', label='RECEPTOR', room='CUPULA', rect=(22, 8, 8, 4), walk=(208, 108),
         draw=draw_receptor, images=(0, 1)),
    dict(name='CEU', label='CÉU', room='CUPULA', rect=(14, 0, 4, 6), walk=(128, 108)),
    # --- atores clicaveis
    dict(name='BIA', label='BIA', room=None, actor='BIA'),
    dict(name='TEO', label='TÉO', room=None, actor='TEO'),
    dict(name='GANSA', label='DONA GANSA', room=None, actor='GANSA'),
    dict(name='VALDEMAR', label='VALDEMAR', room=None, actor='VALDEMAR'),
    dict(name='ARLINDO', label='SEU ARLINDO', room=None, actor='ARLINDO'),
]

# (rotulo, linha, coluna, tecla) na ordem dos ids: ANDAR OLHAR PEGAR ABRIR FECHAR USAR MOVER FALAR LIGAR DAR TROCAR
# a tecla precisa ser uma letra do rotulo: ela aparece destacada no menu. Itens: teclas 1-6.
VERB_LAYOUT = [
    ('ANDAR', 19, 1, 'A'), ('OLHAR', 19, 9, 'O'), ('PEGAR', 19, 17, 'P'),
    ('ABRIR', 20, 1, 'B'), ('FECHAR', 20, 9, 'C'), ('USAR', 20, 17, 'U'),
    ('MOVER', 21, 1, 'M'), ('FALAR', 21, 9, 'F'), ('LIGAR', 21, 17, 'L'),
    ('DAR', 20, 25, 'D'), ('TROCAR', 19, 25, 'T'),
]

ACTORS = [
    dict(name='BIA', costume='BIA', room='PORTAO', x=112, y=110, color=LRED, playable=True),
    dict(name='TEO', costume='TEO', room='PORTAO', x=146, y=112, color=LGREEN, playable=True, dir='left'),
    dict(name='GANSA', costume='GANSA', room='PATIO', x=300, y=108, color=WHITE),
    dict(name='VALDEMAR', costume='VALDEMAR', room='CUPULA', x=196, y=114, color=CYAN, dir='left'),
    dict(name='ARLINDO', costume='ARLINDO', room='CORREDOR', x=200, y=110, color=LBLUE, slow=True),
]

# ====================================================================== costumes
# halves=2: 16x32 (top/bottom, cada metade com camadas A e B); '.' = transparente (olhos!)
# cores: (topo A, topo B, baixo A, baixo B)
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
    'BIA': dict(halves=2, colors=(BLACK, LRED, RED, BLACK), top=[
        '................',
        '....AAAAAA......',
        '...AAAAAAAA.....',
        '..AAABBBBBBA....',
        '..AABBBBBBBB....',
        '..AABBB.BB.B....',
        '..AABBBBBBBBB...',
        '..AAABBBBBBB....',
        '..AAA.BBBBB.....',
        '..AAA..BBB......',
        '....AAAAAAAA....',
        '...AAAAAAAAAA...',
        '..AA.AAAAAA.AA..',
        '..AA.AAAAAA.AA..',
        '..AA.AAAAAA.AA..',
        '..BB.AAAAAA.BB..',
    ], bottom=_LEGS),
    'TEO': dict(halves=2, colors=(DGREEN, LYEL, DBLUE, WHITE), top=[
        '................',
        '....AAAAAAA.....',
        '...AAAAAAAAA....',
        '...AABBBBBBAA...',
        '...ABBBBBBBBA...',
        '...ABBB.BB.BA...',
        '...ABBBBBBBBBA..',
        '...AABBBBBBBA...',
        '....AABBBBBA....',
        '....AAAAAAAAA...',
        '...AAAAAAAAAAA..',
        '..AAAAAAAAAAAAA.',
        '..AA.AAAAAAA.AA.',
        '..AA.AAAAAAA.AA.',
        '..AA.AAAAAAA.AA.',
        '..BB.AAAAAAA.BB.',
    ], bottom=_LEGS),
    'VALDEMAR': dict(halves=2, colors=(WHITE, LRED, WHITE, GRAY), top=[
        '................',
        '....AAAAAAA.....',
        '...AAAAAAAAA....',
        '...AABBBBBBA....',
        '...ABBBBBBBB....',
        '...ABBB.BB.B....',
        '...ABBBBBBBBB...',
        '...AAAAAAAAA....',
        '....AAAAAAA.....',
        '.....AAAAA......',
        '...AAAAAAAAAA...',
        '..AAAAAAAAAAAA..',
        '..AA.AAAAAA.AA..',
        '..AA.AAAAAA.AA..',
        '..AA.AAAAAA.AA..',
        '..BB.AAAAAA.BB..',
    ], bottom=[
        ['...AAAAAAAAA....', '...AAAAAAAAA....', '...AAAAAAAAA....', '...AAAAAAAAA....',
         '...AAAAAAAAA....', '...AAAAAAAAA....', '...AAAAAAAAA....', '....BB..BB......',
         '....BB..BB......', '....BB..BB......', '....BB..BB......', '....BB..BB......',
         '....BB..BB......', '...BBB.BBB......', '...BBB.BBB......', '................'],
        ['...AAAAAAAAA....', '...AAAAAAAAA....', '...AAAAAAAAA....', '..AAAAAAAAAA....',
         '..AAAAAAAAAAA...', '..AAAAAAAAAAA...', '..AAAAAAAAAAA...', '...BB.....BB....',
         '..BB.......BB...', '..BB.......BB...', '.BB.........BB..', '.BB.........BB..',
         '.BB.........BB..', 'BBB.........BBB.', 'BBB.........BBB.', '................'],
        ['...AAAAAAAAA....', '...AAAAAAAAA....', '...AAAAAAAAA....', '...AAAAAAAAA....',
         '...AAAAAAAAA....', '...AAAAAAAA.....', '....AAAAAAA.....', '.....BBB........',
         '....BB.BB.......', '....BB.BB.......', '...BB..BB.......', '...BB...BB......',
         '...BB...BB......', '..BBB...BBB.....', '..BBB...BBBB....', '................'],
    ]),
    # o zelador sonambulo: touca e pijama (A), pele (B), bracos esticados pra frente
    'ARLINDO': dict(halves=2, colors=(LBLUE, LRED, LBLUE, DRED), top=[
        '.....AA.........',
        '....AAAA........',
        '...AAAAAAA......',
        '..AAAAAAAAA.....',
        '...BBBBBBBB.....',
        '...BBBBBBBBB....',
        '...BB.BBB.BB....',
        '...BBBBBBBBB....',
        '....BBB..BB.....',
        '.....BBBBB......',
        '....AAAAAAAAAABB',
        '...AAAAAAAAAAABB',
        '...AAAAAAA......',
        '...AAAAAAA......',
        '...AAAAAAA......',
        '...AAAAAAA......',
    ], bottom=_LEGS),
    'GANSA': dict(halves=1, colors=(WHITE, DYEL), frames=[
        ['................', '...........AA...', '..........AAAA..', '..........A.ABBB',
         '..........AAAB..', '..........AA....', '..........AA....', '...A......AA....',
         '..AAAAAAAAAA....', '.AAAAAAAAAAA....', 'AAAAAAAAAAAA....', '.AAAAAAAAAA.....',
         '...AAAAAAA......', '.....B..B.......', '....BB.BB.......', '................'],
        ['................', '...........AA...', '..........AAAA..', '..........A.ABBB',
         '..........AAAB..', '..........AA....', '..........AA....', '...A......AA....',
         '..AAAAAAAAAA....', '.AAAAAAAAAAA....', 'AAAAAAAAAAAA....', '.AAAAAAAAAA.....',
         '...AAAAAAA......', '....B....B......', '...BB....BB.....', '................'],
        ['................', '................', '............AA..', '...........AAAA.',
         '...........A.ABB', '..........AAAB..', '.........AA.....', '..A.....AA......',
         '.AAAAAAAAAA.....', 'AAAAAAAAAAA.....', 'AAAAAAAAAAA.....', '.AAAAAAAAAA.....',
         '...AAAAAAA......', '......BB........', '.....BBB........', '................'],
    ]),
}

# ====================================================================== som (PSG)
# efeito = lista de passos (periodo de tom | None, periodo de ruido 0-31 | None, volume 0-15), 1 por frame.
# Periodo de tom P -> 111861/P Hz. PEGAR e PORTA (nessa ordem, no inicio) sao tocados pelo engine.
_rnd = random.Random(1987)
SOUNDS = {
    'PEGAR': [(p, None, 12) for p in (224, 190, 160, 134, 112)] + [(112, None, v) for v in (9, 6, 3)],
    'PORTA': [(600 + i * 25, None, 7) for i in range(6)] + [(None, 30, v) for v in (13, 11, 9, 7, 5, 3, 1)],
    'CORRENTE': [(60 if i % 2 else 44, 4, 14) for i in range(4)] + [(None, 4, v) for v in range(11, 0, -1)],
    'GANSA': [(380, None, 14)] * 6 + [(None, None, 0)] * 3 + [(396 + i * 6, 24, 14 - i) for i in range(9)],
    'GERADOR': [(1600 - i * 25, 31, 5 + i // 4) for i in range(32)] + [(800, 31, 13)] * 12 +
               [(800, 31, v) for v in (11, 9, 7, 5, 3)],
    'ESTATICA': [(None, _rnd.randint(1, 9), _rnd.randint(8, 11)) for _ in range(45)] + [(None, 6, 4)],
    'FLAGRADO': [(90 + (i % 8) * 28, None, 14) for i in range(24)] + [(None, None, 0)],
    'GRADE': [(50, None, 13), (50, None, 11), (70, 3, 12), (70, 3, 9), (90, None, 7), (90, None, 4)],
    'ABRIR': [(720 - i * 18, None, 8) for i in range(12)] + [(500, None, v) for v in (6, 4, 2)],
}

# musica: 2 canais (a = melodia, b = baixo); 'nota+oitava:duracao' (s = sustenido, r = pausa)
MUSIC = {
    # tema da intro: misterioso, La menor
    'INTRO': dict(unit=9, loop=True,
                  a='a4:4 c5:4 e5:6 d5:2 c5:4 b4:4 a4:8 g4:4 b4:4 d5:6 c5:2 b4:4 gs4:4 e4:8 '
                    'a4:4 c5:4 e5:4 a5:4 g5:4 f5:4 e5:8 d5:4 f5:4 e5:4 c5:4 b4:6 gs4:2 a4:8',
                  b='a2:8 e3:8 a2:8 e3:8 g2:8 d3:8 e2:8 b2:8 a2:8 e3:8 f2:8 c3:8 d2:8 a2:8 e2:8 e2:8'),
    # final: Do maior, mais aberto
    'FINAL': dict(unit=7, loop=True,
                  a='c5:4 e5:4 g5:4 c6:4 b5:4 g5:4 e5:8 f5:4 a5:4 g5:4 e5:4 d5:12 r:4 '
                    'c5:4 e5:4 g5:4 c6:4 d6:4 c6:4 a5:8 g5:4 f5:4 e5:4 d5:4 c5:12 r:4',
                  b='c3:8 g2:8 e3:8 c3:8 f2:8 c3:8 g2:8 g2:8 c3:8 g2:8 f2:8 a2:8 g2:8 g2:8 c3:8 c3:8'),
}

# ====================================================================== senha (save)
# (tipo, nome, bits): var / state / owner (0 sala, 1..n ator, tudo-1 = sumiu) / room (sala do ator) / ego
SAVE = [
    ('var', 'GANSA_COMEU', 1), ('var', 'ENERGIA', 1), ('var', 'FUSIVEL_OK', 1), ('var', 'LANTERNA_PORAO', 1),
    ('var', 'VALDEMAR_VIU', 1), ('var', 'ARLINDO_VISTO', 1), ('var', 'ARLINDO_SALA', 1),
    ('state', 'PORTAO', 1), ('state', 'CAIXA', 1), ('state', 'CARTA', 1), ('state', 'PAIOL', 1),
    ('state', 'SACO', 1), ('state', 'GAVETA', 1), ('state', 'FUSIVEL', 1), ('state', 'GERADOR', 1),
    ('state', 'LAMPADA', 1), ('state', 'DUTO', 1), ('state', 'PORTA_CUP', 1), ('state', 'TRANSMISSOR', 1),
    ('owner', 'ALICATE', 2), ('owner', 'LANTERNA', 2), ('owner', 'CARTA', 2), ('owner', 'MILHO', 2),
    ('owner', 'FUSIVEL', 2),
    ('room', 'BIA', 4), ('room', 'TEO', 4), ('ego', '', 2),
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
# (o cursor e desenhado com o centro em (7,5); o engine usa o canto: ajuste visual apenas)

# ====================================================================== fonte 5x7 (original) + acentos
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
#  ...#. .###. #...# ##### #...# #...# #...#
$  .#.## #.#.. .###. #...# ##### #...# #...#
%  ..#.. .#.#. .###. #...# ##### #...# #...#
&  .#... .###. #...# ##### #...# #...# #...#
*  ...#. ##### #.... ####. #.... #.... #####
+  ..#.. .#.#. ##### #.... ####. #.... #####
;  ...#. ..... .###. ..#.. ..#.. ..#.. .###.
<  ...#. .###. #...# #...# #...# #...# .###.
=  .#.## #.#.. .###. #...# #...# #...# .###.
>  ..#.. .#.#. .###. #...# #...# #...# .###.
@  ...#. #...# #...# #...# #...# #...# .###.
[  .###. #...# #.... #.... #...# .###. ..##.
"""
for _line in _F.strip('\n').splitlines():
    _p = _line.split()
    FONT[_p[0]] = _p[1:]
