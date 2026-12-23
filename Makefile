# ASTRON for the Atari 2600. `make` builds the cartridge; `make test` checks
# it. The framework is the lab kit, copied into kit/: see kit/KIT.md.

NAME     := astron
KIT      := kit
ROM      := build/$(NAME).bin
GEN      := build/gen
DASM_INC := $(shell dirname $$(dirname $$(readlink -f $$(which dasm))))/machines/atari2600
PY       := python3
SRC      := $(wildcard src/*.asm src/*.inc $(KIT)/src/*.inc)

all: $(ROM)

$(GEN)/font.inc: tools/font.py $(KIT)/tools/make_font.py
	@mkdir -p $(GEN)
	$(PY) tools/font.py $@
$(GEN)/pics.inc: tools/data.py tools/font.py tools/model.py tools/wheel.py tools/chart.py tools/title.py tools/pairs.py tools/readings.py tools/sky.py tools/sun_days.txt tools/sky_signs.txt tools/elements.json
	@mkdir -p $(GEN)
	$(PY) tools/data.py $(GEN)

$(ROM): $(SRC) $(GEN)/font.inc $(GEN)/pics.inc
	dasm src/main.asm -Isrc -I$(KIT)/src -I$(GEN) -I$(DASM_INC) -f3 -v0 -o$@ -lbuild/$(NAME).lst -sbuild/$(NAME).sym
	@size=$$(wc -c < $@); if [ $$size -ne 65536 ]; then echo "FAIL: ROM is $$size bytes, not 65536"; exit 1; fi

test: $(ROM)
	$(PY) $(KIT)/tools/vendor.py --check .
	$(PY) tests/test_game.py

# The days the Sun changed sign, and every other body's sign and place on every
# day, against the ASTRON app's own engine. tools/fit_sky.py makes their lists.
# Needs Node, and the app's repository, built, beside this one.
test-app:
	@mkdir -p build
	node tools/sun_days.mjs | cmp - tools/sun_days.txt && echo "sun_days.txt is what the app says"
	node tools/sky_app.mjs build/sky.bin
	$(PY) tools/check_sky.py build/sky.bin

# The web page's ROM and document pages, in site/. Needs pandoc and the studio's
# landing-kit beside this folder. tools/site_art.py draws the page's picture, and
# site/index.html holds a copy of it.
site: $(ROM)
	cp $(ROM) site/$(NAME).bin
	node ../landing-kit/pages.mjs
	node ../landing-kit/pages.mjs check

.PHONY: all test test-app site
.DELETE_ON_ERROR:
