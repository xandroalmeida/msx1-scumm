"""A Festa do Arthur - Convites por Itu. Conteudo original (roteiro em ROTEIRO.md).

Salas bitmap pintadas em codigo (paint_*) so com as 15 cores do MSX1, em pixel art (ARTE = 'codigo';
as imagens do Codex em art/ ficam como alternativa). Coordenadas de pintura = pixels da sala (256x128); rect = tiles 8x8.
Os amigos, a mae e os NPCs sao pintados nas salas (objetos); so o Arthur e o Loper sao sprites.
"""
BLACK, GREEN, LGREEN, DBLUE, LBLUE, DRED, CYAN, RED, LRED, DYEL, LYEL, DGREEN, MAGENTA, GRAY, WHITE = range(1, 16)

NARRATOR_COLOR = CYAN
UI_COLOR = LYEL
CURSOR_HOT = (7, 5)
VERB_ROLES = dict(walk='ANDAR', use='USAR', give='DAR', switch='TROCAR')
ENGINE_SOUNDS = dict(pickup='PEGAR', door='PORTA')
UI = dict(pw_prompt='DIGITE A SENHA (RETURN/ESC):', pw_bad='SENHA INVÁLIDA.', pw_ok='JOGO CARREGADO.',
          pw_label='SENHA: ', to=' PARA', thanks='VALEU!', title='A  F E S T A   D O   A R T H U R',
          alone='O LOPER AINDA ESTÁ DORMINDO.', **{'with': ' COM'})

# ====================================================================== pintura (so cores da paleta)
# Arte pintada em codigo direto nas 15 cores do TMS9918, em pixel art: nada de degrade, a conversao
# (snap + metodo 'paleta') so resolve o limite de 2 cores por 8 px. Rostos desenhados pixel a pixel,
# com a cabeca alinhada numa coluna de 8 px (so pele e preto dentro dela).
K, GR, LG, DB, LB, DR, CY, RD, LR, DY, LY, DG, MG, GY, WH = (
    '#000000', '#21c842', '#5edc78', '#5455ed', '#7d76fc', '#d4524d', '#42ebf5', '#fc5554',
    '#ff7978', '#d4c154', '#e6ce80', '#21b03b', '#c95bba', '#cccccc', '#ffffff')
PX = dict(K=K, G=GR, g=LG, d=DG, B=DB, L=LB, r=DR, C=CY, R=RD, S=LR, Y=DY, y=LY, M=MG, A=GY, W=WH)


def box(c, x, y, w, h, fill, line=K):
    """retangulo com contorno de 1 px."""
    c.rect(x, y, w, h, line); c.rect(x + 1, y + 1, w - 2, h - 2, fill)


def px(c, x, y, rows):
    """desenho pixel a pixel: cada caractere e uma cor de PX ('.' = nao pinta)."""
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != '.':
                c.rect(x + i, y + j, 1, 1, PX[ch])


def window_view(c, x, y, w, h):
    """janela com a vista de Itu: ceu, morros e a torre da Matriz."""
    box(c, x, y, w, h, WH)
    c.rect(x + 2, y + 2, w - 4, h - 4, CY)
    c.ellipse(x + 10, y + 8, 3, 3, LY)                                     # sol
    c.poly([(x + 2, y + h - 10), (x + 14, y + h - 15), (x + 26, y + h - 9), (x + 26, y + h - 2), (x + 2, y + h - 2)], DG)
    c.poly([(x + 18, y + h - 8), (x + 34, y + h - 13), (x + w - 2, y + h - 8), (x + w - 2, y + h - 2), (x + 18, y + h - 2)], GR)
    tx = x + w - 16
    c.rect(tx, y + 9, 6, h - 13, LY); c.rect(tx + 2, y + 12, 2, 3, K); c.poly([(tx - 1, y + 9), (tx + 3, y + 4), (tx + 7, y + 9)], DR)
    c.rect(tx - 8, y + h - 8, 8, 5, WH); c.rect(tx - 9, y + h - 10, 10, 2, DR)
    c.rect(x + w // 2 - 1, y + 1, 2, h - 2, WH)                         # travessa


# ====================================================================== 1 QUARTO
def paint_quarto(c):
    c.fill(DB)
    c.rect(0, 0, 256, 4, LB); c.rect(0, 4, 256, 1, K)                     # sanca
    c.rect(0, 93, 256, 3, WH); c.rect(0, 96, 256, 1, K)                   # rodape
    c.rect(0, 97, 256, 31, DY)                                            # piso de tabua
    for i, y in enumerate((97, 106, 116)):
        c.rect(0, y, 256, 1, DR)
        for x in range(i * 12, 256, 36):
            c.rect(x, y, 1, 10, DR)
    c.ellipse(176, 116, 30, 7, RD); c.ellipse(176, 116, 24, 5, DR); c.ellipse(176, 116, 19, 4, RD)   # tapete
    # porta para a garagem
    box(c, 4, 18, 26, 79, LY)
    for py in (24, 60):
        box(c, 8, py, 18, 30, DY); c.rect(9, py + 1, 16, 1, LY)
    c.rect(24, 56, 3, 3, K)
    # poster de rock (sem texto): raio amarelo
    box(c, 36, 10, 22, 16, K, WH); c.poly([(48, 12), (42, 19), (47, 19), (44, 25), (52, 16), (47, 16)], DY)
    # guitarra preta no suporte, cubo amplificador ao lado, cabo no chao
    c.rect(36, 94, 12, 2, K); c.line(38, 94, 42, 84, K, 1); c.line(46, 94, 42, 84, K, 1)
    c.rect(41, 36, 2, 40, DY); c.rect(41, 38, 2, 1, K); c.rect(41, 46, 2, 1, K); c.rect(41, 54, 2, 1, K)
    px(c, 39, 29, ['.KKKK.', 'AKKKKA', '.KKKK.', 'AKKKKA', '.KKKK.', '..KK..', '..KK..'])
    px(c, 34, 70, ['......KKKK......', '....KKKKKKKK....', '...KKKKKKKKKK...', '...KKKKKKKKKK...',
                   '....KKKAAKKK....', '....KKKKKKKK....', '...KKKAAAAKKK...', '..KKKKKKKKKKKK..',
                   '..KKKKAAAAKKKK..', '..KKKKKKKKKKKK..', '..KKKKKKKKKKKK..', '...KKKKKKKKKK...',
                   '....KKKKKKKK....', '......KKKK......'])
    c.rect(50, 74, 14, 22, K); c.rect(52, 80, 10, 14, GY); c.rect(52, 76, 10, 2, WH)
    for gx in (54, 57, 60):
        c.rect(gx, 76, 1, 2, K)
    c.rect(56, 72, 2, 2, K); c.line(45, 84, 50, 95, K, 1)
    # janela sobre a cama
    window_view(c, 78, 10, 50, 30)
    # cama: cabeceira, colchao verde, travesseiro, vao escuro
    c.rect(64, 48, 5, 49, DY); c.rect(64, 48, 1, 49, K); c.rect(68, 48, 1, 49, DR); c.rect(63, 46, 7, 3, DR)
    c.rect(140, 62, 5, 35, DY); c.rect(144, 62, 1, 35, DR); c.rect(139, 60, 7, 3, DR)
    c.rect(69, 64, 71, 16, GR); c.rect(69, 64, 71, 2, LG); c.rect(69, 76, 71, 4, DG); c.rect(69, 80, 71, 1, K)
    c.rect(100, 66, 2, 10, DG)
    box(c, 71, 56, 20, 10, WH); c.rect(72, 63, 18, 2, GY)
    c.rect(69, 81, 71, 3, DY); c.rect(69, 84, 71, 13, K)
    # calendario
    box(c, 148, 12, 20, 22, WH); c.rect(149, 13, 18, 5, RD)
    for i in range(3):
        for j in range(4):
            c.rect(151 + j * 4, 21 + i * 4, 2, 2, K)
    c.ellipse(163, 30, 3, 3, RD); c.ellipse(163, 30, 2, 2, WH); c.rect(162, 29, 2, 2, K)
    # escrivaninha (a gaveta e objeto) com o computador; prateleira (o cofrinho e objeto)
    c.rect(146, 70, 56, 4, DY); c.rect(146, 70, 56, 1, LY); c.rect(146, 74, 56, 1, DR)
    c.rect(148, 75, 4, 22, DY); c.rect(151, 75, 1, 22, DR); c.rect(196, 75, 4, 22, DY); c.rect(199, 75, 1, 22, DR)
    c.rect(180, 75, 16, 12, DY); c.rect(180, 87, 16, 1, DR)
    box(c, 158, 42, 30, 22, K); c.rect(161, 45, 24, 16, CY)
    for ly, lw in ((47, 14), (51, 10), (55, 16)):
        c.rect(163, ly, lw, 2, WH)
    c.rect(171, 64, 4, 4, K); c.rect(166, 67, 14, 1, K)
    c.rect(160, 68, 26, 2, GY); c.rect(160, 69, 26, 1, K)
    c.rect(172, 40, 34, 3, DY); c.rect(172, 43, 34, 1, DR); c.rect(176, 44, 2, 3, DR); c.rect(200, 44, 2, 3, DR)
    # guarda-roupa com pezinhos e o vao escuro embaixo
    box(c, 208, 8, 46, 82, DY)
    c.rect(230, 9, 2, 80, K)
    for bx in (212, 234):
        box(c, bx, 14, 16, 34, LY, DR); box(c, bx, 52, 16, 34, LY, DR)
    c.rect(226, 46, 2, 6, K); c.rect(234, 46, 2, 6, K)
    c.rect(208, 90, 46, 6, K); c.rect(210, 90, 4, 6, DR); c.rect(248, 90, 4, 6, DR)


def paint_loper_cama(c, s):
    if s == 0:                                            # o Loper dormindo de barriga pra cima, no chao
        px(c, 92, 98, ['....K..K......K..K.......',
                       '....K..K......K..K.......',
                       '..KKKKKKKKKKKKKKKKK.KK...',
                       '.KKAKKKAKKKAKKKKKKKKKKK..',
                       'KKKKKKKKKKKKKKKKKKKKKKKK.',
                       '.KKKAKKKAKKKAKKKKKKKAKKK.',
                       '..KKKKKKKKKKKKKKKKKKKKKK.',
                       '...................K..K..',
                       '...................K..K..'])


def paint_gaveta(c, s):
    if s == 0:
        box(c, 154, 76, 24, 11, LY); c.rect(155, 86, 22, 1, DR); c.rect(162, 80, 8, 2, K)
    else:
        c.rect(154, 76, 24, 6, K)                         # buraco da gaveta
        box(c, 151, 81, 30, 10, LY); c.rect(152, 81, 28, 2, DY); c.rect(162, 86, 8, 2, K)


def paint_convites(c, s):
    if s:
        for i, col in enumerate((WH, MG, WH)):
            px(c, 156 + i * 7, 77 - i, [])
            box(c, 156 + i * 7, 77 - i, 9, 6, col); c.line(157 + i * 7, 78 - i, 160 + i * 7, 80 - i, K, 0.5)


def paint_cofrinho(c, s):
    px(c, 180, 30, ['....K.K.....K...',
                    '...KSK.....KSK..',
                    '..KSSSSSSSSSSK..',
                    '.KSSSSSSSSSSSSK.',
                    'KSSSKSSSSSSSSSSK',
                    'KSSSSSSSSSSSrrSK',
                    '.KSSSSSSSSSSSSK.',
                    '..KrK......KrK..',
                    '...K........K...'])


def paint_moeda(c, s):
    if s:
        px(c, 224, 92, ['.YYY.', 'YyWyY', 'YyyyY', '.YYY.'])


# ====================================================================== 2 GARAGEM
def paint_garagem(c):
    c.fill(LY)
    c.rect(0, 84, 192, 12, DY); c.rect(0, 84, 192, 1, DR)                # barrado
    c.rect(0, 96, 256, 1, K); c.rect(0, 97, 256, 31, GY)                  # cimento
    for x in range(8, 256, 56):
        c.rect(x, 118, 28, 2, WH)
    # porta verde para dentro de casa
    box(c, 6, 18, 28, 79, GR)
    for py in (24, 60):
        box(c, 10, py, 20, 30, DG)
    c.rect(28, 56, 3, 3, DY)
    # vaso pendurado e prateleira com caixas
    c.line(58, 4, 52, 14, K, 0.6); c.line(58, 4, 64, 14, K, 0.6)
    px(c, 46, 12, ['..d.GG.d.GG.d...', '.dGGdGGGdGGGdG..', 'dGGGGGdGGGGGdGGd', '.GdGrrrrrrrdGdG.',
                   'dG.GrrrrrrrrG.Gd', 'G...rrrrrrr...dG', 'd....rrrrr....G.', 'G............d..'])
    c.rect(40, 48, 56, 3, DR); c.rect(40, 51, 56, 1, K); c.rect(44, 52, 2, 4, K); c.rect(90, 52, 2, 4, K)
    box(c, 48, 38, 14, 10, MG); box(c, 70, 40, 12, 8, CY)
    for x, y, w, h in [(42, 70, 26, 26), (68, 76, 24, 20), (48, 56, 20, 14), (70, 60, 18, 16)]:
        box(c, x, y, w, h, DY); c.rect(x + w // 2 - 1, y + 1, 3, h - 2, DR); c.rect(x + 1, y + 1, w - 2, 1, LY)
    # quadro de ferramentas, relogio, pneu velho e latas de tinta
    box(c, 98, 4, 50, 12, DR, K)
    for tx, tl in ((102, 8), (110, 6), (118, 9), (127, 7), (136, 8)):
        c.rect(tx, 6, 2, tl - 1, K)
    c.ellipse(76, 24, 7, 7, K); c.ellipse(76, 24, 6, 6, WH); c.rect(76, 19, 1, 5, K); c.rect(76, 24, 4, 1, K)
    c.ellipse(152, 92, 7, 4, K); c.ellipse(152, 92, 3, 2, DY)
    for lx, col in ((36, RD), (96, CY)):
        box(c, lx, 86, 9, 10, col); c.rect(lx, 86, 9, 2, GY)
    # porta da cozinha, lisa e clara atras da mae
    c.rect(158, 18, 34, 79, DY); c.rect(158, 18, 34, 1, K); c.rect(158, 18, 1, 79, K); c.rect(191, 18, 1, 79, K)
    c.rect(160, 20, 30, 77, WH)
    # portao da garagem: persiana em cima, rua de Itu pela parte aberta
    c.rect(192, 6, 64, 44, GY)
    for y in range(9, 50, 5):
        c.rect(192, y, 64, 1, K)
    c.rect(192, 50, 64, 1, K)
    c.rect(192, 51, 64, 28, CY)
    c.ellipse(204, 56, 6, 2, WH); c.ellipse(240, 58, 8, 2, WH)
    for hx, hw in ((194, 26), (226, 28)):
        c.rect(hx, 68, hw, 14, WH); c.rect(hx - 1, 64, hw + 2, 4, DR)
        c.rect(hx + 4, 72, 4, 6, DB); c.rect(hx + hw - 9, 72, 4, 6, DB)
    c.rect(220, 58, 6, 24, LY); c.poly([(219, 58), (223, 52), (227, 58)], DR)
    c.rect(192, 82, 64, 14, GR); c.rect(192, 82, 64, 2, DG)


def paint_armario(c, s):
    if s == 0:
        box(c, 100, 18, 48, 70, DB)
        c.rect(101, 19, 2, 68, LB); c.rect(123, 19, 2, 68, K)
        for vy in (24, 28, 76, 80):
            c.rect(108, vy, 10, 1, K); c.rect(130, vy, 10, 1, K)
        c.rect(118, 48, 2, 8, WH); c.rect(128, 48, 2, 8, WH)
        return
    box(c, 100, 18, 48, 70, K)                            # aberto: fundo escuro e prateleiras
    c.rect(102, 48, 44, 2, GY); c.rect(102, 70, 44, 2, GY)
    box(c, 89, 18, 12, 70, DB); c.rect(90, 19, 2, 68, LB); c.rect(96, 48, 2, 8, WH)
    box(c, 147, 18, 12, 70, DB); c.rect(148, 19, 2, 68, LB); c.rect(150, 48, 2, 8, WH)


def paint_capacete(c, s):
    if s:
        px(c, 106, 36, ['....KKKKKK....', '..KKRRWWRRKK..', '.KRRRRWWRRRRK.', 'KRRRRRWWRRRRRK',
                        'KRRRRRRRRRRRRK', 'KKKKKKKKKKKKKK', '.K..........K.'])


def paint_guia(c, s):
    if s:
        c.rect(135, 26, 3, 3, GY)
        c.line(136, 29, 133, 44, GR, 1); c.line(136, 29, 140, 44, GR, 1)
        c.ellipse(136, 48, 4, 4, GR); c.ellipse(136, 48, 2, 2, K)


MAE_PX = [
    '......KKKK..........',
    '.....KKKKKK.........',
    '......KKKK..........',
    '....KKKKKKKK........',
    '...KKKKKKKKKK.......',
    '...KKSSSSSSKK.......',
    '...KSSSSSSSSK.......',
    '...KSSSSSSSSK.......',
    '...KSKKSSKKSK.......',
    '...KSSSSSSSSK.......',
    '...KSSKSSKSSK.......',
    '...KSSSSSSSSK.......',
    '....SSKSSKSS........',
    '....KSSKKSSK........',
    '......SSSS..........',
    '..BBBBWWWWBBBB......',
    '.BBBBBBWWBBBBBB.....',
    'BBLBBBBWWBBBBLBB....',
    'BBLBBBBWWBBBBLBB....',
    'BBLBBBBWWBBBBLBB....',
    'BBLBBBBBBBBBBLBB....',
    'BBLBBBBBBBBBBLBB....',
    'BB.BBBBBBBBBB.BB....',
    'BB.BBBBKBBBBB.BBB...',
    'BB.BBBBBBBBBB..BBB..',
    'BB.BBBBBBBBBB...BBB.',
    'SS.BBBBKBBBBB....SSR',
    'KK.BBBBBBBBBB...RRRR',
    'KK.BBBBBBBBBB...RRR.',
    'SS.BBBBBBBBBB.......',
    '...BBBBBBBBBB.......',
] + ['...KKKKKKKKKK.......'] * 12 + ['...KKKKK.KKKK.......'] * 21 + ['..KKKKKK.KKKKK......'] * 2


def paint_mae(c, s):
    return                                                # a mae e carimbada (art/manifest.py)
    px(c, 164, 28, MAE_PX)                                # cabeca nas colunas 168-175 (um tile so)
    c.rect(166, 97, 16, 2, GY)                            # sombra


def paint_bicicleta(c, s):
    c.ellipse(204, 103, 11, 11, K); c.ellipse(204, 103, 8, 8, GY)      # roda de tras
    c.ellipse(240, 106, 12, 8, K); c.ellipse(240, 105, 9, 5, GY)       # roda da frente: pneu murcho
    c.rect(229, 112, 22, 2, K)
    for a, b in ((204, 95), (198, 103), (210, 103), (204, 111)):
        c.line(204, 103, a, b, K, 0.5)
    for a, b in ((240, 100), (234, 105), (246, 105)):
        c.line(240, 105, a, b, K, 0.5)
    c.line(204, 103, 220, 88, RD, 2); c.line(220, 88, 238, 88, RD, 2); c.line(204, 103, 224, 103, RD, 2)
    c.line(224, 103, 238, 88, RD, 2); c.line(220, 88, 224, 103, RD, 2); c.line(238, 86, 240, 105, RD, 2)
    c.rect(214, 84, 12, 3, K); c.line(236, 86, 234, 78, GY, 1.5); c.rect(230, 77, 8, 2, K)
    box(c, 240, 78, 14, 10, DY, DR); c.rect(243, 80, 1, 7, DR); c.rect(247, 80, 1, 7, DR); c.rect(251, 80, 1, 7, DR)


# ====================================================================== 3 MAPA DE ITU
def tree(c, x, y):
    c.rect(x - 1, y + 3, 2, 4, K); c.ellipse(x, y, 7, 6, K); c.ellipse(x, y, 6, 5, DG); c.ellipse(x - 2, y - 2, 3, 2, LG)


def paint_mapa(c):
    c.fill(GR)
    c.poly([(196, 0), (256, 0), (256, 34), (226, 22)], DB)               # o rio Tiete
    for wx, wy in ((222, 6), (240, 14), (232, 22)):
        c.rect(wx, wy, 6, 1, LB)
    for pts in ([(0, 50), (256, 32)], [(70, 0), (96, 102)], [(152, 0), (168, 102)], [(0, 98), (256, 96)]):
        c.line(*pts[0], *pts[1], WH, 3)
    for tx, ty in ((84, 18), (14, 44), (60, 60), (150, 80), (90, 84), (204, 30), (246, 52), (70, 30), (130, 92)):
        tree(c, tx, ty)
    c.rect(0, 100, 256, 28, LY); c.rect(0, 100, 256, 1, DY)              # estrada de baixo
    # casa do Arthur
    box(c, 14, 70, 32, 26, WH); c.poly([(10, 71), (30, 54), (50, 71)], DR); c.rect(10, 70, 40, 2, K)
    c.rect(27, 82, 7, 14, GR); box(c, 17, 76, 7, 6, CY); box(c, 37, 76, 7, 6, CY)
    # varvito: paredao em camadas
    box(c, 24, 8, 40, 28, GY)
    for i, col in enumerate((WH, DY, GY, LY, WH)):
        c.rect(25, 10 + i * 5, 38, 3, col)
    # centro historico: a Matriz na praca
    c.rect(96, 62, 58, 8, GY); c.rect(96, 62, 58, 1, K)
    box(c, 104, 30, 42, 32, LY)
    for ix in (104, 116, 132, 144):
        c.rect(ix + 1, 31, 2, 30, WH)
    c.poly([(102, 31), (125, 20), (148, 31)], WH)
    box(c, 118, 6, 14, 20, LY); c.rect(123, 12, 4, 6, K); c.ellipse(125, 6, 6, 4, DR); c.rect(124, 0, 2, 4, K)
    for wx in (108, 136):
        box(c, wx, 38, 6, 8, GR)
    box(c, 121, 46, 8, 16, GR)
    # praca dos exageros: o orelhao gigante
    box(c, 162, 30, 38, 10, GY); c.rect(163, 31, 36, 2, WH)                 # praca
    c.rect(179, 14, 4, 18, DB)
    c.ellipse(181, 12, 13, 10, K); c.ellipse(181, 12, 12, 9, GR); c.ellipse(178, 9, 5, 3, LG)
    c.rect(168, 15, 27, 6, GR); c.rect(168, 21, 27, 1, K); c.ellipse(181, 18, 9, 3, DG)
    c.ellipse(166, 26, 4, 4, RD); c.ellipse(196, 24, 4, 4, DY)         # bola e outros exageros
    # estacao: predio vermelho e a locomotiva verde
    box(c, 180, 44, 42, 20, DR); c.poly([(178, 45), (201, 36), (224, 45)], K)
    for wx in (184, 196, 208):
        box(c, wx, 50, 7, 9, LY)
    c.rect(176, 66, 50, 1, K)
    box(c, 184, 62, 26, 8, DG); box(c, 204, 56, 8, 8, DG); c.rect(188, 58, 4, 4, K)
    for wx in (189, 197, 205):
        c.ellipse(wx, 70, 3, 2, K)
    # estadio
    box(c, 208, 74, 46, 26, RD)
    for sy in (76, 80):
        c.rect(209, sy, 44, 1, WH)
    c.ellipse(231, 90, 18, 7, GR); c.ellipse(231, 90, 18, 7, GR); c.rect(230, 83, 1, 14, WH); c.ellipse(231, 90, 3, 2, WH)
    c.ellipse(231, 90, 2, 1, GR)


# ====================================================================== abertura
def palm(c, x, y):
    c.line(x, y, x + 2, y - 26, DY, 2); c.line(x + 1, y, x + 3, y - 26, DR, 0.6)
    for dx, dy in ((-12, 4), (12, 4), (-9, -4), (9, -4), (0, -8)):
        c.line(x + 2, y - 26, x + 2 + dx, y - 26 + dy, DG, 2)
        c.line(x + 2, y - 27, x + 2 + dx, y - 27 + dy, GR, 1)


def casario(c, x, w):
    c.rect(x, 66, w, 34, WH); c.rect(x - 1, 60, w + 2, 6, DR); c.rect(x - 1, 60, w + 2, 1, K); c.rect(x, 66, w, 1, K)
    for wx in range(x + 6, x + w - 8, 18):
        box(c, wx, 72, 8, 12, GR, DB); c.rect(wx + 4, 73, 1, 10, DG)
    c.rect(x, 96, w, 4, LY)


def paint_titulo(c):
    c.fill(CY)
    for cx, cy, r in ((30, 14, 12), (170, 10, 10), (230, 22, 12), (60, 34, 8)):
        c.ellipse(cx, cy, r, r * 0.4, WH); c.ellipse(cx + r * 0.4, cy - 2, r * 0.6, r * 0.35, WH)
    c.ellipse(40, 70, 40, 14, DG); c.ellipse(230, 70, 40, 14, DG); c.ellipse(130, 72, 60, 10, GR)
    palm(c, 18, 66); palm(c, 236, 64)
    casario(c, 0, 72); casario(c, 152, 104)
    # a Matriz: corpo amarelo com pilastras e cornijas brancas, fronte, torre com cupula
    box(c, 72, 40, 80, 60, LY)
    c.rect(73, 40, 78, 4, WH); c.rect(73, 66, 78, 3, WH); c.rect(73, 69, 78, 1, K); c.rect(73, 44, 78, 1, K)
    for ix in (73, 95, 125, 147):
        c.rect(ix, 44, 4, 56, WH); c.rect(ix + 4, 44, 1, 56, DY)
    c.poly([(92, 40), (112, 26), (132, 40)], LY); c.line(92, 40, 112, 26, WH, 1.5); c.line(112, 26, 132, 40, WH, 1.5)
    c.ellipse(112, 34, 3, 3, WH); c.ellipse(112, 34, 2, 2, K)
    box(c, 102, 6, 20, 22, LY); c.rect(103, 6, 18, 2, WH); c.rect(103, 25, 18, 2, WH)
    c.rect(108, 11, 8, 11, K); c.ellipse(112, 11, 4, 3, K); c.rect(111, 14, 2, 4, DY)
    c.ellipse(112, 5, 9, 5, DR); c.rect(103, 5, 18, 2, K); c.rect(111, 0, 2, 3, K)
    for wx in (82, 134):                                  # janelas laterais em arco
        c.ellipse(wx + 4, 50, 4, 3, K); c.rect(wx, 50, 9, 10, K); c.ellipse(wx + 4, 51, 3, 2, GR); c.rect(wx + 1, 51, 7, 8, GR)
    for wx in (101, 116):
        c.ellipse(wx + 3, 48, 3, 3, K); c.rect(wx, 48, 7, 12, K); c.rect(wx + 1, 49, 5, 10, GR)
    c.ellipse(112, 82, 9, 7, K); c.rect(103, 82, 18, 18, K); c.ellipse(112, 83, 8, 6, DG); c.rect(104, 83, 16, 17, DG)
    c.rect(112, 78, 1, 22, K)
    for wx in (82, 134):
        box(c, wx, 76, 9, 14, DG)
    c.rect(66, 100, 92, 2, WH); c.rect(62, 102, 100, 2, GY); c.rect(62, 101, 100, 1, K)
    # o orelhao gigante com baloes
    c.rect(198, 46, 5, 54, DB); c.rect(198, 46, 1, 54, LB)
    c.ellipse(200, 42, 20, 16, K); c.ellipse(200, 42, 19, 15, GR); c.ellipse(195, 36, 9, 6, LG)
    c.ellipse(202, 52, 14, 5, DG); c.rect(181, 52, 40, 6, CY)
    c.rect(184, 52, 34, 1, K)
    for bx, by, col in ((174, 12, RD), (190, 6, DB), (212, 8, DY), (226, 18, MG)):
        c.line(bx, by + 7, 200, 28, WH, 0.6); c.ellipse(bx, by, 6, 7, K); c.ellipse(bx, by, 5, 6, col)
        c.rect(bx - 3, by - 3, 2, 2, WH)
    c.rect(0, 100, 256, 28, GY)
    for x in range(0, 256, 32):
        c.line(x, 104, x - 20, 128, WH, 1)
    c.rect(0, 104, 256, 1, WH)


def post_titulo(c):
    pass


# ====================================================================== ato 2: referencias de composicao
# (o Codex repinta; aqui so ficam posicoes e tamanhos, alinhados aos rects dos objetos)
def kid(c, x, y, shirt, pants=DB, hair=K, h=56, skin=LR):
    """amigo em pe (referencia), pes em (x, y). As pessoas sao pixel art carimbada depois da conversao
    (art/manifest.py, PESSOAS): a referencia do Codex fica sem gente."""
    return
    c.rect(x - 5, y - h * 0.42, 4, h * 0.42, pants); c.rect(x + 1, y - h * 0.42, 4, h * 0.42, pants)
    box(c, x - 8, y - h * 0.8, 16, h * 0.4, shirt)
    c.ellipse(x, y - h * 0.9, 6, 7, skin); c.rect(x - 6, y - h * 0.98 - 2, 12, 4, hair)
    c.rect(x - 3, y - h * 0.92, 1, 1, K); c.rect(x + 2, y - h * 0.92, 1, 1, K)


def street(c, sky=CY):
    c.fill(sky)
    c.rect(0, 96, 256, 32, GY); c.rect(0, 96, 256, 1, K)


def bike(c, x, y):
    c.ellipse(x, y, 7, 7, K); c.ellipse(x, y, 5, 5, GY); c.ellipse(x + 24, y, 7, 7, K); c.ellipse(x + 24, y, 5, 5, GY)
    c.line(x, y, x + 10, y - 10, RD, 2); c.line(x + 10, y - 10, x + 24, y, RD, 2); c.line(x + 10, y - 10, x + 22, y - 12, RD, 2)
    box(c, x + 18, y - 16, 10, 6, DY)


def paint_praca(c):
    street(c)
    box(c, 0, 24, 60, 72, WH); c.rect(0, 20, 60, 5, DR)                 # casarao do museu republicano
    box(c, 10, 42, 26, 54, DR); c.rect(44, 40, 10, 14, DB)
    box(c, 66, 22, 84, 74, LY); box(c, 96, 0, 24, 26, LY); c.ellipse(108, 2, 10, 5, DR)   # a Matriz
    box(c, 99, 64, 18, 32, GR)
    box(c, 98, 74, 20, 14, DY)                                           # a placa de bronze
    c.rect(208, 22, 6, 76, DB); c.rect(202, 20, 12, 12, DB); c.ellipse(188, 34, 20, 16, GR)   # orelhao: concha pendurada no alto do poste
    c.rect(226, 16, 18, 52, K); c.ellipse(235, 26, 6, 6, RD); c.ellipse(235, 42, 6, 6, DY); c.ellipse(235, 58, 6, 6, GR)
    c.rect(233, 68, 4, 28, K)
    box(c, 244, 76, 12, 20, WH)                                          # rua para o Bom Jesus
    bike(c, 48, 104)


def paint_pipa(c, s):
    if s == 0:
        c.poly([(192, 2), (204, 12), (192, 22), (180, 12)], MG); c.line(192, 22, 196, 30, WH, 1)


def paint_anne(c, s):
    return                                                # a Anne e carimbada (art/manifest.py)
    kid(c, 164, 102, MG, hair=DR)
    if s:
        c.poly([(170, 50), (178, 58), (170, 66), (162, 58)], MG)


def paint_republicano(c):
    c.fill(LY)
    c.rect(0, 96, 256, 32, DR); c.rect(0, 96, 256, 1, K)
    box(c, 4, 18, 28, 79, DR)
    box(c, 50, 10, 60, 36, DY); c.rect(56, 16, 48, 24, GR)               # quadro da convencao
    box(c, 50, 58, 60, 38, CY)                                           # vitrine
    box(c, 146, 72, 46, 24, DR)                                          # mesa de estudo
    kid(c, 168, 96, WH, hair=K, h=60)
    box(c, 202, 8, 50, 88, DR)                                           # estante
    for y in (24, 44, 64):
        c.rect(204, y, 46, 2, K)


def paint_energia(c):
    c.fill(WH)
    c.rect(0, 96, 256, 32, DY); c.rect(0, 96, 256, 1, K)
    box(c, 4, 18, 28, 79, DR)
    box(c, 66, 64, 44, 32, GY); c.ellipse(88, 70, 12, 12, K)             # gerador de manivela
    c.rect(110, 66, 10, 3, K); c.rect(118, 66, 3, 14, K)
    c.line(100, 0, 100, 16, K, 1)
    box(c, 170, 20, 80, 76, GY); c.ellipse(210, 56, 26, 26, K); c.ellipse(210, 56, 22, 22, GR)   # turbina antiga
    kid(c, 152, 102, GR, hair=K)


def paint_lampada(c, s):
    c.ellipse(100, 26, 7, 8, LY if s else GY); c.rect(97, 16, 6, 4, K)
    if s:
        c.glow(100, 26, 16, '#fff080', 0.6)


def paint_bomjesus(c):
    street(c)
    box(c, 0, 50, 16, 46, WH)
    box(c, 28, 18, 88, 78, WH); c.poly([(28, 18), (72, 0), (116, 18)], WH); box(c, 62, 54, 20, 42, DB)   # Bom Jesus
    for i in range(14):
        c.ellipse(118 + (i * 9) % 48, 88 + (i * 5) % 12, 3, 2, GY)      # pombos
    kid(c, 180, 102, LG, hair=DY)
    box(c, 196, 20, 44, 76, LY); box(c, 206, 40, 22, 56, DR)             # sobrado do museu da energia
    box(c, 242, 56, 14, 40, WH)


def paint_mercado(c):
    c.fill(LY)
    c.rect(0, 0, 256, 8, DR)
    c.rect(0, 96, 256, 32, GY); c.rect(0, 96, 256, 1, K)
    box(c, 0, 40, 22, 56, DR)
    box(c, 40, 56, 80, 40, DR); c.rect(40, 30, 80, 6, RD)                # banca do pastel
    kid(c, 80, 60, WH, hair=GY, h=48)                                     # o tio, atras do balcao
    box(c, 98, 58, 20, 10, DY)                                           # pastel gigante
    kid(c, 148, 102, RD, hair=K)
    box(c, 196, 40, 58, 56, GR)                                          # banca de frutas
    for i in range(8):
        c.ellipse(204 + i * 6, 46, 3, 3, (RD, DY)[i % 2])


def paint_vara(c, s):
    c.line(184, 10, 186, 94, DY, 2); c.line(185, 10, 187, 94, DG, 0.6)


def paint_varvito(c):
    c.fill(CY)
    for i, col in enumerate((GY, WH, DY, GY, LY, WH, DY, GY)):
        c.rect(28, i * 8, 184, 8, col)                                   # paredao em camadas
    c.rect(0, 64, 256, 8, DG)
    c.rect(0, 72, 84, 24, DB)                                            # o lago
    c.rect(0, 96, 256, 32, LY); c.rect(84, 72, 172, 24, GR)
    kid(c, 172, 102, DY, hair=K)
    bike(c, 214, 96)


def paint_estacao(c):
    c.fill(CY)
    box(c, 0, 8, 96, 64, DR); c.rect(0, 4, 96, 6, K)                     # predio de tijolo
    c.rect(0, 72, 256, 24, GY); c.rect(0, 88, 256, 2, K)                 # plataforma e trilho
    box(c, 104, 28, 128, 48, DG); box(c, 200, 16, 30, 30, DG); c.rect(118, 14, 10, 16, K)   # locomotiva verde
    for wx in (122, 150, 178, 206):
        c.ellipse(wx, 78, 9, 9, K)
    c.rect(0, 96, 256, 32, LY)
    kid(c, 60, 102, CY, hair=K)
    bike(c, 12, 100)


def paint_exageros(c):
    street(c, CY)
    c.rect(0, 64, 256, 32, GR)
    box(c, 26, 10, 66, 10, DR); c.rect(28, 20, 8, 76, DR); c.rect(82, 20, 8, 76, DR); box(c, 26, 58, 66, 10, DR)   # cadeira
    c.rect(36, 68, 46, 28, K)                                            # vao escuro sob o assento
    box(c, 116, 0, 24, 88, DY); c.poly([(116, 88), (128, 100), (140, 88)], LY)   # lapis gigante
    box(c, 152, 56, 80, 10, DR); c.rect(156, 66, 8, 30, K); c.rect(220, 66, 8, 30, K)   # banco gigante
    box(c, 122, 97, 18, 6, WH)                                           # bilhete
    bike(c, 236, 100)


def paint_sbrissa(c, s):
    if s:
        kid(c, 58, 102, CY, hair=DY, h=40)


def paint_estadio(c):
    street(c)
    box(c, 0, 10, 256, 70, WH); c.rect(0, 10, 256, 8, RD)               # muro do estadio
    box(c, 30, 24, 84, 72, GY)
    for x in range(34, 112, 8):
        c.rect(x, 26, 2, 68, K)                                          # portao de grade
    c.rect(32, 88, 80, 8, K)                                             # vao sob o portao
    kid(c, 156, 102, RD, hair=K)
    bike(c, 206, 100)


def paint_bola(c, s):
    c.ellipse(68, 110, 6, 5, WH); c.rect(64, 109, 8, 1, K)


def paint_festa(c):
    c.fill(LY)
    for x in range(0, 256, 32):
        c.line(x, 0, x + 16, 12, RD, 1); c.line(x + 16, 12, x + 32, 0, DB, 1)
    c.rect(0, 96, 256, 32, GY)
    box(c, 96, 70, 64, 26, WH); box(c, 112, 52, 32, 20, MG)              # mesa e bolo
    for i, col in enumerate((MG, RD, CY, GR, DY, LG, DB, WH, DR)):
        kid(c, 16 + i * 26 + (40 if i > 3 else 0), 100, col, h=44)


# ====================================================================== salas
FLOOR = [(16, 104, 247, 124)]
ROOMS = [
    dict(name='QUARTO', width=32, paint=paint_quarto, boxes=[(16, 104, 247, 124)], spawn=(120, 112)),
    dict(name='GARAGEM', width=32, paint=paint_garagem, boxes=[(16, 104, 247, 124)], spawn=(32, 112)),
    dict(name='MAPA', width=32, paint=paint_mapa, boxes=[(8, 108, 247, 124)], spawn=(40, 116)),
    dict(name='PRACA', width=32, paint=paint_praca, boxes=[(8, 104, 247, 124)], spawn=(40, 112)),
    dict(name='REPUBLICANO', width=32, paint=paint_republicano, boxes=[(16, 104, 247, 124)], spawn=(28, 112)),
    dict(name='ENERGIA', width=32, paint=paint_energia, boxes=[(16, 104, 247, 124)], spawn=(28, 112)),
    dict(name='BOMJESUS', width=32, paint=paint_bomjesus, boxes=[(8, 104, 247, 124)], spawn=(20, 114)),
    dict(name='MERCADO', width=32, paint=paint_mercado, boxes=[(8, 104, 247, 124)], spawn=(20, 114)),
    dict(name='VARVITO', width=32, paint=paint_varvito, boxes=[(8, 104, 247, 124)], spawn=(200, 114)),
    dict(name='ESTACAO', width=32, paint=paint_estacao, boxes=[(8, 104, 247, 124)], spawn=(40, 114)),
    dict(name='EXAGEROS', width=32, paint=paint_exageros, boxes=[(8, 104, 247, 124)], spawn=(220, 114)),
    dict(name='ESTADIO', width=32, paint=paint_estadio, boxes=[(8, 104, 247, 124)], spawn=(200, 114)),
    dict(name='FESTA', width=32, paint=paint_festa, boxes=[(8, 104, 247, 124)], spawn=(128, 116)),
    # tela de abertura (menu do engine): sempre a ultima sala, fica fora da senha
    dict(name='TITULO', width=32, paint=paint_titulo, post=post_titulo, boxes=FLOOR, title=True, music='TEMA'),
]

HELP = [
    'A HISTÓRIA|'
    '|'
    'ITU, SÁBADO DE MANHÃ.|'
    'AMANHÃ É O ANIVERSÁRIO DO|'
    'ARTHUR, E OS NOVE CONVITES DA|'
    'FESTA AINDA ESTÃO NA GAVETA.|'
    '|'
    'CADA AMIGO SE ENFIOU NUM CANTO|'
    'DA CIDADE: NA PRAÇA DA MATRIZ,|'
    'NOS MUSEUS, NO MERCADO, NO|'
    'VARVITO, NA ESTAÇÃO, NA PRAÇA|'
    'DOS EXAGEROS E NO ESTÁDIO.|'
    '|'
    'PEGUE A BICICLETA, LEVE O|'
    'LOPER E ENTREGUE TODOS OS|'
    'CONVITES. SEM CONVIDADO, NÃO|'
    'TEM FESTA!',

    'COMANDOS|'
    '|'
    'SETAS OU JOYSTICK: MOVEM A MIRA|'
    'ESPAÇO OU BOTÃO: CLICA|'
    '|'
    'CLIQUE NUM VERBO E DEPOIS NUM|'
    'OBJETO OU PESSOA. NO CHÃO, O|'
    'PERSONAGEM ANDA ATÉ LÁ.|'
    '|'
    'A LETRA ACESA DE CADA VERBO É|'
    'O SEU ATALHO NO TECLADO.|'
    '1 A 6: ITENS DO INVENTÁRIO|'
    'T: TROCA ENTRE ARTHUR E LOPER|'
    'O LOPER FAREJA COM OLHAR E|'
    'BUSCA COISAS COM PEGAR.|'
    '|'
    'ESPAÇO: PULA UMA FALA|'
    'F1: MOSTRA A SENHA DO PONTO|'
    'F2: DIGITA UMA SENHA',
]

# rect = (coluna, linha, largura, altura) em tiles; item=True -> inventario (rotulo <= 9)
OBJECTS = [
    # ---- QUARTO
    dict(name='PORTA_Q', label='GARAGEM', room='QUARTO', rect=(0, 2, 4, 11), walk=(20, 112)),
    dict(name='GUITARRA', label='GUITARRA', room='QUARTO', rect=(4, 3, 2, 10), walk=(44, 112)),
    dict(name='AMPLI', label='AMPLIFICADOR', room='QUARTO', rect=(6, 9, 2, 4), walk=(56, 112)),
    dict(name='CALENDARIO', label='CALENDÁRIO', room='QUARTO', rect=(18, 1, 3, 4), walk=(158, 112)),
    dict(name='JANELA', label='JANELA', room='QUARTO', rect=(10, 1, 6, 4), walk=(104, 112)),
    dict(name='CAMA', label='CAMA', room='QUARTO', rect=(8, 6, 10, 4), walk=(104, 112)),
    dict(name='LOPER_CAMA', label='RONCO', room='QUARTO', rect=(10, 11, 7, 3), walk=(136, 114),
         paint=paint_loper_cama, images=(0,)),
    dict(name='COMPUTADOR', label='COMPUTADOR', room='QUARTO', rect=(19, 5, 5, 4), walk=(172, 112)),
    dict(name='GAVETA', label='GAVETA', room='QUARTO', rect=(18, 9, 5, 3), walk=(164, 112),
         paint=paint_gaveta, images=(0, 1)),
    dict(name='CONVITES', label='CONVITES', room='QUARTO', rect=(19, 9, 4, 2), walk=(164, 112), item=True,
         paint=paint_convites, images=(1,), hidden=True, context={'GAVETA': 1}),
    dict(name='COFRINHO', label='COFRINHO', room='QUARTO', rect=(22, 3, 3, 2), walk=(186, 112),
         paint=paint_cofrinho, images=(0,)),
    dict(name='ARMARIO_Q', label='GUARDA-ROUPA', room='QUARTO', rect=(26, 1, 6, 10), walk=(230, 112)),
    dict(name='MOEDA', label='MOEDA', room='QUARTO', rect=(27, 11, 3, 2), walk=(226, 110), item=True,
         paint=paint_moeda, images=(1,), hidden=True),
    # ---- GARAGEM
    dict(name='PORTA_G', label='QUARTO', room='GARAGEM', rect=(0, 2, 5, 11), walk=(24, 112)),
    dict(name='CAIXAS', label='CAIXAS', room='GARAGEM', rect=(5, 6, 7, 7), walk=(70, 112)),
    dict(name='ARMARIO_G', label='ARMÁRIO', room='GARAGEM', rect=(11, 2, 9, 9), walk=(124, 112),
         paint=paint_armario, images=(0, 1)),
    dict(name='CAPACETE', label='CAPACETE', room='GARAGEM', rect=(13, 3, 3, 3), walk=(124, 112), item=True,
         paint=paint_capacete, images=(1,), hidden=True, context={'ARMARIO_G': 1}),
    dict(name='GUIA', label='GUIA', room='GARAGEM', rect=(16, 3, 2, 4), walk=(132, 112), item=True,
         paint=paint_guia, images=(1,), hidden=True, context={'ARMARIO_G': 1}),
    dict(name='MAE', label='MÃE', room='GARAGEM', rect=(19, 3, 5, 10), walk=(156, 112),
         paint=paint_mae),
    dict(name='BICICLETA', label='BICICLETA', room='GARAGEM', rect=(24, 9, 8, 6), walk=(214, 114),
         paint=paint_bicicleta, images=(0, 1)),
    dict(name='PORTAO', label='RUA', room='GARAGEM', rect=(24, 1, 8, 8), walk=(214, 112)),
    # ---- MAPA
    dict(name='M_CASA', label='CASA DO ARTHUR', room='MAPA', rect=(1, 6, 5, 6), walk=(28, 116)),
    dict(name='M_VARVITO', label='PARQUE DO VARVITO', room='MAPA', rect=(3, 0, 5, 5), walk=(42, 116)),
    dict(name='M_CENTRO', label='CENTRO HISTÓRICO', room='MAPA', rect=(12, 1, 7, 8), walk=(122, 116)),
    dict(name='M_EXAGEROS', label='PRAÇA DOS EXAGEROS', room='MAPA', rect=(20, 0, 5, 5), walk=(180, 116)),
    dict(name='M_ESTACAO', label='ESTAÇÃO DO TREM', room='MAPA', rect=(22, 5, 6, 4), walk=(196, 116)),
    dict(name='M_ESTADIO', label='ESTÁDIO DO ITUANO', room='MAPA', rect=(26, 9, 6, 4), walk=(228, 116)),
    # ---- PRACA DA MATRIZ (Anne)
    dict(name='P_REP', label='MUSEU REPUBLICANO', room='PRACA', rect=(1, 5, 4, 8), walk=(24, 112)),
    dict(name='MATRIZ', label='IGREJA MATRIZ', room='PRACA', rect=(8, 0, 11, 8), walk=(108, 112)),
    dict(name='PLACA', label='PLACA', room='PRACA', rect=(12, 9, 3, 3), walk=(108, 112)),
    dict(name='ORELHAO', label='ORELHÃO GIGANTE', room='PRACA', rect=(21, 3, 6, 10), walk=(196, 112)),
    dict(name='PIPA', label='PIPA', room='PRACA', rect=(22, 0, 4, 3), walk=(196, 112),
         paint=paint_pipa, images=(0, 1)),
    dict(name='SEMAFORO', label='SEMÁFORO GIGANTE', room='PRACA', rect=(28, 1, 3, 8), walk=(232, 112)),
    dict(name='ANNE', label='ANNE', room='PRACA', rect=(19, 7, 3, 6), walk=(150, 114),
         paint=paint_anne, images=(0, 1)),
    dict(name='R_BOMJESUS', label='LARGO DO BOM JESUS', room='PRACA', rect=(30, 9, 2, 5), walk=(244, 114)),
    dict(name='BIKE_P', label='BICICLETA', room='PRACA', rect=(5, 11, 5, 3), walk=(70, 114)),
    # ---- MUSEU REPUBLICANO (Helena)
    dict(name='SAIDA_R', label='PRAÇA DA MATRIZ', room='REPUBLICANO', rect=(0, 2, 4, 11), walk=(20, 112)),
    dict(name='QUADRO', label='QUADRO', room='REPUBLICANO', rect=(6, 1, 8, 5), walk=(80, 112)),
    dict(name='VITRINE', label='VITRINE', room='REPUBLICANO', rect=(6, 7, 8, 5), walk=(80, 112)),
    dict(name='HELENA', label='HELENA', room='REPUBLICANO', rect=(18, 4, 6, 9), walk=(140, 114)),
    dict(name='ESTANTE', label='ESTANTE', room='REPUBLICANO', rect=(25, 1, 7, 11), walk=(226, 112)),
    # ---- MUSEU DA ENERGIA (Gustavo)
    dict(name='SAIDA_E', label='LARGO DO BOM JESUS', room='ENERGIA', rect=(0, 2, 4, 11), walk=(20, 112)),
    dict(name='LAMPADA', label='LÂMPADA', room='ENERGIA', rect=(9, 1, 7, 5), walk=(100, 112),
         paint=paint_lampada, images=(0, 1)),
    dict(name='MANIVELA', label='GERADOR DE MANIVELA', room='ENERGIA', rect=(8, 7, 7, 6), walk=(100, 112)),
    dict(name='GUSTAVO', label='GUSTAVO', room='ENERGIA', rect=(17, 4, 4, 9), walk=(130, 114)),
    dict(name='TURBINA', label='TURBINA ANTIGA', room='ENERGIA', rect=(22, 2, 9, 10), walk=(210, 112)),
    # ---- LARGO DO BOM JESUS (Lorena)
    dict(name='R_PRACA', label='PRAÇA DA MATRIZ', room='BOMJESUS', rect=(0, 7, 2, 7), walk=(12, 114)),
    dict(name='IGREJA_BJ', label='IGREJA DO BOM JESUS', room='BOMJESUS', rect=(3, 0, 12, 10), walk=(72, 112)),
    dict(name='POMBOS', label='POMBOS', room='BOMJESUS', rect=(14, 10, 7, 3), walk=(150, 112)),
    dict(name='LORENA', label='LORENA', room='BOMJESUS', rect=(21, 5, 3, 8), walk=(164, 114)),
    dict(name='P_ENERGIA', label='MUSEU DA ENERGIA', room='BOMJESUS', rect=(25, 4, 4, 9), walk=(216, 112)),
    dict(name='R_MERCADO', label='MERCADO MUNICIPAL', room='BOMJESUS', rect=(30, 7, 2, 7), walk=(244, 114)),
    # ---- MERCADO MUNICIPAL (Rodrigues)
    dict(name='R_BJ', label='LARGO DO BOM JESUS', room='MERCADO', rect=(0, 5, 3, 9), walk=(14, 114)),
    dict(name='BANCA', label='BANCA DE PASTEL', room='MERCADO', rect=(5, 4, 10, 8), walk=(80, 112)),
    dict(name='TIO', label='TIO DA BANCA', room='MERCADO', rect=(8, 7, 3, 4), walk=(80, 112)),
    dict(name='PASTEL', label='PASTEL', room='MERCADO', rect=(11, 9, 4, 2), walk=(104, 112)),
    dict(name='RODRIGUES', label='RODRIGUES', room='MERCADO', rect=(17, 5, 3, 8), walk=(132, 114)),
    dict(name='VARA', label='VARA', room='MERCADO', rect=(22, 1, 2, 11), walk=(184, 112), item=True,
         paint=paint_vara, images=(0,)),
    dict(name='FRUTAS', label='BANCA DE FRUTAS', room='MERCADO', rect=(24, 4, 8, 8), walk=(220, 112)),
    # ---- VARVITO (Daniel)
    dict(name='ROCHA', label='PAREDÃO DE VARVITO', room='VARVITO', rect=(4, 0, 22, 8), walk=(120, 112)),
    dict(name='LAGO', label='LAGO', room='VARVITO', rect=(0, 9, 10, 3), walk=(60, 112)),
    dict(name='DANIEL', label='DANIEL', room='VARVITO', rect=(20, 5, 3, 8), walk=(154, 114)),
    dict(name='BIKE_V', label='BICICLETA', room='VARVITO', rect=(25, 9, 6, 4), walk=(214, 114)),
    # ---- ESTACAO (Raul)
    dict(name='PREDIO', label='ESTAÇÃO', room='ESTACAO', rect=(0, 1, 12, 8), walk=(50, 112)),
    dict(name='TREM', label='LOCOMOTIVA', room='ESTACAO', rect=(13, 2, 17, 9), walk=(170, 112)),
    dict(name='RAUL', label='RAUL', room='ESTACAO', rect=(6, 5, 3, 8), walk=(80, 114)),
    dict(name='BIKE_ES', label='BICICLETA', room='ESTACAO', rect=(0, 10, 5, 3), walk=(28, 114)),
    # ---- PRACA DOS EXAGEROS (Sbrissa)
    dict(name='CADEIRA', label='CADEIRA GIGANTE', room='EXAGEROS', rect=(3, 1, 9, 11), walk=(60, 112)),
    dict(name='SBRISSA', label='SBRISSA', room='EXAGEROS', rect=(5, 8, 4, 5), walk=(84, 114),
         paint=paint_sbrissa, images=(1,), hidden=True),
    dict(name='LAPIS', label='LÁPIS GIGANTE', room='EXAGEROS', rect=(14, 0, 4, 11), walk=(128, 112)),
    dict(name='BANCO', label='BANCO GIGANTE', room='EXAGEROS', rect=(19, 6, 10, 6), walk=(190, 112)),
    dict(name='BILHETE', label='BILHETE', room='EXAGEROS', rect=(15, 12, 3, 1), walk=(130, 112)),
    dict(name='BIKE_X', label='BICICLETA', room='EXAGEROS', rect=(29, 9, 3, 4), walk=(236, 114)),
    # ---- ESTADIO DO ITUANO (Bernardes)
    dict(name='PORTAO_ST', label='PORTÃO DO ESTÁDIO', room='ESTADIO', rect=(4, 3, 10, 9), walk=(72, 112)),
    dict(name='BOLA', label='BOLA', room='ESTADIO', rect=(7, 13, 3, 2), walk=(100, 114), item=True,
         paint=paint_bola, images=(0,)),
    dict(name='BERNARDES', label='BERNARDES', room='ESTADIO', rect=(18, 5, 3, 8), walk=(134, 114)),
    dict(name='BIKE_ST', label='BICICLETA', room='ESTADIO', rect=(25, 9, 6, 4), walk=(214, 114)),
    # ---- FESTA (tela final)
    dict(name='BOLO', label='BOLO', room='FESTA', rect=(12, 6, 8, 6), walk=(128, 116)),
    # ---- itens sem lugar no cenario
    dict(name='BOMBA', label='BOMBA', room=None, item=True, rect=(0, 0, 1, 1)),
    dict(name='MILHO', label='MILHO', room=None, item=True, rect=(0, 0, 1, 1)),
    dict(name='LUPA', label='LUPA', room=None, item=True, rect=(0, 0, 1, 1)),
    dict(name='PILHAS', label='PILHAS', room=None, item=True, rect=(0, 0, 1, 1)),
    # ---- atores
    dict(name='ARTHUR', label='ARTHUR', room=None, actor='ARTHUR'),
    dict(name='LOPER', label='LOPER', room=None, actor='LOPER'),
]

VERB_LAYOUT = [
    ('ANDAR', 19, 1, 'A'), ('OLHAR', 19, 9, 'O'), ('PEGAR', 19, 17, 'P'),
    ('ABRIR', 20, 1, 'B'), ('FECHAR', 20, 9, 'C'), ('USAR', 20, 17, 'U'),
    ('MOVER', 21, 1, 'M'), ('FALAR', 21, 9, 'F'), ('LIGAR', 21, 17, 'L'),
    ('TROCAR', 19, 25, 'T'), ('DAR', 20, 25, 'D'), ('LER', 21, 25, 'R'),
]

# atores 1-2 jogaveis; VOZ e MAE_VOZ nao aparecem: dao a cor das falas dos amigos e da mae
ACTORS = [
    dict(name='ARTHUR', costume='ARTHUR', room='QUARTO', x=128, y=114, color=WHITE, playable=True),
    dict(name='LOPER', costume='LOPER', room=None, x=0, y=0, color=GRAY, playable=True),
    dict(name='VOZ', costume='LOPER', room=None, x=0, y=0, color=LYEL),
    dict(name='MAE_VOZ', costume='LOPER', room=None, x=0, y=0, color=LRED),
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
    # Arthur: bone e camiseta vermelhos (A), rosto e bracos (B); bermuda jeans e tenis brancos
    'ARTHUR': dict(halves=2, colors=(RED, LRED, LBLUE, WHITE), top=[
        '................',
        '....AAAAAA......',
        '...AAAAAAAAAA...',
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
        '..BB.AAAAAA.BB..',
        '..BB.AAAAAA.BB..',
        '.....AAAAAA.....',
    ], bottom=_LEGS),
    # Loper: buldogue frances escuro (A) com o malhado e o focinho em cinza (B); orelhas de morcego
    'LOPER': dict(halves=1, colors=(BLACK, GRAY), frames=[
        ['................', '................', '..........A.A...', '..........AAA...',
         '.........AAAAA..', '.........ABAAA..', '.........AAABBB.', '..A......AAAAA..',
         '..AAAAAAAAAAA...', '..AABAABAAAAA...', '..AAAAABAAAAA...', '..ABAAAAAAABA...',
         '..AAAAAAAAAA....', '..AA.AA..AA.AA..', '..AA.AA..AA.AA..', '..BB.BB..BB.BB..'],
        ['................', '................', '..........A.A...', '..........AAA...',
         '.........AAAAA..', '.........ABAAA..', '.........AAABBB.', '..A......AAAAA..',
         '..AAAAAAAAAAA...', '..AABAABAAAAA...', '..AAAAABAAAAA...', '..ABAAAAAAABA...',
         '..AAAAAAAAAA....', '.AA...AA.AA..AA.', '.AA...AA.AA..AA.', '.BB...BB.BB..BB.'],
        ['................', '................', '..........A.A...', '..........AAA...',
         '.........AAAAA..', '.........ABAAA..', '.........AAABBB.', '..A......AAAAA..',
         '..AAAAAAAAAAA...', '..AABAABAAAAA...', '..AAAAABAAAAA...', '..ABAAAAAAABA...',
         '..AAAAAAAAAA....', '...AAAA...AAAA..', '...AAAA...AAAA..', '...BBBB...BBBB..'],
    ]),
}

# ====================================================================== som (PSG)
# passo = (periodo de tom | None, ruido 0-31 | None, volume 0-15), 1 por frame. PEGAR e PORTA primeiro.
SOUNDS = {
    'PEGAR': [(p, None, 12) for p in (224, 190, 160, 134, 112)] + [(112, None, v) for v in (9, 6, 3)],
    'PORTA': [(600 + i * 25, None, 7) for i in range(6)] + [(None, 30, v) for v in (13, 11, 9, 7, 5, 3, 1)],
    'DESPERTADOR': ([(60, None, 13)] * 3 + [(None, None, 0)] * 2) * 10,
    'LATIDO': [(300 - i * 20, 20, 14) for i in range(6)] + [(None, None, 0)] * 4 +
              [(300 - i * 20, 20, 13) for i in range(6)],
    'UIVO': [(140 + i * 2, None, 12) for i in range(24)] + [(188 - i * 3, None, 10 - i // 3) for i in range(24)],
    'MOEDA': [(40, None, 13), (40, None, 11), (30, None, 12), (30, None, 9), (30, None, 6), (30, None, 3)],
    'GAVETA': [(None, 20, 8), (None, 18, 9), (None, 16, 8), (None, 14, 6), (None, 12, 4)],
    'BOMBA': ([(None, 4 + i, 12 - i) for i in range(8)] + [(None, None, 0)] * 3) * 4,
    # acorde distorcido da guitarra: tom grave com ruido, decaindo
    'RIFF': [(380, 6, 15), (380, 6, 14), (285, 6, 14), (285, 6, 13), (254, 6, 13)] * 3 +
            [(190, 5, 15 - i // 4) for i in range(40)],
    'APITO': [(70, None, 13)] * 20 + [(70, None, v) for v in (11, 9, 7)] + [(None, None, 0)] * 4 + [(56, None, 13)] * 36 +
             [(56, None, v) for v in (11, 9, 7, 5, 3)],
    'POMBOS': ([(None, 8, 11), (None, 4, 9), (None, None, 0)] * 3 + [(None, None, 0)] * 2) * 4,
    'GERADOR': [(400 - i * 9, 12, 10) for i in range(36)] + [(80, None, 14 - i // 3) for i in range(30)],
    'CHUTE': [(None, 6, 15), (None, 8, 13), (None, 10, 10), (None, 12, 7)] + [(None, None, 0)] * 6 +
             [(None, 20, 6)] * 4,
    'BUZINA': [(160, None, 13)] * 6 + [(None, None, 0)] * 3 + [(160, None, 13)] * 10 + [(160, None, v) for v in (9, 5)],
}

# musica: a = melodia, b = baixo; 'nota+oitava:duracao' (s = sustenido, r = pausa); vol = ataque por voz
MUSIC = {
    # abertura e menu: alegre, Do maior
    'TEMA': dict(unit=7, loop=True,
                 a='c5:2 e5:2 g5:4 e5:2 g5:2 c6:4 b5:2 a5:2 g5:4 e5:4 f5:2 a5:2 g5:2 f5:2 e5:2 d5:2 c5:8 '
                   'c5:2 e5:2 g5:4 a5:2 g5:2 e5:4 f5:2 e5:2 d5:4 g4:4 a4:2 b4:2 c5:2 d5:2 e5:2 d5:2 c5:8',
                 b='c3:4 g2:4 c3:4 g2:4 f2:4 c3:4 g2:4 g2:4 c3:4 g2:4 c3:4 c3:4 '
                   'c3:4 g2:4 a2:4 e2:4 f2:4 c3:4 g2:4 d3:4 f2:4 g2:4 c3:4 c3:4'),
    # durante o jogo: cantiga simples em Sol maior, baixinha
    'PASSEIO': dict(unit=8, loop=True, vol=(6, 5),
                    a='g4:2 g4:2 a4:2 b4:2 d5:4 b4:4 c5:2 c5:2 b4:2 a4:2 g4:8 '
                      'a4:2 a4:2 b4:2 c5:2 d5:4 g4:4 a4:2 b4:2 a4:2 fs4:2 g4:8',
                    b='g2:8 g2:8 c3:8 g2:8 d3:8 g2:8 d3:8 g2:8'),
}

MUSIC['FESTA'] = dict(unit=5, loop=True,
                      a='c5:2 c5:1 e5:1 g5:2 e5:2 g5:2 c6:2 g5:4 a5:2 a5:1 g5:1 f5:2 a5:2 g5:8 '
                        'f5:2 f5:1 a5:1 g5:2 e5:2 f5:2 d5:2 e5:4 d5:2 e5:2 f5:2 d5:2 c5:8',
                      b='c3:2 g3:2 c3:2 g3:2 c3:2 g3:2 c3:2 g3:2 f2:2 c3:2 f2:2 c3:2 g2:2 d3:2 g2:2 d3:2 '
                        'f2:2 c3:2 f2:2 c3:2 c3:2 g3:2 c3:2 g3:2 g2:2 d3:2 g2:2 d3:2 c3:2 g3:2 c3:4')

# ====================================================================== senha
SAVE = [
    ('var', 'ATO', 2), ('var', 'LOPER_ON', 1), ('var', 'PNEU', 1), ('var', 'CAPACETE_OK', 1), ('var', 'GUIA_OK', 1),
    ('var', 'MOEDA_CAIU', 1), ('var', 'AMP', 1), ('var', 'BOMBA_ACHADA', 1), ('var', 'CONV', 4),
    ('state', 'GAVETA', 1), ('state', 'CONVITES', 1), ('state', 'ARMARIO_G', 1), ('state', 'CAPACETE', 1),
    ('state', 'GUIA', 1), ('state', 'LOPER_CAMA', 1), ('state', 'MOEDA', 1),
    ('owner', 'CONVITES', 2), ('owner', 'MOEDA', 2), ('owner', 'BOMBA', 2), ('owner', 'CAPACETE', 2),
    ('owner', 'GUIA', 2),
    ('var', 'F_ANNE', 2), ('var', 'F_HELENA', 2), ('var', 'F_GUSTAVO', 2), ('var', 'F_LORENA', 2),
    ('var', 'F_ROD', 2), ('var', 'F_DANIEL', 2), ('var', 'F_RAUL', 2), ('var', 'F_SB', 2), ('var', 'F_BER', 2),
    ('var', 'DATA', 1), ('var', 'FARO', 1), ('var', 'BOLA_CHEIA', 1),
    ('state', 'PIPA', 1), ('state', 'ANNE', 1), ('state', 'LAMPADA', 1), ('state', 'SBRISSA', 1),
    ('owner', 'MILHO', 2), ('owner', 'VARA', 2), ('owner', 'LUPA', 2), ('owner', 'PILHAS', 2), ('owner', 'BOLA', 2),
    ('room', 'ARTHUR', 4), ('room', 'LOPER', 4), ('ego', '', 2),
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

# ====================================================================== fonte 5x7 (a mesma do Serra Fria) + acentos
FONT = {}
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
for _line in _F.strip("\n").splitlines():
    _p = _line.split()
    FONT[_p[0]] = _p[1:]
