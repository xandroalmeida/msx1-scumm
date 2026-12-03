# A FESTA DO ARTHUR — Convites por Itu

*Roteiro, versão 2. Decisões: salas geradas pelo Codex a partir de fotos reais de Itu; amigos pintados
nas salas; o campinho virou o estádio do Ituano; o Loper (buldogue francês) é o segundo jogável; a
Sprissa passa a se chamar Sbrissa; música na abertura e, durante o jogo, uma música infantil discreta.*

## Premissa

**Itu, interior de São Paulo, hoje.** Itu é a "cidade dos exageros", com orelhão e semáforo gigantes
na praça, e o "berço da República". Num sábado de manhã, o **Arthur**, de 11 anos, acorda com uma
missão: amanhã é o aniversário dele, e os **9 convites** da festa ainda estão na gaveta. A mãe avisa
que a festa só acontece se os amigos souberem dela. O problema é que é sábado e cada amigo se enfiou
num canto diferente da cidade. O **Loper**, o buldogue francês do Arthur, vai junto na cestinha da
bicicleta.

Não há vilão. O obstáculo é a vida de cada amigo: uma está presa num trabalho de escola, outra
brincando de esconde-esconde, outro sem pilha na câmera. Cada um só aceita o convite depois que o
Arthur (e o Loper) resolvem o problema dele.

## Tom

Aventura leve e cotidiana, para toda a família. O humor vem dos amigos, cada um com a sua mania, do
Loper (um cachorro que acha que tudo é comida ou brincadeira) e dos exageros da cidade (*"EM ITU ATÉ
O PROBLEMA É GRANDE."*). Ninguém se machuca, não há pressa e não há beco sem saída: todo item pode ser
pego de novo e todo lugar continua aberto até o fim.

## Personagens

| Personagem | Papel | Pode | Não pode |
|---|---|---|---|
| **ARTHUR** (jogável) | 11 anos, de bicicleta, otimista e um pouco atrasado | ler, usar e carregar objetos, falar com as pessoas, entrar nos museus | passar por baixo dos móveis e das grades; farejar |
| **LOPER** (jogável depois de acordar) | buldogue francês de pelagem escura, levemente malhada; baixinho, teimoso e guloso | passar por baixo de móveis, cercas e grades; farejar (OLHAR, para ele, é cheirar); buscar coisas com a boca; latir | ler; usar objetos; entrar nos museus (*"CACHORRO NÃO ENTRA, NEM SE FOR REPUBLICANO."*) |
| **MÃE** | em casa | executiva (de blazer), carinhosa mas um pouquinho brava: quando cruza os braços, é melhor obedecer. Só deixa sair de capacete e com o Loper na guia; encomendou o bolo | — |
| **TIO DA BANCA** | Mercado Municipal | vende pastel; dá o milho e libera a vara | — |
| **GUARDA DO MUSEU** | porta dos museus | barra o Loper | — |

O Loper não fala: ele late, e o narrador traduz (*"O LOPER DISSE: CADÊ O LANCHE?"*).

### Os 9 amigos

| Amigo | Onde | Mania / problema | Precisa de |
|---|---|---|---|
| **ANNE** | Praça da Matriz | a pipa dela enroscou no alto do orelhão gigante | VARA DE BAMBU |
| **HELENA** | Museu Republicano | não sai sem terminar o trabalho sobre a Convenção de Itu | a DATA (placa na praça) |
| **GUSTAVO** | Museu da Energia | vidrado no gerador de manivela; quer ver a lâmpada acesa | alguém girando a manivela |
| **LORENA** | Largo do Bom Jesus | prometeu alimentar os pombos e o milho acabou | MILHO |
| **RODRIGUES** | Mercado Municipal | ajudando na banca do tio, com fome, sem dinheiro para o pastel | MOEDA |
| **DANIEL** | Parque do Varvito | caçando marcas de geleira nas pedras | LUPA |
| **RAUL** | estação do trem | quer fotografar a locomotiva do Trem Republicano e a câmera está sem pilha | PILHAS |
| **SBRISSA** | Praça dos Exageros | escondida, ganhando o esconde-esconde | o faro do Loper |
| **BERNARDES** | estádio do Ituano | a bola murchou e rolou para baixo do portão | Loper buscar + BOMBA DE AR |

Os amigos, a mãe, o tio e o guarda são **pintados nas salas** (objetos com imagem: "com problema" e
"resolvido"). Só o Arthur e o Loper são sprites, por isso não há pisca-pisca.

**O fio condutor:** os **CONVITES**, um só item no inventário com contador. Cada DAR CONVITES a um
amigo resolvido baixa o número (*"FALTAM 6."*). Dar antes de resolver gera a fala da mania do amigo,
que é a dica do problema.

**TROCAR** alterna entre o Arthur e o Loper. Numa viagem pelo mapa, os dois vão juntos para o destino
(o Loper vai na cestinha). Dentro da sala, cada um anda por conta própria.

## Mapa (12 salas + abertura + festa)

```
[1 QUARTO]──[2 GARAGEM]
                 │ (bicicleta)
            [3 MAPA DE ITU] ── viagem por clique no mapa
   ┌─────────┬───┴─────┬──────────────┬──────────────┐
   │      CENTRO       │              │              │
[4 PRAÇA DA MATRIZ]  [9 VARVITO]  [10 ESTAÇÃO]  [11 PRAÇA DOS  [12 ESTÁDIO
   │  (orelhão e semáforo gigantes)                 EXAGEROS]     DO ITUANO]
   ├──[5 MUSEU REPUBLICANO]  (Loper fica na porta)
   ├──[6 MUSEU DA ENERGIA]   (Loper fica na porta)
   ├──[7 LARGO DO BOM JESUS]
   └──[8 MERCADO MUNICIPAL]
```

**Como ficou na implementação:** a pé, o centro é uma linha: Praça da Matriz (porta do Museu
Republicano à esquerda) → Largo do Bom Jesus (porta do Museu da Energia) → Mercado. A bicicleta fica
na praça e nos lugares de fora. O guarda dos museus não aparece pintado: quando o Loper tenta entrar,
uma fala do narrador avisa *"O GUARDA: CACHORRO NÃO ENTRA, NEM SE FOR REPUBLICANO."* Os amigos estão
pintados na base da sala; só mudam de imagem a pipa e a Anne, a lâmpada do Gustavo, a Sbrissa, a vara
de bambu e a bola.

O **mapa de Itu** é a sala-hub: uma vista de cima, desenhada, com ícones dos lugares. ANDAR num ícone
leva os dois direto para lá; toda sala tem a saída *"VOLTAR PARA O MAPA"*. As salas do centro também
se ligam a pé pela Praça da Matriz. Se o Loper tentar entrar num museu, o guarda o devolve para a
praça.

A **abertura** (título + menu INICIAR/AJUDA) e a **festa** (tela final) são salas só de cena.

## Música

- **Abertura e menu:** tema alegre, original, em 2 vozes, no volume normal (`TEMA`).
- **Durante o jogo:** uma música infantil original, simples e repetitiva (estilo cantiga de roda),
  **em volume baixo**, que toca em loop em todas as salas (`PASSEIO`). Ela não recomeça a cada troca
  de sala e para nas cutscenes de efeito importante (o apito do trem, a lâmpada).
- **Festa:** a melodia do `TEMA` em ritmo de festa (`FESTA`).
- Sem melodias conhecidas (nem "Parabéns a você"): tudo composto para o jogo.

## Roteiro

### Abertura

Tela de título: a Igreja Matriz e o orelhão gigante ao entardecer, com balões de festa amarrados no
orelhão e o texto *"A FESTA DO ARTHUR"*. Menu **INICIAR / AJUDA**, com o `TEMA`.

### Ato 1 — O sábado começa (tutorial: quarto e garagem)

**Cutscene.** O despertador toca. Arthur: *"AMANHÃ É MEU ANIVERSÁRIO! E OS CONVITES?!"* A mãe, de fora:
*"ARTHUR, SE NINGUÉM RECEBER CONVITE, NÃO TEM FESTA!"* Entra o `PASSEIO`.

**1. Quarto (Arthur).**
- OLHAR CALENDÁRIO: *"DOMINGO: MEU ANIVERSÁRIO. CIRCULADO TRÊS VEZES."*
- ABRIR GAVETA e PEGAR **CONVITES** (9). FECHAR GAVETA (*"MINHA MÃE ME CONHECE."*).
- LER (12º verbo) o grupo da turma no **computador** da escrivaninha: *"TODO MUNDO SAIU HOJE. CADA UM
  PRUM LADO DE ITU."*
- Um ronco embaixo da cama: OLHAR CAMA *"O LOPER. DORMINDO DE BARRIGA PRA CIMA."* FALAR COM LOPER não
  adianta. Ao lado da porta, a **guitarra preta** do Arthur está ligada num **cubo amplificador**: USAR
  GUITARRA com o cubo desligado não faz som; LIGAR AMPLIFICADOR e USAR GUITARRA: o acorde acorda o Loper,
  que uiva junto. A partir daqui, **TROCAR** inclui o Loper.
- O **COFRINHO** de porquinho na estante: USAR COFRINHO → a **MOEDA** cai e rola para baixo do
  guarda-roupa (*"MEU BRAÇO NÃO PASSA AÍ."*). Com o Loper: ANDAR até o guarda-roupa, PEGAR MOEDA (ele
  traz na boca) e DAR MOEDA ao Arthur. Primeira cooperação.

**2. Garagem.**
- A **BICICLETA** está com o pneu murcho. A **BOMBA DE AR** caiu atrás das caixas pesadas: o Arthur
  tenta MOVER CAIXAS (*"PESAM MAIS QUE EU."*); o Loper passa por baixo da prateleira e a traz.
  USAR BOMBA COM BICICLETA enche o pneu (a bomba continua no inventário).
- FALAR COM A MÃE: *"SÓ SAI DE CAPACETE, COM O LOPER NA GUIA E VOLTA ANTES DO BOLO CHEGAR DA CONFEITARIA."* O **CAPACETE** e
  a **GUIA** estão no armário: ABRIR ARMÁRIO, PEGAR CAPACETE (vai direto para a cabeça), PEGAR GUIA e
  USAR GUIA COM LOPER.
- USAR BICICLETA leva os dois para o mapa. Fim do tutorial: todos os verbos usados.

### Ato 2 — Nove amigos, uma cidade (qualquer ordem)

Cada amigo resolvido aceita o convite e diz uma frase própria. As dependências formam cadeias curtas:

```
MOEDA (quarto) ──► RODRIGUES ──► MILHO ──► LORENA
                             └─► VARA DE BAMBU ──► ANNE
PLACA (praça) ──► HELENA ──► LUPA ──► DANIEL
GUSTAVO ──► PILHAS ──► RAUL
FARO DO LOPER ──► SBRISSA
LOPER BUSCA A BOLA + BOMBA DE AR (garagem) ──► BERNARDES
```

**4. Praça da Matriz — ANNE.** A Igreja Matriz de Nossa Senhora da Candelária, o **orelhão gigante** e
o **semáforo gigante**. A pipa da Anne está presa no alto do orelhão: *"ATÉ O ORELHÃO DESSA CIDADE É
ALTO DEMAIS."* (O Loper pula e não alcança: *"O LOPER DESISTIU NO SEGUNDO PULO."*) Ao pé da igreja há
uma **PLACA** sobre a Convenção Republicana. LER PLACA: *"EM 18 DE ABRIL DE 1873, AQUI PERTO, NASCEU A
IDEIA DA REPÚBLICA."* USAR VARA DE BAMBU COM PIPA solta a pipa. Anne: *"FESTA? EU LEVO A PIPA!"* O
semáforo gigante é só piada (OLHAR: *"ELE FICA VERDE DEVAGAR. TUDO AQUI É TAMANHO FAMÍLIA."*).

**5. Museu Republicano — HELENA.** No salão do casarão, Helena escreve o trabalho de história:
*"NÃO SAIO DAQUI SEM A DATA DA CONVENÇÃO."* As vitrines não ajudam (*"SÓ CANETA DE PENA E BIGODE."*).
Depois de LER a placa na praça, FALAR COM HELENA passa a data. Ela agradece e DÁ a **LUPA** que usava
nos documentos: *"PRO DANIEL. ELE VIVE COLADO NAS PEDRAS."*

**6. Museu da Energia — GUSTAVO.** Sobrado antigo com um gerador de manivela ligado a uma lâmpada.
Gustavo encara a lâmpada apagada: *"SE ALGUÉM GIRAR, EU VEJO A ENERGIA NASCER."* USAR MANIVELA: a
lâmpada acende (efeito de som). Gustavo aceita o convite e DÁ as **PILHAS** sobressalentes do kit de
experiências: *"O RAUL PEDIU PILHA NO GRUPO."*

**7. Largo do Bom Jesus — LORENA.** Diante da Igreja do Bom Jesus, uma revoada de pombos cerca a
Lorena: *"PROMETI ALIMENTAR. O MILHO ACABOU E ELES NÃO ACEITAM DESCULPA."* Se o Loper chega perto, os
pombos voam e voltam (*"O LOPER ACHA QUE ELES SÃO BRINQUEDO."*). USAR MILHO COM POMBOS (ou DAR MILHO à
Lorena). Lorena: *"SALVOU MINHA REPUTAÇÃO COM OS POMBOS."*

**8. Mercado Municipal — RODRIGUES.** Na banca do tio, um pastel do tamanho de um tijolo (*"PASTEL DE
ITU: PEDIU UM, VEM TRÊS."*). Rodrigues: *"ESTOU COM FOME E SEM UM TOSTÃO."* O Loper, ao farejar a
banca, ganha um pedaço de linguiça e fica feliz, mas isso não resolve nada. DAR MOEDA ao tio → o
pastel vai para o Rodrigues, que aceita o convite. O tio dá o **MILHO** (*"LEVA PRA LORENA, ELA PASSA
AQUI TODO DIA."*) e libera a **VARA DE BAMBU** da banca ao lado; antes disso, PEGAR VARA dá
*"NÃO É DE GRAÇA, MOLEQUE."*

**9. Parque Geológico do Varvito — DANIEL.** O paredão de varvito em camadas, com o lago na frente.
Daniel examina a rocha: *"DIZEM QUE TEM MARCA DE GELEIRA AQUI. NÃO VEJO NADA."* USAR LUPA COM ROCHA:
*"RISCOS NA PEDRA! UMA GELEIRA PASSOU POR AQUI!"* Daniel, eufórico, aceita o convite.

**10. Estação do trem — RAUL.** Na plataforma, a locomotiva verde do Trem Republicano parada. Raul com a câmera:
*"SEM PILHA, SEM FOTO. SEM FOTO, NÃO SAIO."* DAR PILHAS ao Raul. O trem apita (efeito), ele tira a
foto e aceita: *"VOU LEVAR A FOTO PRA FESTA."*

**11. Praça dos Exageros — SBRISSA.** Objetos gigantes espalhados pela praça (cadeira, lápis, banco).
A Sbrissa não aparece. Um bilhete no chão (LER): *"SE ACHAR, GANHA. TEM QUE TER FARO!"* OLHAR do
Arthur nos objetos dá dicas erradas e engraçadas. Com o Loper, OLHAR (farejar) o lápis e o banco não
dá nada (*"CHEIRO DE TINTA."*); OLHAR CADEIRA GIGANTE: o Loper late e abana o rabo. O Arthur então
FALA COM a CADEIRA: *"ACHEI VOCÊ!"* A imagem muda: a Sbrissa sai de baixo do assento e aceita.

**12. Estádio do Ituano — BERNARDES.** Diante do portão do estádio, um racha parado. Bernardes: *"SEM
BOLA NÃO TEM JOGO. SEM JOGO, NÃO TEM BERNARDES."* A bola rolou para baixo do portão (*"SÓ PASSA
CACHORRO OU BOLA."*). O Loper passa por baixo e a traz, murcha e babada. USAR BOMBA DE AR COM BOLA (a
mesma da bicicleta; se ficou em casa, é só voltar). Bernardes chuta, faz gol e aceita.

### Ato 3 — A festa

Ao entregar o 9º convite, cutscene: a mãe liga (*"ARTHUR, O BOLO CHEGOU DA CONFEITARIA!"*) e a cena
corta direto para a festa (implementado sem a garagem enfeitada). A mãe: *"E OS CONVITES?"* Arthur: *"NOVE
ENTREGUES. ZERO SOBRANDO."* O Loper late duas vezes.

**Tela final (festa).** Imagem cheia, no estilo do título: o Arthur atrás do bolo com velas, o Loper
de chapéu de festa e os 9 amigos em volta, cada um com o seu objeto-marca (a pipa da Anne, a lupa do
Daniel, a câmera do Raul, a bola do Bernardes...). Texto *"PARABÉNS, ARTHUR!"*, música `FESTA` e
depois *"FIM"*.

## Itens

| Item | Onde | Quem usa | Para quê |
|---|---|---|---|
| CONVITES (9) | gaveta do quarto | Arthur → os 9 amigos | o objetivo do jogo |
| MOEDA | cofrinho → embaixo do guarda-roupa | Loper busca, Arthur dá ao tio | pastel do Rodrigues |
| BOMBA (de ar) | garagem, atrás das caixas | Loper busca, Arthur usa | pneu da bicicleta e bola do Bernardes |
| CAPACETE | armário da garagem | Arthur (vai direto para a cabeça) | sair de casa |
| GUIA | armário da garagem | Arthur, no Loper | sair de casa |
| MILHO | tio da banca | Arthur | os pombos da Lorena |
| VARA (de bambu) | mercado, depois do Rodrigues | Arthur | soltar a pipa da Anne |
| LUPA | Helena | Arthur | marcas da geleira |
| PILHAS | Gustavo | Arthur → Raul | a foto do trem |
| BOLA | embaixo do portão do estádio | Loper busca, Arthur enche | o jogo do Bernardes |

Todos os rótulos cabem em 9 caracteres. O inventário do Arthur não passa de 6 itens ao mesmo tempo
(os itens usados somem). O Loper carrega um item por vez, na boca.

## Encaixe no engine e no MSX1

- **Volume:** 12 salas jogáveis + abertura + festa = **14 salas bitmap**. A ~10 KB por sala, são
  ~140 KB: ROM de **256 KB**.
- **Atores:** 2 sprites, o Arthur e o Loper (cabe com folga; cursor + 2 atores não piscam). Os amigos,
  a mãe, o tio e o guarda são objetos pintados, com 2 estados de imagem cada (com problema e
  resolvido; a Sbrissa escondida e visível).
- **Loper:** sprite baixo (≈16×12), preto com detalhes em cinza para sugerir o malhado. Ele não pode
  pegar 2 itens: o script recusa (*"A BOCA DO LOPER ESTÁ CHEIA."*).
- **Objetos:** ~75 no jogo (cerca de 6 por sala), abaixo do limite de 96.
- **Verbos:** os 11 padrão + **LER** (placas, bilhete, computador). Para o Loper, OLHAR responde como
  faro e FALAR vira latido (por `if ego LOPER`).
- **Som:** efeitos do acorde da guitarra, apito do trem, revoada dos pombos, gerador de manivela, bola chutada, latido,
  despertador.
- **Música:** `TEMA` (menu), `PASSEIO` (jogo, baixa) e `FESTA` (final). **Falta no engine:** hoje o
  volume da música é fixo (12/10 nas duas vozes, em `engine/engine.c`). É preciso um campo `vol` por
  música no `MUSIC` do `game.py`, levado ao engine, para o `PASSEIO` tocar baixo. É uma mudança
  pequena, com padrão igual ao atual (os jogos antigos não mudam), validada com `make test-all`.
  Também conferir se `music PASSEIO` numa sala que já está tocando a mesma música não a reinicia.
- **Senha:** 9 bits dos amigos + itens obtidos/usados (~10) + donos (Arthur/Loper) + sala dos dois +
  Loper acordado, capacete, guia e pneu. Cabe em 64 bits.
- **Arte (skill `imagens-codex`):** cada sala é gerada pelo Codex a partir de **fotos reais de
  referência** de Itu (Wikimedia Commons). As fotos ficam em `games/festa-do-arthur/art/fotos/` (fora
  do Git; créditos e links em `art/FOTOS.md`) e entram no prompt da base (`photos=` no manifesto). Estilo **pixel art detalhada na paleta do MSX1** (`SNAP = True`, `METHOD = 'paleta'`):
  sombras em poucas faixas de cor, contornos pretos, conversão sem pontilhado; rostos com pele lisa e
  olhos pretos, com caixa de rosto (`faces`) em cada sala. Cada imagem é avaliada já convertida para
  Screen 2. Os amigos entram pintados na própria geração (base + variação "resolvido"). O mapa de Itu
  e a festa também saem do Codex, mas são composições, não fotos. No estádio, nada de escudo ou marca
  do clube: só a arquitetura e as cores.
- **Paleta:** o casario colonial em branco/amarelo-escuro, telhados vermelho-escuro, verde-escuro das
  praças, o varvito em cinza/marrom-escuro, céu azul-claro de sábado.

## Próximos passos

1. Engine: volume por música (e teste de não reiniciar a música).
2. Fotos de referência e geração das salas com o Codex: abertura, quarto, garagem e mapa primeiro
   (ato 1), para validar o estilo.
3. Ato 1 jogável → validação no WebMSX → ato 2 em blocos (centro, depois os lugares de bicicleta) →
   ato 3 e a festa.
