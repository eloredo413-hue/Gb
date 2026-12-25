# Shaggy Cat, for the original Game Boy. Built with GBDK-2020: python3 tools/build.py && make GBDK_HOME=/path/to/gbdk
GBDK_HOME ?= /opt/gbdk
LCC = $(GBDK_HOME)/bin/lcc
OBJ = build/main.o build/sound.o build/foes.o build/debug.o build/b1.o build/b2.o build/b3.o build/b6.o
VPATH = source:gen
shaggycat.gb: $(OBJ)
	$(LCC) -Wm-yt1 -Wm-yo8 -Wm-yn"SHAGGY CAT" -Wl-m -Wl-j -o $@ $(OBJ)
build/%.o: %.c source/game.h source/debug.h gen/assets.h
	@mkdir -p build
	$(LCC) -Wf--max-allocs-per-node$(ALLOCS) -c -o $@ $<
ALLOCS ?= 1500
clean:
	rm -rf build shaggycat.gb shaggycat.map shaggycat.noi shaggycat.ihx
.PHONY: clean
