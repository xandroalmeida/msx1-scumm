"""Harness comum dos testes de jogo: liga um MSX headless (test/msxsim.py) na ROM de build/<jogo>/ e
oferece leitura de estado, conferencia da VRAM, entrada de alto nivel (cursor, verbos, atalhos, senha)
e screenshots em build/<jogo>/shots/.

Uso em games/<jogo>/play.py:
    import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'test'))
    from harness import *          # depois de harness.start('<jogo>') ... ver os play.py
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from msxsim import MSX

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.environ.get('GAME') or os.path.basename(os.path.dirname(os.path.abspath(sys.argv[0])))
B = os.path.join(ROOT, 'build', GAME)
OUT = os.path.join(B, 'shots')
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    os.remove(os.path.join(OUT, f))
LAY = json.load(open(os.path.join(B, 'layout.json')))
OBJ = {name: oid for name, oid in LAY['objids'].items()}
OBJD = {int(k): v for k, v in LAY['objects'].items()}
ACT = LAY['actors']
ROOM = LAY['rooms_ids']
VAR = LAY['vars']
VERB = LAY['verbs']
ROLE = LAY['roles']          # verbos com papel no engine (walk, use, give, switch)
ACT_SIZE = 20
ACCENTS = {'#': 'Á', '$': 'Ã', '%': 'Â', '&': 'À', '*': 'É', '+': 'Ê', ';': 'Í', '<': 'Ó', '=': 'Õ',
           '>': 'Ô', '@': 'Ú', '[': 'Ç'}

msx = MSX(os.path.join(B, GAME + '.rom'), os.path.join(B, 'engine.map'))
import vivo as _vivo
VIVO = _vivo.liga(msx)              # VIVO=1: tempo real, tela transmitida no navegador
fails, step = [], [0]
t0 = time.time()


# ------------------------------------------------------------------ leitura de estado
def text(row):
    return ''.join(ACCENTS.get(c, c) for c in msx.text_row(row))


def msg():
    return (text(0) + ' ' + text(1)).strip()


def actor(name, field):
    off = {'x': (0, 2), 'y': (6, 1), 'room': (9, 1), 'walking': (13, 1)}[field]
    return msx.peek('actors', ACT[name] * ACT_SIZE + off[0], off[1])


def ego_name():
    e = msx.peek('ego')
    return [n for n, i in ACT.items() if i == e][0]


def var(name):
    return msx.peek('vars', VAR[name])


def state(o):
    return msx.peek('obj_state', OBJ[o])


def owner(o):
    return msx.peek('obj_owner', OBJ[o])


def room():
    return msx.peek('cur_room')


def verify_screen():
    r = room()
    lay = LAY['rooms'][str(r)]
    w, m = lay['w'], list(lay['map'])
    if not msx.peek('room_lit'):
        expect = None
    else:
        for oid in sorted(OBJD):
            o = OBJD[oid]
            if o['actor'] or o['room'] != r or owner(o['name']) != 0:
                continue
            img = o['img'][1 if msx.peek('obj_state', oid) else 0]
            if not img:
                continue
            x, y, ow, oh = o['rect']
            for yy in range(oh):
                m[(y + yy) * w + x:(y + yy) * w + x + ow] = img[yy * ow:(yy + 1) * ow]
        expect = m
    camx = msx.peek('camx')
    bad = 0
    if lay.get('bitmap') and expect is not None:
        bad += verify_bitmap(r, lay)
    for row in range(16):
        for col in range(32):
            got = msx.vram[0x1800 + (row + 2) * 32 + col]
            want = 0 if expect is None else expect[row * w + camx + col]
            bad += got != want
    return bad


def verify_bitmap(r, lay):
    """sala bitmap: padroes e cores da VRAM = fundo + imagens dos objetos presentes (em ordem de id)."""
    pat, col = bytearray.fromhex(lay['pat']), bytearray.fromhex(lay['col'])
    for oid in sorted(OBJD, key=int):
        o = OBJD[oid]
        imgs = LAY.get('bmimg', {}).get(o['name'])
        if not imgs or o['actor'] or o['room'] != r or owner(o['name']) != 0:
            continue
        img = imgs.get(str(1 if msx.peek('obj_state', int(oid)) else 0))
        if not img:
            continue
        ip, ic = bytes.fromhex(img[0]), bytes.fromhex(img[1])
        x, y, ow, oh = o['rect']
        k = 0
        for yy in range(y, y + oh):
            for xx in range(x, x + ow):
                t = (yy * 32 + xx) * 8
                pat[t:t + 8], col[t:t + 8] = ip[k:k + 8], ic[k:k + 8]
                k += 8
    bad = 0
    for t in range(512):
        a = t * 8 if t < 192 else 0x800 + (t - 192) * 8 if t < 448 else 0x1000 + (t - 448) * 8
        bad += msx.vram[a:a + 8] != pat[t * 8:t * 8 + 8] or msx.vram[0x2000 + a:0x2000 + a + 8] != col[t * 8:t * 8 + 8]
    return bad


def check(cond, what):
    print(f'    {"OK  " if cond else "FAIL"} {what}', flush=True)
    if not cond:
        fails.append(what)


def shot(name, room_view=True):
    bads = [0]
    for _ in range(3 if room_view else 0):
        msx.run_frames(1)
        bads.append(verify_screen())
        if not bads[-1]:
            break
    step[0] += 1
    path = os.path.join(OUT, f'{step[0]:02d}_{name}.png')
    msx.screenshot(path)
    print(f'  [{msx.frame:6d}f sala={room()} ego={ego_name()}] "{msg()}" -> {os.path.basename(path)}', flush=True)
    check(bads[-1] == 0, f'VRAM da sala confere ({name}) {bads}')


# ------------------------------------------------------------------ esperas e entrada
def idle(limit=2400):
    for _ in range(limit):
        msx.run_frames(1)
        if (not actor(ego_name(), 'walking') and not msx.peek('msg_timer', 0, 2) and not msx.peek('cutscene')
                and not msx.peek('sentence_busy')):
            msx.run_frames(2)
            return
    raise RuntimeError(f'timeout esperando idle (msg="{msg()}")')


def wait_msg(substr=None, limit=1500):
    for _ in range(limit):
        msx.run_frames(1)
        if msx.peek('msg_timer', 0, 2) and (substr is None or substr in msg()):
            return msg()
    raise RuntimeError(f'mensagem nao apareceu: {substr!r} (tela: "{msg()}")')


def skip_cutscene(limit=6000):
    """Avanca a cutscene apertando espaco para pular cada fala (como o jogador faria)."""
    for i in range(limit):
        if not msx.peek('cutscene'):
            return
        msx.keys = {'space'} if i % (150 if VIVO else 8) < 2 else set()   # ao vivo: ~2,5 s por fala
        msx.run_frames(1)
    raise RuntimeError('cutscene nao terminou')


def click_verb(v):
    row, col = VERB[v]
    msx.click(col * 8 + 4, row * 8 + 4)


def inv_pos(o):
    items = [oid for oid in sorted(OBJD) if not OBJD[oid]['actor'] and msx.peek('obj_owner', oid) == msx.peek('ego')]
    slot = items.index(OBJ[o])
    return ((1, 11, 21)[slot % 3]) * 8 + 8, (22 + slot // 3) * 8 + 4


def obj_pos(o):
    od = OBJD[OBJ[o]]
    camx = msx.peek('camx')
    if od['actor']:
        a = [n for n, i in ACT.items() if i == od['actor']][0]
        return actor(a, 'x') - camx * 8, actor(a, 'y') + 16 - 10
    x, y, w, h = od['rect']
    return (x - camx) * 8 + w * 4, (y + 2) * 8 + h * 4


def scroll_to(o):
    """Anda ate o objeto ficar visivel (salas largas)."""
    for _ in range(6):
        sx, _sy = obj_pos(o)
        if 8 <= sx <= 248:
            return
        msx.click(250 if sx > 248 else 4, 120)
        idle()
    raise RuntimeError(f'{o} nao ficou visivel')


def inv_slot(o):
    items = [oid for oid in sorted(OBJD) if not OBJD[oid]['actor'] and msx.peek('obj_owner', oid) == msx.peek('ego')]
    return items.index(OBJ[o])


def do(v, target, with_item=None, expect=None, keys=False):
    """keys=True: verbo pela letra de atalho e item pela tecla 1-6 (sem mirar no menu)."""
    if owner(target) != msx.peek('ego') or OBJD[OBJ[target]]['actor']:
        scroll_to(target)
    if keys:
        press(LAY['verbkeys'][v])
        if with_item:
            press(str(inv_slot(with_item) + 1))
    else:
        click_verb(v)
    if with_item and not keys:
        msx.click(*inv_pos(with_item))
    pos = inv_pos(target) if owner(target) == msx.peek('ego') and not OBJD[OBJ[target]]['actor'] else obj_pos(target)
    msx.click(*pos)
    got = wait_msg(expect) if expect else None
    return got


def trocar():
    before = ego_name()
    click_verb(ROLE['switch'])
    for _ in range(60):                          # espera a carga da sala do outro personagem
        msx.run_frames(1)
        if room() == actor(ego_name(), 'room') and ego_name() != before:
            break
    print(f'    (trocar: {before} -> {ego_name()}, sala {room()}, busy={msx.peek("sentence_busy")}, cutscene={msx.peek("cutscene")})')


# ------------------------------------------------------------------ som
def psg_since(f0):
    return msx.psg_hist[f0:]


def sfx_seen(f0, noise=None):
    """Canal C (efeitos) tocou desde o frame f0; noise=True/False exige ruido ligado/desligado."""
    for r in psg_since(f0):
        if r[10] & 15 and (noise is None or noise == (not r[7] & 0x20)):
            return True
    return False


# ------------------------------------------------------------------ senha
SAVE = LAY['save']


def save_snapshot():
    out = []
    for kind, name, bits in SAVE:
        if kind == 'var': out.append(var(name))
        elif kind == 'state': out.append(state(name))
        elif kind == 'owner': out.append(owner(name))
        elif kind == 'room': out.append(actor(name, 'room'))
        else: out.append(msx.peek('ego'))
    return out


def press(k, frames=2):
    msx.keys = {k}
    msx.run_frames(frames)
    msx.keys = set()
    msx.run_frames(2)


def read_password():
    press('f1')
    m = None
    for _ in range(30):                          # o F1 pode levar alguns frames numa sala cheia
        msx.run_frames(1)
        if msg() == m and m.startswith('SENHA:'):
            break
        m = msg()
    if not m.startswith('SENHA:'):
        raise RuntimeError(f'F1 nao mostrou a senha: "{m}"')
    return m.split(':', 1)[1].replace(' ', '')


def type_password(pw):
    for _ in range(5):                           # o laco do jogo pode estar ocupado (carga de sala)
        press('f2')
        if 'DIGITE' in msg():
            break
    for ch in pw:
        press(ch)
    press('ret')
    last, still = None, 0
    for _ in range(300):                         # carregar uma sala bitmap leva alguns frames:
        msx.run_frames(1)                        # espera a mensagem final ficar parada
        m = msg()
        still = still + 1 if m == last else 0
        last = m
        if still >= 10 and 'DIGITE' not in m:
            break


def title_menu(start=True, help_pages=()):
    """Tela de abertura (sala com title=True): confere o menu, percorre a ajuda e inicia o jogo."""
    for _ in range(600):
        msx.run_frames(1)
        if 'INICIAR' in text(19):
            break
    msx.run_frames(20)
    check(room() == ROOM['TITULO'] and 'INICIAR' in text(19), f'menu da abertura ("{text(19)}")')
    shot('titulo')
    if help_pages:
        press('down'); press('space')
        for i, head in enumerate(help_pages):
            for _ in range(120):                 # a pagina termina com a linha 23 (teclas)
                msx.run_frames(1)
                if head in text(1) and text(23):
                    break
            msx.run_frames(3)
            check(head in text(1), f'ajuda pagina {i + 1}: {head} ("{text(1)}")')
            shot(f'ajuda_{i + 1}', room_view=False)
            press('space')
        for _ in range(300):
            msx.run_frames(1)
            if 'INICIAR' in text(19):
                break
        check('INICIAR' in text(19), 'ajuda volta ao menu')
        msx.run_frames(20)
        press('up')
    if start:
        press('space')


def go(door, expect_room):
    do(ROLE['walk'], door)
    for _ in range(900):
        msx.run_frames(1)
        if room() == ROOM[expect_room] and not actor(ego_name(), 'walking'):
            break
    msx.run_frames(3)                    # o script de entrada da sala comeca no frame seguinte
    skip_cutscene()
    idle()
    check(room() == ROOM[expect_room], f'{ego_name()} chegou em {expect_room}')




def finish():
    dt = time.time() - t0
    print(f'\n{msx.frame} frames ({msx.frame / 60 / 60:.1f} min de MSX) em {dt:.1f} s; trocas de banco: {msx.bank_switches}')
    print('RESULTADO:', 'PASSOU' if not fails else f'FALHOU ({len(fails)}): {fails}')
    sys.exit(1 if fails else 0)
