# Stardrifter for Game Boy and Game Boy Color, built with GBDK-2020 (https://github.com/gbdk-2020/gbdk-2020)
#   python3 ../tools/gbc.py && make GBDK_HOME=/path/to/gbdk
GBDK_HOME ?= /opt/gbdk
LCC = $(GBDK_HOME)/bin/lcc
CF = -Wm-yc -Wm-yt0x1B -Wm-yo64 -Wm-ya4 -Wm-yn"STARDRIFTER" -Wf--max-allocs-per-node3000
SRC = $(wildcard source/*.c) $(wildcard gen/b*.c)
OBJ = $(patsubst %.c,build/%.o,$(notdir $(SRC)))
VPATH = source:gen

stardrifter.gbc: $(OBJ)
	$(LCC) $(CF) -Wl-m -o $@ $(OBJ)

build/%.o: %.c source/game.h gen/assets.h | build
	$(LCC) $(CF) -c -o $@ $<

build:
	mkdir -p build

clean:
	rm -rf build stardrifter.gbc

.PHONY: clean
