# MSX1-SCUMM

Engine de aventura point-and-click estilo SCUMM para MSX1 (Z80, TMS9918, 64 KB) e os jogos feitos
com ele. **Um engine só** (`engine/`) e um compilador só (`tools/sfc.py`): cada jogo em `games/<nome>/` é
só conteúdo (`game.py` + `script.scu`) e o teste dele (`play.py`). Todo jogo sai como MegaROM ASCII16 de
128 KB. A análise de viabilidade original está em [VIABILIDADE.md](VIABILIDADE.md).

| Jogo | O que é |
|---|---|
| [`games/serra-fria`](games/serra-fria/README.md) | *Serra Fria — Rádio Fantasma*: 8 salas, 2 personagens jogáveis, NPCs, som, senha |
| `games/demo` | a demo do POC (HALL → GARDEN, capacho/chave/porta), portada para o engine v2 |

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
| `tools/mkrom.py` | engine (banco 0) + bancos de dados → MegaROM ASCII16 |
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
