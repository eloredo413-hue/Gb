# Build Pocket Brawl with GBDK-2020 (https://github.com/gbdk-2020/gbdk-2020)
#   make GBDK_HOME=/path/to/gbdk
GBDK_HOME ?= /opt/gbdk
LCC = $(GBDK_HOME)/bin/lcc
ROM = pocketbrawl.gb

SRC = src/main.c src/assets.c

all: $(ROM)

src/assets.c src/assets.h: tools/gen_assets.py
	python3 tools/gen_assets.py

$(ROM): $(SRC) src/assets.h
	$(LCC) -Wm-yn"POCKETBRAWL" -o $@ $(SRC)

clean:
	rm -f $(ROM) *.map *.noi *.ihx *.sym src/*.o src/*.asm src/*.lst src/*.sym

.PHONY: all clean
