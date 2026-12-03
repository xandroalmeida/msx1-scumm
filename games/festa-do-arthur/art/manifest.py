"""Imagens das salas geradas pelo Codex (skill imagens-codex) a partir das fotos reais de Itu.

Mesma tecnica da Estacao Kraken: pintura cinematografica SEM pessoas, convertida pelo conversor
'spatial' (screen2.mjs). As pessoas (amigos, mae, tio) sao pixel art feita a mao, carimbada na VRAM
depois da conversao (bitmap.stamp): o pontilhado nunca passa por cima de um rosto.

Cada sala tem uma imagem BASE (fundo: itens ausentes, objetos no estado sem imagem) e VARIACOES (a
mesma sala com objetos em outro estado); o build recorta de cada variacao so o retangulo do objeto.
photos: fotos reais (art/fotos/, fora do Git; creditos em art/FOTOS.md) usadas so na geracao da base.
states: estados dos objetos com imagem; None = ausente (item pego, escondido).
sprites: (x, y, linhas[, {objeto: estado}]) em pixels da sala; x multiplo de 8 (faixas de 8 px limpas).
"""

STYLE = (
    'Detailed cinematic digital painting for a family point-and-click adventure game set in the Brazilian '
    'town of Itu (Sao Paulo state), side view (flat front view, like a theater stage), realistic materials '
    'and warm, soft natural light of a sunny Saturday. It will be converted to the MSX1 palette, so: strong '
    'contrast, big readable shapes, saturated colors (deep blue, cyan sky, green, magenta, red, orange, warm '
    'yellow), neutral grays only for stone and metal; NO desaturated blue-gray surfaces, NO glossy mirror '
    'floors, NO fine noise, NO tiny details, NO text, NO letters, NO logos, NO people (characters are added '
    'later by the game). Where the scene asks for an EMPTY SPOT for a character, leave that area plain and '
    'calm (flat wall or flat sky behind it, nothing standing there). Keep the floor (bottom quarter) clear '
    'and matte so characters can walk. Wide 2:1 landscape.'
)


# ------------------------------------------------------------------ pessoas em pixel art
# letras (bitmap.PIXCOR): K preto, W branco, A cinza, B azul-escuro, L azul-claro, C ciano, G verde,
# d verde-escuro, g verde-claro, r vermelho-escuro, R vermelho, S pele, Y amarelo-escuro, y amarelo-claro,
# M magenta. Cada faixa de 8 px de uma linha usa no maximo 2 cores (o '.' e o fundo, ajustado no carimbo).

def crianca(cabelo='K', estilo='curto', pele='S', camisa='R', baixo='B', shorts=True, sapato='K',
            oculos=False, chapeu=None, oculos_testa=False, pipa=False):
    """amigo de 11 anos, 24x33, de frente. A cabeca ocupa exatamente a faixa do meio (colunas 8-15): ali a
    linha e toda da pessoa e as faixas dos lados tem uma cor so (braco, cabelo), entao o carimbo nunca
    precisa misturar a pessoa com o fundo numa faixa de 3 cores."""
    r = [
        '.........HHHHHH.........',
        '........HHHHHHHH........',
        '........HHHHHHHH........',
        '........HSSSSSSH........',
        '........SSSSSSSS........',
        '........SSKSSKSS........',
        '........SSKSSKSS........',
        '........SSSSSSSS........',
        '........SSSKKSSS........',
        '.........SSSSSS.........',
        '..........SSSS..........',
    ] + ['......TTTTTTTTTTTT......'] * 5 + ['......SSTTTTTTTTSS......'] * 6 + [
        '......SSPPPPPPPPSS......',
        '........PPPPPPPP........',
        '........PPPPPPPP........',
        '........PPP..PPP........',
    ] + (['.........SS..SS.........'] if shorts else ['........PPP..PPP........']) * 5 + [
        '........FFF..FFF........',
        '.......FFFF..FFFF.......',
    ]
    r = [list(x) for x in r]

    def put(y, x, ch):
        r[y][x] = ch
    if estilo == 'cacheado':
        r[0] = list('.......HH.HHHH.HH.......')
        for y in (1, 2, 3, 4):
            put(y, 7, 'H'); put(y, 16, 'H')
    if estilo in ('longo', 'trancas'):
        for y in range(2, 11):
            put(y, 7, 'H'); put(y, 16, 'H')
        for y in range(11, 14 if estilo == 'longo' else 16):
            put(y, 6, 'H'); put(y, 7, 'H'); put(y, 16, 'H'); put(y, 17, 'H')
    if estilo == 'rabo':
        for y in range(6):
            put(y, 16, 'H')
            if y < 4:
                put(y, 17, 'H')
    if chapeu:
        r[0] = list('.........' + chapeu * 6 + '.........')
        r[1] = list('........' + chapeu * 8 + '........')
        r[2] = list('.....' + chapeu * 14 + '.....')
    if oculos_testa:
        r[3] = list('........HCCCCCCH........')
    if oculos:
        r[5] = list('........KKKSSKKK........')
        r[6] = list('........KKKSSKKK........')
    tr = dict(H=cabelo, S=pele, T=camisa, P=baixo, F=sapato)
    out = [''.join(tr.get(c, c) for c in x) for x in r]
    if pipa:   # pipa magenta erguida acima da cabeca, com a linha
        out = ['..........MMMM..........', '.........MMMMMM.........', '........MMMMMMMM........',
               '.........MMMMMM.........', '..........MMMM..........', '...........K............',
               '............K...........', '...........K............'] + out
    return out


MAE = [   # executiva: coque, cabelo nos ombros, blazer azul, blusa branca, saia preta, pasta. 24x49
    '..........KKKK..........',
    '.........KKKKKK.........',
    '..........KKKK..........',
    '.........KKKKKK.........',
    '.......KKKKKKKKKK.......',
    '......KKKKKKKKKKKK......',
    '......KKKSSSSSKKKK......',
    '......KKSSSSSSSSKK......',
    '......KKSSKSSKSSKK......',
    '......KKSSKSSKSSKK......',
    '......KKSSSSSSSSKK......',
    '......KKSSRSSRSSKK......',
    '......KKSSSRRSSSKK......',
    '......KKKSSSSSSKKK......',
    '......KKKKSSSSKKKK......',
    '.....BBBBSSSSSSBBBB.....',
    '....BBBBBBSSSSBBBBBB....',
    '....BBBBBBWWWWBBBBBB....',
    '....BBBBBBBWWBBBBBBB....',
    '....BBBBBBBBBBBBBBBB....',
    '....BBBBBBBBKBBBBBBB....',
    '....BBBBBBBBBBBBBBBB....',
    '....BBBBBBBBKBBBBBBB....',
    '....BBBBBBBBBBBBBBBB....',
    '....BB.BBBBBBBBBB.BB....',
    '....BB..BBBBBBBB..BB....',
    '....BB..KKKKKKKK..BB....',
    '....SS..KKKKKKKK..SS....',
    '....SS..KKKKKKKK..rr....',
    '........KKKKKKKK.rrrrrr.',
    '........KKKKKKKK.rrrrrr.',
    '........KKKKKKKK.rrrrrr.',
    '........KKKKKKKK.rrrrrr.',
    '........KKKKKKKK.rrrrrr.',
    '........KKKKKKKK........',
] + ['.........SS..SS.........'] * 11 + [
    '.........KK..KK.........',
    '........KKK..KKK........',
    '........KKK..KKK........',
]

TIO = [   # o tio da banca, do peito para cima (o balcao esconde o resto). 24x22, cabeca na faixa do meio
    '........AAAAAAAA........',
    '.......AAAAAAAAAA.......',
    '.......ASSSSSSSSA.......',
    '........SSSSSSSS........',
    '........SKSSSSKS........',
    '........SKSSSSKS........',
    '........SSSSSSSS........',
    '........KKKKKKKK........',
    '........SSKKKKSS........',
    '........SSSSSSSS........',
    '.........SSSSSS.........',
    '....WWWWWWWWWWWWWWWW....',
    '...WWWWWWWWWWWWWWWWWW...',
    '..WWWWWWWWWWWWWWWWWWWW..',
] + ['.WWWWWWWWWWWWWWWWWWWWWW.'] * 8


ANNE = crianca(cabelo='K', estilo='longo', camisa='M', baixo='B')
ANNE_PIPA = crianca(cabelo='K', estilo='longo', camisa='M', baixo='B', pipa=True)
HELENA = crianca(cabelo='K', estilo='trancas', camisa='W', baixo='B', oculos=True)
GUSTAVO = crianca(cabelo='K', camisa='G', baixo='Y', oculos_testa=True)
LORENA = crianca(cabelo='Y', estilo='rabo', camisa='g', baixo='g')
RODRIGUES = crianca(cabelo='K', camisa='R', baixo='B', shorts=False)
DANIEL = crianca(cabelo='Y', camisa='Y', baixo='d', chapeu='r')
RAUL = crianca(cabelo='K', estilo='cacheado', pele='r', camisa='C', baixo='B', shorts=False)
SBRISSA = crianca(cabelo='Y', estilo='longo', camisa='C', baixo='M')
BERNARDES = crianca(cabelo='K', pele='r', camisa='R', baixo='W', sapato='W')


VARA = ['...YY...'] + (['...YY...'] * 7 + ['..dddd..']) * 10 + ['...YY...'] * 6   # bambu, 8x87

BOLA = [   # bola murcha, 16x9
    '....KKKKKKKK....',
    '..KKWWWWWWWWKK..',
    '.KWWWWKKWWWWWWK.',
    'KWWWWKKKKWWWWWWK',
    'KWWWWWKKWWWWKKWK',
    'KWWWWWWWWWWKKKWK',
    '.KWWWWWWWWWWWWK.',
    '..KKKKKKKKKKKK..',
    '................',
]


def pe(x, y_pes, rows, cond=None):
    """sprite com os pes na linha y_pes."""
    s = (x, y_pes - len(rows), rows)
    return s + (cond,) if cond else s


ROOMS = {
    'QUARTO': dict(
        desc='The bedroom of an 11-year-old Brazilian boy who loves rock, cozy and a bit messy. Blue painted '
             'walls, wooden floor. Left: cream wooden door to the garage. Right of the door: a BLACK electric '
             'guitar standing upright on a guitar stand, plugged by a cable into a small black cube guitar '
             'amplifier on the floor next to it (amp off). Center-left: a wooden single bed with a green '
             'blanket and a white pillow, with a big DARK EMPTY GAP under the bed; a window with blue sky above '
             'the bed. Center-right: a small wooden desk with a CLOSED drawer and a desktop computer on it '
             '(monitor with a blue screen, keyboard); on the wall above the desk a paper wall calendar with a '
             'red header and one date circled in red, and a wall shelf with a pink piggy bank. Right: a tall '
             'wooden wardrobe standing on short feet, with a dark low gap under it.',
        base={'LOPER_CAMA': None, 'GAVETA': 0, 'CONVITES': None, 'COFRINHO': 0, 'MOEDA': None},
        variants=[
            ('alt', 'Three changes, each in its own place: (1) on the wooden floor right in front of the bed, a small '
                    'black French bulldog with bat ears is sleeping on its back, belly up, paws in the air; (2) the '
                    'desk drawer is pulled OPEN and holds a small stack of colorful party invitation envelopes '
                    '(pink and yellow); (3) in the dark gap under the wardrobe a single shiny gold coin glints.',
             {'LOPER_CAMA': 0, 'GAVETA': 1, 'CONVITES': 1, 'MOEDA': 1}),
            ('vazia', 'The desk drawer is pulled OPEN and is EMPTY (nothing inside).',
             {'GAVETA': 1, 'CONVITES': None}),
        ]),
    'GARAGEM': dict(
        desc='The garage of a simple Brazilian family house, bright and tidy. Cream painted walls, matte gray '
             'cement floor. Left: green door into the house. Then a low wooden shelf with a pile of brown '
             'cardboard moving boxes stacked in front of it (a dark low gap under the shelf, behind the '
             'boxes). Center: a tall blue metal cabinet with two CLOSED doors. Center-right: an open doorway to '
             'the kitchen, its inside a PLAIN bright white wall, EMPTY SPOT for a character. Right: the garage '
             'door half open showing a sunny street with green grass; in front of it, a red kid\'s bicycle with '
             'a wicker basket on the handlebar, its front tire visibly FLAT (squashed against the floor).',
        sprites=[pe(160, 97, MAE)],
        base={'ARMARIO_G': 0, 'CAPACETE': None, 'GUIA': None, 'BICICLETA': 0},
        variants=[
            ('aberto', 'The blue metal cabinet has both doors swung OPEN; inside, on the shelves: a red bicycle '
                       'helmet (left) and a green dog leash hanging from a hook (right).',
             {'ARMARIO_G': 1, 'CAPACETE': 1, 'GUIA': 1}),
            ('vazio', 'The blue metal cabinet has both doors swung OPEN and its shelves are EMPTY.',
             {'ARMARIO_G': 1, 'CAPACETE': None, 'GUIA': None}),
            ('cheia', 'The FRONT tire of the red bicycle is now fully INFLATED and perfectly round, exactly like '
                      'the back tire.',
             {'BICICLETA': 1}),
        ]),
    'MAPA': dict(
        desc='A charming illustrated top-down town map of Itu for a kids\' game, like a painted board game: '
             'green grass, cream streets, a blue river at the top right. Six big landmark icons drawn as small '
             '3D buildings: bottom-left a little family house with a red roof; top-left a gray-beige rock '
             'wall with horizontal stripes (geological park); center a yellow colonial baroque church with a '
             'bell tower on a town square; top-right a plaza with a giant pink telephone booth and giant '
             'objects; right a red brick old railway station with a green locomotive; bottom-right a small '
             'football stadium with red and white stands and a green pitch. A light sandy road runs along the '
             'whole bottom strip. No text, no labels.',
        base={},
        variants=[]),
    'TITULO': dict(
        desc='Title screen: the main square of Itu at golden sunset. Center: the yellow and white colonial '
             'baroque church (Igreja Matriz de Nossa Senhora da Candelaria) with its single bell tower, '
             'exactly as in the photos. Right: Itu\'s famous GIANT public telephone booth (a huge green '
             'acrylic shell shaped like a classic Brazilian "orelhao", on a tall blue pole, without any logo), '
             'with colorful party balloons tied to it. Low white colonial houses with terracotta roofs on '
             'both sides, palm and tropical trees, warm orange sky. No people, no text.',
        photos=['fotos/matriz_1.jpg', 'fotos/matriz_3.jpg', 'fotos/orelhao_2.jpg'],
        base={},
        variants=[]),

    'PRACA': dict(
        desc='Praca da Matriz in Itu on a sunny Saturday morning, seen from the square. Far left: the white colonial '
             'two-storey mansion of the Republican Museum (Museu Republicano) with a big dark red wooden door at '
             'ground level and blue-framed windows. Center-left: the yellow and white baroque Igreja Matriz de Nossa '
             'Senhora da Candelaria with its central bell tower, exactly as in the photos, and at the foot of its '
             'steps a small BRONZE PLAQUE on a stone base. Right: Itu\'s famous GIANT public telephone (a huge green '
             'acrylic shell shaped like a classic Brazilian "orelhao" on a tall blue pole, no logo) with a MAGENTA '
             'KITE stuck at the very top of it, its tail hanging. Far right: the GIANT traffic light of Itu (tall '
             'black, with red, yellow and green lights) and a street going down to the right. Between the church '
             'and the giant phone: an EMPTY SPOT for a character, with plain cyan sky behind it. Bottom-left on '
             'the gray stone pavement: a red kid\'s bicycle with a wicker basket, parked. Gray stone square floor '
             'in the bottom quarter.',
        photos=['fotos/matriz_1.jpg', 'fotos/orelhao_2.jpg', 'fotos/semaforo_1.jpg', 'fotos/republicano_1.jpg'],
        sprites=[pe(152, 102, ANNE, {'ANNE': 0}), pe(152, 102, ANNE_PIPA, {'ANNE': 1})],
        base={'PIPA': 0, 'ANNE': 0},
        variants=[
            ('solta', 'The magenta kite is NO LONGER on top of the giant phone: the top of the green shell is clean, '
                      'nothing hanging from it.',
             {'PIPA': 1, 'ANNE': 1}),
        ]),
    'REPUBLICANO': dict(
        desc='Inside the Republican Museum of Itu: a high-ceilinged 19th-century colonial mansion room with '
             'cream walls, dark red wooden floor and a dark wood door on the left. Left-center on the wall: a big '
             'framed historical oil painting of men in 1870s suits around a table (no text). Below it: a glass '
             'display case with old quill pens and documents. Center-right: a small wooden study table with an '
             'open old book, and next to it an EMPTY SPOT for a character in front of a plain cream wall. Right: '
             'a tall dark wood bookcase full of old books.',
        photos=['fotos/republicano_2.jpg'],
        sprites=[pe(152, 97, HELENA)],
        base={},
        variants=[]),
    'ENERGIA': dict(
        desc='Inside the Museum of Energy of Itu (Museu da Energia), an old two-storey townhouse room with white '
             'walls, a dark yellow wooden floor and a dark red door on the left. Center-left: an old cast-iron '
             'hand-crank electric generator on a wooden stand, with a big black crank handle, connected by a wire '
             'up to a single old light bulb hanging from the ceiling (the bulb is OFF, gray). Center-right: an '
             'EMPTY SPOT for a character in front of the plain white wall. Right: a big antique green turbine and '
             'gauges of a small old hydroelectric plant.',
        photos=['fotos/energia_1.jpg', 'fotos/energia_2.jpg'],
        sprites=[pe(136, 102, GUSTAVO)],
        base={'LAMPADA': 0},
        variants=[
            ('acesa', 'The old light bulb hanging from the ceiling is now ON: big, bright light yellow and white '
                      'with a strong glow around it.',
             {'LAMPADA': 1}),
        ]),
    'BOMJESUS': dict(
        desc='Largo do Bom Jesus in Itu on a sunny day: a small square with gray stone pavement. Far left: a '
             'white colonial house corner. Center-left: the white and yellow colonial Igreja do Bom Jesus with '
             'its towers, exactly as in the photos, with a big dark blue door. Center: a flock of gray pigeons on '
             'the pavement. Center-right: an EMPTY SPOT for a character, with plain wall or sky behind it. Right: '
             'a two-storey light yellow colonial townhouse with a dark red door (the Museum of Energy). Far right: '
             'a white house corner and the street going on.',
        photos=['fotos/bomjesus_1.jpg', 'fotos/bomjesus_2.jpg'],
        sprites=[pe(168, 102, LORENA)],
        base={},
        variants=[]),
    'MERCADO': dict(
        desc='Inside the Municipal Market of Itu (Mercado Municipal): an old market hall with light yellow walls, '
             'dark red beams and a gray floor. Far left: a big arched doorway to the street. Center-left: a '
             'pastry stall (pastel) with a dark red counter (top of the counter at about 45% of the image height) '
             'and a red awning; behind the counter, a plain light yellow wall: EMPTY SPOT for the stall owner; on '
             'the counter a GIANT golden pastel as big as a brick. Center: an EMPTY SPOT for a character in front '
             'of the plain wall. Right: a fruit stall with green crates of red and yellow fruits.',
        photos=['fotos/mercado_1.jpg', 'fotos/mercado_2.jpg'],
        sprites=[pe(64, 58, TIO), pe(136, 102, RODRIGUES), pe(176, 96, VARA, {'VARA': 0})],
        base={'VARA': None},
        variants=[
            ('vara', 'Nothing changes (identical image: the pole is stamped as pixel art).', {'VARA': 0}),
        ]),
    'VARVITO': dict(
        desc='The Varvito Geological Park in Itu: a tall rock wall of varvite made of many thin horizontal '
             'layers in gray, white, cream and light brown, filling the top half of the image, exactly as in the '
             'photos. In front of it on the left a small dark blue lake; green grass and a sandy light yellow '
             'path along the bottom. Center-right in front of the rock: an EMPTY SPOT for a character. Right: '
             'a red kid\'s bicycle with a wicker basket, parked on the path.',
        photos=['fotos/varvito_1.jpg', 'fotos/varvito_2.jpg'],
        sprites=[pe(160, 102, DANIEL)],
        base={},
        variants=[]),
    'ESTACAO': dict(
        desc='The old railway station of Itu on a sunny day: left, the dark red brick station building with '
             'white trims and arched windows, exactly as in the photos; a gray platform runs across. Center and '
             'right: the GREEN vintage steam locomotive of the Trem Republicano standing on the track, black '
             'wheels, chimney. A light yellow ground in the bottom quarter. Left in front of the station: an '
             'EMPTY SPOT for a character. Far left bottom: a red kid\'s bicycle with a wicker basket.',
        photos=['fotos/estacao_1.jpg', 'fotos/estacao_2.jpg'],
        sprites=[pe(48, 102, RAUL)],
        base={},
        variants=[]),
    'EXAGEROS': dict(
        desc='A small playful square in Itu, the "city of exaggerations", full of GIANT everyday objects on a '
             'green lawn with a gray path: left, a GIANT dark red wooden chair (as tall as a house) with a dark '
             'empty shadow under its seat; center, a GIANT yellow pencil standing upright on its tip; right, a '
             'GIANT dark red park bench. On the path below the pencil: a small white folded paper note. Far '
             'right: a red kid\'s bicycle with a wicker basket. Sunny cyan sky with white clouds.',
        sprites=[pe(40, 102, SBRISSA, {'SBRISSA': 1})],
        base={'SBRISSA': None},
        variants=[              # exageros_achada.jpg = copia da base: a Sbrissa e carimbada, nada muda no fundo
            ('achada', 'Nothing changes (identical image).', {'SBRISSA': 1}),
        ]),
    'ESTADIO': dict(
        desc='In front of the Ituano football stadium in Itu on a sunny day (no club crest, no letters): a long '
             'white and red stadium wall with floodlight towers behind it. Left: a big gray metal bar GATE, '
             'closed, with a dark gap under it. Right of the gate: an EMPTY SPOT for a character in front of the '
             'plain wall. Right: a red kid\'s bicycle with a wicker basket. Gray sidewalk in the bottom quarter.',
        photos=['fotos/estadio_1.jpg', 'fotos/estadio_2.jpg'],
        sprites=[pe(144, 102, BERNARDES), pe(56, 116, BOLA, {'BOLA': 0})],
        base={'BOLA': None},
        variants=[
            ('bola', 'Nothing changes (identical image: the ball is stamped as pixel art).', {'BOLA': 0}),
        ]),
    'FESTA': dict(
        desc='Final screen: a happy birthday party in the backyard of a Brazilian family house on Sunday. Plain '
             'light yellow wall with colorful paper bunting and balloons near the top. Center (only the middle '
             'quarter of the width): a small table with a white tablecloth, its top at about 56% of the image '
             'height, with a big chocolate birthday cake with candles. Both sides of the table: EMPTY SPACE in '
             'front of the plain wall (the guests are added by the game). Gray floor in the bottom quarter.',
        sprites=[pe(0, 100, HELENA), pe(24, 100, GUSTAVO), pe(48, 100, LORENA), pe(72, 100, RODRIGUES),
                 pe(160, 100, DANIEL), pe(184, 100, RAUL), pe(208, 100, SBRISSA), pe(232, 100, BERNARDES),
                 pe(96, 72, ANNE_PIPA[:30])],
        base={},
        variants=[]),
}
