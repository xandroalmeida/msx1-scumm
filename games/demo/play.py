"""Joga a demo do POC (agora no engine v2) do inicio ao fim: capacho -> chave -> porta -> jardim.
Funcoes em test/harness.py."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'test'))
from harness import *  # noqa: F401,F403

print('== intro', flush=True)
wait_msg('WHERE AM I'); shot('intro')
skip_cutscene(); idle()
check(ego_name() == 'HERO' and room() == ROOM['HALL'], 'comeca no hall')
hl = sorted(msx.vram[0x1800 + r * 32 + c + LAY['verblabels'][v].index(LAY['verbkeys'][v])]
            for v, (r, c) in LAY['verbs'].items())
check(hl == list(range(172, 181)), f'atalhos destacados nos 9 verbos {hl}')
shot('hall')

print('== hall largo: rolar ate a planta', flush=True)
do('LOOK', 'PLANT', expect='PLASTIC'); idle()
check(msx.peek('camx') > 0, f'camera rolou (camx={msx.peek("camx")})')
do('TALK', 'PLANT', expect='HELLO'); idle()

print('== capacho e chave', flush=True)
do('LOOK', 'DOOR', expect='LOCKED'); idle()
do('PUSH', 'MAT', expect='SOMETHING', keys=True); idle()
check(state('MAT') == 1 and state('KEY') == 1, 'capacho empurrado, chave a vista')
shot('chave')
do('PICKUP', 'KEY', expect='GOT IT'); idle()
check(owner('KEY') == ACT['HERO'], 'pegou a chave')

print('== porta', flush=True)
do('USE', 'DOOR', with_item='KEY', expect='CLICK', keys=True); shot('porta_aberta')
idle()
check(state('DOOR') == 1, 'porta aberta com a chave')
press('f1')
check('SENHA' not in msg(), 'jogo sem SAVE: F1 nao mostra senha')

print('== jardim', flush=True)
do('WALK', 'DOOR')
for _ in range(2000):
    msx.run_frames(1)
    if 'THANKS' in msg():
        break
shot('final')
skip_cutscene(); idle()
check(room() == ROOM['GARDEN'] and var('FINAL') == 1, 'saiu para o jardim e viu o final')
do('LOOK', 'MOON', expect='MOON'); idle()
go('HOUSEDOOR', 'HALL')
go('DOOR', 'GARDEN')
check(var('FINAL') == 1 and not msx.peek('cutscene'), 'final nao se repete')

finish()
