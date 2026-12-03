# AGENTS.md — test/

- `msxsim.py`: MSX1 headless — CPU do pacote `z80`, VRAM/registradores do TMS9918, PPI (matriz de
  teclado), PSG com histórico (`psg_hist`), mapper ASCII16, `text_row`, screenshot PNG.
  **Não modela** temporização de acesso à VRAM, interrupções nem perda de escrita: algo pode passar
  aqui e falhar no MSX real (escrever na VRAM rápido demais com a tela ligada, por exemplo).
- `vivo.py`: modo ao vivo — `VIVO=1 make test GAME=<jogo>` roda em tempo real (`VIVO=2` = dobro) e
  transmite a tela em http://127.0.0.1:8767/ com o log ao lado; cutscenes seguram ~2,5 s por fala.
- `harness.py`: importado pelo `games/<jogo>/play.py` (`from harness import *`). O jogo vem de
  `GAME` (env) ou da pasta do script; carrega `build/<jogo>/layout.json`.

## Helpers principais

`wait_msg(substr)`, `skip_cutscene()`, `idle()`, `do(VERBO, OBJ, with_item=, expect=, keys=)`,
`go(OBJ_PORTA, SALA)`, `trocar()`, `shot(nome)` (screenshot + `verify_screen`), `check(cond, texto)`,
`var()`, `state()`, `owner()`, `actor(nome, campo)`, `room()`, `ego_name()`, `msg()`, `text(linha)`,
`press(tecla)` (nomes do `KEYS` do msxsim: `'T'`, `'f1'`, `'space'`…), `read_password()`,
`type_password()`, `save_snapshot()`, `sfx_seen(f0, noise=)`, `finish()` (resultado + código de saída).

## Convenções

- `verify_screen` compara a tabela de nomes com o mapa esperado; em sala bitmap compara também
  **padrões e cores** (fundo + imagens de objetos presentes, em ordem de id).
- Use os papéis de verbo do layout (`ROLE['walk']`, `ROLE['switch']`), nunca nomes fixos de verbo.
- O laço do jogo pode levar mais de um frame (carga de sala bitmap, F1/F2 com senha longa): os helpers
  esperam a tela estabilizar. Ao escrever um helper novo, espere uma condição, não um nº fixo de frames.
- Atores podem cobrir o ponto de clique de um objeto (o engine prioriza atores): no script, afaste o NPC
  ou ajuste o `walk=` do objeto.
- Screenshots em `build/<jogo>/shots/NN_nome.png` — olhe-os ao mexer em arte.
