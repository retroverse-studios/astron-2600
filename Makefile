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
$(GEN)/pics.inc: tools/data.py tools/font.py tools/model.py tools/wheel.py tools/chart.py tools/title.py tools/pairs.py tools/qr.py tools/readings.py tools/sky.py tools/sun_days.txt tools/sky_signs.txt tools/elements.json tools/ink.py
	@mkdir -p $(GEN)
	$(PY) tools/data.py $(GEN)

$(GEN)/how_pic.inc: tools/how.py tools/font.py words/how.txt
	@mkdir -p $(GEN)
	$(PY) tools/how.py $@

$(ROM): $(SRC) $(GEN)/font.inc $(GEN)/pics.inc $(GEN)/how_pic.inc
	dasm src/main.asm -Isrc -I$(KIT)/src -I$(GEN) -I$(DASM_INC) -f3 -v0 -o$@ -lbuild/$(NAME).lst -sbuild/$(NAME).sym
	@size=$$(wc -c < $@); if [ $$size -ne 65536 ]; then echo "FAIL: ROM is $$size bytes, not 65536"; exit 1; fi

test: $(ROM)
	$(PY) $(KIT)/tools/vendor.py --check .
	$(PY) tests/test_game.py
	$(PY) tests/test_how.py
	$(PY) tests/test_ink.py
	$(MAKE) test-report

# The web page's report, in site/report/, against the same Python. Needs Node.
test-report:
	@mkdir -p build
	$(PY) tools/web_data.py build/data.js
	cmp build/data.js site/report/data.js
	node tests/test_report.mjs

# The days the Sun changed sign, and every other body's sign and place on every
# day, against the ASTRON app's own engine. tools/fit_sky.py makes their lists.
# Needs Node, and the app's repository, built, beside this one.
test-app:
	@mkdir -p build
	node tools/sun_days.mjs | cmp - tools/sun_days.txt && echo "sun_days.txt is what the app says"
	node tools/sky_app.mjs build/sky.bin
	$(PY) tools/check_sky.py build/sky.bin

# The box, labels, ROM and document pages of the web page, in site/. Needs
# Pillow, pandoc, Chrome and the studio's
# landing-kit beside this folder. The paintings are in art/, and
# art/README.md says how they were made.
site: $(ROM)
	cp $(ROM) site/$(NAME).bin
	cp $(ROM) downloads/$(NAME).bin
	$(PY) tools/web_data.py site/report/data.js
	$(PY) tools/compose_print.py site/print
	node ../landing-kit/pages.mjs
	node ../landing-kit/pages.mjs check

.PHONY: all test test-app test-report site
.DELETE_ON_ERROR:
