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
$(GEN)/pics.inc: tools/data.py tools/font.py tools/model.py tools/wheel.py tools/sun_days.txt
	@mkdir -p $(GEN)
	$(PY) tools/data.py $(GEN)

$(ROM): $(SRC) $(GEN)/font.inc $(GEN)/pics.inc
	dasm src/main.asm -Isrc -I$(KIT)/src -I$(GEN) -I$(DASM_INC) -f3 -v0 -o$@ -lbuild/$(NAME).lst -sbuild/$(NAME).sym
	@size=$$(wc -c < $@); if [ $$size -ne 32768 ]; then echo "FAIL: ROM is $$size bytes, not 32768"; exit 1; fi

test: $(ROM)
	$(PY) $(KIT)/tools/vendor.py --check .
	$(PY) tests/test_game.py

# The days the Sun changed sign, again from the ASTRON app's own engine.
# Needs Node, and the app's repository, built, beside this one.
test-app:
	node tools/sun_days.mjs | cmp - tools/sun_days.txt && echo "sun_days.txt is what the app says"

.PHONY: all test test-app
.DELETE_ON_ERROR:
