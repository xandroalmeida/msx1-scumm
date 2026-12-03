# MSX1-SCUMM

Engine de aventura point-and-click estilo SCUMM para MSX1 (Z80, TMS9918, 64 KB) e os jogos feitos
com ele. **Um engine só** (`engine/`) e um compilador só (`tools/sfc.py`): cada jogo em `games/<nome>/` é
só conteúdo (`game.py` + `script.scu`) e o teste dele (`play.py`). Todo jogo sai como MegaROM ASCII16 de
128 KB. A análise de viabilidade original está em [VIABILIDADE.md](VIABILIDADE.md).

| Jogo | O que é |
|---|---|
| `games/estacao-kraken` | *Estação Kraken — Contagem Regressiva em Titã* ([roteiro](games/estacao-kraken/ROTEIRO.md), [solução](games/estacao-kraken/solucao/index.html)): salas bitmap pintadas em cor real; 3 atos e 2 finais (15 salas, 3 personagens jogáveis) |
| `games/festa-do-arthur` | *A Festa do Arthur — Convites por Itu* ([roteiro](games/festa-do-arthur/ROTEIRO.md), [solução](games/festa-do-arthur/solucao/index.html)): Itu de verdade em salas pintadas pelo Codex; 2 jogáveis (Arthur e o buldogue Loper), 9 amigos para convidar |
| [`games/serra-fria`](games/serra-fria/README.md) | *Serra Fria — Rádio Fantasma*: 8 salas, 2 personagens jogáveis, NPCs, som, senha |
| `games/demo` | a demo do POC (HALL → GARDEN, capacho/chave/porta), portada para o engine v2 |

**Jogue no navegador:** https://xandroalmeida.github.io/msx1-scumm/ (site gerado por `make site` e
publicado pelo GitHub Actions a cada push na `main`).

## Build

Tudo é instalado **dentro da pasta do projeto**: `.tools/` (SDCC), `.venv/` (Python do teste) e
`web/wmsx.js` (WebMSX). Nada vai para o sistema. O `setup` só precisa de `brew` (usado apenas para
baixar o bottle do SDCC, sem instalar), `python3` e `curl`.

```
make setup                 # baixa SDCC, venv de teste e WebMSX para dentro do projeto
make [GAME=serra-fria]     # build/<jogo>/<jogo>.rom
make test [GAME=...]       # joga o jogo inteiro num MSX emulado headless
make all-games | test-all  # todos os jogos de games/
make run [GAME=...]        # WebMSX em http://127.0.0.1:8765/index.html?game=<jogo> (links p/ os outros)
make site | site-run       # site do GitHub Pages em build/site | servido em http://127.0.0.1:8766/
make clean                 # apaga build/ e as ROMs copiadas para web/
make distclean             # apaga também tudo que o setup baixou (sobra só o código-fonte)
```

Controles (todos os jogos): setas movem a mira, espaço clica (e pula falas em cutscene), joystick na
porta 1. A letra em destaque de cada verbo o escolhe pelo teclado e 1–6 escolhem o item do
inventário. F1 mostra a senha e F2 carrega uma, nos jogos que declaram `SAVE`.

## Estrutura

| Caminho | O que é |
|---|---|
| `engine/engine.c`, `engine/crt0.s` | engine v2: VM de scripts com threads, salas com walkboxes, objetos, vários atores, verbos com atalhos, inventário por personagem, som PSG, senha; I/O direto no hardware |
| `tools/sfc.py` | compilador de recursos: arte (Python ou PNG) → tiles Screen 2 com relatório de *color clash*, sprites com padrões compartilhados, scripts → bytecode, som/música, tabela da senha; empacota em bancos de 16 KB |
| `tools/bitmap.py`, `tools/paint.py` | salas bitmap: pintura em alta resolução (gradiente, luz, brilho, sombra) ou PNG → 512 tiles únicos |
| `tools/screen2.mjs`, `tools/sc2enc.mjs` | conversor de imagens reais para Screen 2 do projeto msx1-image (rodado pelo Node) |
| `tools/mkrom.py` | engine (banco 0) + bancos de dados → MegaROM ASCII16 (128, 256 ou 512 KB) |
| `test/msxsim.py` | MSX headless (Z80 + TMS9918 + PPI + PSG + mapper ASCII16) com screenshot em PNG |
| `test/harness.py` | funções comuns dos testes: estado da VM, VRAM vs. composição esperada, cursor, verbos, atalhos, senha, som |
| `games/<jogo>/game.py` | arte, salas, objetos, atores, costumes, fonte, verbos (e papéis: andar/usar/dar/trocar), sons, música, senha, textos da interface |
| `games/<jogo>/script.scu` | scripts do jogo |
| `games/<jogo>/play.py` | playthrough automático do jogo |
| `web/index.html` | página do WebMSX, escolhe o jogo por `?game=` |

## Novo jogo

Crie `games/<nome>/` com `game.py`, `script.scu` e `play.py`; a demo é o menor exemplo. O que o
engine precisa saber vem de `game.py`:

- `VERB_LAYOUT`: tuplas `(nome, linha, coluna, tecla[, rótulo])`;
- `VERB_ROLES`: obrigatório `walk`; opcionais `use`, `give` e `switch`;
- `CURSOR_HOT`: ponto ativo da mira;
- `UI`: textos da interface;
- opcionais: `SOUNDS`, `MUSIC`, `ENGINE_SOUNDS` (pickup/door) e `SAVE`.

Depois: `make GAME=<nome>`, e acrescente o jogo ao mapa `GAMES` de `web/index.html`.

### Salas bitmap

Uma sala com `paint=` (função que pinta num `tools/paint.Canvas`, em coordenadas 256×128) ou `image=`
(PNG/foto 2:1) vira bitmap: a imagem é convertida pelo conversor do msx1-image (método `method=`,
padrão `spatial`) e cada célula 8×8 ganha padrão próprio (192 tiles no banco 0 da VRAM, 256 no banco
1, 64 no banco 2). Objetos com `images` são pintados por `o['paint'](cv, estado)` e o engine copia as
células deles para a VRAM; os sem `images` fazem parte do fundo. Limites: largura 32 (sem rolagem),
sem `lights off`, ~11 KB por sala (uma sala por banco). Precisa do Node.js (`node`) no PATH; as
conversões ficam em cache em `build/<jogo>/sc2cache`. Paleta: azuis, ciano, verde, magenta e laranja
convertem bem; cinza azulado vira ruído.
