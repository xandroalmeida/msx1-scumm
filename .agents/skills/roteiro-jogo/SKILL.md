---
name: roteiro-jogo
description: Cria o roteiro (games/<jogo>/ROTEIRO.md) de um novo jogo de aventura point-and-click para o engine MSX1-SCUMM — premissa, personagens, mapa de salas, cadeia de puzzles por ato, itens e encaixe nos limites do engine e do MSX1. Use quando o usuário pedir uma história, ideia, roteiro ou "um jogo novo", ou quiser revisar/estender o roteiro de um jogo existente, antes de qualquer código.
---

# Roteiro de um novo jogo

O roteiro vem **antes** do código e precisa de aprovação do usuário. Modelo de referência:
[games/estacao-kraken/ROTEIRO.md](../../../games/estacao-kraken/ROTEIRO.md) (leia-o antes de escrever).

## Fluxo

1. **Entenda o pedido.** Se o usuário só deu um tema, proponha; não faça questionário. Pergunte apenas
   o que muda o jogo inteiro e não dá para supor (ex.: "um ou vários jogáveis?") — e no máximo uma vez.
2. **Escreva a versão 1** direto em `games/<slug>/ROTEIRO.md` (slug em minúsculas com hífen, sem
   acento). Use a estrutura abaixo.
3. **Feche com decisões abertas**: liste de 3 a 5 pontos numerados que o usuário pode decidir
   (vilão, final alternativo, nº de jogáveis, tom, cronômetro...), cada um com a sua recomendação.
4. **Revise** com as respostas: suba a versão no subtítulo (*"Roteiro, versão 2. Decisões: ..."*).
   Só comece `game.py`/`script.scu` depois do "aprovado".
5. Ao implementar, quando algo divergir do roteiro, **atualize o ROTEIRO.md** e avise o usuário.

## Estrutura do ROTEIRO.md (PT-BR)

```
# NOME DO JOGO — Subtítulo
*Roteiro, versão N. Decisões: ...*
## Premissa          — lugar, época, o que está em jogo, o vilão e o motivo dele; quem ficou e por quê
## Tom               — gênero, de onde vem o humor, o que nunca acontece (morte, beco sem saída)
## Personagens       — tabela: Personagem | Papel | Pode | Não pode
## (mecânica-tema)   — opcional: o fio condutor (ex.: contagem regressiva só dramática)
## Mapa (N salas)    — diagrama ASCII numerado com as ligações e quem passa onde
## Roteiro           — ### Ato 1 / 2 / 3: cutscene de abertura, salas na ordem, puzzle por puzzle,
                       com as falas-chave entre *"ASPAS EM MAIÚSCULAS"*
## Itens             — tabela: Item | Onde | Quem usa | Para quê
## Encaixe no engine e no MSX1 — volume, sprites, verbos, som, senha, paleta, o que falta no engine
```

## Regras de design

- **Original**: nada de nomes, personagens, cenários, falas ou enredo de jogos existentes (nem
  "inspirado em X com outro nome"). Ambientação brasileira ou ficção própria é bem-vinda.
- **Sem morte e sem beco sem saída**: todo item necessário pode ser obtido depois; nenhuma ação
  quebra o jogo. Falha = fala engraçada + tentar de novo.
- **Puzzles justos**: cada solução tem uma dica no mundo (fala, OLHAR, item que "quase" funciona).
  Um puzzle por obstáculo; cadeias curtas (2–4 passos). No ato do meio, partes em qualquer ordem.
- **Vários jogáveis**: o que um pode e o outro não gera os puzzles de cooperação (DAR item, um abre
  e outro passa). Jogável novo entra fora de cena (`room=None`) e aparece por script.
- **Ato 1 = tutorial**: ensina os verbos usando cada um pelo menos uma vez, em 2–3 salas.
- **Falas**: maiúsculas, **até 2 linhas de 32 caracteres** por mensagem (64 no total; o build recusa
  mais). Humor vem dos personagens; antagonistas podem não falar (só som/luz).
- **Itens**: rótulo ≤ 9 caracteres no inventário (até 6 itens visíveis por personagem); nome de objeto
  ≤ 24.

## Limites do engine/MSX1 (para o "Encaixe")

- **Salas**: 256×128 por sala. Tile (até 171 tiles únicos, rolagem até 64 colunas) ou **bitmap**
  (estilo Estação Kraken, 32 colunas, arte rica — ver skill `arte-msx1`). ~9–12 KB por sala bitmap,
  ~2 KB por sala tile; ROM até 512 KB. Sala bitmap não tem "luz apagada".
- **Atores**: até 6 (jogáveis + NPCs). Sprites de 1 cor, 4 por linha: 3 atores na mesma altura + cursor
  piscam — separe os personagens nos puzzles.
- **Objetos**: até 128 no jogo (cada um custa ~20 B do banco GLOBAL de 16 KB), 32 (objetos+atores) por sala; 2 estados de imagem por objeto.
- **Verbos**: 12 na grade 3×4 (ANDAR, OLHAR, PEGAR, TROCAR, ABRIR, FECHAR, USAR, DAR, MOVER, FALAR,
  LIGAR + 1 temático, como TOCAR). Diálogos são falas encadeadas, sem árvore de escolhas.
- **Som**: PSG — efeitos curtos e músicas de 2 vozes; um motivo musical curto funciona bem como tema.
- **Senha** no lugar de save: até 96 bits (20 caracteres). Planeje o que precisa ser lembrado
  (variáveis, estados, donos de itens, sala de cada jogável); final de ato = boa hora para a senha.
- **Tela**: 2 linhas de mensagem em cima; sem retratos nem texto longo — cutscenes são falas + sprites
  andando + sons.

## Entrega

Diga em poucas linhas o caminho do ROTEIRO.md, o resumo (premissa em 1 frase, nº de salas/atos/
jogáveis) e as decisões abertas numeradas. Depois da aprovação, o próximo passo é o
[games/AGENTS.md](../../../games/AGENTS.md) (criar `game.py`, `script.scu`, `play.py`) — ato por ato,
com validação no WebMSX entre os atos.
