# devkitARM + libctru + citro3d + 3ds-libvorbisidec   (assets: python3 ../tools/build.py 3ds)
DEVKITPRO ?= /opt/devkitpro
export DEVKITPRO
PATH := $(DEVKITPRO)/tools/bin:$(DEVKITPRO)/devkitARM/bin:$(PATH)
export PATH
CC := arm-none-eabi-gcc
ARCH := -march=armv6k -mtune=mpcore -mfloat-abi=hard -mtp=soft
PORT := $(DEVKITPRO)/portlibs/3ds
CFLAGS := -std=gnu17 -O2 -g -Wall -Wno-unused -Wno-parentheses -ffast-math -mword-relocations -ffunction-sections $(ARCH) -D__3DS__ -Ibuild -I$(DEVKITPRO)/libctru/include -I$(PORT)/include $(EXTRA)
OBJ := $(patsubst %,build/%.o,main sound game ui sphere lit.shbin flat.shbin water.shbin)

all: stardrifter.3dsx stardrifter.cia
stardrifter.3dsx: build/stardrifter.elf build/stardrifter.smdh $(wildcard gen/romfs/*)
	3dsxtool build/stardrifter.elf $@ --smdh=build/stardrifter.smdh --romfs=gen/romfs
# The CIA needs makerom (github.com/3DSGuy/Project_CTR). Raise RemasterVersion in cia.rsf for updates.
MAKEROM ?= makerom
stardrifter.cia: build/stardrifter.elf build/stardrifter.smdh cia.rsf $(wildcard banner.bnr gen/romfs/*)
	$(MAKEROM) -f cia -o $@ -rsf cia.rsf -target t -exefslogo -elf build/stardrifter.elf -icon build/stardrifter.smdh $(if $(wildcard banner.bnr),-banner banner.bnr)
build/stardrifter.smdh: gen/icon.png
	smdhtool --create "Stardrifter" "Explore six tiny planets" "2026" gen/icon.png $@
build/stardrifter.elf: $(OBJ)
	$(CC) -specs=3dsx.specs -g $(ARCH) -Wl,--gc-sections $^ -L$(PORT)/lib -L$(DEVKITPRO)/libctru/lib -lcitro3d -lctru -lvorbisidec -logg -lm -o $@
build/%.o: source/%.c ../common/game.h ../common/gen/assets.h | shaders
	$(CC) $(CFLAGS) -c $< -o $@
build/%.o: ../common/%.c ../common/game.h ../common/gen/assets.h | build
	$(CC) $(CFLAGS) -c $< -o $@
build/%.shbin: source/%.v.pica | build
	picasso -o $@ $<
build/%.shbin.o: build/%.shbin
	cd build && bin2s -a 4 -H $*_shbin.h $*.shbin | arm-none-eabi-as -o $*.shbin.o -
shaders: build/lit.shbin.o build/flat.shbin.o build/water.shbin.o
build:
	mkdir -p build
clean:
	rm -rf build stardrifter.3dsx stardrifter.cia
.PHONY: all clean shaders
