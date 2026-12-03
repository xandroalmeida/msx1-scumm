---
name: arte-msx1
description: Gera imagens no estilo das salas bitmap da Estação Kraken — cena pintada em cor real com tools/paint.py e convertida para MSX1 Screen 2 pelo motor do projeto ../msx1-image (screen2.mjs), comparando os 4 métodos de conversão. Use para criar ou revisar salas bitmap, objetos com imagem, telas de título/abertura, artes de divulgação ou qualquer imagem que deva funcionar no MSX1 (256×128 de sala ou 256×192 de tela cheia, com .SC2).
---

# Arte MSX1 no estilo Estação Kraken

A imagem é **pintada em código** (formas, gradientes, luz) em cor real, 4× maior que a sala, e só
depois convertida para Screen 2 pelo mesmo motor do msx1-image (`tools/screen2.mjs`, cópia de
`../msx1-image/web/screen2.mjs`). Não desenhe pixel a pixel na paleta: o conversor faz o dithering.

## Fluxo

1. **Escreva a cena** num `.py` (rascunho em `build/arte/` ou no scratchpad; sala de jogo vai direto
   para `paint_*`/`post_*` em `games/<jogo>/game.py`). A cena define `paint(c)` e, se quiser, `post(c)`.
   Já estão disponíveis, sem import: `Canvas`, `mix`, `W`, `H` e `kraken` (o `game.py` da Estação
   Kraken: `kraken.interior`, `kraken.slide_door`, `kraken.saturn_window`, `kraken.titan_sky`,
   `kraken.door_sign`, cores `kraken.WALL_T`, `kraken.STEEL`, `kraken.HAZARD`...). Exemplo pronto:
   [exemplos/observatorio.py](exemplos/observatorio.py).
2. **Renderize e converta** (da raiz do projeto; precisa de `make setup` e do `node`):
   ```sh
   .venv/bin/python .agents/skills/arte-msx1/scripts/render.py CENA.py build/arte/NOME
   #   --tela              256x192 + arquivo .SC2 (BLOAD "X.SC2",S) em vez de sala 256x128
   #   --metodos spatial   só um método (spatial, detail, gradients, closeTones)
   #   --zoom 4            ampliação das prévias
   ```
   Uma imagem pronta (`.png`/`.jpg`) também serve de entrada: é preenchida e recortada no centro.
   Saídas: `fonte.png`, `<método>.png`, `comparacao.png` (fonte + métodos) e o erro médio de cada um.
3. **Olhe `comparacao.png`** (Read na imagem). Julgue pela legibilidade, não pelo erro: o erro médio
   favorece o `detail` chapado, mas o padrão das salas é **`spatial` (Equilibrado)**. `gradients` para
   céu/névoa; `detail` para contornos e arte de linhas; `closeTones` quando o matiz importa mais.
4. **Corrija a causa e repita** até a cena ler bem: silhueta do assunto, objetos clicáveis destacados,
   portas óbvias, piso andável claro.
5. Numa sala de jogo, confirme com `make GAME=<jogo>` (gera `build/<jogo>/preview_*.png` e
   `source_*.png`) e `make test GAME=<jogo>` (screenshots em `build/<jogo>/shots/`).

## Regras de estilo (o que converte bem)

- **Paleta**: azuis (parede `interior()`), ciano, verde, magenta, laranja (céu de Titã), amarelo de
  perigo, cinza neutro/aço. **Evite cinza azulado e tons pastel médios**: viram ruído de dithering.
- **Formas grandes e contraste de brilho**: o limite é 2 cores por faixa de 8×1 px. Assunto separado do
  fundo por luminosidade; nada de detalhe fino (texto pequeno, grades densas, folhagem).
- **Luz dá o volume**: `cone` das luminárias, `glow` em telas/cristais/lâmpadas, `sphere`/`cylinder`
  para volumes, `panel` para placas chanfradas, `shadow` no chão sob objetos e personagens.
- `post`: `vignette` ≤ 0,3. `texture` só em baixa frequência. Estrelas: pixels isolados brancos.
- **Sala** = 256×128 (32×16 tiles), sem rolagem; o chão andável fica embaixo (y ≈ 96–128). Deixe
  espaço livre para os sprites dos atores (16×32) andarem sem cobrir objetos clicáveis.
- **Objeto com imagem** (`images=` no `game.py`): pinte só dentro do `rect` dele (tiles 8×8); cada
  estado é uma render separada. Mantenha a borda do `rect` com cores parecidas com o fundo para não
  aparecer "caixa" quando o estado muda.
- Original sempre: nada de recriar cenários, personagens ou logotipos de jogos existentes.

## API do Canvas (`tools/paint.py`, coordenadas da sala)

`fill`, `rect(x,y,w,h,cor,alpha)`, `vgrad`/`hgrad(x,y,w,h,c1,c2)`, `poly(pts, cor, grad=(c1,c2))`,
`ellipse(cx,cy,rx,ry,cor)`, `line(x0,y0,x1,y1,cor,width)`, `sphere(cx,cy,r,cor,light)`,
`panel(x,y,w,h,cor,bevel)`, `cylinder(x,y,w,h,cor,horizontal)`, `glow(cx,cy,r,cor,strength)`,
`cone(x,y,spread,length,cor,strength)`, `shade(x,y,w,h,amount,direction)`, `vignette(amount)`,
`shadow(cx,cy,rx,ry,amount)`, `texture(amount,size,seed)`, `blur(radius)`; `mix(a,b,t)` mistura cores.
Cores: `'#rrggbb'` ou tupla RGB.

## Entrega

Mostre ao usuário a `comparacao.png` ou a prévia escolhida (caminho absoluto) e diga o método. Para
tela cheia, entregue também o `.SC2`. Sala nova de jogo: só vale depois do `make test` e da validação
no WebMSX (`http://127.0.0.1:8765/index.html?game=<jogo>`).
