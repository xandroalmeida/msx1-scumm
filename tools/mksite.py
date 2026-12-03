"""Gera o site do projeto (GitHub Pages) em build/site/: capa com a lista de jogos, uma pagina por jogo
(historia, personagens, ficha tecnica, telas), a pagina de jogar em tela cheia no WebMSX com efeito de TV
e a solucao.

Entra no site todo jogo com games/<jogo>/site.json (a demo/POC nao tem). Pre-requisitos: a ROM e os
screenshots do playthrough (make test GAME=<jogo>) e o web/wmsx.js (make setup). Rode via `make site`.

Uso: .venv/bin/python tools/mksite.py [saida]      (padrao: build/site)
"""
import html
import importlib
import json
import os
import re
import shutil
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from PIL import Image  # noqa: E402

from sfc import ACCENTS, PALETTE  # noqa: E402

ASSETS = os.path.join(ROOT, 'tools', 'site')
REPO = 'https://github.com/xandroalmeida/msx1-scumm'
FONTE_SITE = 'serra-fria'          # fonte 5x7 do engine usada no texto do site
T0 = time.time()


def log(msg):
    print(f'[site {time.time() - T0:5.1f}s] {msg}', flush=True)


def e(s):
    return html.escape(str(s), quote=True)


# ====================================================================== fonte bitmap -> TTF
def gera_fonte(font, nome, path):
    """FONT do jogo (5x7 por caractere, '#' = pixel) vira TrueType: celula 8x8 com 100 unidades por pixel,
    o desenho comeca na coluna 1 como no engine (sfc.py). Minusculas usam as maiusculas; as letras
    acentuadas usam os simbolos que o sfc reserva para elas (ACCENTS)."""
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    U = 100
    accent_slots = set(ACCENTS.values())
    order, cmap, glyphs = ['.notdef', 'space'], {32: 'space'}, {}

    def desenha(rows):
        pen = TTGlyphPen(None)
        for y, row in enumerate(rows):
            x = 0
            while x < len(row):
                if row[x] != '#':
                    x += 1
                    continue
                x0 = x
                while x < len(row) and row[x] == '#':
                    x += 1
                top, bot = (7 - y) * U, (6 - y) * U
                a, b = (x0 + 1) * U, (x + 1) * U
                pen.moveTo((a, bot)); pen.lineTo((a, top)); pen.lineTo((b, top)); pen.lineTo((b, bot))
                pen.closePath()
        return pen.glyph()

    glyphs['.notdef'] = desenha(['#####', '#...#', '#...#', '#...#', '#...#', '#...#', '#####'])
    glyphs['space'] = desenha([])
    for ch, rows in sorted(font.items()):
        if ch == ' ':
            continue
        g = f'g{ord(ch):02x}'
        order.append(g)
        glyphs[g] = desenha(rows)
        if ch in accent_slots:
            continue
        cmap[ord(ch)] = g
        if ch.isalpha():
            cmap[ord(ch.lower())] = g
    for acc, slot in ACCENTS.items():
        if slot in font:
            cmap[ord(acc)] = cmap[ord(acc.lower())] = f'g{ord(slot):02x}'
    for alt, base in {'–': '-', '—': '-', '“': '"', '”': '"', '‘': "'", '’': "'", '·': '.', '…': '.', '×': 'X',
                      '«': '<', '»': '>', 'ª': 'A', 'º': 'O', '°': 'O'}.items():
        if base in font and base not in accent_slots:
            cmap[ord(alt)] = f'g{ord(base):02x}'
    fb = FontBuilder(8 * U, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics({g: (8 * U, 0) for g in order})
    fb.setupHorizontalHeader(ascent=7 * U, descent=-U)
    fb.setupNameTable({'familyName': nome, 'styleName': 'Regular'})
    fb.setupOS2(sTypoAscender=7 * U, sTypoDescender=-U, sTypoLineGap=0, usWinAscent=7 * U, usWinDescent=U)
    fb.setupPost()
    fb.save(path)


# ====================================================================== dados de cada jogo
def carrega_game(jogo):
    gdir = os.path.join(ROOT, 'games', jogo)
    for m in ('game',):
        sys.modules.pop(m, None)
    sys.path.insert(0, gdir)
    try:
        return importlib.import_module('game')
    finally:
        sys.path.remove(gdir)


def jogos():
    out = []
    for jogo in sorted(os.listdir(os.path.join(ROOT, 'games'))):
        p = os.path.join(ROOT, 'games', jogo, 'site.json')
        if os.path.exists(p):
            with open(p, encoding='utf-8') as f:
                meta = json.load(f)
            meta['id'] = jogo
            out.append(meta)
    return sorted(out, key=lambda m: (m.get('ordem', 99), m['id']))


def acha_tela(jogo, nome):
    """screenshot do playthrough pelo nome (sem o numero do passo); o mais novo se houver repetido."""
    d = os.path.join(ROOT, 'build', jogo, 'shots')
    achados = [f for f in os.listdir(d) if re.fullmatch(r'\d+_' + re.escape(nome) + r'\.png', f)]
    if not achados:
        sys.exit(f'ERRO: {jogo}: tela "{nome}" nao existe em {d} (rode make test GAME={jogo})')
    return os.path.join(d, max(achados, key=lambda f: os.path.getmtime(os.path.join(d, f))))


def ficha(meta, game):
    jogo = meta['id']
    rom = os.path.getsize(os.path.join(ROOT, 'build', jogo, f'{jogo}.rom')) // 1024
    salas = [r for r in game.ROOMS if not r.get('title')]
    jogaveis = [a['name'] for a in game.ACTORS if a.get('playable')]
    bits = sum(b for _, _, b in getattr(game, 'SAVE', []))
    f = [('Cartucho', f'MegaROM ASCII16 {rom} KB'), ('Máquina', 'MSX1 com 64 KB'),
         ('Salas', f'{len(salas)}'), ('Personagens jogáveis', f'{len(jogaveis)}'),
         ('Músicas no PSG', f'{len(getattr(game, "MUSIC", {}))}'),
         ('Efeitos sonoros', f'{len(getattr(game, "SOUNDS", {}))}')]
    if bits:
        f.append(('Save', f'senha de 10 letras ({bits} bits)'))
    f.append(('Tipo de sala', 'bitmap (pintura convertida)' if any(r.get('bitmap') or r.get('paint') or r.get('codex')
                                                                    for r in salas) else 'tiles desenhados'))
    f.append(('Gênero', meta.get('genero', 'aventura')))
    return f, rom, len(salas), len(jogaveis)


# ====================================================================== moldes
PALETA = ''.join(f'<i style="background:rgb{c}"></i>' for c in PALETTE[1:])


def pagina(titulo, corpo, prof, extra_head='', desc=''):
    up = '../' * prof
    return f'''<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titulo)}</title>
<meta name="description" content="{e(desc)}">
<link rel="stylesheet" href="{up}css/msx.css">
{extra_head}</head>
<body>
{corpo}
<div class="tela"><div class="paleta">{PALETA}</div>
<footer>MSX1-SCUMM &middot; aventuras originais para MSX1 &middot; <a href="{REPO}">código no GitHub</a></footer></div>
</body></html>
'''


CONTROLES = '''<ul class="teclas">
<li><kbd>SETAS</kbd> ou joystick movem a mira</li>
<li><kbd>ESPAÇO</kbd> clica (e pula as falas)</li>
<li>a letra em destaque de cada verbo o escolhe</li>
<li><kbd>1</kbd>-<kbd>6</kbd> escolhem um item do inventário</li>
<li><kbd>F1</kbd> mostra a senha, <kbd>F2</kbd> digita uma senha</li>
<li>clique na tela do emulador antes de usar o teclado</li>
</ul>'''


def capa_site(lista, info):
    itens = []
    for n, m in enumerate(lista, 1):
        _, rom, salas, jog, _ = info[m["id"]]
        sol = (f' <a class="btn spoiler" href="{m["id"]}/solucao/">solução</a>' if info[m['id']][4] else '')
        itens.append(f'''<li class="jogo">
<a class="capa" href="{m["id"]}/"><img src="{m["id"]}/telas/{m["capa"]}.png" alt="{e(m["titulo"])}" width="256" height="192"></a>
<div><h3><span class="n">{n}.</span> {e(m["titulo"])}</h3>
<p class="sub">{e(m["subtitulo"])}</p>
<p>{e(m["chamada"])}</p>
<p class="ficha-curta">{rom} KB &middot; {salas} salas &middot; {jog} jogáveis &middot; {e(" · ".join(m.get("destaques", [])))}</p>
<div class="botoes"><a class="btn" href="{m["id"]}/"><span class="k">{n}</span> detalhes</a>
<a class="btn jogar" href="{m["id"]}/jogar.html">jogar</a>{sol}</div></div></li>''')
    rola = ('   ***   MSX1-SCUMM   ***   aventuras point-and-click originais para o seu MSX1   ***   '
            + '   ***   '.join(f'{m["titulo"]}: {m["subtitulo"]}' for m in lista)
            + '   ***   Z80 a 3,58 MHz, TMS9918 e AY-3-8910: nada de MSX2 por aqui   ***   '
              'aperte o número do jogo para ver os detalhes   ***   saudações a toda a cena MSX!   ***')
    boot = ('MSX1-SCUMM SYSTEM  versão 1.0\nCopyright 2026 MSX1-SCUMM\n'
            f'64K RAM  ·  VDP TMS9918  ·  PSG AY-3-8910\n{len(lista)} cartuchos encontrados\nOk')
    corpo = f'''<div class="tela">
<div class="boot" id="boot" data-texto="{e(boot)}"></div>
<div class="logo"><h1>MSX<span class="x">1</span>-SCUMM</h1>
<p>aventuras point-and-click para MSX1</p></div>
<div class="scroller"><span>{e(rola)}</span></div>
<section class="caixa"><h2> DISQUETE DE JOGOS </h2>
<p class="dim">Jogos originais feitos com o mesmo engine, rodando aqui no navegador pelo WebMSX ou num MSX1 de
verdade. Escolha um título.</p>
<ol class="jogos">{"".join(itens)}</ol></section>
<div class="duas">
<section class="caixa"><h2> O ENGINE </h2>
<p>Um engine estilo SCUMM escrito em C para o Z80, num banco de 16 KB: scripts com threads, salas com
walkboxes, vários personagens, inventário, verbos com atalho, música e efeitos no PSG e save por senha.</p>
<p class="dim">Cada jogo é só conteúdo: arte, salas e roteiro, compilados para um cartucho MegaROM ASCII16.
E cada jogo é testado de ponta a ponta num MSX emulado antes de sair.</p>
<p><a href="{REPO}">&gt; código-fonte no GitHub</a></p></section>
<section class="caixa"><h2> COMO JOGAR </h2>{CONTROLES}</section>
</div></div>
<script>
// digita o texto de boot como um MSX ligando; os numeros abrem os jogos
(function () {{
  var el = document.getElementById('boot'), t = el.getAttribute('data-texto'), i = 0;
  var c = document.createElement('span'); c.className = 'cursor';
  (function passo() {{
    el.textContent = t.slice(0, i); el.appendChild(c);
    if (i++ < t.length) setTimeout(passo, t[i - 1] === '\\n' ? 160 : 14);
  }})();
  var ids = {json.dumps([m["id"] for m in lista])};
  document.addEventListener('keydown', function (ev) {{
    var n = parseInt(ev.key, 10);
    if (n >= 1 && n <= ids.length) location.href = ids[n - 1] + '/';
  }});
}})();
</script>'''
    return pagina('MSX1-SCUMM — aventuras para MSX1', corpo, 0,
                  desc='Aventuras point-and-click originais para MSX1, jogáveis no navegador.')


def pagina_jogo(m, info, n):
    f, rom, salas, jog, tem_sol = info[m['id']]
    hist = ''.join(f'<p>{e(p)}</p>' for p in m['historia'])
    pers = ''.join(f'<dt>{e(a)}</dt><dd>{e(b)}</dd>' for a, b in m.get('personagens', []))
    tab = ''.join(f'<tr><td>{e(a)}</td><td>{e(b)}</td></tr>' for a, b in f)
    gal = ''.join(f'<a href="telas/{t}.png" data-zoom><img src="telas/{t}.png" alt="" loading="lazy" '
                  f'width="256" height="192"></a>' for t in m.get('telas', []))
    sol = (f'<a class="btn spoiler" href="solucao/">solução (spoiler!)</a>' if tem_sol else '')
    fonte = f'''<style>@font-face {{ font-family: "jogo"; src: url("fonte.ttf") format("truetype"); }}
.cabeca h1 {{ font-family: "jogo", var(--fonte); }}</style>
<meta property="og:image" content="telas/{m["capa"]}.png">'''
    corpo = f'''<div class="tela">
<a class="voltar" href="../">&lt; voltar ao disquete</a>
<div class="cabeca">
<div><p class="dim">jogo {n} &middot; {e(m.get("genero", ""))}</p>
<h1>{e(m["titulo"])}</h1>
<p class="sub">{e(m["subtitulo"])}</p>
<p class="chamada">{e(m["chamada"])}</p>
<div class="botoes"><a class="btn jogar" href="jogar.html">&gt; jogar em tela cheia</a>
{sol}<a class="btn" href="{m["id"]}.rom" download>baixar a ROM</a></div></div>
<div class="tv-mini"><img src="telas/{m["capa"]}.png" alt="{e(m["titulo"])}" width="256" height="192"></div>
</div>
<section class="caixa"><h2> A HISTÓRIA </h2>{hist}</section>
<div class="duas">
<section class="caixa"><h2> PERSONAGENS </h2><dl class="pers">{pers}</dl></section>
<section class="caixa"><h2> FICHA TÉCNICA </h2><table class="ficha">{tab}</table></section>
</div>
<section class="caixa"><h2> TELAS </h2><div class="galeria">{gal}</div>
<p class="dim" style="margin-top:16px">Capturas do próprio MSX1 emulado, tiradas pelo teste automático que
joga o jogo inteiro.</p></section>
<div class="duas">
<section class="caixa"><h2> COMO JOGAR </h2>{CONTROLES}</section>
<section class="caixa"><h2> NUM MSX DE VERDADE </h2>
<p>Grave a ROM num cartucho flash com mapper ASCII16 (ou carregue num SofaRun/ODO) e ligue o MSX1.</p>
<p class="dim">Em emuladores, escolha um MSX1 e o mapper ASCII16.</p>
<p><a href="{m["id"]}.rom" download>&gt; {m["id"]}.rom ({rom} KB)</a></p></section>
</div></div>
<div id="zoom"><img alt=""></div>
<script>
(function () {{
  var z = document.getElementById('zoom'), zi = z.querySelector('img');
  document.querySelectorAll('[data-zoom]').forEach(function (a) {{
    a.addEventListener('click', function (ev) {{ ev.preventDefault(); zi.src = a.href; z.classList.add('on'); }});
  }});
  z.addEventListener('click', function () {{ z.classList.remove('on'); }});
  document.addEventListener('keydown', function (ev) {{ if (ev.key === 'Escape') z.classList.remove('on'); }});
}})();
</script>'''
    return pagina(f'{m["titulo"]} — MSX1', corpo, 1, fonte, desc=m['chamada'])


def pagina_jogar(m):
    return f'''<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Jogando: {e(m["titulo"])} (MSX1)</title>
<link rel="stylesheet" href="../css/jogar.css">
</head>
<body data-rom="{m["id"]}.rom">
<div id="inicio">
<div><div class="t">{e(m["titulo"])}</div>
<img src="telas/{m["capa"]}.png" alt="">
<div class="pisca">clique ou aperte espaço para ligar o MSX</div>
<small>tela cheia &middot; ESC sai &middot; mexa o mouse para as opções</small></div>
</div>
<div id="barra"><a href="./">&lt; voltar</a><button id="b-cheia">tela cheia</button>
<button id="b-crt"></button><button id="b-moldura"></button></div>
<div id="tv"><div id="tubo">
<div id="wmsx"><div id="wmsx-screen"></div></div>
<canvas id="chiado" class="crt-camada" width="160" height="120"></canvas>
<div id="mascara" class="crt-camada"></div>
<div id="varredura" class="crt-camada"></div>
<div id="rolo" class="crt-camada"></div>
<div id="vinheta" class="crt-camada"></div>
<div id="ligar"></div>
</div></div>
<div id="ajuda">clique na tela &middot; setas + espaço &middot; F1 senha &middot; ESC sai da tela cheia</div>
<script src="../js/jogar.js"></script>
</body></html>
'''


def pagina_solucao(m, n):
    passos = ''.join(f'<li><img src="../telas/{p["tela"]}.png" alt="" loading="lazy" width="256" height="192">'
                     f'<p>{p["texto"]}</p></li>' for p in m['solucao'])
    corpo = f'''<div class="tela">
<a class="voltar" href="../">&lt; voltar para {e(m["titulo"])}</a>
<div class="logo" style="margin-top:24px"><h1 style="font-size:40px;line-height:48px">{e(m["titulo"])}</h1>
<p class="vermelho">solução completa: só leia se estiver travado!</p></div>
<section class="caixa"><h2> PASSO A PASSO </h2><ol class="passos">{passos}</ol></section>
<p><a class="btn jogar" href="../jogar.html">&gt; jogar em tela cheia</a></p></div>'''
    return pagina(f'{m["titulo"]} — Solução', corpo, 2, desc=f'Solução de {m["titulo"]}.')


BARRA_SOL = '''<div style="position:relative;z-index:50;background:#000;border-bottom:4px solid #5455ed;padding:8px 16px;
font:16px/24px msxsite,ui-monospace,monospace;text-transform:uppercase;-webkit-font-smoothing:none;display:flex;gap:24px;flex-wrap:wrap">
<style>@font-face{font-family:msxsite;src:url("../../fonts/msx.ttf") format("truetype")}
.msxbar a{color:#42ebf5;text-decoration:none}.msxbar a:hover{background:#42ebf5;color:#000}</style>
<span class="msxbar"><a href="../">&lt; voltar para o jogo</a></span>
<span class="msxbar"><a href="../jogar.html">&gt; jogar em tela cheia</a></span>
<span class="msxbar"><a href="../../">disquete de jogos</a></span></div>
'''


def copia_solucao(src, dst):
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns('gerar.py', '__pycache__', '*.pyc'))
    p = os.path.join(dst, 'index.html')
    with open(p, encoding='utf-8') as f:
        h = f.read()
    h, k = re.subn(r'(<body[^>]*>)', lambda mt: mt.group(1) + '\n' + BARRA_SOL, h, count=1)
    if not k:
        sys.exit(f'ERRO: {src}/index.html sem <body>')
    with open(p, 'w', encoding='utf-8') as f:
        f.write(h)


def escreve(path, txt):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(txt)


def tela(src, dst):
    """screenshot 3x do teste -> 256x192 nativo (o CSS amplia sem suavizar)."""
    im = Image.open(src).convert('RGB')
    if im.size != (256, 192):
        im = im.resize((256, 192), Image.NEAREST)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im.save(dst, optimize=True)


def main():
    out = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'build', 'site'))
    wmsx = os.path.join(ROOT, 'web', 'wmsx.js')
    if not os.path.exists(wmsx):
        sys.exit('ERRO: falta web/wmsx.js (make setup)')
    lista = jogos()
    log(f'{len(lista)} jogos: {", ".join(m["id"] for m in lista)} -> {out}')
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(os.path.join(out, 'fonts'))
    gera_fonte(carrega_game(FONTE_SITE).FONT, 'msx', os.path.join(out, 'fonts', 'msx.ttf'))
    for sub, arqs in (('css', ('msx.css', 'jogar.css')), ('js', ('jogar.js',))):
        os.makedirs(os.path.join(out, sub))
        for a in arqs:
            shutil.copy(os.path.join(ASSETS, a), os.path.join(out, sub, a))
    shutil.copy(wmsx, os.path.join(out, 'wmsx.js'))
    escreve(os.path.join(out, '.nojekyll'), '')

    info = {}
    for i, m in enumerate(lista, 1):
        jogo = m['id']
        log(f'{i}/{len(lista)} {jogo}')
        game = carrega_game(jogo)
        d = os.path.join(out, jogo)
        rom = os.path.join(ROOT, 'build', jogo, f'{jogo}.rom')
        if not os.path.exists(rom):
            sys.exit(f'ERRO: falta {rom} (make GAME={jogo})')
        os.makedirs(d)
        shutil.copy(rom, d)
        gera_fonte(game.FONT, f'msx-{jogo}', os.path.join(d, 'fonte.ttf'))
        telas = {m['capa'], *m.get('telas', []), *(p['tela'] for p in m.get('solucao', []))}
        for t in sorted(telas):
            tela(acha_tela(jogo, t), os.path.join(d, 'telas', f'{t}.png'))
        sol_dir = os.path.join(ROOT, 'games', jogo, 'solucao')
        if os.path.exists(os.path.join(sol_dir, 'index.html')):
            copia_solucao(sol_dir, os.path.join(d, 'solucao'))
            tem_sol = True
        elif m.get('solucao'):
            escreve(os.path.join(d, 'solucao', 'index.html'), pagina_solucao(m, i))
            tem_sol = True
        else:
            tem_sol = False
        f, kb, salas, jog = ficha(m, game)
        info[jogo] = (f, kb, salas, jog, tem_sol)
        escreve(os.path.join(d, 'index.html'), pagina_jogo(m, info, i))
        escreve(os.path.join(d, 'jogar.html'), pagina_jogar(m))
    escreve(os.path.join(out, 'index.html'), capa_site(lista, info))
    total = sum(os.path.getsize(os.path.join(a, b)) for a, _, bs in os.walk(out) for b in bs)
    log(f'pronto: {total // 1024} KB em {out}')


if __name__ == '__main__':
    main()
