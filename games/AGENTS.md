# AGENTS.md — games/

Cada subpasta é um jogo (o Makefile descobre por `games/*/script.scu`): só conteúdo, nunca código de engine.

| Arquivo | O que é |
|---|---|
| `game.py` | arte, salas, objetos, atores, costumes, fonte, verbos e papéis, som, música, SAVE, textos da UI |
| `script.scu` | scripts (DSL documentada em [tools/AGENTS.md](../tools/AGENTS.md)) |
| `play.py` | playthrough automático do início ao fim (`make test GAME=<jogo>`) |
| `site.json` | página do jogo no site do GitHub Pages (obrigatório, menos na demo/POC) |
| `solucao/index.html` | opcional: página de solução própria (com `gerar.py` para as imagens); sem ela, a solução sai dos `passos` do `site.json` |
| `README.md` / `ROTEIRO.md` | opcional: solução, roteiro |

Jogos: `demo` (POC, salas tile, inglês), `serra-fria` (salas tile, 2 jogáveis), `estacao-kraken`
(salas bitmap, 3 jogáveis — ver [estacao-kraken/AGENTS.md](estacao-kraken/AGENTS.md)).

## Criar ou estender um jogo

1. Roteiro primeiro: história, salas, cadeia de puzzles — aprovado pelo usuário antes de codar.
   O jogo tem de ser **original**.
2. `game.py` obrigatórios: `ROOMS`, `OBJECTS`, `ACTORS`, `COSTUMES`, `VERB_LAYOUT`
   `(nome, linha, coluna, tecla[, rótulo])`, `VERB_ROLES` (`walk` obrigatório; `use`, `give`,
   `switch`), `CURSOR`, `FONT`. Opcionais: `SOUNDS`, `MUSIC`, `ENGINE_SOUNDS` (`pickup`, `door`),
   `SAVE`, `UI`, `CURSOR_HOT`, `NARRATOR_COLOR`, `UI_COLOR`.
3. Objeto: `rect=(coluna, linha, larg, alt)` em tiles relativos à sala; `walk=(x, y)` em pixels;
   `item=True` vai para o inventário; `images=(estados com imagem)`; `hidden=True` some no estado 0;
   `context={OBJ: estado}` para pintar a imagem com outro objeto num estado. Atores também são objetos
   (`actor='NOME'`, `room=None`).
4. Ator: `room=None` = fora de cena (o TROCAR ignora). Item que nasce sem lugar: `room=None` + `give`.
5. Toda sala precisa de uma saída de volta; as portas são objetos com `on ANDAR PORTA → put ego SALA x y`.
6. `SAVE`: tudo que muda o mundo (vars, estados, donos, salas dos jogáveis, `ego`). Dono com 2 bits
   não distingue o 3º jogável de "sumiu" — use 3 bits se o item puder estar com o ator 3+. NPCs
   reposicionados por script de entrada de sala (`room X enter`), não pela senha.
7. Acrescente o jogo ao mapa `GAMES` de `web/index.html`, escreva o `play.py` cobrindo a solução
   inteira + senha, e rode `make test-all`.
8. Crie o `site.json` e a solução (ver abaixo) e rode `make site`; confira em `make site-run`.

## Tela de abertura e menu (opcional)

- Uma sala bitmap com `title=True` (e `music='...'`), **a última de `ROOMS`**: fica fora da senha e não
  muda os ids das outras. O engine mostra a imagem com `UI['title']` na linha 0 e o menu INICIAR /
  AJUDA embaixo, antes do script `boot`. Sem essa sala o jogo começa direto, como antes.
- `HELP = ['página|linha|...', ...]`: páginas da ajuda, até 21 linhas de 31 caracteres. Não use
  `# $ % & * + ; < = > @ [` (são acentos na fonte).
- No `play.py`, chame `title_menu(help_pages=(...))` antes do resto.

## Arte

- Salas tile: desenho no `Canvas` do sfc com paleta TMS9918 (1–15), alinhado a 8 px; o build gera
  `clash_*.png` se alguma linha de 8 px tiver mais de 2 cores — mantenha 0.
- Salas bitmap: ver tools/AGENTS.md. Confira `build/<jogo>/preview_*.png` (o que o MSX mostra) contra
  `source_*.png` (a pintura) e os screenshots do teste.

## Site (GitHub Pages)

`make site` testa todos os jogos e roda `tools/mksite.py`, que monta `build/site/` (publicado pelo
`.github/workflows/pages.yml` a cada push na `main`). Estética de revista em disquete da cena MSX do
começo dos anos 90: paleta TMS9918, fonte 5x7 do engine convertida em TTF, barras de raster, scroller.
Entra no site **todo jogo com `site.json`**; a demo/POC fica de fora (não crie `site.json` nela).

Por jogo o site gera: `<jogo>/index.html` (detalhes), `<jogo>/jogar.html` (WebMSX em tela cheia com
efeito de TV: varredura, vinheta, chiado, ligar do tubo; a barra do topo liga/desliga o efeito e a
moldura), `<jogo>/solucao/`, `<jogo>/<jogo>.rom` (download), `<jogo>/fonte.ttf` (a fonte do jogo, no
título) e `<jogo>/telas/*.png` (screenshots do `play.py`, reduzidos a 256×192).

`site.json`:

| Campo | O que é |
|---|---|
| `ordem` | posição na lista da capa (1 = primeiro) |
| `titulo`, `subtitulo`, `genero` | cabeçalho |
| `chamada` | uma frase de venda (capa e página do jogo) |
| `historia` | parágrafos da premissa, sem spoiler |
| `personagens` | `[[NOME, descrição], ...]` |
| `destaques` | 2–3 marcas curtas (`"2 finais"`) |
| `capa` | tela de capa; `telas`: a galeria. Nomes dos `shot('nome')` do `play.py`, **sem** o número |
| `solucao` | opcional: `[{"tela": nome, "texto": html}, ...]`, usado só se não houver `solucao/index.html` |

A ficha técnica (tamanho da ROM, salas, jogáveis, músicas, sons, bits da senha) sai sozinha do
`game.py` e da ROM. A solução própria (`solucao/index.html`) é copiada sem o `gerar.py`, com uma barra
de navegação do site injetada depois do `<body>`.

**Mantenha o site em dia**: jogo novo → `site.json` + solução; mudou o roteiro, as salas, os nomes dos
`shot()` ou a solução → atualize o `site.json` (e o `solucao/`) e rode `make site`. O `make site` para
com erro se uma tela citada não existir.
