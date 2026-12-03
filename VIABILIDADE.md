# SCUMM no MSX1: análise de viabilidade

## Conclusão

**É viável para SCUMM v0/v1**, a família de *Maniac Mansion* e *Zak McKracken* na versão Commodore 64, e
com perdas também para a v2. **Não é viável da v3 em diante** (Indy 3, Loom, Monkey Island).
Não estamos falando de "rodar o ScummVM" (C++, multi-engine, vários MB de RAM). Estamos falando de um
**interpretador SCUMM próprio em Z80**, no espírito do ScummVM: o engine é reimplementado e os
dados originais do usuário passam por um **conversor offline no PC** para o formato do TMS9918.

A versão de C64 é o paralelo direto: um 6502 a 1 MHz, 64 KB de RAM, fundos em *charset* e atores em
sprites de hardware. O MSX1 tem a mesma ordem de recursos, mais CPU efetiva, mais mídia (720 KB de
disco ou MegaROM) e mais VRAM dedicada. O ponto fraco é a cor: 2 cores por linha de 8 px e sprites de
uma cor só.

## Hardware alvo (MSX1 padrão)

| Recurso | MSX1 | C64 (referência v0/v1) |
|---|---|---|
| CPU | Z80A 3,58 MHz | 6502 ~1 MHz |
| RAM | 64 KB (16 KB livres num cartucho com BIOS; ~54 KB de TPA no MSX-DOS) | 64 KB |
| Vídeo | TMS9918A, 16 KB de VRAM, 256x192, 15 cores fixas | VIC-II, 160x200 multicolor |
| Cor do fundo | **2 cores por linha de 8 px** (Screen 2) | 4 cores por célula 4x8 |
| Sprites | 32 sprites 16x16, **1 cor**, **4 por linha** | 8 sprites multicolor (multiplexados) |
| Som | PSG AY-3-8910, 3 canais | SID |
| Mídia | disco 360/720 KB ou MegaROM até 512 KB-2 MB | disco 1541, 170 KB por lado |

## O que cabe, por versão do SCUMM

| Versão | Jogos | Veredito no MSX1 |
|---|---|---|
| v0/v1 | Maniac Mansion e Zak (C64) | **Viável.** Dados em *charset* combinam com o Screen 2. Atores em sprites, como no C64 |
| v2 | MM/Zak (PC, Amiga, Apple II) | **Viável com perdas.** Fundos em bitmap de 16 cores precisam virar tiles: redução de cor, de largura (320→256) e muito *color clash* |
| v3 | Indy 3, Loom, Zak FM-Towns | **Inviável.** 320x200 em 16 cores com máscaras de profundidade e ~0,5-1 MB de dados quentes por cena. Um MSX2 (Screen 5, 128 KB de VRAM) seria o alvo mínimo |
| v4+ | Monkey Island, LeChuck, Indy 4 | **Inviável.** 256 cores, iMUSE, mais de 1 MB de RAM |

## Mapeamento das restrições (v0/v1 → MSX1)

**Fundo da sala.** No C64 o *room area* tem 40x16 células. No MSX são 32x16 células, então a câmera
mostra 80% da largura do C64 e rola mais. A rolagem é por coluna de 8 px, como no original: basta
reescrever 512 bytes da *name table*. Medido no POC: **15,6k T-states, 26% de um frame**.

**Tiles.** O Screen 2 tem 3 bancos de 256 padrões, um por terço da tela. Com a fonte ocupando 64
posições, sobram 192 tiles de sala por banco, ou até ~450 tiles únicos se cada faixa da sala tiver o
seu banco. O POC usa um único conjunto replicado (192): as duas salas ficaram com 65 e 59.

**Cor.** É o maior risco de qualidade. Uma célula C64 com 4 cores, numa linha de 8 px, vira 2 cores
no TMS. O conversor escolhe as 2 cores dominantes por linha e mapeia o resto para a mais próxima, e
conta as linhas com *clash*. Para jogos reais vai haver perda visível: é preciso retoque manual ou
*dithering*. A arte do POC foi desenhada respeitando a regra e fecha com 0 *clash*.

**Atores.** Cada ator de 16x32 em 2 cores usa 4 sprites (2 camadas x 2 metades). Com o limite de 4
sprites por linha, cabem 2 atores lado a lado. Com 3 personagens em cena (comum no MM) é preciso
*flicker multiplexing*, girando a prioridade a cada frame, técnica padrão no MSX. Alternativa:
atores de 1 cor.

**Máscara (ator atrás de objeto).** Sprite do TMS fica sempre na frente do fundo. Esconder parte do
ator exigiria composição em software, o que é caro. Na v0/v1 isso quase não aparece, então dá para
aceitar a limitação.

**RAM.** O POC usa ~1,3 KB. Um jogo real precisa de engine (~16-20 KB), estado de VM, objetos e
variáveis (~2-4 KB) e um cache de recursos (sala atual, scripts e *costumes*, ~20-30 KB). Cabe nos
64 KB rodando sob MSX-DOS, ou em cartucho MegaROM com dados paginados na ROM, que dispensa cache.

**CPU.** Medido no POC: em média **14% do frame** a 60 Hz e **p95 de 36%**. Sobra margem para dezenas
de scripts concorrentes, como no MM. Estouros só acontecem no boot, na troca de sala (tela desligada)
e em 1 frame quando uma sentença dispara.

**Mídia.** MM no C64 ocupa ~2 lados de 170 KB. Um disco de 720 KB ou uma MegaROM de 512 KB comporta
o jogo inteiro. A carga de sala do disco do MSX é ordens de grandeza mais rápida que a do 1541.

**Texto e som.** Com 32 colunas contra 40, as falas quebram em 2 linhas. A música do SID tem de ser
rearranjada para os 3 canais do PSG. MM tem pouca música, então o impacto é baixo.

**Legal.** Reimplementar o engine é aceitável (é o precedente do ScummVM), mas os dados não podem ser
distribuídos: o usuário fornece os arquivos dele e o conversor roda no PC. Se o código do ScummVM for
usado como referência de formato e opcodes, o engine provavelmente precisa ser GPL.

## O que o POC prova (build/msxscumm.rom, 32 KB)

Ele roda numa ROM real de MSX1 e foi validado num MSX emulado headless (Z80 + TMS9918), jogando a
demo do início ao fim:

- **VM de scripts cooperativa**: 6 *threads*, `delay`/`break`/`waitmsg`/`waitwalk`, `if/else`,
  `loop`, variáveis, *start script*. Um script de fundo (a lâmpada piscando) roda em paralelo com os
  scripts de sentença e de sala.
- **Interface SCUMM clássica**: 9 verbos, linha de sentença com *hover* ("WALK TO PAINTING"),
  sentenças de 2 objetos ("USE KEY WITH FRONT DOOR"), inventário, respostas *default* por verbo e
  *cutscene* (input bloqueado, cursor escondido).
- **Objetos com estado**: a imagem de cada estado é aplicada sobre o mapa da sala, há objetos ocultos
  até mudarem de estado (a chave sob o capacho) e o *pickup* manda o objeto para o inventário.
- **Salas** com *tileset* próprio, sala de 48 colunas com rolagem por coluna, *walk box* retangular
  e script de entrada de sala.
- **Ator** em 4 sprites com 3 *frames* de caminhada e espelhamento pré-calculado, mais cursor em
  sprite.
- **Toolchain offline** (`tools/scummc.py` no POC; hoje `tools/sfc.py`, do engine v2 comum): bitmap → tiles Screen 2 com deduplicação e contagem de
  *color clash*, ASCII-art → sprites, linguagem de script → bytecode, preview PNG da sala convertida.
- **Teste automático** (`make test`): emula ~2.500 frames, clica nos verbos com o cursor real (setas)
  e confere o estado da VM e a **VRAM tile a tile** contra a composição esperada.

| Medida | Valor |
|---|---|
| ROM usada | 11 KB de 32 KB (código do engine ~5,3 KB, dados da demo 5,7 KB) |
| RAM do engine | ~1,3 KB |
| CPU por frame | média 14%, p95 36% |
| Redesenho da sala (rolagem) | 15,6k T (26% do frame), com laço `outi` |

Achado de campo: o **SDCC 4.6.0 gerou código errado** em `blit_obj` (o ponteiro em IY era sobrescrito
por `ld iy,#_room_w`). O contorno está comentado no código. O teste de VRAM existe para pegar esse
tipo de coisa.

## O que falta para rodar Maniac Mansion de verdade

1. **Opcodes v0/v1 reais** (~100), no lugar do bytecode próprio do POC: semântica de sentença, *parent
   objects*, *classes*, cores de fala por ator, scripts locais e globais e *walk boxes* com matriz de
   caminho.
2. **Conversor dos dados C64** (D64/LFL → tiles, *costumes* → camadas de sprite), com tratamento de
   *clash* e retoque manual.
3. **Streaming de recursos**: MegaROM ASCII16 (o mais simples) ou disco MSX-DOS com cache em RAM.
4. Vários atores com **multiplexação de sprites**, falas em 2 linhas e cor por ator.
5. Som no PSG, *save/load*.
6. Validar em hardware real e no openMSX (timing de VRAM do TMS9918 e teclados de outras regiões).

Estimativa grosseira: o engine v0/v1 completo leva alguns meses de trabalho de uma pessoa. O
conversor de arte e o retoque de cor são a maior incerteza.
