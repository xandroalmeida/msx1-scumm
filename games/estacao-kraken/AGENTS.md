# AGENTS.md — Estação Kraken

*Contagem Regressiva em Titã*. Roteiro aprovado: [ROTEIRO.md](ROTEIRO.md) — siga-o; mudanças de
história passam pelo usuário (e atualize o ROTEIRO quando a implementação divergir).

## Estado

- Ato 1 (LAB, CORREDOR, HIDRO) e ato 2 (ANEL, ENFERMARIA, ALOJAMENTOS, OFICINA, MARGEM, TORRE,
  COMANDO, DADOS) prontos e cobertos pelo `play.py`.
- **Falta o ato 3**: CONTROLE DO REATOR, REATOR (só o FAÍSCA), DOCA DE EVACUAÇÃO; desligamento com duas
  chaves (Bento no comando + Iara com a CHAVE RESERVA do armário do Bento), o ESPINHO, a volta dos
  Silenciosos e a escolha final (ficar = final verdadeiro; fugir = final incompleto com senha).
  O `script progresso` hoje termina com "FIM DO ATO 2" — é o gancho para o ato 3.

## Decisões fixas

- Alienígenas (Silenciosos) são **só vilões**; **sem cronômetro real** (a ARGO anuncia o tempo);
  final alternativo mantido; Bento vira jogável após o resgate.
- A ARGO não tem sprite: fala com `narrate "ARGO: …"` (cor do narrador = ciano).
- Atores 1–3 = IARA, FAÍSCA, BENTO (jogáveis); BENTO_PRESO e SENTINELA são NPCs. Bento e FAÍSCA
  nascem fora de cena (`room=None`). Não reordene os atores (a senha guarda donos com 3 bits).
- O motivo de 4 notas (`sound SINAL`) é o fio condutor: lacre, Espinho e o final.

## Arte (salas bitmap)

- Todas as salas são `paint=` em `game.py`, 32 colunas, pintadas com `tools/paint.py`.
- Paleta que converte bem: azul (paredes `interior()`), ciano, verde, magenta, laranja (céu de Titã),
  cinza neutro. **Evite cinza azulado** (vira ruído). Use `post_*` com `vignette` ≤ 0,3.
- Helpers do jogo: `interior()`, `slide_door()`, `saturn_window()`, `titan_sky()`, `door_sign()`.
- Objeto com imagem cobre o retângulo inteiro (`rect`): pinte dentro dele; objetos sobrepostos são
  compostos em ordem de id.
- ~9–12 KB por sala (uma por banco); a ROM está em 256 KB e pode ir a 512 KB.

## Teste

`make test GAME=estacao-kraken` joga os atos 1 e 2, confere VRAM das salas bitmap, som e as senhas
(ato 1 e fim do ato 2). Ao acrescentar o ato 3, estenda o `play.py` e mantenha a checagem de senha
no fim.
