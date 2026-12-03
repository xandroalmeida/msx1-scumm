"""Os Rios do Céu - Uma Odisseia pelo Portal de Tritão. Conteudo original (roteiro em ROTEIRO.md).

Salas bitmap: as imagens sao geradas pelo Codex (art/, skill imagens-codex); as funcoes paint_* abaixo
sao a referencia de composicao (posicao e tamanho de cada objeto clicavel). ARTE_CODIGO=1 usa elas no build.
Coordenadas de pintura = pixels da sala (256x128); rect dos objetos = tiles 8x8 (coluna, linha, larg, alt).
As pessoas que nao sao atores (Vo Zefa, Ze, Dra. Celeste, Ferrao) sao pixel art em pessoas.py.
"""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location('rios_pessoas', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pessoas.py'))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)

BLACK, GREEN, LGREEN, DBLUE, LBLUE, DRED, CYAN, RED, LRED, DYEL, LYEL, DGREEN, MAGENTA, GRAY, WHITE = range(1, 16)

NARRATOR_COLOR = CYAN                # narrador, radio e a ARACI (IA da nave)
UI_COLOR = LYEL
CURSOR_HOT = (7, 5)
VERB_ROLES = dict(walk='ANDAR', use='USAR', give='DAR', switch='TROCAR')
ENGINE_SOUNDS = dict(pickup='PEGAR', door='PORTA')
UI = dict(pw_prompt='DIGITE A SENHA (RETURN/ESC):', pw_bad='SENHA INVÁLIDA.', pw_ok='JOGO CARREGADO.',
          pw_label='SENHA: ', to=' PARA', thanks='OBRIGADA!', title='O S   R I O S   D O   C É U',
          alone='NÃO HÁ OUTRO PERSONAGEM AINDA.', **{'with': ' COM'})

# ====================================================================== cores de pintura
SKY_T, SKY_B = '#3a7ae0', '#a8d8f0'           # ceu do sertao sem nuvem
EARTH_T, EARTH_B = '#c8783a', '#6a3418'       # chao de terra vermelha
ADOBE = '#d89850'


def sertao(c, horizon=70):
    """ceu limpo, serras da chapada ao fundo e chao de terra seca."""
    c.vgrad(0, 0, 256, horizon, SKY_T, SKY_B)
    c.poly([(0, horizon - 14), (30, horizon - 26), (70, horizon - 26), (80, horizon - 16), (140, horizon - 18),
            (150, horizon - 30), (210, horizon - 30), (220, horizon - 14), (256, horizon - 18), (256, horizon),
            (0, horizon)], '#a85a30', grad=('#c87a48', '#7a3a1c'))
    c.vgrad(0, horizon, 256, 128 - horizon, EARTH_T, EARTH_B)


# ====================================================================== 1 QUARTO da Lia (2091)
def paint_quarto(c):
    """escala de corpo inteiro: porta de ~46 px para personagens de ~30 px."""
    c.vgrad(0, 0, 256, 100, '#e0a050', '#c07a40')                 # parede de adobe, luz da tarde
    c.rect(0, 0, 256, 12, '#4a2410')                               # teto: caibros e telha va
    for x in range(0, 256, 24):
        c.rect(x, 12, 6, 4, '#5a2a10')
    c.rect(0, 100, 256, 28, '#7a3a1c'); c.rect(0, 100, 256, 2, '#4a200c')
    c.panel(8, 54, 24, 46, '#6a3010', bevel=1.5)                   # porta de madeira
    c.ellipse(27, 78, 1.5, 1.5, '#f0d060')
    c.panel(112, 82, 56, 4, '#8a4a20', bevel=1)                    # mesa
    c.rect(114, 86, 3, 14, '#5a2a10'); c.rect(163, 86, 3, 14, '#5a2a10')
    c.panel(116, 66, 28, 16, '#404048', bevel=1)                   # radio amador
    c.rect(119, 69, 12, 6, '#f0c040'); c.ellipse(137, 71, 2.5, 2.5, '#202020'); c.ellipse(137, 78, 2, 2, '#202020')
    c.rect(172, 40, 18, 22, '#f0f0f0'); c.ellipse(181, 47, 6, 3, '#7090ff'); c.line(178, 52, 176, 59, '#3060ff', 1)
    c.panel(176, 86, 40, 14, '#c03050', bevel=1)                  # cama com colcha
    c.panel(176, 80, 10, 6, '#f0f0f0', bevel=1)


def paint_janela(c, s):
    c.rect(54, 28, 52, 44, '#5a2a10')
    c.vgrad(58, 32, 44, 36, SKY_T, SKY_B)
    c.poly([(58, 56), (70, 50), (86, 52), (102, 46), (102, 68), (58, 68)], '#a85a30')
    c.rect(78, 32, 2, 36, '#5a2a10'); c.rect(58, 49, 44, 2, '#5a2a10')
    if s == 1:                                                     # a vara de pescar virou antena
        c.line(96, 70, 108, 18, '#d8c090', 2)
        c.line(108, 18, 118, 66, '#202020', 1)


def paint_caixinha(c, s):
    c.panel(148, 74, 10, 8, '#c05030', bevel=1); c.rect(150, 72, 6, 2, '#f0d060')


def paint_armario(c, s):
    c.panel(218, 40, 32, 60, '#7a3a14', bevel=1.5)
    if s == 0:
        c.rect(233, 42, 2, 56, '#3a1a08')
        c.ellipse(230, 70, 1.5, 1.5, '#f0d060'); c.ellipse(237, 70, 1.5, 1.5, '#f0d060')
    else:
        c.rect(221, 43, 26, 54, '#2a1408')
        c.rect(222, 54, 24, 2, '#5a3018')                         # prateleira com roupas
        c.rect(224, 47, 20, 7, '#3060c0')


def paint_vara(c, s):
    if s == 1:
        c.line(230, 96, 236, 58, '#d8c090', 2); c.ellipse(231, 88, 2, 2, '#808080')


# ====================================================================== 2 HANGAR (quintal, 2091)
def paint_hangar(c):
    sertao(c, 62)
    c.poly([(96, 14), (240, 14), (248, 22), (88, 22)], '#9a9aa0')  # telhado de zinco do galpao aberto
    c.rect(92, 22, 4, 76, '#6a3a1c'); c.rect(236, 22, 4, 76, '#6a3a1c')
    c.panel(0, 34, 38, 66, ADOBE, bevel=1)                         # fundo da casa e a porta (~46 px)
    c.rect(0, 30, 40, 5, '#8a3a1c')
    c.panel(10, 54, 22, 46, '#6a3010', bevel=1)
    c.panel(58, 82, 28, 4, '#7a4a20', bevel=1)                     # bancada de ferramentas
    c.rect(60, 86, 3, 14, '#5a2a10'); c.rect(81, 86, 3, 14, '#5a2a10')
    c.rect(62, 76, 6, 6, '#a0a0a0'); c.rect(72, 78, 10, 4, '#c03030')
    # o Beija-Flor: monomotor amarelo de asa baixa, de perfil, bico para a esquerda
    c.poly([(112, 70), (200, 64), (220, 56), (222, 76), (120, 84)], '#f0c020', grad=('#ffe060', '#c08010'))
    c.poly([(204, 60), (222, 36), (226, 38), (218, 66)], '#f0c020')
    c.poly([(130, 78), (196, 74), (200, 82), (126, 86)], '#e0a010')
    c.ellipse(112, 74, 6, 10, '#404040'); c.rect(108, 58, 2, 32, '#202020')
    c.poly([(140, 64), (168, 62), (166, 70), (142, 71)], '#6ad0f0')
    c.rect(150, 86, 3, 10, '#303030'); c.ellipse(152, 96, 5, 5, '#202020')
    c.ellipse(210, 82, 3, 3, '#202020')
    c.rect(244, 60, 12, 40, '#c87a48', 0.0)


def paint_cilindro(c, s):
    c.cylinder(42, 78, 12, 22, '#c0c4c8'); c.rect(45, 75, 6, 3, '#4a4a4a'); c.rect(42, 86, 12, 3, '#3060e0')


# ====================================================================== 3 VILA seca (2091)
def paint_vila(c):
    sertao(c, 66)
    c.panel(24, 10, 64, 64, '#f0e8d8', bevel=1)                    # igreja branca, porta azul
    c.poly([(24, 10), (56, -4), (88, 10)], '#e0d8c8')
    c.rect(48, 40, 16, 34, '#3050b0'); c.rect(54, 18, 4, 12, '#202020')
    c.panel(60, 86, 40, 6, '#8a5a2a', bevel=1)                     # banco na sombra
    c.rect(24, 74, 70, 24, '#000000', 0.25)
    c.panel(100, 8, 60, 38, '#e04030', bevel=1.5)                  # outdoor do Ferrao (gota amarela)
    c.ellipse(130, 26, 8, 12, '#f0d040'); c.rect(126, 46, 8, 22, '#5a5a5a')
    c.panel(164, 20, 82, 74, '#c02828', bevel=1.5)                 # quiosque Ferrao
    c.rect(164, 14, 82, 8, '#f0d040')
    c.rect(172, 40, 66, 30, '#301010')                             # janela do balcao
    c.panel(166, 70, 78, 6, '#f0d040', bevel=1)
    for x in (172, 192, 212):
        c.cylinder(x, 76, 12, 18, '#4080f0')                       # galoes de agua a venda


# ====================================================================== 4 PLATAFORMA de Alcantara
def paint_plataforma(c):
    c.vgrad(0, 0, 256, 70, '#2a1a6a', '#f08040')                   # crepusculo sobre o mar
    c.vgrad(0, 70, 256, 18, '#1a3a8a', '#0a1a4a')
    c.glow(60, 68, 40, '#ffa040', 0.6)
    c.vgrad(0, 88, 256, 40, '#9a9a9a', '#4a4a4a')                  # concreto da plataforma
    c.panel(0, 56, 44, 40, '#c0c0c0', 0)                            # o Beija-Flor estacionado
    c.poly([(4, 82), (40, 78), (46, 70), (46, 86), (6, 90)], '#f0c020')
    c.panel(144, 8, 28, 90, '#d04020', bevel=1)                    # torre de servico vermelha
    for y in range(12, 96, 10):
        c.line(144, y, 172, y + 10, '#802010', 1)
    c.cylinder(186, 4, 40, 92, '#f0f0f0')                          # o foguete
    c.poly([(186, 4), (206, -14), (226, 4)], '#f0f0f0')
    c.rect(186, 40, 40, 6, '#3050c0')
    c.poly([(186, 80), (176, 96), (186, 96)], '#3050c0'); c.poly([(226, 80), (236, 96), (226, 96)], '#3050c0')
    c.panel(108, 82, 24, 14, '#505060', bevel=1)                   # projetor do holograma
    c.glow(120, 70, 18, '#40e0ff', 0.5)


# ====================================================================== ESPACO: a nave Iraúna
def stars(c, x, y, w, h, n=40, seed=1):
    for i in range(n):
        sx, sy = x + (i * 97 + seed * 31) % w, y + (i * 53 + seed * 17) % h
        c.rect(sx, sy, 1, 1, '#ffffff', 0.5 + (i % 3) * 0.2)


def ship_wall(c):
    """casco interno da Iraúna: paredes azul-escuras com placas e luz ciano."""
    c.vgrad(0, 0, 256, 100, '#141850', '#2a3090')
    for x in range(0, 256, 32):
        c.panel(x + 1, 4, 30, 94, '#232a7a', bevel=1)
    c.rect(0, 0, 256, 4, '#06081a')
    c.rect(0, 98, 256, 2, '#40e0ff', 0.6)
    c.vgrad(0, 100, 256, 28, '#30346a', '#0c0e24')


# ---------------------------------------------------------------- 5 CABINE
def paint_cabine(c):
    ship_wall(c)
    c.panel(14, 40, 28, 34, '#101430', bevel=1)                    # painel da ARACI: um olho ciano
    c.ellipse(28, 56, 8, 8, '#40e0ff'); c.glow(28, 56, 14, '#40e0ff', 0.6)
    c.panel(64, 76, 128, 22, '#3a3e60', bevel=1.5)                 # console de navegacao
    for i in range(6):
        c.rect(72 + i * 19, 80, 12, 5, ('#40e0ff', '#f0c040', '#40ff70')[i % 3])
    c.panel(224, 48, 28, 52, '#5a6070', bevel=1.5)                 # porta para o porao
    c.rect(236, 50, 4, 48, '#20242c')


def paint_janela_c(c, s):
    c.rect(44, 4, 168, 72, '#0a0c18')
    c.rect(48, 8, 160, 64, '#02020a')
    stars(c, 48, 8, 160, 64)
    if s == 0:                                                     # Netuno e o portal de Tritao
        c.sphere(84, 48, 26, '#3a6af0')
        c.ellipse(160, 36, 26, 22, '#40e0ff', 0.9); c.ellipse(160, 36, 19, 15, '#02020a')
        c.glow(160, 36, 34, '#a0f0ff', 0.4)
    else:                                                          # o Boitata e os planetas
        c.sphere(80, 40, 10, '#d0f0ff')                             # Maira, gelo
        c.sphere(120, 40, 10, '#30c060')                            # Caapora, floresta
        c.glow(168, 40, 16, '#ffffff', 1.0); c.sphere(168, 40, 5, '#ffffff')
        c.line(168, 40, 150, 10, '#40e0ff', 3, 0.8); c.line(168, 40, 186, 70, '#40e0ff', 3, 0.8)


# ---------------------------------------------------------------- 6 PORAO-LABORATORIO
def paint_porao(c):
    ship_wall(c)
    c.panel(4, 52, 26, 48, '#5a6070', bevel=1.5)                   # porta para a cabine
    c.rect(15, 54, 4, 44, '#20242c')
    c.panel(44, 52, 26, 48, '#5a6070', bevel=1.5)                  # porta estreita da camarinha (vigia redonda)
    c.ellipse(57, 64, 5, 5, '#80e0ff')
    c.panel(84, 28, 32, 40, '#30344a', bevel=1)                    # painel onde o modulo esta ligado
    c.panel(120, 40, 60, 4, '#8a90a0', bevel=1)                    # prateleira
    c.panel(120, 72, 60, 4, '#8a90a0', bevel=1)
    c.ellipse(222, 64, 26, 32, '#5a6070'); c.ellipse(222, 64, 20, 26, '#2a2e3a')   # eclusa redonda
    c.rect(220, 40, 4, 48, '#f0c040')


def paint_modulo(c, s):
    c.panel(90, 34, 20, 26, '#202020', bevel=1)
    if s == 0:
        c.rect(94, 38, 12, 6, '#ff3030'); c.glow(100, 41, 12, '#ff2020', 0.8)
        c.rect(94, 48, 12, 6, '#f0d040')
    else:
        c.rect(94, 38, 12, 6, '#401010'); c.rect(94, 48, 12, 6, '#403a10')


def paint_tanque(c, s):
    c.cylinder(124, 50, 18, 22, '#c0c8d0'); c.rect(128, 46, 10, 4, '#404040')


def paint_frasco(c, s):
    c.cylinder(156, 52, 10, 20, '#a0e0ff', alpha=0.8); c.rect(156, 48, 10, 4, '#e0e0e0')


# ---------------------------------------------------------------- 8 BOIA do portal (la fora)
def paint_boia(c):
    c.fill('#02020a'); stars(c, 0, 0, 256, 100, 70, 3)
    c.sphere(40, 40, 34, '#3a6af0', alpha=0.9)
    c.ellipse(200, 30, 50, 30, '#40e0ff', 0.9); c.ellipse(200, 30, 40, 22, '#02020a')
    c.glow(200, 30, 60, '#a0f0ff', 0.35)
    c.vgrad(0, 96, 256, 32, '#9aa0b0', '#3a3e4a')                   # casco da Iraúna (o chao)
    c.panel(10, 56, 30, 44, '#6a7080', bevel=1.5)                  # escotilha da eclusa
    c.ellipse(25, 78, 10, 14, '#20242c')
    c.cylinder(140, 40, 40, 56, '#d0d4dc')                          # a boia de retransmissao
    c.rect(158, 10, 3, 30, '#c0c0c0'); c.glow(160, 10, 6, '#ff3030', 0.8)
    c.rect(150, 74, 14, 12, '#20242c')                              # a portinhola pequena


# ====================================================================== MAIRA: o mar de vidro
def aurora(c):
    c.vgrad(0, 0, 256, 60, '#02061a', '#0a2a4a')
    for i, (x, col) in enumerate(((40, '#40ff90'), (120, '#40ffd0'), (200, '#80ff60'))):
        c.cone(x, 0, 0.5, 60, col, 0.35)


def paint_maira(c):
    aurora(c)
    c.poly([(0, 60), (60, 52), (120, 58), (200, 50), (256, 56), (256, 70), (0, 70)], '#a0d0f0')
    c.vgrad(0, 68, 256, 60, '#c8f0ff', '#6aa8d8')                   # gelo transparente
    c.panel(8, 50, 44, 50, '#c0c4cc', bevel=1.5)                    # modulo de pouso da Iraúna
    c.poly([(8, 50), (30, 36), (52, 50)], '#e0e4ec')
    c.poly([(84, 92), (96, 64), (130, 70), (136, 100)], '#808890')  # destrocos da JACI-1
    c.line(96, 64, 110, 48, '#a0a0a0', 2)
    c.rect(150, 92, 52, 8, '#20406a')                               # a fenda no gelo
    c.ellipse(240, 82, 18, 22, '#0a1a3a')                           # boca da gruta


def paint_broca(c, s):
    c.rect(164, 90, 24, 4, '#f0c040'); c.rect(184, 89, 6, 6, '#a0a0a0')


def paint_gruta(c):
    c.fill('#04102a')
    c.vgrad(0, 0, 256, 100, '#0a2050', '#143a80')
    for x, y, r in ((40, 30, 30), (220, 20, 36), (130, 10, 24)):
        c.ellipse(x, y, r, r * 0.6, '#1a4a9a')
    c.ellipse(16, 80, 14, 24, '#02060f')                            # saida
    c.poly([(112, 20), (150, 14), (168, 60), (150, 92), (118, 88)], '#40c0ff')   # o veio de helio
    c.glow(140, 54, 40, '#80e0ff', 0.8)
    c.vgrad(0, 100, 256, 28, '#5a90c8', '#1a3a6a')


# ====================================================================== CAAPORA: a floresta luminosa
def caapora_ceu(c):
    c.vgrad(0, 0, 256, 70, '#060420', '#1a1060')
    c.glow(200, 16, 30, '#ffffff', 1.0); c.sphere(200, 16, 5, '#ffffff')  # o Boitata
    c.line(200, 16, 170, -6, '#40e0ff', 3, 0.8); c.line(200, 16, 232, 40, '#40e0ff', 3, 0.8)


def trees(c, xs, y0=40):
    for x in xs:
        c.rect(x - 3, y0, 6, 100 - y0, '#0a3a20')
        c.ellipse(x, y0, 18, 14, '#0a5a30'); c.glow(x, y0, 18, '#40ff90', 0.35)
        for k in range(4):
            c.ellipse(x - 10 + k * 7, y0 + 4 - (k % 2) * 8, 2, 2, '#a0ffd0')


def paint_clareira(c):
    caapora_ceu(c); trees(c, (20, 236), 46)
    c.vgrad(0, 96, 256, 32, '#0a4a2a', '#021a0c')
    c.panel(8, 52, 44, 48, '#c0c4cc', bevel=1.5)                    # modulo de pouso da Iraúna
    c.poly([(8, 52), (30, 38), (52, 52)], '#e0e4ec')
    c.poly([(72, 98), (84, 50), (140, 54), (146, 98)], '#8a8a90')   # a JACI-1 coberta de cipos
    for k in range(6):
        c.line(80 + k * 10, 52, 76 + k * 12, 98, '#40ff90', 1.5, 0.8)
    c.ellipse(186, 100, 8, 3, '#ff8020'); c.glow(186, 98, 10, '#ffa040', 0.6)   # fogareiro do Rui


def paint_rio(c):
    caapora_ceu(c); trees(c, (24, 230), 44)
    c.vgrad(0, 96, 256, 32, '#0a4a2a', '#021a0c')
    c.vgrad(80, 70, 112, 58, '#20c0a0', '#40ffd0')                  # o rio de plancton luminoso
    c.glow(136, 100, 50, '#60ffe0', 0.5)
    c.poly([(196, 56), (256, 52), (256, 100), (192, 100)], '#0a4a2a')   # a outra margem


def paint_corda(c, s):
    c.line(64, 84, 210, 60, '#e0c080', 2)


def paint_orvalheira(c):
    caapora_ceu(c)
    c.vgrad(0, 96, 256, 32, '#0a4a2a', '#021a0c')
    c.rect(104, 30, 48, 70, '#3a2a18'); c.rect(96, 88, 64, 12, '#2a1a10')   # tronco imenso


def paint_copa(c, s):
    if s == 0:                                                      # flores fechadas sob o Boitata
        c.ellipse(128, 14, 110, 22, '#0a6a30')
        for k in range(12):
            c.ellipse(40 + k * 16, 20 + (k % 3) * 4, 3, 3, '#e0e0a0')
    else:                                                           # paraquedas na copa, flores abertas
        c.ellipse(128, 14, 110, 22, '#062a18')
        c.ellipse(128, 8, 70, 10, '#f04040')
        for k in range(16):
            c.ellipse(36 + k * 12, 20 + (k % 3) * 5, 4, 4, '#80ffd0'); c.glow(36 + k * 12, 20 + (k % 3) * 5, 8, '#80ffd0', 0.5)


# ====================================================================== abertura
def paint_titulo(c):
    """Netuno azul e o portal girando como um anel de vidro."""
    c.fill('#02020a')
    for i in range(70):
        x, y = (i * 97) % 256, (i * 53) % 128
        c.rect(x, y, 1, 1, '#ffffff', 0.4 + (i % 3) * 0.2)
    c.sphere(70, 92, 56, '#3a6af0')
    c.ellipse(186, 50, 44, 34, '#40e0ff', 0.9); c.ellipse(186, 50, 34, 25, '#02020a')
    c.glow(186, 50, 60, '#a0f0ff', 0.5)


def post_titulo(c):
    c.vignette(0.25)


# ====================================================================== ATO 3: duas datas
def paint_camarinha(c):
    ship_wall(c)
    c.panel(4, 52, 26, 48, '#5a6070', bevel=1.5)                   # porta para o porao
    c.rect(15, 54, 4, 44, '#20242c')
    c.panel(74, 32, 54, 38, '#101420', bevel=1.5)                  # monitor de mensagens
    c.vgrad(78, 36, 46, 30, '#1a6a9a', '#0a2a4a')
    c.panel(146, 66, 80, 14, '#a0a8b8', bevel=1)                   # beliche: duas camas
    c.panel(146, 86, 80, 14, '#a0a8b8', bevel=1)
    c.rect(150, 62, 30, 4, '#e04070'); c.rect(150, 82, 30, 4, '#40a0e0')
    c.ellipse(212, 30, 18, 14, '#5a6070'); c.ellipse(212, 30, 14, 11, '#02020a')   # vigia
    c.glow(212, 30, 8, '#ffffff', 0.8)


def paint_quarto2(c):
    paint_quarto(c)
    c.rect(0, 0, 256, 100, '#302010', 0.35)                        # 23 anos depois: poeira, luz de fim de tarde


def paint_janela2(c, s):
    c.rect(54, 28, 52, 44, '#4a2410')
    c.vgrad(58, 32, 44, 36, '#e07040', '#f0c070')
    c.poly([(58, 56), (70, 50), (86, 52), (102, 46), (102, 68), (58, 68)], '#7a3a20')
    c.rect(78, 32, 2, 36, '#4a2410'); c.rect(58, 49, 44, 2, '#4a2410')
    if s == 1:                                                     # o arame do varal virou antena
        c.line(100, 70, 112, 16, '#c0c0c0', 1); c.line(112, 16, 120, 66, '#c0c0c0', 1)


def paint_varal(c, s):
    if s == 0:
        c.line(140, 22, 214, 26, '#c0c0c0', 1)
        c.rect(150, 23, 10, 12, '#40a0e0'); c.rect(176, 24, 12, 10, '#e04070'); c.rect(198, 25, 8, 12, '#f0f0f0')


def paint_vila2(c):
    sertao(c, 66)
    c.cylinder(24, 0, 76, 98, '#c02828')                           # torre-reservatorio do Ferrao
    c.ellipse(62, 40, 14, 20, '#f0d040')
    c.panel(104, 92, 32, 6, '#505060', bevel=1)                    # projetor do holograma
    c.glow(120, 80, 20, '#40e0ff', 0.4)
    c.panel(160, 30, 70, 66, '#7a3a2a', bevel=1)                   # quiosque abandonado
    c.rect(168, 46, 54, 26, '#201010'); c.panel(162, 72, 66, 6, '#9a7a3a', bevel=1)


def paint_cracha(c, s):
    c.rect(178, 74, 10, 7, '#f0f0f0'); c.rect(180, 76, 6, 3, '#c02828')


def paint_controle(c):
    c.vgrad(0, 0, 256, 100, '#1a1e30', '#2a3048')                  # sala de controle de Alcantara, noite
    c.panel(4, 52, 26, 48, '#4a5060', bevel=1.5)                   # porta
    c.rect(40, 8, 112, 56, '#0a0c18')                              # janelao: a torre de lancamento la fora
    c.vgrad(44, 12, 104, 48, '#0a1040', '#3a2a6a')
    c.rect(112, 20, 6, 40, '#d04020')
    c.panel(144, 66, 72, 34, '#3a4060', bevel=1.5)                 # console de retransmissao
    for i in range(5):
        c.rect(150 + i * 13, 72, 9, 5, ('#40e0ff', '#f0c040', '#40ff70')[i % 3])
    c.rect(164, 48, 2, 18, '#202020'); c.ellipse(165, 48, 4, 4, '#404040')   # microfone
    c.panel(232, 10, 20, 20, '#303030', bevel=1)                   # alto-falante


def paint_hangar2(c):
    paint_hangar(c)
    c.rect(0, 0, 256, 62, '#ff6020', 0.25)                         # 2116: fim de tarde
    c.ellipse(36, 88, 22, 14, '#e0e0e0'); c.rect(14, 70, 44, 18, '#d0d0d0')   # a capsula pousada
    c.poly([(10, 60), (36, 50), (62, 60)], '#e04040')


def paint_epilogo(c):
    c.vgrad(0, 0, 256, 70, '#3a4a6a', '#8090a0')                   # nuvens de chuva sobre a chapada
    for i in range(14):
        c.ellipse(10 + i * 19, 16 + (i % 3) * 8, 24, 12, '#5a6a80')
    sertao_chao = '#7a3a1c'
    c.vgrad(0, 70, 256, 58, '#9a5a30', sertao_chao)
    c.poly([(140, 40), (170, 34), (200, 38), (170, 44)], '#f0c020')  # o Beija-Flor com rastro verde
    c.line(0, 50, 140, 40, '#40ff70', 2)
    for i in range(60):
        c.line((i * 37) % 256, (i * 23) % 100, (i * 37) % 256 - 2, (i * 23) % 100 + 8, '#a0c0ff', 1)


# ====================================================================== salas
FLOOR = [(16, 104, 247, 124)]
ROOMS = [
    dict(name='QUARTO', width=32, paint=paint_quarto, boxes=[(16, 104, 247, 124)], spawn=(128, 114)),
    dict(name='HANGAR', width=32, paint=paint_hangar, boxes=[(8, 104, 247, 124)], spawn=(40, 114)),
    dict(name='VILA', width=32, paint=paint_vila, boxes=[(8, 104, 247, 124)], spawn=(24, 114),
         sprites=P.SPRITES['VILA']),
    dict(name='PLATAFORMA', width=32, paint=paint_plataforma, boxes=[(16, 104, 247, 124)], spawn=(64, 114),
         sprites=P.SPRITES['PLATAFORMA']),
    # ---- ato 2: a nave e o outro lado do portal
    dict(name='CABINE', width=32, paint=paint_cabine, boxes=[(16, 104, 247, 124)], spawn=(128, 114)),
    dict(name='PORAO', width=32, paint=paint_porao, boxes=[(16, 104, 247, 124)], spawn=(40, 114),
         sprites=P.SPRITES['PORAO']),
    dict(name='BOIA', width=32, paint=paint_boia, boxes=[(16, 104, 247, 124)], spawn=(40, 114)),
    dict(name='MAIRA', width=32, paint=paint_maira, boxes=[(16, 104, 247, 124)], spawn=(56, 114)),
    dict(name='GRUTA', width=32, paint=paint_gruta, boxes=[(16, 104, 247, 124)], spawn=(36, 114)),
    dict(name='CLAREIRA', width=32, paint=paint_clareira, boxes=[(16, 104, 247, 124)], spawn=(56, 114),
         sprites=P.SPRITES['CLAREIRA']),
    dict(name='RIO', width=32, paint=paint_rio, boxes=[(8, 104, 76, 124)], spawn=(36, 114)),
    dict(name='ORVALHEIRA', width=32, paint=paint_orvalheira, boxes=[(8, 104, 247, 124)], spawn=(36, 114)),
    # ---- ato 3 (HANGAR2 e CAMARINHA antes: a sala da Dalva cabe em 4 bits na senha)
    dict(name='HANGAR2', width=32, paint=paint_hangar2, boxes=[(8, 104, 247, 124)], spawn=(100, 114)),
    dict(name='CAMARINHA', width=32, paint=paint_camarinha, boxes=[(16, 104, 247, 124)], spawn=(40, 114)),
    dict(name='QUARTO2', width=32, paint=paint_quarto2, boxes=[(16, 104, 247, 124)], spawn=(128, 114)),
    dict(name='VILA2', width=32, paint=paint_vila2, boxes=[(8, 104, 247, 124)], spawn=(24, 114),
         sprites=P.SPRITES['VILA2']),
    dict(name='CONTROLE', width=32, paint=paint_controle, boxes=[(16, 104, 247, 124)], spawn=(40, 114),
         sprites=P.SPRITES['CONTROLE']),
    dict(name='EPILOGO', width=32, paint=paint_epilogo, boxes=FLOOR),
    # tela de abertura (menu do engine): sempre a ultima sala, fica fora da senha
    dict(name='TITULO', width=32, paint=paint_titulo, post=post_titulo, boxes=FLOOR, title=True, music='TEMA'),
]

# paginas da ajuda (menu da abertura): '|' separa linhas, ate 21 linhas de 31 caracteres
HELP = [
    'A HISTÓRIA|'
    '|'
    'CHAPADA DIAMANTINA, 2091. OS|'
    'RIOS VOADORES SECARAM E FAZ|'
    'SEIS ANOS QUE NÃO CHOVE.|'
    '|'
    'ALÉM DO PORTAL DE TRITÃO, PERTO|'
    'DE NETUNO, CRESCE UMA ÁRVORE|'
    'CUJOS ESPOROS FAZEM CHOVER.|'
    '|'
    'A PILOTA DALVA MORENO VAI|'
    'BUSCÁ-LOS. A FILHA, LIA, FICA.|'
    '|'
    'MAS PERTO DA ESTRELA BOITATÁ|'
    'O TEMPO CORRE DIFERENTE: CADA|'
    'HORA LÁ SÃO SETE ANOS AQUI.|'
    '|'
    'TRAGA A CHUVA DE VOLTA. E|'
    'VOLTE PARA CASA.',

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
    # ---- QUARTO
    dict(name='PORTA_Q', label='QUINTAL', room='QUARTO', rect=(0, 6, 5, 7), walk=(24, 110)),
    dict(name='JANELA', label='JANELA', room='QUARTO', rect=(6, 2, 9, 8), walk=(80, 110),
         paint=paint_janela, images=(0, 1)),
    dict(name='RADIO', label='RÁDIO', room='QUARTO', rect=(14, 8, 4, 3), walk=(128, 110)),
    dict(name='CAIXINHA', label='CAIXINHA', room='QUARTO', rect=(18, 9, 2, 2), walk=(152, 110), item=True,
         paint=paint_caixinha, images=(0,)),
    dict(name='DESENHO', label='DESENHO', room='QUARTO', rect=(21, 5, 3, 3), walk=(180, 110)),
    dict(name='CAMA', label='CAMA', room='QUARTO', rect=(22, 10, 5, 3), walk=(196, 110)),
    dict(name='ARMARIO', label='ARMÁRIO', room='QUARTO', rect=(27, 5, 4, 8), walk=(232, 110),
         paint=paint_armario, images=(0, 1)),
    dict(name='VARA', label='VARA', room='QUARTO', rect=(28, 7, 2, 6), walk=(232, 110), item=True,
         paint=paint_vara, images=(1,), hidden=True, context={'ARMARIO': 1}),
    # ---- HANGAR
    dict(name='SAIDA_CASA', label='CASA', room='HANGAR', rect=(0, 6, 5, 7), walk=(22, 112)),
    dict(name='CILINDRO', label='IODETO', room='HANGAR', rect=(5, 9, 2, 4), walk=(48, 112), item=True,
         paint=paint_cilindro, images=(0,)),
    dict(name='BANCADA', label='BANCADA', room='HANGAR', rect=(7, 9, 4, 4), walk=(72, 112)),
    dict(name='AVIAO', label='BEIJA-FLOR', room='HANGAR', rect=(13, 4, 16, 8), walk=(132, 112)),
    dict(name='ESTRADA', label='VILA', room='HANGAR', rect=(30, 7, 2, 7), walk=(246, 112)),
    # ---- VILA
    dict(name='SAIDA_VILA', label='CASA', room='VILA', rect=(0, 7, 2, 7), walk=(10, 112)),
    dict(name='IGREJA', label='IGREJA', room='VILA', rect=(3, 0, 8, 9), walk=(56, 112)),
    dict(name='ZEFA', label='VÓ ZEFA', room='VILA', rect=(9, 8, 3, 5), walk=(84, 112)),
    dict(name='OUTDOOR', label='OUTDOOR', room='VILA', rect=(12, 1, 8, 5), walk=(128, 112)),
    dict(name='ZE', label='ZÉ DA BOMBA', room='VILA', rect=(23, 5, 3, 4), walk=(200, 112)),
    dict(name='GALOES', label='GALÕES DE ÁGUA', room='VILA', rect=(21, 9, 7, 3), walk=(200, 112)),
    # ---- PLATAFORMA
    dict(name='AVIAO_P', label='BEIJA-FLOR', room='PLATAFORMA', rect=(0, 7, 6, 6), walk=(40, 112)),
    dict(name='CELESTE', label='DRA. CELESTE', room='PLATAFORMA', rect=(8, 7, 3, 6), walk=(96, 112)),
    dict(name='HOLO', label='HOLOGRAMA', room='PLATAFORMA', rect=(13, 6, 4, 7), walk=(124, 112)),
    dict(name='TORRE', label='TORRE DE SERVIÇO', room='PLATAFORMA', rect=(18, 1, 4, 12), walk=(160, 112)),
    dict(name='FOGUETE', label='FOGUETE', room='PLATAFORMA', rect=(23, 0, 6, 13), walk=(204, 112)),
    dict(name='MAR', label='MAR', room='PLATAFORMA', rect=(0, 4, 17, 3), walk=(80, 112)),
    # ---- CABINE da Iraúna (as janelas mudam depois do salto: estados ajustados no script de entrada)
    dict(name='ARACI', label='ARACI', room='CABINE', rect=(1, 5, 5, 5), walk=(40, 112)),
    dict(name='JANELA_C', label='JANELA', room='CABINE', rect=(5, 0, 22, 10), walk=(128, 112),
         paint=paint_janela_c, images=(0, 1)),
    dict(name='NETUNO_V', label='NETUNO', room='CABINE', rect=(7, 3, 6, 6), walk=(88, 112), hidden=True, state=1),
    dict(name='PORTAL_V', label='PORTAL DE TRITÃO', room='CABINE', rect=(16, 1, 9, 8), walk=(160, 112),
         hidden=True, state=1),
    dict(name='MAIRA_V', label='MAIRA', room='CABINE', rect=(8, 3, 4, 4), walk=(80, 112), hidden=True),
    dict(name='CAAPORA_V', label='CAAPORA', room='CABINE', rect=(13, 3, 4, 4), walk=(120, 112), hidden=True),
    dict(name='BOITATA_V', label='BOITATÁ', room='CABINE', rect=(18, 1, 6, 8), walk=(168, 112), hidden=True),
    dict(name='CONSOLE', label='CONSOLE', room='CABINE', rect=(8, 10, 16, 3), walk=(128, 112)),
    dict(name='PORTA_P', label='PORÃO', room='CABINE', rect=(28, 6, 4, 7), walk=(236, 112)),
    # ---- PORAO
    dict(name='SAIDA_PORAO', label='CABINE', room='PORAO', rect=(0, 6, 4, 7), walk=(22, 112)),
    dict(name='PORTA_CAM', label='CAMARINHA', room='PORAO', rect=(5, 5, 4, 5), walk=(56, 112)),
    dict(name='TATU_BOLA', label='ROBÔ', room='PORAO', rect=(5, 10, 3, 3), walk=(70, 112),
         images=(0, 1)),
    dict(name='MODULO', label='MÓDULO', room='PORAO', rect=(11, 4, 3, 4), walk=(100, 112),
         paint=paint_modulo, images=(0, 1)),
    dict(name='PRATELEIRA', label='PRATELEIRA', room='PORAO', rect=(15, 4, 8, 6), walk=(148, 112)),
    dict(name='TANQUE', label='TANQUE', room='PORAO', rect=(15, 6, 3, 3), walk=(136, 112), item=True,
         paint=paint_tanque, images=(0,)),
    dict(name='FRASCO', label='FRASCO', room='PORAO', rect=(19, 6, 2, 3), walk=(160, 112), item=True,
         paint=paint_frasco, images=(0,)),
    dict(name='ECLUSA', label='ECLUSA', room='PORAO', rect=(24, 3, 7, 10), walk=(222, 112)),
    # ---- BOIA (la fora)
    dict(name='ECLUSA_B', label='ECLUSA', room='BOIA', rect=(1, 7, 4, 6), walk=(30, 112)),
    dict(name='BOIA_R', label='BOIA', room='BOIA', rect=(17, 1, 6, 12), walk=(160, 112)),
    dict(name='PORTAL_B', label='PORTAL DE TRITÃO', room='BOIA', rect=(24, 0, 8, 7), walk=(200, 112)),
    dict(name='NETUNO_B', label='NETUNO', room='BOIA', rect=(1, 0, 8, 7), walk=(60, 112)),
    # ---- MAIRA
    dict(name='LANDER_M', label='MÓDULO DE POUSO', room='MAIRA', rect=(1, 4, 6, 9), walk=(56, 112)),
    dict(name='DESTROCOS', label='DESTROÇOS DA JACI-1', room='MAIRA', rect=(10, 6, 8, 7), walk=(110, 112)),
    dict(name='FENDA', label='FENDA', room='MAIRA', rect=(19, 11, 7, 2), walk=(176, 112)),
    dict(name='BROCA', label='BROCA', room='MAIRA', rect=(20, 10, 4, 3), walk=(176, 112), item=True,
         paint=paint_broca, images=(0,)),
    dict(name='AURORA', label='AURORA', room='MAIRA', rect=(4, 0, 22, 3), walk=(128, 112)),
    dict(name='GRUTA_E', label='GRUTA', room='MAIRA', rect=(28, 7, 4, 6), walk=(236, 112)),
    # ---- GRUTA
    dict(name='SAIDA_GRUTA', label='MAR DE VIDRO', room='GRUTA', rect=(0, 6, 4, 7), walk=(20, 112)),
    dict(name='VEIO', label='VEIO DE HÉLIO', room='GRUTA', rect=(13, 1, 9, 11), walk=(140, 112)),
    # ---- CLAREIRA
    dict(name='LANDER_C', label='MÓDULO DE POUSO', room='CLAREIRA', rect=(1, 4, 6, 9), walk=(56, 112)),
    dict(name='JACI', label='JACI-1', room='CLAREIRA', rect=(9, 5, 10, 8), walk=(110, 112)),
    dict(name='RUI', label='RUI', room='CLAREIRA', rect=(20, 7, 3, 6), walk=(150, 112), images=(0, 1)),
    dict(name='BOITATA_C', label='BOITATÁ', room='CLAREIRA', rect=(21, 0, 9, 5), walk=(200, 112)),
    dict(name='TRILHA', label='TRILHA', room='CLAREIRA', rect=(28, 5, 4, 8), walk=(240, 112)),
    # ---- RIO de luz
    dict(name='VOLTA_RIO', label='CLAREIRA', room='RIO', rect=(0, 6, 3, 7), walk=(14, 112)),
    dict(name='RIO_LUZ', label='RIO DE LUZ', room='RIO', rect=(10, 9, 14, 4), walk=(72, 114)),
    dict(name='CORDA', label='CABO', room='RIO', rect=(8, 7, 19, 4), walk=(72, 114), paint=paint_corda,
         images=(1,), hidden=True),
    dict(name='OUTRA', label='OUTRA MARGEM', room='RIO', rect=(25, 4, 7, 8), walk=(72, 114)),
    # ---- ORVALHEIRA
    dict(name='VOLTA_ORV', label='RIO DE LUZ', room='ORVALHEIRA', rect=(0, 6, 3, 7), walk=(14, 112)),
    dict(name='ARVORE', label='ORVALHEIRA', room='ORVALHEIRA', rect=(11, 5, 10, 8), walk=(128, 112)),
    dict(name='COPA', label='FLORES', room='ORVALHEIRA', rect=(2, 0, 28, 5), walk=(128, 112),
         paint=paint_copa, images=(0, 1)),
    # ---- HANGAR2 (2116, o reencontro)
    dict(name='CAPSULA', label='CÁPSULA', room='HANGAR2', rect=(1, 6, 8, 7), walk=(64, 112)),
    dict(name='AVIAO2', label='BEIJA-FLOR', room='HANGAR2', rect=(13, 4, 16, 8), walk=(132, 112)),
    # ---- CAMARINHA
    dict(name='SAIDA_CAM', label='PORÃO', room='CAMARINHA', rect=(0, 6, 4, 7), walk=(22, 112)),
    dict(name='MONITOR', label='MONITOR', room='CAMARINHA', rect=(9, 4, 7, 5), walk=(100, 112)),
    dict(name='BELICHE', label='BELICHE', room='CAMARINHA', rect=(18, 8, 10, 5), walk=(184, 112)),
    dict(name='VIGIA', label='VIGIA', room='CAMARINHA', rect=(24, 2, 4, 3), walk=(212, 112)),
    # ---- QUARTO2 (2114)
    dict(name='PORTA_Q2', label='RUA', room='QUARTO2', rect=(0, 6, 5, 7), walk=(24, 110)),
    dict(name='JANELA2', label='JANELA', room='QUARTO2', rect=(6, 2, 9, 8), walk=(80, 110),
         paint=paint_janela2, images=(0, 1)),
    dict(name='RADIO2', label='RÁDIO', room='QUARTO2', rect=(14, 8, 4, 3), walk=(128, 110)),
    dict(name='VARAL', label='VARAL', room='QUARTO2', rect=(17, 2, 10, 3), walk=(176, 110),
         paint=paint_varal, images=(0,)),
    dict(name='DESENHO2', label='DESENHO', room='QUARTO2', rect=(21, 5, 3, 3), walk=(180, 110)),
    dict(name='CAMA2', label='CAMA', room='QUARTO2', rect=(22, 10, 5, 3), walk=(196, 110)),
    # ---- VILA2 (2114)
    dict(name='SAIDA_V2', label='CASA', room='VILA2', rect=(0, 7, 2, 7), walk=(10, 112)),
    dict(name='TORRE_F', label='TORRE FERRÃO', room='VILA2', rect=(3, 0, 10, 12), walk=(64, 112)),
    dict(name='HOLO2', label='HOLOGRAMA', room='VILA2', rect=(14, 8, 3, 5), walk=(124, 112)),
    dict(name='QUIOSQUE', label='QUIOSQUE', room='VILA2', rect=(20, 4, 9, 5), walk=(192, 112)),
    dict(name='CRACHA', label='CRACHÁ', room='VILA2', rect=(22, 9, 2, 2), walk=(180, 112), item=True,
         paint=paint_cracha, images=(0,)),
    dict(name='ESTRADA2', label='ALCÂNTARA', room='VILA2', rect=(30, 7, 2, 7), walk=(246, 112)),
    # ---- CONTROLE de Alcantara (2114)
    dict(name='SAIDA_CT', label='VILA', room='CONTROLE', rect=(0, 6, 4, 7), walk=(20, 112)),
    dict(name='JANELAO', label='JANELÃO', room='CONTROLE', rect=(5, 1, 14, 7), walk=(96, 112)),
    dict(name='MICROFONE', label='MICROFONE', room='CONTROLE', rect=(19, 5, 3, 3), walk=(164, 112)),
    dict(name='CONSOLE2', label='CONSOLE', room='CONTROLE', rect=(18, 8, 8, 5), walk=(172, 112)),
    dict(name='ZE2', label='ZÉ', room='CONTROLE', rect=(26, 8, 3, 5), walk=(196, 112), images=(0, 1)),
    dict(name='ALTOFALANTE', label='ALTO-FALANTE', room='CONTROLE', rect=(29, 1, 3, 3), walk=(236, 112)),
    # ---- itens sem lugar no cenario
    dict(name='APITO', label='APITO', room=None, item=True, rect=(0, 0, 1, 1)),
    dict(name='BILHETE', label='BILHETE', room=None, item=True, rect=(0, 0, 1, 1)),
    dict(name='GALAO', label='QUEROSENE', room=None, item=True, rect=(0, 0, 1, 1)),
    dict(name='CARTA', label='CARTA', room=None, item=True, rect=(0, 0, 1, 1)),
    dict(name='DIARIO', label='DIÁRIO', room=None, item=True, rect=(0, 0, 1, 1)),
    dict(name='CABO', label='CABO', room=None, item=True, rect=(0, 0, 1, 1)),
    dict(name='PARAQUEDAS', label='PARAQUEDA', room=None, item=True, rect=(0, 0, 1, 1)),
    dict(name='ESPOROS', label='ESPOROS', room=None, item=True, rect=(0, 0, 1, 1)),
    dict(name='FITA', label='FITA', room=None, item=True, rect=(0, 0, 1, 1)),
    # ---- atores
    dict(name='DALVA', label='DALVA', room=None, actor='DALVA'),
    dict(name='LIA', label='LIA', room=None, actor='LIA'),
    dict(name='TATU', label='TATU', room=None, actor='TATU'),
    dict(name='LIA2', label='LIA', room=None, actor='LIA2'),
]

VERB_LAYOUT = [
    ('ANDAR', 19, 1, 'A'), ('OLHAR', 19, 9, 'O'), ('PEGAR', 19, 17, 'P'),
    ('ABRIR', 20, 1, 'B'), ('FECHAR', 20, 9, 'C'), ('USAR', 20, 17, 'U'),
    ('MOVER', 21, 1, 'M'), ('FALAR', 21, 9, 'F'), ('LIGAR', 21, 17, 'L'),
    ('TROCAR', 19, 25, 'T'), ('DAR', 20, 25, 'D'), ('TOCAR', 21, 25, 'R'),
]

# atores 1-4 jogaveis (Dalva, Lia menina, TATU, Lia adulta). Nao reordene (a senha guarda donos de item pelo numero do ator).
ACTORS = [
    dict(name='DALVA', costume='DALVA', room='HANGAR', x=90, y=114, color=LYEL, playable=True),
    dict(name='LIA', costume='LIA', room='QUARTO', x=128, y=114, color=WHITE, playable=True),
    dict(name='TATU', costume='TATU', room=None, x=0, y=0, color=GRAY, playable=True),
    dict(name='LIA2', costume='LIA2', room=None, x=0, y=0, color=WHITE, playable=True),   # a Lia adulta (ato 3)
]

# ====================================================================== costumes
_LEGS = [   # parado: pernas de 4 px, quadril, sapatos
    ['...AAAAAAAAA....', '...AAAAAAAAA....', '...AAAAAAAAA....', '...AAAA.AAAA....',
     '...AAAA.AAAA....', '...AAAA.AAAA....', '...AAAA.AAAA....', '...AAAA.AAAA....',
     '...AAAA.AAAA....', '...AAAA.AAAA....', '...AAAA.AAAA....', '...AAAA.AAAA....',
     '...AAAA.AAAA....', '..BBBBB.BBBBBB..', '..BBBBB.BBBBBB..', '................'],
    ['...AAAAAAAAA....', '...AAAAAAAAA....', '...AAAAAAAAAA...', '..AAAAA..AAAA...',     # passada
     '..AAAA....AAAA..', '..AAAA....AAAA..', '.AAAA......AAA..', '.AAAA......AAAA.',
     '.AAA.......AAAA.', 'AAAA........AAA.', 'AAAA........AAA.', 'AAA.........AAA.',
     'AAA.........AAA.', 'BBBB........BBBB', 'BBBB........BBBB', '................'],
    ['...AAAAAAAAA....', '...AAAAAAAAA....', '...AAAAAAAAA....', '....AAAA.AAA....',     # cruzando
     '....AAAA.AAA....', '....AAAA..AAA...', '....AAAA..AAA...', '....AAAA..AAA...',
     '....AAAA...AAA..', '....AAAA...AAA..', '....AAAA...AAA..', '....AAAA....AAA.',
     '....AAAA....AAA.', '...BBBBBB...BBBB', '...BBBBBB.......', '................'],
]
_LEGS_KID = [   # Lia menina: saia do vestido (A, magenta) ate o joelho; meias e pes (B, branco)
    ['...AAAAAAAAAA...', '...AAAAAAAAAA...', '..AAAAAAAAAAAA..', '..AAAAAAAAAAAA..',
     '.AAAAAAAAAAAAAA.', '.AAAAAAAAAAAAAA.', '....BBB..BBB....', '....BBB..BBB....',
     '....BBB..BBB....', '....BBB..BBB....', '....BBB..BBB....', '....BBB..BBB....', '....BBB..BBB....',
     '...BBBB..BBBB...', '...BBBB..BBBB...', '................'],
    ['...AAAAAAAAAA...', '...AAAAAAAAAA...', '..AAAAAAAAAAAA..', '..AAAAAAAAAAAA..',
     '.AAAAAAAAAAAAAA.', '.AAAAAAAAAAAAAA.', '...BBB....BBB...', '..BBB......BBB..',
     '..BBB......BBB..', '.BBB........BBB.', '.BBB........BBB.', 'BBB..........BBB', 'BBB..........BBB',
     'BBBB.........BBB', 'BBBB........BBBB', '................'],
    ['...AAAAAAAAAA...', '...AAAAAAAAAA...', '..AAAAAAAAAAAA..', '..AAAAAAAAAAAA..',
     '.AAAAAAAAAAAAAA.', '.AAAAAAAAAAAAAA.', '....BBB..BBB....', '....BBB..BBB....',
     '....BBB...BBB...', '....BBB...BBB...', '....BBB....BBB..', '....BBB....BBB..', '....BBB....BBB..',
     '...BBBB....BBBB.', '...BBBB.........', '................'],
]

COSTUMES = {
    # Dalva: gorro e jaqueta de aviadora brancos (A), rosto e maos (B); jeans e botas pretas
    'DALVA': dict(halves=2, colors=(WHITE, LRED, DBLUE, BLACK), top=[
        '.....AAAAA......',
        '....AAAAAAAA....',
        '...AAAAAAAAAA...',
        '...AAAABBBBBA...',
        '...AAABBBBBBB...',
        '...AAABBB.BBB...',
        '...AA.BBBBBBBB..',
        '...AA.BBBBBBB...',
        '......BBBBBB....',
        '.......BBBB.....',
        '...AAAAAAAAAAA..',
        '..AAAAAAAAAAAAA.',
        '..AAA.AAAAAA.AAA',
        '..AAA.AAAAAA.AAA',
        '..BBB.AAAAAA.BBB',
        '...BB.AAAAAA.BB.',
    ], bottom=_LEGS),
    # Lia, 10 anos: lenco e vestido magenta (A), rosto e bracos (B); saia magenta, meias brancas (pele some no chao vermelho)
    'LIA': dict(halves=2, colors=(MAGENTA, LRED, MAGENTA, WHITE), top=[
        '................',
        '................',
        '................',
        '.....AAAAAA.....',
        '....AAAAAAAA....',
        '...AAABBBBBBA...',
        '...AABBBBBBBB...',
        '...AABB.BB.BB...',
        '...AABBBBBBBBB..',
        '....ABBBBBBBB...',
        '.....BBBBBBB....',
        '...AAAAAAAAAA...',
        '..BAAAAAAAAAAB..',
        '..BAAAAAAAAAAB..',
        '..BBAAAAAAAABB..',
        '..AAAAAAAAAAAA..',
    ], bottom=_LEGS_KID),
    # Lia aos 33: lenco e jaqueta magenta (A, o mesmo do vestido de menina), rosto e maos (B); calca azul e botas pretas
    'LIA2': dict(halves=2, colors=(MAGENTA, LRED, DBLUE, BLACK), top=[
        '.....AAAAAA.....',
        '....AAAAAAAAA...',
        '...AAAAAAAAAAA..',
        '...AAABBBBBBA...',
        '..AAABBBBBBBB...',
        '..AAABBB.BBBB...',
        '..AAABBBBBBBBB..',
        '..AAA.BBBBBBB...',
        '..AA...BBBBB....',
        '.......BBBB.....',
        '...AAAAAAAAAAA..',
        '..AAAAAAAAAAAAA.',
        '..AAA.AAAAAA.AAA',
        '..AAA.AAAAAA.AAA',
        '..BBB.AAAAAA.BBB',
        '...BB.AAAAAA.BB.',
    ], bottom=_LEGS),
    # TATU: robo de sondagem tatu-bola, carapaca de placas (A) e olho/patas ciano (B)
    'TATU': dict(halves=1, colors=(GRAY, CYAN), frames=[
        ['................', '................', '................', '................',
         '................', '......AAAAA.....', '....AAAAAAAAA...', '...AA.AA.AA.AA..',
         '..AAAAAAAAAAAAB.', '..AA.AA.AA.AAAAA', '..AAAAAAAAAAAAA.', '.AAAAAAAAAAAAA..',
         '...AA..AA..AA...', '...AA..AA..AA...', '...BB..BB..BB...', '................'],
        ['................', '................', '................', '................',
         '................', '......AAAAA.....', '....AAAAAAAAA...', '...AA.AA.AA.AA..',
         '..AAAAAAAAAAAAB.', '..AA.AA.AA.AAAAA', '..AAAAAAAAAAAAA.', '.AAAAAAAAAAAAA..',
         '..AA..AA..AA....', '..AA..AA..AA....', '..BB..BB..BB....', '................'],
        ['................', '................', '................', '................',
         '................', '......AAAAA.....', '....AAAAAAAAA...', '...AA.AA.AA.AA..',
         '..AAAAAAAAAAAAB.', '..AA.AA.AA.AAAAA', '..AAAAAAAAAAAAA.', '.AAAAAAAAAAAAA..',
         '....AA..AA..AA..', '....AA..AA..AA..', '....BB..BB..BB..', '................'],
    ]),
}

# ====================================================================== som (PSG)
# passo = (periodo de tom | None, ruido 0-31 | None, volume 0-15), 1 por frame. PEGAR e PORTA primeiro.
def _notas(periodos, dur=10, fim=24):
    out = []
    for i, p in enumerate(periodos):
        d = fim if i == len(periodos) - 1 else dur
        out += [(p, None, 13)] * d + [(p, None, v) for v in (10, 7, 4)] + [(None, None, 0)] * 2
    return out


SOUNDS = {
    'PEGAR': [(p, None, 12) for p in (224, 190, 160, 134, 112)] + [(112, None, v) for v in (9, 6, 3)],
    'PORTA': [(600 + i * 25, None, 7) for i in range(6)] + [(None, 30, v) for v in (13, 11, 9, 7, 5, 3, 1)],
    # a cantiga de ninar (Sol, Mi, La, Sol, Re): o fio condutor do jogo
    'CANTIGA': _notas((143, 170, 127, 143, 191)),
    'CHIADO': [(None, 1 + (i * 7) % 9, 9 - i // 5) for i in range(40)],
    'RADIO': [(None, 3, 9)] * 6 + [(90, None, 12)] * 8 + [(None, 3, 8)] * 4 + [(70, None, 12)] * 10 + [(None, 2, v) for v in (6, 3)],
    'ARMARIO': [(500 + i * 40, None, 8) for i in range(10)] + [(None, 18, v) for v in (9, 7, 5, 3)],
    'MOTOR': [(None, 28 - i // 2, 9 + i // 6) for i in range(24)] + [(220 - i * 2, 20, 13) for i in range(30)],
    'GALAO': [(None, 12, 10), (None, 14, 11)] * 10 + [(None, 20, v) for v in (8, 6, 4, 2)],
    'BIP': [(56, None, 12)] * 4 + [(None, None, 0)] * 2 + [(42, None, 12)] * 6,
    'FOGUETE': [(None, 31 - i // 2, min(15, 6 + i // 3)) for i in range(30)] + [(None, 6, 15)] * 20 +
               [(None, 6 + i // 2, 15 - i // 3) for i in range(40)],
    'SALTO': [(400 - i * 10, None, 14) for i in range(36)] + [(None, 1 + i // 3, 15 - i // 4) for i in range(50)],
    'ARACI': [(80, None, 10), (80, None, 10), (60, None, 10), (60, None, 10), (None, None, 0), (90, None, 9), (90, None, 6)],
    'BROCA': [(300 + (i % 4) * 40, 10, 12) for i in range(30)] + [(None, 4, v) for v in (10, 7, 4, 2)],
    'ROLA': [(None, 20 - i // 4, 9) for i in range(40)] + [(None, 30, v) for v in (6, 3)],
    'TIQUE': [(40, None, 13), (40, None, 8), (None, None, 0)] * 2,
    'BRILHO': [(60 - (i % 8) * 5, None, 12 - i // 3) for i in range(32)],
    'ECLUSA': [(None, 8 + i // 4, 12) for i in range(30)] + [(None, 16, v) for v in range(11, 0, -2)],
    'CHOQUE': [(None, 0, 15), (30, 0, 15), (None, 2, 14), (25, 0, 14)] * 3 + [(None, 4, v) for v in (10, 6, 3)],
    'CHUVA': [(None, 1 + (i * 5) % 4, 7 + (i % 3)) for i in range(48)] + [(None, 2, v) for v in (6, 4, 2)],
    'PAPEL': [(None, 24, 7), (None, 20, 8), (None, 26, 6), (None, 22, 5), (None, 28, 3)],
}

# musica: a = melodia, b = baixo; 'nota+oitava:duracao' (s = sustenido, r = pausa)
MUSIC = {
    # abertura: a cantiga, lenta, com o baixo em Do / La menor
    'TEMA': dict(unit=8, loop=True,
                 a='g4:4 e4:4 a4:4 g4:4 d4:12 r:4 g4:4 e4:4 a4:4 b4:4 c5:12 r:4 '
                   'e5:4 d5:4 c5:4 a4:4 g4:6 e4:2 d4:4 e4:4 c4:16',
                 b='c3:16 a2:16 f2:16 c3:16 a2:16 f2:16 g2:16'),
    # espaco: arpejos frios e lentos em Mi menor
    'ESPACO': dict(unit=6, loop=True, vol=(8, 7),
                   a='e4:2 b4:2 e5:2 g5:2 fs5:4 e5:4 r:4 c4:2 g4:2 c5:2 e5:2 d5:4 b4:4 r:4 '
                     'a3:2 e4:2 a4:2 c5:2 b4:4 g4:4 r:4 b3:2 fs4:2 b4:2 ds5:2 e5:12 r:4',
                   b='e2:24 c2:24 a1:24 b1:24'),
    # Caapora: a cantiga em menor sobre o tique do Boitata (o tempo passando)
    'CAAPORA': dict(unit=8, loop=True, vol=(9, 7),
                    a='g4:4 e4:4 a4:4 g4:4 d4:8 r:8 g4:4 e4:4 a4:4 as4:4 a4:8 r:8',
                    b='c2:1 r:3 c2:1 r:3 c2:1 r:3 c2:1 r:3 c2:1 r:3 c2:1 r:3 c2:1 r:3 c2:1 r:3 '
                      'c2:1 r:3 c2:1 r:3 c2:1 r:3 c2:1 r:3 c2:1 r:3 c2:1 r:3 c2:1 r:3 c2:1 r:3'),
}

# final: a cantiga em tom maior, mais viva
MUSIC['FINAL'] = dict(unit=7, loop=True, vol=(10, 8),
                      a='g4:4 e4:4 a4:4 g4:4 d5:8 r:4 g4:4 e4:4 a4:4 b4:4 c5:8 r:4 '
                        'e5:4 d5:4 c5:4 a4:4 g4:4 e4:4 d4:4 e4:4 c5:16',
                      b='c3:8 g2:8 f2:8 c3:8 c3:8 g2:8 f2:8 g2:8 c3:8 a2:8 f2:8 g2:8 c3:16')

# ====================================================================== senha
SAVE = [
    ('var', 'ATO', 2), ('var', 'CHAMADO', 1), ('var', 'RECUSA', 1), ('var', 'CONVENCIDA', 1),
    ('var', 'ABAST', 1), ('var', 'BRIEF', 1),
    ('state', 'ARMARIO', 1), ('state', 'JANELA', 1), ('state', 'VARA', 1),
    # itens do ato 1 so ficam com a Dalva ou a Lia (o TATU recusa a caixinha): 2 bits; o apito vai a Lia adulta
    ('owner', 'VARA', 2), ('owner', 'CAIXINHA', 2), ('owner', 'APITO', 3), ('owner', 'BILHETE', 2),
    ('owner', 'CILINDRO', 2), ('owner', 'GALAO', 2),
    ('room', 'DALVA', 4), ('room', 'LIA', 2), ('ego', '', 3),
    # ato 2
    ('var', 'SALTO', 1), ('var', 'HELIO', 1), ('var', 'COMBUST', 1), ('var', 'RUI_FALOU', 1),
    ('var', 'DIARIO_OK', 1), ('var', 'POUSOU', 1), ('var', 'COLHEU', 1), ('var', 'CARTA_PEGA', 1),
    ('var', 'DIARIO_PEGO', 1),
    ('state', 'TATU_BOLA', 1), ('state', 'CORDA', 1), ('state', 'COPA', 1), ('state', 'RUI', 1),
    ('owner', 'CARTA', 3), ('owner', 'DIARIO', 3), ('owner', 'BROCA', 3), ('owner', 'TANQUE', 3),
    ('owner', 'FRASCO', 3), ('owner', 'CABO', 3), ('owner', 'PARAQUEDAS', 3), ('owner', 'ESPOROS', 3),
    ('room', 'TATU', 4),
    # ato 3: as variaveis reaproveitam bits dos atos 1 e 2 (VAR_ALIAS) e sao zeradas no inicio do ato
    ('room', 'LIA2', 5), ('owner', 'FITA', 3), ('owner', 'CRACHA', 3),
    ('state', 'MODULO', 1),
]

# variavel do ato 3 -> variavel dos atos 1/2 que ja nao e lida (mesmo bit da senha). Zeradas em fim_ato2.
VAR_ALIAS = {'MSGS': 'CHAMADO', 'LEU': 'RECUSA', 'SERIE': 'CONVENCIDA', 'VARAL_OK': 'ABAST',
             'CRACHA_OK': 'BRIEF', 'PORTAO': 'RUI_FALOU', 'CANAL': 'DIARIO_OK', 'TOCOU_L': 'POUSOU',
             'TOCOU_D': 'CARTA_PEGA', 'CARREGOU': 'DIARIO_PEGO'}

# salas por onde cada jogavel anda (campos de sala da senha com menos de 5 bits)
SAVE_ROOMS = {
    'LIA': ('QUARTO', 'HANGAR', 'VILA'),
    'DALVA': ('QUARTO', 'HANGAR', 'VILA', 'PLATAFORMA', 'CABINE', 'PORAO', 'BOIA', 'MAIRA', 'GRUTA',
              'CLAREIRA', 'RIO', 'ORVALHEIRA', 'HANGAR2', 'CAMARINHA'),
    'TATU': ('CABINE', 'PORAO', 'BOIA', 'MAIRA', 'GRUTA', 'CLAREIRA', 'RIO', 'ORVALHEIRA', 'CAMARINHA'),
}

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

# ====================================================================== fonte 5x7 (a mesma do Serra Fria e da Festa) + acentos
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
