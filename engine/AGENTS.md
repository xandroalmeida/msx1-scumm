# AGENTS.md — engine/

`engine.c` (SDCC 4.6, `-mz80`, sdcccall(1)) + `crt0.s` (cabeçalho da ROM, slot da página 2, banco 1).
Compilado **uma vez** para todos os jogos (`build/engine/`). Tudo que é do jogo vem dos bancos de dados.

## Orçamento

- Código em **0x4010–0x7FFF (banco 0, máx. 16 384 B)** — `mkrom.py` imprime o uso; hoje ~13,8 KB.
  Prefira código pequeno: `--opt-code-size`, sem tabelas grandes em ROM.
- RAM a partir de 0xC000 (dados ~2,2 KB), pilha em 0xF380 para baixo. Interrupções desligadas
  (`di`); o laço principal sincroniza por *polling* do bit 7 do status do VDP (`wait_vblank`).
- CPU: ~34% de um frame em média. Um laço que demore mais que um frame atrasa leitura de teclas —
  o harness tolera, mas evite trabalho pesado por frame.

## Mapa de memória / bancos

- Página 2 (0x8000) = banco 1 GLOBAL por padrão (`map(GBANK)`). Para ler dados de sala/textos:
  `map(room_bank)` / `map(banco)` → ler → **sempre `map(GBANK)` de volta** antes de tocar em `U8/U16(H_*)`.
- Cabeçalho do GLOBAL (`H_*`, offsets a partir de 0x8000): BOOT 0, VERBS 2, DEFAULTS 4, OBJECTS 6,
  NOBJ 8, ROOMS 9, FONT 11, SPRITES 13, NSPR 15, ACTORS 16, NACT 18, NVERBS 19, COSTUMES 20, NARR 22,
  UICOLOR 23, SFX 24, MUSIC 26, NOTES 28, SAVE 30, NSAVE 32, VROLES 33 (4 B), CURHOT 37, UI 39.
  **Mudou aqui → mude junto o `sfc.py` (bloco "banco GLOBAL").**
- Sala (6 B na tabela ROOMS): banco, ponteiro, spawn x (u16), spawn y. Cabeçalho da sala: largura, nº de
  tiles (**0 = sala bitmap**), padrões, cores, mapa, nbox, boxes, nexthop, gates, script de entrada.
- Objeto: `OBJ_SIZE` 20 B (sala, x, y, w, h, flags, walk x/y, estado inicial, img0, img1, nome, verbos,
  ator). Flags `OF_HIDDEN0`, `OF_DARKOK`, `OF_ACTOR`.

## Salas

- **Tile** (`n > 0`): até 171 tiles únicos carregados igual nos 3 bancos; `roommap` com largura até 64
  (rolagem). Imagens de objeto = índices de tile copiados no `roommap`.
- **Bitmap** (`n == 0`): 512 células únicas, largura 32, sem rolagem. Tile linear t = linha*32+coluna:
  linhas 0–5 → banco 0 da VRAM (tiles 0–191; 192–255 = fonte), 6–13 → banco 1, 14–15 → banco 2 (0–63;
  172–191 = destaques dos verbos/inventário). Objetos: `bm_cells` copia padrões+cores com a tela ligada;
  `bm_refresh` devolve o fundo e redesenha os objetos que se cruzam. Sem `lights off` em sala bitmap.

## VM de scripts

- Threads cooperativas (`NTHREADS` 8), flags `TF_SENTENCE`, `TF_ROOM` (mortas ao trocar de sala).
- Opcodes 0–35 (`enum OP_*`), mesma numeração do `OP` em `tools/sfc.py`. **Opcode novo = no fim do
  enum + no `OP` do sfc + no `stmt()` do compilador.** `OP_SAYB` (35) = fala num banco de textos
  (quem, banco, ponteiro) copiada para `msgtxt`.
- Limites: `MAXOBJ` 128, `MAXACT` 6, `MAXBOX` 8, `vars[64]`, `robj[32]` (objetos+atores por sala).
  Ao subir um limite, suba o equivalente em `sfc.py` (`MAX_*`).

## Senha

- Tabela SAVE (tipo, índice, bits); 8 bits de checksum + campos; LFSR embaralha; 5 bits/caractere,
  alfabeto `ABCDEFGHJKLMNPQRSTUVWXYZ23456789`; até 96 bits (20 caracteres, grupos de 5).
- `pw_check` usa 8 bytes quando a senha tem ≤13 caracteres (compatibilidade com senhas já distribuídas)
  e 12 bytes acima disso. Não mude isso sem necessidade.

## Som

PSG: efeitos no canal C (4 bytes/frame), música nos canais A/B (streams nota,frames; 0xFF loop, 0xFE fim).
R7 = 0x98/0xBC (preserva os bits de E/S do PSG — o joystick depende disso).

## Armadilhas conhecidas

- SDCC 4.6 com IY: copie membros/globais para locais antes de laços (ver `blit_obj`).
- Escrever na VRAM com a tela ligada: use os laços em C (`vdp_write`); `otir` só com a tela desligada
  (`vdp_reg(1, 0x82)`) ou para 32 bytes (`out_row32`).
- `TROCAR` só vai para jogáveis com `room != 0`; sem ninguém mostra `UI_ALONE`.
- Sprites: padrão 63 = cursor, 62 = seta amarela sobre o personagem selecionado (só aparece com outro
  jogável na sala; `MARKER` no `game.py` troca o desenho). Costumes usam os padrões 0–61.
