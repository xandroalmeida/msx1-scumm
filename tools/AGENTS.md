# AGENTS.md — tools/

| Arquivo | Papel |
|---|---|
| `sfc.py` | compilador comum: `games/<jogo>/game.py` + `script.scu` → `build/<jogo>/bank01..NN.bin`, `layout.json`, prévias |
| `mkrom.py` | `engine.ihx` (banco 0) + bancos de dados → MegaROM ASCII16; cresce 128 → 256 → 512 KB |
| `bitmap.py` | salas bitmap: imagem 256×128 → 512 células Screen 2 (cache em `build/<jogo>/sc2cache`) |
| `paint.py` | `Canvas` de pintura em cor real (4× a resolução da sala): gradientes, painéis, luz, esfera, sombra |
| `screen2.mjs` | **cópia** de `../msx1-image/web/screen2.mjs` (conversor de imagens reais para Screen 2) |
| `codex_art.py` | arte gerada pelo Codex e versionada em `games/<jogo>/art/` (skill `imagens-codex`); `apply()` é chamado pelo `sfc.py` |
| `sc2enc.mjs` | ponte Node: `node sc2enc.mjs MÉTODO in.rgba out.vram [...]` |
| `mksite.py` | site do GitHub Pages (`make site` → `build/site/`): lê `games/*/site.json`, ROMs, screenshots do teste e `web/wmsx.js`; gera as fontes TTF a partir do `FONT` dos jogos (fontTools) |
| `site/` | CSS e JS estáticos do site (`msx.css`, `jogar.css`, `jogar.js` = player em tela cheia com efeito de TV) |

`sfc.py` roda com o Python do `.venv` (Pillow, numpy) — `make` já faz isso.

## sfc.py — como é organizado

1. Carrega `game.py` como módulo; aplica padrões (`SOUNDS`, `MUSIC`, `SAVE`, `UI`, …).
2. **Salas**: uma `Blob` por sala (tiles ou bitmap), empacotadas *first fit* nos bancos 2+.
3. **Banco 1 GLOBAL**: cabeçalho (ordem fixa = `H_*` do engine), som, fonte, sprites, costumes, atores,
   tabela de salas, nomes, verbos, scripts compilados, objetos, SAVE, defaults. Máx. 16 KB.
4. **Falas** (`say`/`sayas`/`narrate`) não ficam no GLOBAL: cada texto vira uma `Blob` (deduplicada) e
   vai para o espaço livre dos bancos de dados (`OP_SAYB`).
5. `Linker` resolve `ref` (endereço 0x8000+off) e `refbank` (nº do banco).

Mudanças que exigem mexer no engine junto: cabeçalho GLOBAL, layout de sala/objeto, opcodes, SAVE.

## DSL `script.scu`

Blocos: `script NOME`, `room SALA enter`, `on VERBO OBJ [with ITEM]`, `default VERBO...`; `end` fecha.
Comandos: `say "…"`, `sayas ATOR "…"`, `narrate "…"`, `waitmsg`, `walk ATOR x y`, `waitwalk ATOR`,
`put ATOR SALA x y` (`SALA` = `NENHUMA` tira de cena), `face ATOR left|right`, `state OBJ n`,
`pickup OBJ`, `destroy OBJ`, `give OBJ ATOR|ego`, `setvar V n`, `incvar V`, `delay n`, `break`, `stop`,
`cutscene on|off`, `lights on|off`, `setego ATOR`, `start SCRIPT`, `startglobal SCRIPT`, `sound NOME`,
`music NOME|off`, `if [not] state OBJ n | var V n | owned OBJ | ego ATOR | near A B dist | inroom ATOR SALA`,
`else`, `endif`, `loop`, `endloop`.
Falas: **até 2 linhas de 32 caracteres** (quebra automática; `|` força quebra) — o build falha se passar.
Rótulos de item ≤ 9 caracteres; de objeto ≤ 24.

## Salas bitmap (resumo)

`room['paint'](cv)` ou `room['image']` (PNG 2:1) + `room['post'](cv)` opcional (vinheta/luz final);
`method` = `spatial` (padrão, melhor), `detail`, `gradients`, `closeTones`. Objetos com `images` são
pintados só nas renders deles (`o['paint'](cv, estado)`, com `context` para o estado de outros objetos);
objetos sem `images` fazem parte do fundo. Cada render é uma conversão (~0,5 s, com cache).
Com `room['image']`, um objeto pode ter `art={estado: 'arquivo'}`: o retângulo dele é copiado desse
arquivo (variação da mesma sala) em vez de pintado.
Para rascunhar e comparar os métodos fora do build: skill `arte-msx1` (`.agents/skills/arte-msx1/`).

## screen2.mjs

É cópia de outro projeto do mesmo autor (`../msx1-image`). Não edite aqui; se o conversor melhorar
lá, copie de novo (a primeira linha marca a origem) — o hash do arquivo invalida o cache sozinho.
