"""Joga A Festa do Arthur na ROM real (ato 1: quarto, garagem, mapa). Funcoes em test/harness.py."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'test'))
from harness import *  # noqa: F401,F403


def ser(nome):
    for _ in range(3):
        if ego_name() == nome:
            break
        trocar()
        idle()
    check(ego_name() == nome, f'controlando {nome}')


def ate_sala(sala, limite=900):
    for _ in range(limite):
        msx.run_frames(1)
        if room() == ROOM[sala] and not actor(ego_name(), 'walking'):
            break
    msx.run_frames(3)
    skip_cutscene(); idle()
    check(room() == ROOM[sala], f'chegou em {sala}')


print('== menu e ajuda', flush=True)
title_menu(help_pages=('HISTÓRIA', 'COMANDOS'))
f0 = msx.frame
wait_msg('SÁBADO'); shot('abertura')
skip_cutscene(); idle()
check(ego_name() == 'ARTHUR' and room() == ROOM['QUARTO'], 'comeca com o Arthur no quarto')
msx.run_frames(120)
vols = [r[8] & 15 for r in psg_since(msx.frame - 120)]
check(0 < max(vols) <= 6, f'musica do jogo discreta (volume max {max(vols)})')
shot('quarto')

print('== quarto: convites, Loper, moeda', flush=True)
do('OLHAR', 'CALENDARIO', expect='CIRCULADO'); idle()
do('LER', 'COMPUTADOR', expect='GRUPO'); skip_cutscene(); idle()
trocar()
check(ego_name() == 'ARTHUR' and 'DORMINDO' in msg(), f'Loper dormindo: TROCAR avisa ("{msg()}")')
idle()
do('ABRIR', 'GAVETA', expect='ABERTA'); idle(); shot('gaveta')
check(state('GAVETA') == 1 and state('CONVITES') == 1, 'gaveta aberta com os convites')
do('PEGAR', 'CONVITES', expect='NOVE'); idle()
check(owner('CONVITES') == ACT['ARTHUR'] and var('CONV') == 1, 'nove convites com o Arthur')
do('FECHAR', 'GAVETA', expect='CONHECE'); idle()
do('USAR', 'COFRINHO', expect='ROLOU'); idle(); shot('moeda')
check(state('MOEDA') == 1, 'moeda embaixo do guarda-roupa')
do('PEGAR', 'MOEDA', expect='FOCINHO'); idle()
do('USAR', 'GUITARRA', expect='NINGUÉM'); idle()
do('LIGAR', 'AMPLI', expect='LIGADO'); idle()
do('USAR', 'GUITARRA', expect='ACORDE'); skip_cutscene(); idle(); shot('loper_acorda')
check(var('LOPER_ON') == 1 and actor('LOPER', 'room') == ROOM['QUARTO'], 'Loper acordou')
ser('LOPER')
do('PEGAR', 'MOEDA', expect='BOCA'); idle()
check(owner('MOEDA') == ACT['LOPER'], 'Loper pegou a moeda')
do('DAR', 'ARTHUR', with_item='MOEDA'); idle()
check(owner('MOEDA') == ACT['ARTHUR'], 'Loper deu a moeda ao Arthur')
go('PORTA_Q', 'GARAGEM')

print('== garagem: bomba, capacete, guia, bicicleta', flush=True)
do('OLHAR', 'CAIXAS', expect='BOMBA'); idle()
check(owner('BOMBA') == ACT['LOPER'], 'Loper achou a bomba atras das caixas')
ser('ARTHUR')
go('PORTA_Q', 'GARAGEM')
shot('garagem')
do('OLHAR', 'BICICLETA', expect='MURCHO'); idle()
do('FALAR', 'MAE', expect='CAPACETE'); skip_cutscene(); idle()
ser('LOPER')
do('DAR', 'ARTHUR', with_item='BOMBA'); idle()
check(owner('BOMBA') == ACT['ARTHUR'], 'bomba com o Arthur')
ser('ARTHUR')
do('USAR', 'BICICLETA', with_item='BOMBA', expect='CHEIO'); idle()
check(var('PNEU') == 1 and state('BICICLETA') == 1, 'pneu cheio')
shot('pneu_cheio')
do('USAR', 'BICICLETA', expect='CAPACETE'); idle()
do('ABRIR', 'ARMARIO_G'); idle(); shot('armario')
check(state('ARMARIO_G') == 1, 'armario aberto')
do('PEGAR', 'CAPACETE', expect='CABEÇA'); skip_cutscene(); idle()
do('USAR', 'BICICLETA', expect='GUIA'); idle()
do('PEGAR', 'GUIA', expect='COLEIRA'); skip_cutscene(); idle()
shot('armario_vazio')
check(var('CAPACETE_OK') == 1 and var('GUIA_OK') == 1, 'capacete e guia ok')

print('== senha antes de sair', flush=True)
password = read_password()
snapshot = save_snapshot()
nchar = (8 + sum(b for _, _, b in SAVE) + 4) // 5
check(len(password) == nchar, f'senha de {nchar} caracteres: {password}')
msx.poke('msg_timer', 0); msx.run_frames(2)

print('== mapa', flush=True)
do('USAR', 'BICICLETA', expect='BOLO')
ate_sala('MAPA'); shot('mapa')
check(actor('LOPER', 'room') == ROOM['MAPA'] and var('ATO') == 1, 'Arthur e Loper no mapa')
do('ANDAR', 'M_CASA')
ate_sala('GARAGEM')
check(actor('LOPER', 'room') == ROOM['GARAGEM'], 'os dois voltaram para casa')

print('== senha', flush=True)
type_password(password)
check('CARREGADO' in msg(), f'senha aceita ("{msg()}")')
check(save_snapshot() == snapshot, 'estado restaurado pela senha')
idle()
shot('senha')
do('USAR', 'BICICLETA', expect='BOLO')
ate_sala('MAPA')


def entregar(amigo, faltam):
    do('DAR', amigo, with_item='CONVITES')
    seen = []
    for _ in range(1500):
        msx.run_frames(1)
        if msg() and (not seen or seen[-1] != msg()):
            seen.append(msg())
        if faltam in msg():
            break
    check(faltam in msg(), f'convite para {amigo}: {seen}')
    idle()


def viajar(icone, sala):
    do('ANDAR', icone)
    ate_sala(sala)
    check(actor('LOPER', 'room') == ROOM[sala], f'Loper junto em {sala}')


def pedalar(bike):
    do('ANDAR', bike)
    ate_sala('MAPA')


print('== ato 2: centro (praca, museus, Bom Jesus, mercado)', flush=True)
viajar('M_CENTRO', 'PRACA'); shot('praca')
do('FALAR', 'ANNE', expect='ORELHÃO'); idle()
do('PEGAR', 'PIPA', expect='COMPRIDA'); idle()
do('LER', 'PLACA', expect='1873'); idle()
check(var('DATA') == 1, 'leu a data na placa')
ser('LOPER')
do('ANDAR', 'P_REP', expect='CACHORRO'); idle()
check(room() == ROOM['PRACA'], 'o Loper nao entra no museu')
ser('ARTHUR')
go('P_REP', 'REPUBLICANO'); shot('republicano')
do('OLHAR', 'VITRINE', expect='BIGODE'); idle()
do('FALAR', 'HELENA', expect='1873'); skip_cutscene(); idle()
check(owner('LUPA') == ACT['ARTHUR'] and var('F_HELENA') == 1, 'Helena deu a lupa')
entregar('HELENA', 'FALTAM 8')
go('SAIDA_R', 'PRACA')
go('R_BOMJESUS', 'BOMJESUS'); shot('bomjesus')
do('FALAR', 'LORENA', expect='MILHO'); skip_cutscene(); idle()
go('P_ENERGIA', 'ENERGIA'); shot('energia')
do('FALAR', 'GUSTAVO', expect='MANIVELA'); idle()
do('USAR', 'MANIVELA', expect='VRRR'); skip_cutscene(); idle(); shot('energia_acesa')
check(state('LAMPADA') == 1 and owner('PILHAS') == ACT['ARTHUR'], 'lampada acesa e pilhas')
entregar('GUSTAVO', 'FALTAM 7')
go('SAIDA_E', 'BOMJESUS')
go('R_MERCADO', 'MERCADO'); shot('mercado')
do('PEGAR', 'VARA', expect='GRAÇA'); idle()
do('DAR', 'TIO', with_item='MOEDA', expect='PASTEL'); skip_cutscene(); idle()
check(owner('MILHO') == ACT['ARTHUR'] and var('F_ROD') == 1, 'pastel pago, milho na mao')
do('PEGAR', 'VARA', expect='BAMBU'); idle()
check(owner('VARA') == ACT['ARTHUR'], 'vara de bambu')
entregar('RODRIGUES', 'FALTAM 6')
go('R_BJ', 'BOMJESUS')
do('USAR', 'POMBOS', with_item='MILHO', expect='POMBOS'); skip_cutscene(); idle()
check(var('F_LORENA') == 1, 'pombos alimentados')
entregar('LORENA', 'FALTAM 5')
go('R_PRACA', 'PRACA')
do('USAR', 'PIPA', with_item='VARA', expect='SOLTOU'); skip_cutscene(); idle(); shot('praca_solta')
check(state('PIPA') == 1 and state('ANNE') == 1, 'pipa solta')
entregar('ANNE', 'FALTAM 4')
pedalar('BIKE_P')

print('== ato 2: varvito, estacao, exageros, estadio', flush=True)
viajar('M_VARVITO', 'VARVITO'); shot('varvito')
do('FALAR', 'DANIEL', expect='GELEIRA'); idle()
do('USAR', 'ROCHA', with_item='LUPA', expect='GELEIRA'); skip_cutscene(); idle()
entregar('DANIEL', 'FALTAM 3')
pedalar('BIKE_V')
viajar('M_ESTACAO', 'ESTACAO'); shot('estacao')
do('DAR', 'RAUL', with_item='PILHAS'); skip_cutscene(); idle()
check(var('F_RAUL') == 1, 'foto do trem')
entregar('RAUL', 'FALTAM 2')
pedalar('BIKE_ES')
viajar('M_EXAGEROS', 'EXAGEROS'); shot('exageros')
do('LER', 'BILHETE', expect='FARO'); idle()
do('FALAR', 'CADEIRA', expect='NÃO RESPONDE'); idle()
ser('LOPER')
do('OLHAR', 'LAPIS', expect='TINTA'); idle()
do('OLHAR', 'CADEIRA', expect='RABO'); idle()
ser('ARTHUR')
do('FALAR', 'CADEIRA', expect='ACHEI'); skip_cutscene(); idle(); shot('sbrissa')
check(state('SBRISSA') == 1, 'Sbrissa achada')
entregar('SBRISSA', 'FALTA SÓ 1')
pedalar('BIKE_X')

print('== senha no ato 2', flush=True)
password2 = read_password()
snapshot2 = save_snapshot()
msx.poke('msg_timer', 0); msx.run_frames(2)

viajar('M_ESTADIO', 'ESTADIO'); shot('estadio')
do('FALAR', 'BERNARDES', expect='BOLA'); idle()
do('PEGAR', 'BOLA', expect='BRAÇO'); idle()
ser('LOPER')
do('PEGAR', 'BOLA', expect='BABADA'); idle()
do('DAR', 'ARTHUR', with_item='BOLA'); idle()
ser('ARTHUR')
do('DAR', 'BERNARDES', with_item='BOLA', expect='MURCHA'); idle()
do('USAR', 'BOLA', with_item='BOMBA', expect='BOLA CHEIA'); idle()
do('DAR', 'BERNARDES', with_item='BOLA'); skip_cutscene(); idle()
check(var('F_BER') == 1, 'gol do Bernardes')

print('== ato 3: a festa', flush=True)
do('DAR', 'BERNARDES', with_item='CONVITES')
for _ in range(4000):
    msx.run_frames(1)
    if room() == ROOM['FESTA']:
        break
check(room() == ROOM['FESTA'] and var('CONV') == 10, 'nove convites entregues, festa')
wait_msg('DOMINGO')
f1 = msx.frame
wait_msg('PARABÉNS'); shot('festa')
wait_msg('FIM')
check(var('ATO') == 3, 'ato 3')

print('== senha do ato 2 em jogo novo', flush=True)
type_password(password2)
check('CARREGADO' in msg(), f'senha 2 aceita ("{msg()}")')
check(save_snapshot() == snapshot2, 'estado do ato 2 restaurado')

finish()
