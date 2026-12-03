# Serra Fria — Rádio Fantasma (MSX1)

Aventura point-and-click original para MSX1 (Z80, TMS9918, 64 KB), num engine próprio estilo SCUMM.
Cartucho MegaROM ASCII16 de 128 KB. **Demo 2**: 8 salas, 2 personagens jogáveis, a Dona Gansa
patrulhando o pátio, o Seu Arlindo (zelador sonâmbulo) no corredor, som e música no PSG e save por senha.

## Comandos

Usa o engine comum do projeto (`../../engine`, `../../tools/sfc.py`). Na raiz do projeto:

```
make setup                    # uma vez: ferramentas locais (SDCC, venv, WebMSX)
make GAME=serra-fria          # build/serra-fria/serra-fria.rom
make GAME=serra-fria test     # joga o jogo inteiro num MSX emulado headless e confere estado e VRAM
make GAME=serra-fria run      # WebMSX em http://127.0.0.1:8765/index.html?game=serra-fria
```

Controles: as setas movem a mira e o espaço clica (em cutscene, o espaço pula a fala). Joystick na
porta 1 também funciona. O verbo **TROCAR** alterna entre a Bia e o Téo.
Atalhos: a letra invertida (em destaque) de cada verbo o escolhe (A andar, O olhar, P pegar, B abrir, C fechar,
U usar, M mover, F falar, L ligar, D dar, T trocar); **1-6** escolhem o item do inventário (o número
aparece ao lado). Ex.: `U`, `2`, mira na porta, espaço = USAR <item 2> COM PORTA.
**F1** mostra a senha do jogo (10 caracteres); **F2** digita uma senha (RETURN confirma, BS apaga, ESC
cancela) e funciona a qualquer momento, inclusive na tela de FIM.

## Solução (spoiler)

1. **Bia**: USAR ALICATE COM PORTÃO, ANDAR PORTÃO. No pátio: ABRIR PAIOL, PEGAR SACO DE MILHO.
2. USAR MILHO COM DONA GANSA (sem milho, ela expulsa quem chega perto) e ANDAR PORTA.
3. Cozinha: ABRIR GAVETA, PEGAR FUSÍVEL. Saguão: ANDAR ESCADA (o porão está escuro).
4. **Téo**: vai até o porão e usa LIGAR LANTERNA.
5. **Bia**: USAR FUSÍVEL COM GERADOR, LIGAR GERADOR.
6. Corredor: o Seu Arlindo patrulha dormindo e expulsa quem encosta nele. Depois de vê-lo, LIGAR RÁDIO
   no saguão: ele vai atrás da "novela" e libera o corredor.
7. Para chegar à cúpula, duas saídas: o **Téo** usa MOVER DUTO e ANDAR DUTO, ou a **Bia** usa
   USAR INTERFONE (precisa de energia).
8. Na cúpula, com energia: FALAR VALDEMAR.

## Engine v2 (comum a todos os jogos; o que este jogo usa)

| Recurso | Como |
|---|---|
| MegaROM ASCII16 | banco 0 fixo = engine (9,6 KB); banco 1 = global (fonte, sprites, objetos, **todos os scripts**); bancos 2+ = salas, mapeadas só durante a carga |
| Vários personagens | tabela de atores; TROCAR; inventário por personagem; DAR item entre jogáveis |
| Atores clicáveis | objetos ligados a um ator (OLHAR/FALAR/USAR … COM DONA GANSA) |
| Walkboxes | caixas retangulares + tabela *next-hop* calculada no build (o saguão contorna o buraco da escada) |
| Sala escura | `lights off` deixa só os objetos marcados `darkok`, como a escada |
| Falas | 2 linhas e cor por personagem; quebra automática no build; acentos PT-BR (Á Ã Â À É Ê Í Ó Õ Ô Ú Ç) |
| Sprites | até 4 atores por sala, ordenados por profundidade e rotacionados para o flicker do limite de 4 por linha; blocos de padrões idênticos são compartilhados (pernas da Bia, do Téo e do Arlindo): 52 de 63 padrões |
| Ator lento | flag `slow=True` (Arlindo anda a meio passo) |
| Som | PSG: canais A/B tocam música (2 temas originais, `game.MUSIC`), canal C toca efeitos (`game.SOUNDS`, tom/ruído por frame); `sound`/`music` nos scripts; pegar item e trocar de sala soam sozinhos |
| Senha | `game.SAVE` lista o que é salvo (variáveis, estados, donos de itens, sala de cada personagem, ego): 47 bits com checksum e embaralhamento, 10 caracteres; os scripts de entrada de sala reposicionam os NPCs |
| Arte | desenho em Python **ou PNG** (`png='salas/x.png'` na sala), convertido para Screen 2, com relatório e imagem de *color clash* (`build/clash_*.png`) |

Números do build: engine 12,4 KB de 16 KB; global 12,1 KB de 16 KB; 8 salas em 13,7 KB, nenhuma com
*color clash*; CPU média 34% do frame (p95 58%). O teste completo (solução inteira, Arlindo, som, senha
errada e senha certa) emula ~3 min de jogo em ~2 s.
