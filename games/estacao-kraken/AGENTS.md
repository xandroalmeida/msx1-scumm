# AGENTS.md — Estação Kraken

*Contagem Regressiva em Titã*. Roteiro aprovado: [ROTEIRO.md](ROTEIRO.md) — siga-o; mudanças de
história passam pelo usuário (e atualize o ROTEIRO quando a implementação divergir).

## Estado

- Jogo completo: ato 1 (LAB, CORREDOR, HIDRO), ato 2 (ANEL, ENFERMARIA, ALOJAMENTOS, OFICINA, MARGEM,
  TORRE, COMANDO, DADOS) e ato 3 (CONTROLE, REATOR, DOCA, EPILOGO), com os dois finais; tudo coberto
  pelo `play.py`.
- Salas: 15 (o campo `room` da senha tem 4 bits: **não cabe uma 16ª sala** sem aumentar esses campos).
  Senha: 91 de 96 bits (19 caracteres).

## Decisões fixas

- Alienígenas (Silenciosos) são **só vilões**; **sem cronômetro real** (a ARGO anuncia o tempo);
  final alternativo mantido; Bento vira jogável após o resgate.
- A ARGO não tem sprite: fala com `narrate "ARGO: …"` (cor do narrador = ciano).
- Atores 1–3 = IARA, FAÍSCA, BENTO (jogáveis); BENTO_PRESO e SENTINELA são NPCs. Bento e FAÍSCA
  nascem fora de cena (`room=None`). Não reordene os atores (a senha guarda donos com 3 bits).
- O motivo de 4 notas (`sound SINAL`) é o fio condutor: lacre, Espinho e o final.

## Arte (salas bitmap)

- **As salas usam imagens geradas pelo Codex**, versionadas em `art/` ([art/README.md](art/README.md),
  skill `imagens-codex`). As funções `paint_*` abaixo são a referência de composição (`ARTE_CODIGO=1`
  volta a usá-las no build). Mudou a posição de um objeto? Mude o `paint_*` e regere a imagem.

- Todas as salas são `paint=` em `game.py`, 32 colunas, pintadas com `tools/paint.py`.
- Paleta que converte bem: azul (paredes `interior()`), ciano, verde, magenta, laranja (céu de Titã),
  cinza neutro. **Evite cinza azulado** (vira ruído). Use `post_*` com `vignette` ≤ 0,3.
- Helpers do jogo: `interior()`, `slide_door()`, `saturn_window()`, `titan_sky()`, `door_sign()`.
- Objeto com imagem cobre o retângulo inteiro (`rect`): pinte dentro dele; objetos sobrepostos são
  compostos em ordem de id.
- ~9–12 KB por sala (uma por banco); a ROM já está em 512 KB (o máximo).

## Teste

`make test GAME=estacao-kraken` joga os três atos e os dois finais, confere a VRAM das salas bitmap, o som
e as senhas (ato 1, fim do ato 2 e antes da escolha final).

## Página de solução

`solucao/index.html` (estática, abre direto no navegador) usa as imagens de `solucao/img/`: as salas
pintadas em cor real e as prévias do MSX1. Mudou arte ou sala? `make GAME=estacao-kraken` e
`.venv/bin/python games/estacao-kraken/solucao/gerar.py`; mudou a solução? edite o HTML.
