# Shaggy Cat Color, for the Game Boy Color. Built with GBDK-2020: python3 tools/build.py && make GBDK_HOME=/path/to/gbdk
GBDK_HOME ?= /opt/gbdk
LCC = $(GBDK_HOME)/bin/lcc
ALLOCS ?= 1500
OBJ = $(patsubst %,build/%.o,main draw sound foes debug room ui b1 b2 b3 b4 b5 b6 b7 b8 b9 b10 b11 b12 b13 b14 b15 b16 b18)
VPATH = source:gen
shaggycat-color.gbc: $(OBJ)
	$(LCC) -Wm-yC -Wm-yt0x1B -Wm-yo32 -Wm-ya1 -Wm-yn"SHAGGY COLOR" -Wl-m -Wl-j -o $@ $(OBJ)
build/%.o: %.c source/game.h ../shaggycat/source/debug.h gen/assets.h
	@mkdir -p build
	$(LCC) -Wf--max-allocs-per-node$(ALLOCS) -c -o $@ $<
clean:
	rm -rf build shaggycat-color.gbc shaggycat-color.map shaggycat-color.noi shaggycat-color.ihx
.PHONY: clean
