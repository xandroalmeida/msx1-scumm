"""Pessoas pintadas nas salas (NPCs que nao sao atores): pixel art carimbada na VRAM depois da conversao
(bitmap.stamp), sem pontilhado. Usado pelo game.py e pelo art/manifest.py.

Letras (bitmap.PIXCOR): K preto, W branco, A cinza, B azul-escuro, L azul-claro, C ciano, G verde,
d verde-escuro, g verde-claro, r vermelho-escuro, R vermelho, S pele, Y amarelo-escuro, y amarelo-claro,
M magenta; '.' = fundo. Regra: em cada faixa de 8 px de uma linha, no maximo 2 cores contando o fundo.
Por isso a cabeca e o tronco ocupam exatamente a faixa do meio (colunas 8-15) e as faixas dos lados
tem uma cor so (braco, cabelo, saia). Escala: adulto ~33 px, como os sprites. x do carimbo sempre multiplo de 8.
"""


def _check(nome, rows):
    w = len(rows[0])
    for j, r in enumerate(rows):
        if len(r) != w:
            raise ValueError(f'{nome}: linha {j} com largura {len(r)} != {w}')
        for b in range(0, w, 8):
            cores = set(r[b:b + 8])
            if len(cores) > 2:
                raise ValueError(f'{nome}: linha {j}, faixa {b}: {cores}')
    return rows


def _tr(rows, **cores):
    return [''.join(cores.get(c, c) for c in r) for r in rows]


# Vo Zefa, sentada no banco da igreja, abanando um leque. 24x34
ZEFA = _check('ZEFA', _tr([
    '..........HHHH..........',
    '.........HHHHHH.........',
    '........HHHHHHHH........',
    '........HSSSSSSH........',
    '........SSSSSSSS........',
    '........SKKSSKKS........',
    '........SSSSSSSS........',
    '........SSSSSSSS........',
    '........SSSKKSSS........',
    '.........SSSSSS.........',
    '..........SSSS..........',
    '......VVVVVVVVVVVV......',
    '......VVVVVVVVVVVV......',
    '......VVVVVVVVVVVV......',
    '......SSVVVVVVVVSS......',
    '......SSVVVVVVVVSS......',
    '......SSVVVVVVVVSS......',
    '......SSVVVVVVVVSS......',
    '......VVVVVVVVVVVV......',
    '.....VVVVVVVVVVVVVVV....',
    '.....VVVVVVVVVVVVVVV....',
    '.....VVVVVVVVVVVVVVV....',
    '........VVVVVVVV........',
    '.........SS..SS.........',
    '.........SS..SS.........',
    '.........SS..SS.........',
    '.........SS..SS.........',
    '.........SS..SS.........',
    '........KKK..KKK........',
], H='W', V='M'))

# Ze da Bomba, frentista do quiosque Ferrao: bone e camisa vermelhos, do peito para cima. 24x22
ZE = _check('ZE', _tr([
    '........RRRRRRRR........',
    '.......RRRRRRRRRR.......',
    '........RRRRRRRRRR......',
    '........KSSSSSSK........',
    '........SSSSSSSS........',
    '........SSKSSKSS........',
    '........SSKSSKSS........',
    '........SSSSSSSS........',
    '........SKKKKKKS........',
    '........SSSKKSSS........',
    '.........SSSSSS.........',
    '..........SSSS..........',
    '......RRRRRRRRRRRR......',
    '......RRRyyRRRRRRR......',
    '......RRRRRRRRRRRR......',
    '......RRRRRRRRRRRR......',
    '......SSRRRRRRRRSS......',
    '......SSRRRRRRRRSS......',
    '......SSRRRRRRRRSS......',
]))

# Dra. Celeste, diretora da Agencia Cruzeiro: cabelo grisalho preso, jaleco branco, calca azul. 24x33
CELESTE = _check('CELESTE', _tr([
    '..........AAAA..........',
    '.........AAAAAA.........',
    '........AAAAAAAA........',
    '........ASSSSSSA........',
    '........SSKSSKSS........',
    '........SSSSSSSS........',
    '........SSSRRSSS........',
    '.........SSSSSS.........',
    '..........SSSS..........',
    '.....WWWWWWWWWWWWWW.....',
    '.....WWWWWWCCWWWWWW.....',
    '.....WWWWWWCCWWWWWW.....',
    '.....WWWWWWWWWWWWWW.....',
    '.....WWWWWWWWWWWWWW.....',
    '.....WWWWWWWWWWWWWW.....',
    '.....SSSWWWWWWWWSSS.....',
    '.....SSSWWWWWWWWSSS.....',
    '.......WWWWWWWWWW.......',
    '.......BBBBBBBBBB.......',
] + ['.......BBBB.BBBB........'] * 12 + [
    '......KKKKK.KKKKK.......',
    '......KKKKK.KKKKK.......',
]))

# Otavio Ferrao em holograma: tudo ciano, terno e sorriso largo. 24x33
FERRAO_HOLO = _check('FERRAO_HOLO', _tr([
    '........CCCCCCCC........',
    '.......CCCCCCCCCC.......',
    '........CLLLLLLC........',
    '........LLKLLKLL........',
    '........LLLLLLLL........',
    '........LWWWWWWL........',
    '........LLWWWWLL........',
    '.........LLLLLL.........',
    '.....CCCCCCCCCCCCCC.....',
    '.....CCCCCCWWCCCCCC.....',
    '.....CCCCCCWWCCCCCC.....',
    '.....CCCCCCWWCCCCCC.....',
    '.....CCCCCCCCCCCCCC.....',
    '.....CCCCCCCCCCCCCC.....',
    '.....LLLCCCCCCCCLLL.....',
    '.....LLLCCCCCCCCLLL.....',
    '.......CCCCCCCCCC.......',
] + ['.......CCCC.CCCC........'] * 13 + [
    '......CCCCC.CCCCC.......',
    '....LLLLLLLLLLLLLLLL....',
    '...LLLLLLLLLLLLLLLLLL...',
]))


def pe(x, y, rows, cond=None):
    """carimbo com os pes (ultima linha) em y: x, y em pixels da sala."""
    t = (x, y - len(rows), rows)
    return t + (cond,) if cond else t


# Rui Tavares, da JACI-1: cabelo e barba grisalhos, macacao vermelho de astronauta antigo, barba, caneca de cafe. 24x33
RUI = _check('RUI', _tr([
    '........AAAAAAAA........',
    '.......AAAAAAAAAA.......',
    '........ASSSSSSA........',
    '........SSASSASS........',
    '........SSSSSSSS........',
    '........SAAAAAAS........',
    '........AAASSAAA........',
    '.........AAAAAA.........',
    '.....RRRRRRRRRRRRRR.....',
    '.....RRRRRWWRRRRRRR.....',
    '.....RRRRRWWRRRRRRR.....',
    '.....RRRRRRRRRRRRRR.....',
    '.....RRRRRRRRRRRRRR.....',
    '.....RRRRRRRRRRRRRR.....',
    '.....SSSRRRRRRRRSSS.....',
    '.....SSSRRRRRRRRSSS.....',
    '.......AAAAAAAAAA.......',
    '.......RRRRRRRRRR.......',
] + ['.......RRRR.RRRR........'] * 13 + [
    '......KKKKK.KKKKK.......',
    '......KKKKK.KKKKK.......',
]))

# o TATU enrolado em bola no porao. 16x14
TATU_BOLA = _check('TATU_BOLA', [
    '....AAAAAAAA....',
    '..AAAAAAAAAAAA..',
    '.AAAAAAAAAAAAAA.',
    'AKAAAKAAAAKAAAKA',
    'AAAAAAAAAAAAAAAA',
    'AAKAAAAKAAAAKAAA',
    'AAAAAAAAAAAAAAAA',
    'AKAAAKAAAAKAAAKA',
    'AAAAAAAAAAAAAAAA',
    'AAKAAAAKAAAAKAAA',
    'AAAAAAAAAAAAAAAA',
    '.AAAAAAAAAAAAAA.',
    '..AAAAAAAAAAAA..',
    '....AAAAAAAA....',
])

# Ze da Bomba aos 60 e tantos (2114): cabelo e bigode brancos, farda azul-escura de vigia. 24x33
ZE_VELHO = _check('ZE_VELHO', _tr([
    '........WWWWWWWW........',
    '.......WWWWWWWWWW.......',
    '........WSSSSSSW........',
    '........SSKSSKSS........',
    '........SSSSSSSS........',
    '........SWWWWWWS........',
    '........SSSSSSSS........',
    '.........SSSSSS.........',
    '.....BBBBBBBBBBBBBB.....',
    '.....BBBBBBYYBBBBBB.....',
    '.....BBBBBBBBBBBBBB.....',
    '.....BBBBBBBBBBBBBB.....',
    '.....BBBBBBBBBBBBBB.....',
    '.....BBBBBBBBBBBBBB.....',
    '.....SSSBBBBBBBBSSS.....',
    '.....SSSBBBBBBBBSSS.....',
    '.......KKKKKKKKKK.......',
    '.......BBBBBBBBBB.......',
] + ['.......BBBB.BBBB........'] * 13 + [
    '......KKKKK.KKKKK.......',
    '......KKKKK.KKKKK.......',
]))

# carimbos por sala (game.py e art/manifest.py usam a mesma lista)
SPRITES = {
    'VILA': [pe(72, 104, ZEFA), pe(184, 70, ZE)],
    'PLATAFORMA': [pe(64, 104, CELESTE), pe(104, 84, FERRAO_HOLO)],
    'PORAO': [pe(48, 104, TATU_BOLA, {'TATU_BOLA': 0})],
    'CLAREIRA': [pe(160, 104, RUI, {'RUI': 0})],
    'VILA2': [pe(112, 104, FERRAO_HOLO)],
    'CONTROLE': [pe(208, 104, ZE_VELHO, {'ZE2': 0})],
}
