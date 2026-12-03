---
name: imagens-codex
description: Gera com o Codex (geração de imagem) a arte realista das salas bitmap de um jogo MSX1-SCUMM — uma base por sala e variações por estado de objeto — avaliando cada imagem na conversão real para Screen 2 e refazendo o prompt até aprovar; as imagens ficam versionadas no jogo e o build só converte. Use quando um jogo pedir imagens mais realistas/ricas que a pintura por código (skill arte-msx1), ou para regerar/corrigir uma sala já gerada.
---

# Imagens realistas das salas com o Codex

Fluxo usado na Estação Kraken (`games/estacao-kraken/art/`). A pintura por código (`paint_*` no
`game.py`, skill `arte-msx1`) continua existindo, mas vira **referência de composição**: ela fixa o
enquadramento e a posição de cada objeto, que são as áreas clicáveis. O Codex repinta por cima.

## Pré-requisitos

- `codex` no PATH e logado (`codex exec` com geração de imagem; ~1 min por imagem).
- `make setup` feito (`.venv`, `node`). A sala precisa ser **bitmap** (`paint=` em `game.py`, largura 32).
- Rode tudo da raiz do projeto. Ferramenta: `tools/codex_art.py` (cabeçalho documenta as opções).

## Conceito: base + variações

- **Base** (`art/<sala>_base.jpg`): o que aparece onde nenhum objeto desenha imagem — itens **ausentes**,
  objetos escondidos ausentes, e cada objeto no estado que **não** tem imagem (ex.: lacre já quebrado).
  Objetos que têm imagem em todos os estados podem aparecer no estado inicial.
- **Variação** (`art/<sala>_<nome>.jpg`): a base editada com objetos em outro estado. O build recorta
  dela **só o retângulo (`rect`) do objeto**. Agrupe numa variação as mudanças que não se sobrepõem;
  objetos sobrepostos (gaveta aberta vazia × gaveta com bisturi) pedem variações separadas.
- O build (`codex_art.apply`, chamado pelo `sfc.py`) escolhe, para cada estado de objeto, a imagem em que
  ele está nesse estado com menos objetos sobrepostos. Falta de imagem para algum estado = erro no build.
- Toda `(objeto, estado)` de `images=` precisa aparecer na base ou numa variação.

## Passo a passo

1. **Referências prontas**: confira que os `paint_*` posicionam cada objeto dentro do seu `rect`.
2. **Manifesto** `games/<jogo>/art/manifest.py` (modelo abaixo): `STYLE` comum e, por sala, `desc`,
   `base` (estados) e `variants` `(nome, instrução da mudança, estados)`.
3. **Referências**: `.venv/bin/python tools/codex_art.py <jogo> --refs` e olhe `art/ref/*_base.png`.
4. **Bases**: `.venv/bin/python tools/codex_art.py <jogo> sala1_base sala2_base ... -j 3`
   (em background; o log tem progresso e ETA). Para todas as que faltam: só `<jogo>`.
5. **Avalie cada base** em `build/<jogo>/codex/cmp_<nome>.png` (referência | gerada | no MSX1), juntando
   3 por imagem para ler mais rápido. Critérios abaixo. Reprovou? Refaça só ela com a causa principal:
   `tools/codex_art.py <jogo> <nome> --force --nota "..."` (uma nota por processo; rode vários em paralelo).
6. **Variações** (depois das bases aprovadas): `tools/codex_art.py <jogo> -j 3`. Avalie montando
   *variação inteira* × *base com os recortes colados* (desenhe os `rect` em amarelo): o objeto precisa
   caber no retângulo, sem emenda visível e coerente com o estado.
7. **Build e teste**: `make test GAME=<jogo>` (confere a VRAM de cada estado) e olhe os screenshots em
   `build/<jogo>/shots/`. Se um recorte não cobre o objeto inteiro, corrija o `rect` no `game.py`.
8. **Páginas derivadas**: se o jogo tiver página de solução, regere as imagens dela.
9. **Entregue** a ROM no WebMSX para o usuário validar. Versionar: `art/*.jpg` e `art/manifest.py`
   (as `art/ref/` são ignoradas pelo Git).

## Critérios de aprovação

- **Composição**: objetos clicáveis no mesmo lugar/tamanho da referência (compare com a grade de tiles
  se houver dúvida); portas e saídas óbvias; piso (¼ de baixo) livre e fosco para os personagens.
- **No MSX1** (3ª faixa do cmp): o assunto continua legível; nada de manchas de ruído grandes. Causas
  típicas: holofote/hotspot forte em parede colorida, piso brilhante com reflexos, cinza azulado,
  degradê muito suave em área grande (céu cinza fica xadrez — aceitável se for intencional).
- **Jogo**: nada desenhado que pareça item pegável sem ser (ex.: uma chave no painel quando CHAVE é
  item); estados "quebrado/desligado/aberto" exagerados para contrastar com a variação.
- **Variação**: fora do objeto, igual à base; dentro do `rect`, o objeto inteiro.

## Pessoas e objetos pequenos: pixel art carimbada (recomendado)

Na Festa do Arthur o snap/paleta ficou com artefatos demais; a versão final usa a técnica da Kraken
(pintura cinematográfica, conversor `spatial`, sem `SNAP`/`METHOD`) e **nenhuma pessoa na pintura**:

- `STYLE` pede `NO people`; a `desc` marca *"EMPTY SPOT for a character"* com fundo liso atrás.
- As pessoas (e objetos que o Codex não acerta, como uma vara fina ou uma bola) são pixel art em
  `ROOMS[sala]['sprites'] = [(x, y, linhas[, {obj: estado}])]`, carimbada **na VRAM depois da conversão**
  (`bitmap.stamp`): o pontilhado nunca passa por cima de um rosto. A condição liga o sprite a um estado.
- Desenhe com a **cabeça ocupando exatamente uma faixa de 8 px** (x múltiplo de 8) e as faixas
  parcialmente transparentes com **uma cor só** (braço, cabelo, perna): assim o fundo vizinho vira uma
  cor lisa em vez de halo. O gerador `crianca()` do manifesto da Festa é o modelo (24×33).
- Pisos e paredes atrás das pessoas: peça na `--nota` *"ONE flat solid color, no texture"* com o hex.
- Variação cuja única mudança é um sprite carimbado = cópia da base (`cp sala_base.jpg sala_var.jpg`).

## Menos granulação: pixel art na paleta + `SNAP` (abandonado na Festa: artefatos)

Pintura realista com degradês vira granulação (dithering) na conversão; arte 100% chapada perde o
charme. O meio-termo usado na Festa do Arthur (`games/festa-do-arthur/art/manifest.py`):

- `STYLE` pede **pixel art detalhada de aventura, como se pintada em 256×128**, usando **só as 15 cores
  do TMS9918** (hex no prompt), volumes em **2–3 faixas duras** de tons da mesma família (amarelo-claro/
  escuro/vermelho-escuro, azul-claro/escuro, verdes, branco/cinza), sem degradê, contornos escuros, e
  lembra que cada faixa de 8 px só tem 2 cores.
- `SNAP = True` no manifesto (ou um número: só encaixa pixels até essa distância RGB): no build,
  `bitmap.snap` reduz para 256×128 e troca cada pixel pela cor mais próxima da paleta antes do conversor
  (`spatial`). Na prática, o encaixe total ficou mais limpo que o suave.
- Avalie **a conversão**, não a fonte: compare candidatos convertidos lado a lado (fonte → snap →
  `encode_many` → `decode`) e guarde o melhor; refaça só o que falhar, com a causa na `--nota`.
- `METHOD = 'paleta'` no manifesto: conversor próprio (`bitmap.encode_flat`) que, em cada faixa de 8 px,
  escolhe as 2 cores da paleta de menor erro, sem pontilhado. Para arte já na paleta, sai mais limpo que
  o `spatial` (contornos e fachadas sem confete).
- **Rostos exigem cuidado especial**: no `STYLE`, rosto = área lisa de pele (#FF7978) com olhos, sobrancelhas
  e boca pretos, sem bochecha/sombra, cabeça um pouco grande e fundo liso atrás da cabeça (nada de azulejo
  ou janela). Na sala, `faces=[(x, y, w, h)]` (pixels da sala): na caixa, tons de pele/vermelho viram pele
  lisa e o escuro vira preto, sem mexer em cabelo e fundo; com cores TMS explícitas
  (`(x, y, w, h, (9, 1, 15))`) só essas cores ficam. Ache a caixa pelos pixels de pele em volta da cabeça
  (cabelo vermelho: caixa mais estreita). O conversor `paleta` dá peso 3 ao preto, para olho de 1 px não
  sumir numa faixa de 3 cores. Confira sempre os rostos ampliados na conversão (fonte | MSX).
- Retoques: `fills=[(x, y, w, h, cor TMS)]` na sala pinta retângulos lisos depois do snap (ex.: batente
  fino que vira confete). Use pouco, só onde a geração insiste no defeito.
- Cinza neutro só vira preto/cinza/branco no `snap` (o cinza médio caía no magenta).
- Lições: fachada cheia de ornamento miúdo = conflito de cor (peça formas maiores, mas não chapadas
  demais); grade/tela de amplificador e azulejos = pontos coloridos (peça superfícies lisas); objeto
  escuro em fundo escuro some (ex.: cachorro preto no vão sob a cama → pôr no piso claro); a `--nota`
  deve dar as cores exatas de parede/piso/céu.

## Dicas de prompt (aprendidas)

- O `STYLE` já pede: pintura cinematográfica, vista frontal de palco, cores saturadas (azul, ciano,
  verde, magenta, laranja, amarelo), sem cinza azulado, sem piso espelhado, sem texto/logos/pessoas.
- Diga o que **não** deve aparecer ("pegboard mostly empty with tool outlines, no wrench").
- Luz: "even, soft, flat lighting on the wall" quando a parede tem cor forte.
- Estado: descreva a pose exagerada ("dish clearly tilted DOWN, facing the ground").
- Variação: a ferramenta já manda manter tudo idêntico; na instrução, só a mudança e onde.

## Modelo de manifesto

```python
STYLE = ('Detailed cinematic digital painting for a point-and-click adventure game, side view of a room '
         '(flat front view, like a theater stage) ... Wide 2:1 landscape.')
ROOMS = {
    'LAB': dict(
        desc='Quarantine biology lab ...: left sliding door with red alarm lamp; ...',
        base={'PORTA_LAB': 0, 'GAVETA': 0, 'BISTURI': None},          # None = ausente
        variants=[
            ('alt', 'The door is OPEN ...; the drawer is OPEN with a laser scalpel inside.',
             {'PORTA_LAB': 1, 'GAVETA': 1, 'BISTURI': 1}),
            ('gaveta', 'The drawer is OPEN and EMPTY.', {'GAVETA': 1, 'BISTURI': None}),
        ]),
}
```

## Voltar atrás

`ARTE_CODIGO=1 make GAME=<jogo>` usa a pintura por código; apagar `art/<sala>_base.jpg` faz só aquela
sala voltar a ela.
