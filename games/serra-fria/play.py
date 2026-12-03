"""Joga Serra Fria do inicio ao fim na ROM real (Z80 + TMS9918 + ASCII16 emulados): solucao completa,
Seu Arlindo, som no PSG, atalhos de teclado e senha (errada e certa). Funcoes em test/harness.py."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'test'))
from harness import *  # noqa: F401,F403

# ================================================================== roteiro
print('== intro', flush=True)
wait_msg('SERRA FRIA'); shot('intro')
msx.run_frames(400)
notes = {r[0] | r[1] << 8 for r in msx.psg_hist if r[8]} 
bass = {r[2] | r[3] << 8 for r in msx.psg_hist if r[9]}
check(len(notes) >= 6 and len(bass) >= 3, f'musica da intro tocando (melodia {len(notes)} notas, baixo {len(bass)})')
check(all(r[7] & 0xC0 == 0x80 for r in msx.psg_hist if r[7]), 'R7 preserva portas de E/S do PSG (joystick)')
skip_cutscene(); idle()
check(msx.psg[8] == 0 and msx.psg[9] == 0, 'musica parou depois da intro')
check(ego_name() == 'BIA' and room() == ROOM['PORTAO'], 'comeca com a Bia no portao')
check(owner('ALICATE') == ACT['BIA'] and owner('LANTERNA') == ACT['TEO'], 'itens iniciais (alicate/lanterna)')
hl = []
for v, (row, col) in LAY['verbs'].items():
    name = v
    k = LAY['verbkeys'][v]
    hl.append(msx.vram[0x1800 + row * 32 + col + name.index(k)])
check(sorted(hl) == list(range(172, 183)), f'letras de atalho destacadas no menu {sorted(hl)}')
check(msx.vram[0x1800 + 22 * 32 + 0] == 186, 'tecla 1 ao lado do primeiro item')
shot('portao')

print('== portao: alicate na corrente, carta na caixa', flush=True)
msx.move_cursor(*obj_pos('PORTAO'))
check(text(18) == 'ANDAR PORTÃO', f'hover mostra "ANDAR PORTÃO" ({text(18)})')
f0 = msx.frame
do('USAR', 'PORTAO', with_item='ALICATE', expect='CREC'); shot('corrente_cortada')
check(sfx_seen(f0, noise=True), 'som da corrente (ruido no canal C)')
check(state('PORTAO') == 1, 'portao aberto')
idle()
do('ABRIR', 'CAIXA', expect='CARTA', keys=True); idle()
check(state('CAIXA') == 1, 'ABRIR pela tecla B')
f0 = msx.frame
do('PEGAR', 'CARTA', expect='VAMOS'); idle()
check(sfx_seen(f0, noise=False), 'som de pegar item (tom no canal C)')
do('OLHAR', 'CARTA', expect='PROFESSOR'); shot('carta')
idle()

print('== patio: milho no paiol', flush=True)
go('PORTAO', 'PATIO')
do('ABRIR', 'PAIOL', expect='MILHO'); idle()
do('PEGAR', 'SACO', expect='PUNHADO'); idle()
check(owner('MILHO') == ACT['BIA'], 'Bia tem milho')
for _ in range(900):
    msx.run_frames(1)
    if actor('GANSA', 'x') == 112 and not actor('GANSA', 'walking'):
        break
x0 = actor('GANSA', 'x'); msx.run_frames(120)
check(x0 == 112 and actor('GANSA', 'x') == 112, f'com milho, a gansa vem ate o paiol e fica parada (x={actor("GANSA", "x")})')
shot('paiol')

print('== Teo: tenta passar pela gansa sem milho', flush=True)
trocar()
check(ego_name() == 'TEO' and room() == ROOM['PORTAO'], 'TROCAR -> Teo no portao')
go('PORTAO', 'PATIO')
msx.click(250, 120); idle()
gx = actor('GANSA', 'x')
attacked = False
for _ in range(8):
    msx.click(min(250, gx - msx.peek('camx') * 8 + 4), 120)
    for _ in range(300):
        msx.run_frames(1)
        if msx.peek('cutscene'):
            attacked = True
            break
    if attacked:
        break
    idle()
    gx = actor('GANSA', 'x')
wait_msg('QU'); shot('gansa_ataca')
skip_cutscene(); idle()
check(attacked, 'a gansa ataca quem chega perto sem milho')
check(actor('TEO', 'x') < actor('GANSA', 'x'), 'Teo foi expulso para tras')

print('== Bia alimenta a gansa', flush=True)
trocar()
check(ego_name() == 'BIA', 'TROCAR -> Bia (mesma sala)')
do('USAR', 'GANSA', with_item='MILHO', expect='MILHO')
skip_cutscene(); idle()
check(var('GANSA_COMEU') == 1 and owner('MILHO') == 255, 'gansa comeu, milho consumido')
shot('gansa_comendo')
go('PORTA_EST', 'SAGUAO'); shot('saguao')

print('== saguao: radio e walkboxes', flush=True)
do('LIGAR', 'RADIO', expect='SOCORRO'); skip_cutscene(); idle()
check(var('ARLINDO_SALA') == 0, 'radio antes de ver o Arlindo nao atrai ninguem')
msx.click(230, 124 + 16 - 10)          # canto inferior direito: rota precisa contornar o buraco da escada
idle()
check(actor('BIA', 'x') > 200 and actor('BIA', 'y') > 110, f'rota contornou o buraco ({actor("BIA", "x")},{actor("BIA", "y")})')

print('== cozinha: fusivel na gaveta', flush=True)
go('PORTA_COZ', 'COZINHA')
do('ABRIR', 'GAVETA', expect='FUS'); shot('gaveta')
idle()
do('PEGAR', 'FUSIVEL', expect='ÚTIL'); idle()
check(owner('FUSIVEL') == ACT['BIA'], 'Bia tem o fusivel')
go('PORTA_SAG', 'SAGUAO')

print('== porao escuro', flush=True)
go('ESCADA', 'PORAO')
check(msx.peek('room_lit') == 0, 'porao esta escuro')
shot('porao_escuro')

print('== Teo traz a lanterna', flush=True)
trocar()
check(ego_name() == 'TEO' and room() == ROOM['PATIO'], 'Teo continua no patio')
go('PORTA_EST', 'SAGUAO')
go('ESCADA', 'PORAO')
do('LIGAR', 'LANTERNA', expect='MELHOR'); idle()
check(msx.peek('room_lit') == 1, 'lanterna iluminou o porao')
shot('porao_lanterna')

print('== Bia troca o fusivel e liga o gerador', flush=True)
trocar()
check(ego_name() == 'BIA' and msx.peek('room_lit') == 1, 'Bia no porao iluminado')
do('LIGAR', 'GERADOR', expect='FUS'); idle()
do('USAR', 'GERADOR', with_item='FUSIVEL', expect='TROCADO', keys=True); idle()
check(var('FUSIVEL_OK') == 1, 'USAR (tecla U) + item pela tecla numerica')
do('LIGAR', 'GERADOR', expect='LUZ'); shot('gerador_ligado')
idle()
check(var('ENERGIA') == 1, 'energia ligada')

print('== senha (F1) no meio do jogo', flush=True)
password = read_password()
snapshot = save_snapshot()
check(len(password) == 10, f'senha de 10 caracteres: {password}')
shot('senha')
msx.poke('msg_timer', 0); msx.run_frames(2)

print('== Seu Arlindo, o zelador sonambulo', flush=True)
trocar()
go('ESCADA_SOBE', 'SAGUAO')
go('PORTA_CORR', 'CORREDOR')
check(var('ARLINDO_VISTO') == 1 and actor('ARLINDO', 'room') == ROOM['CORREDOR'], 'Arlindo patrulhando o corredor')
shot('arlindo')
f0 = msx.frame
kicked = False
for _ in range(10):
    ax = actor('ARLINDO', 'x') - msx.peek('camx') * 8
    msx.click(max(4, min(250, ax)), 16 + 122)
    for _ in range(300):
        msx.run_frames(1)
        if msx.peek('cutscene'):
            kicked = True
            break
    if kicked:
        break
    idle()
wait_msg('FORA'); shot('arlindo_acorda')
check(sfx_seen(f0), 'som de flagrado')
skip_cutscene(); idle()
check(kicked and room() == ROOM['SAGUAO'], 'Arlindo acorda e expulsa o Teo para o saguao')
do('LIGAR', 'RADIO', expect='SOCORRO'); skip_cutscene(); idle()
check(var('ARLINDO_SALA') == 1 and actor('ARLINDO', 'room') == ROOM['SAGUAO'], 'radio atraiu o Arlindo ao saguao')
shot('arlindo_radio')

print('== Teo pelo duto ate a cupula', flush=True)
go('PORTA_CORR', 'CORREDOR')
check(actor('ARLINDO', 'room') == ROOM['SAGUAO'], 'corredor livre')
do('ANDAR', 'DUTO', expect='GRADE'); idle()
do('MOVER', 'DUTO', expect='SOLTOU'); idle()
go('DUTO', 'CUPULA'); shot('cupula_teo')
check(var('VALDEMAR_VIU') == 1, 'encontrou o professor')

print('== Bia pelo interfone', flush=True)
trocar()
go('ESCADA_SOBE', 'SAGUAO')
go('PORTA_CORR', 'CORREDOR')
do('USAR', 'INTERFONE', expect='QUEM'); skip_cutscene(); idle()
check(state('PORTA_CUP') == 1, 'porta da cupula aberta pelo interfone')
shot('corredor')
go('PORTA_CUP', 'CUPULA')

print('== final', flush=True)
do('FALAR', 'VALDEMAR', expect='ENERGIA')
for _ in range(8000):
    if 'FIM' in msg():
        break
    msx.keys = {'space'} if msx.frame % 8 < 2 else set()
    msx.run_frames(1)
msx.keys = set()
shot('fim')
check(var('FIM') == 1, 'jogo terminado')

print('== F2: senha errada e depois a senha salva', flush=True)
bad = ('B' if password[0] != 'B' else 'C') + password[1:]
type_password(bad)
check('INVÁLIDA' in msg(), f'senha errada recusada ("{msg()}")')
type_password(password)
check('CARREGADO' in msg(), f'senha aceita ("{msg()}")')
msx.run_frames(10); skip_cutscene(); idle()
got = save_snapshot()
diff = [(SAVE[i][:2], snapshot[i], got[i]) for i in range(len(SAVE)) if snapshot[i] != got[i]]
check(not diff, f'estado restaurado igual ao salvo {diff}')
check(var('FIM') == 0 and room() == actor(ego_name(), 'room'), 'jogo retomado na sala do personagem')
check(msx.peek('room_lit') == 1, 'porao com luz (energia restaurada)')
shot('senha_carregada')
do('OLHAR', 'GERADOR', expect='BELEZA'); idle()

finish()
