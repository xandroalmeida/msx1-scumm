# AGENTS.md — MSX1-SCUMM

Engine de aventura point-and-click estilo SCUMM para **MSX1** (Z80 3,58 MHz, TMS9918 Screen 2, PSG
AY-3-8910, 64 KB) e os jogos feitos com ele. Saída: MegaROM **ASCII16** (128, 256 ou 512 KB).

## Mapa

| Pasta | O que é | Guia |
|---|---|---|
| `engine/` | engine em C (SDCC) + crt0: VM de scripts, salas, atores, som, senha | [engine/AGENTS.md](engine/AGENTS.md) |
| `tools/` | compilador de recursos `sfc.py`, `mkrom.py`, salas bitmap, conversor de imagens | [tools/AGENTS.md](tools/AGENTS.md) |
| `test/` | MSX headless (Z80 + VDP + PSG + mapper) e helpers dos playthroughs | [test/AGENTS.md](test/AGENTS.md) |
| `games/<jogo>/` | conteúdo de cada jogo: `game.py`, `script.scu`, `play.py` | [games/AGENTS.md](games/AGENTS.md) |
| `web/` | página do WebMSX (`index.html`, jogo por `?game=`); ROMs copiadas pelo `make run` | — |
| `tools/mksite.py` + `tools/site/` | **site do GitHub Pages** (capa com os jogos, página por jogo, jogar em tela cheia com efeito de TV, solução) | [games/AGENTS.md](games/AGENTS.md#site-github-pages) |
| `.github/workflows/pages.yml` | publica o site a cada push na `main` (runner macOS: `make setup && make site`) | — |
| `build/` | saídas (gerado; nunca editar) | — |

Um engine só e um compilador só; cada jogo é só conteúdo. **Não copie o engine para dentro de um jogo.**

## Skills

Ficam em **`.agents/skills/<nome>/SKILL.md`** (formato Agent Skills: frontmatter `name`/`description` +
instruções + `scripts/`). Codex e OpenCode leem `.agents/skills/`; `.claude/skills/` (Claude Code) e
`.agent/skills/` (Antigravity) são links simbólicos para a mesma pasta. Agente sem suporte a skills: ao
pegar uma tarefa da descrição abaixo, leia o `SKILL.md` e siga-o.

| Skill | Quando usar |
|---|---|
| [arte-msx1](.agents/skills/arte-msx1/SKILL.md) | criar/revisar salas bitmap, objetos com imagem, telas de título ou qualquer arte para MSX1 no estilo da Estação Kraken (pintura em cor real + conversão Screen 2 do msx1-image, 4 métodos comparados) |
| [roteiro-jogo](.agents/skills/roteiro-jogo/SKILL.md) | criar ou revisar o roteiro (`games/<jogo>/ROTEIRO.md`) de um jogo novo: premissa, personagens, mapa, puzzles por ato, itens e encaixe nos limites do engine — antes de qualquer código |
| [imagens-codex](.agents/skills/imagens-codex/SKILL.md) | arte realista das salas bitmap gerada pelo Codex (base + variações por estado), avaliada na conversão MSX1 e versionada no jogo — quando a pintura por código não basta |

Skill nova: crie em `.agents/skills/` e os links nas outras pastas (`ln -s ../../.agents/skills/X .claude/skills/X`).

## Comandos

```
make setup                  # SDCC (.tools/), venv (.venv/), WebMSX (web/wmsx.js) — tudo dentro do projeto
make [GAME=serra-fria]      # build/<jogo>/<jogo>.rom
make test [GAME=...]        # playthrough completo no MSX emulado headless (games/<jogo>/play.py)
make test-all               # todos os jogos — rode antes de dar algo por pronto
make run                    # WebMSX em http://127.0.0.1:8765/index.html?game=<jogo>
make site | site-run        # site do GitHub Pages em build/site (testa tudo antes) | serve em :8766
make clean | distclean      # apaga build/ | apaga também tudo que o setup baixou
```

## Imagens geradas

- Ao criar ou revisar uma sala bitmap, rode `make GAME=<jogo>` e confira o par de imagens em
  `build/<jogo>/`, usando o identificador da sala em minúsculas no nome dos arquivos.
  - `source_<sala>.png` guarda a pintura RGB antes da conversão para Screen 2, em 512×256.
  - `preview_<sala>.png` mostra a sala convertida para Screen 2, ampliada para 512×256.
- Para salas desenhadas em tiles, o build gera `preview_<sala>.png`. Se precisar exportar o desenho
  original, use `build/<jogo>/source_<sala>.png` e renderize a partir do código em `game.py`.
- Para estudos fora do jogo, use `build/arte/<nome>/`. O renderizador da skill `arte-msx1` salva a
  imagem anterior à conversão como `fonte.png` nesse diretório.
- Mantenha as fontes editáveis no diretório do jogo. Os PNGs em `build/` são saídas geradas e ficam
  fora do Git.

## Regras do projeto

- **Instale tudo dentro da pasta do projeto** (`.tools/`, `.venv/`, `web/`) e mantenha um alvo do
  Makefile que limpe o que foi instalado (`distclean`). Nada de `brew install`, `pip install` global etc.
  Exceção já aceita: o **Node.js do sistema** (`node`), usado pelo conversor das salas bitmap.
- **Jogos originais**: não recrie jogos existentes (nomes, personagens, arte, música, fases).
- Mudou o engine, o compilador ou o harness? Rode **`make test-all`**: todos os jogos precisam passar.
  Senhas de jogos antigos devem continuar válidas (compatibilidade da senha de até 64 bits).
- Textos dos jogos e documentação em **PT-BR**. Comentários de código em PT-BR **sem acento** (C/Python
  existentes seguem isso); strings exibidas no jogo usam acentos via a tabela `ACCENTS` do `sfc.py`.
- **Site**: todo jogo (menos a demo/POC) tem `games/<jogo>/site.json` e aparece no site do GitHub Pages
  (https://xandroalmeida.github.io/msx1-scumm/). Jogo novo, sala nova, tela nova no `play.py`, roteiro
  ou solução mudou? Atualize o `site.json` (telas, história, personagens, passos da solução) e rode
  **`make site`**: ele falha se faltar ROM, tela ou `wmsx.js`. Detalhes em
  [games/AGENTS.md](games/AGENTS.md#site-github-pages).
- O usuário valida rodando no WebMSX antes de seguir para a próxima etapa: entregue o link
  `http://127.0.0.1:8765/index.html?game=<jogo>` (copie a ROM nova para `web/`).
- Respostas ao usuário: diretas e curtas.
- Commit só quando pedido, na branch atual, com a linha `Co-Authored-By` indicada pela sessão.

## Limites de hardware que guiam tudo

- Screen 2: 256×192, **2 cores por linha de 8 px de um tile**; 3 bancos de 256 padrões (terços da tela).
- Sprites 16×16 de **uma cor**, **4 por linha de varredura** (cada ator usa 2 sprites sobrepostos por linha;
  3 atores na mesma altura + cursor = pisca).
- Tela: linhas de tile 0–1 mensagens, 2–17 sala (16 linhas), 18 sentença, 19–21 verbos, 22–23 inventário.
- Página 2 (0x8000–0xBFFF) mapeia o banco GLOBAL (1) ou o banco da sala/textos; banco 0 = engine (≤16 KB).
