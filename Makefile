# MSX1-SCUMM: um engine (engine/) e varios jogos (games/<nome>/: game.py + script.scu + play.py).
#
#   make                       ROM do jogo padrao (GAME=serra-fria)  -> build/<jogo>/<jogo>.rom
#   make GAME=demo             outro jogo
#   make test [GAME=...]       joga o jogo inteiro num MSX emulado headless
#   make run  [GAME=...]       WebMSX em http://127.0.0.1:8765/index.html?game=<jogo>
#   make all-games / test-all  todos os jogos de games/
#   make site                  site do GitHub Pages em build/site (jogos com site.json)
#   make site-run              serve o site em http://127.0.0.1:8766/
#
# Tudo que o projeto precisa fica DENTRO desta pasta:
#   .tools/sdcc-4.6.0  compilador Z80 (bottle do Homebrew extraido, sem `brew install`)
#   .venv              Python do build e do teste (z80, pillow, numpy)
# Salas bitmap usam o Node.js (node) do sistema para o conversor tools/screen2.mjs.
#   web/wmsx.js        WebMSX p/ rodar no navegador
# `make setup` baixa tudo; `make distclean` apaga tudo (deixa so o codigo-fonte).

SDCC_VER  = 4.6.0
TOOLS     = .tools
SDCC_DIR  = $(TOOLS)/sdcc-$(SDCC_VER)
SDCC      = $(SDCC_DIR)/bin/sdcc
SDAS      = $(SDCC_DIR)/bin/sdasz80
VENV      = .venv
PY        = $(VENV)/bin/python
WMSX      = web/wmsx.js
WMSX_URL  = https://raw.githubusercontent.com/ppeccin/WebMSX/master/release/stable/6.0/embedded/wmsx.js
PORT      = 8765

GAME      ?= serra-fria
GAMES     = $(notdir $(patsubst %/script.scu,%,$(wildcard games/*/script.scu)))
G         = games/$(GAME)
B         = build/$(GAME)
EB        = build/engine
ROM       = $(B)/$(GAME).rom
CFLAGS    = -mz80 --opt-code-size --max-allocs-per-node 20000

all: $(ROM)

# ------------------------------------------------------------------ ferramentas locais
setup: $(SDCC) $(PY) $(WMSX)

$(SDCC):
	@mkdir -p $(TOOLS)
	brew fetch --force-bottle sdcc
	tar xzf "$$(brew --cache --force-bottle sdcc)" -C $(TOOLS)
	mv $(TOOLS)/sdcc/*/ $(SDCC_DIR) && rmdir $(TOOLS)/sdcc
	@C="$$(brew --cache)"; rm -f "$$C"/sdcc--* "$$C"/sdcc_bottle_manifest--* "$$C"/downloads/*--sdcc-* "$$C"/downloads/*--sdcc--*
	@$(SDCC) --version | head -1

$(PY):
	python3 -m venv $(VENV)
	$(VENV)/bin/pip -q install z80 pillow numpy fonttools

$(WMSX):
	curl -sSfL -o $@ $(WMSX_URL)

# ------------------------------------------------------------------ engine (comum, compilado uma vez)
$(EB)/crt0.rel: engine/crt0.s | $(SDCC)
	@mkdir -p $(EB)
	$(SDAS) -g -o $@ $<

$(EB)/engine.rel: engine/engine.c | $(SDCC)
	@mkdir -p $(EB)
	$(SDCC) $(CFLAGS) -c $< -o $@

# ------------------------------------------------------------------ jogo: dados (bancos 1+) + engine (banco 0)
$(B)/bank01.bin: $(wildcard tools/*.py tools/*.mjs $(G)/*.py $(G)/art/*) $(G)/script.scu | $(PY)
	@mkdir -p $(B)
	$(PY) tools/sfc.py $(G) $(B)

$(ROM): $(EB)/crt0.rel $(EB)/engine.rel $(B)/bank01.bin tools/mkrom.py
	$(SDCC) -mz80 --no-std-crt0 --code-loc 0x4010 --data-loc 0xC000 -o $(B)/engine.ihx \
		$(EB)/crt0.rel $(EB)/engine.rel
	python3 tools/mkrom.py $(B)/engine.ihx $(B) $@

# ------------------------------------------------------------------ teste e execucao
test: $(ROM) | $(PY)
	$(PY) $(G)/play.py

all-games:
	@for g in $(GAMES); do $(MAKE) --no-print-directory GAME=$$g || exit 1; done

test-all:
	@for g in $(GAMES); do echo "=== $$g"; $(MAKE) --no-print-directory GAME=$$g test || exit 1; done

run: all-games | $(WMSX)
	@for g in $(GAMES); do cp build/$$g/$$g.rom web/$$g.rom; done
	@echo "WebMSX em http://127.0.0.1:$(PORT)/index.html?game=$(GAME)  (Ctrl+C para parar)"
	cd web && python3 -m http.server $(PORT) --bind 127.0.0.1

# ------------------------------------------------------------------ site (GitHub Pages)
# testa todos os jogos (gera os screenshots usados nas paginas) e monta build/site
site: test-all | $(WMSX)
	@$(PY) -c "import fontTools" 2>/dev/null || $(VENV)/bin/pip -q install fonttools
	$(PY) tools/mksite.py build/site

site-run: site
	@echo "site em http://127.0.0.1:8766/  (Ctrl+C para parar)"
	cd build/site && python3 -m http.server 8766 --bind 127.0.0.1

# ------------------------------------------------------------------ limpeza
clean:
	rm -rf build web/*.rom

distclean: clean
	rm -rf $(TOOLS) $(VENV) $(WMSX)

.PHONY: all setup test all-games test-all run site site-run clean distclean
