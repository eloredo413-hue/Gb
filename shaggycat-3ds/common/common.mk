# NAME, TITLE, TEXT, SRC (c files without ending) come from the makefile that includes this
DEVKITPRO ?= /opt/devkitpro
export DEVKITPRO
PATH := $(DEVKITPRO)/tools/bin:$(DEVKITPRO)/devkitARM/bin:$(PATH)
export PATH
CC := arm-none-eabi-gcc
ARCH := -march=armv6k -mtune=mpcore -mfloat-abi=hard -mtp=soft
PORT := $(DEVKITPRO)/portlibs/3ds
C := ../common
CFLAGS := -std=gnu17 -O2 -g -Wall -Wno-unused -Wno-parentheses -Wno-misleading-indentation -Wno-maybe-uninitialized -ffast-math -mword-relocations -ffunction-sections $(ARCH) -D__3DS__ -Ibuild -Igen -I$(C) -I$(DEVKITPRO)/libctru/include -I$(PORT)/include $(EXTRA)
OBJ := $(patsubst %,build/%.o,$(SRC) eng ui sound skin.shbin flat.shbin)
MAKEROM ?= /home/user/3dsguy/project_ctr/makerom/bin/makerom
all: $(NAME).3dsx
$(NAME).3dsx: build/$(NAME).elf build/$(NAME).smdh build/packed
	3dsxtool $< $@ --smdh=build/$(NAME).smdh --romfs=build/rom
BNR := $(wildcard banner.bnr)
$(NAME).cia: build/$(NAME).elf build/$(NAME).smdh cia.rsf build/packed $(BNR)
	$(MAKEROM) -f cia -o $@ -rsf cia.rsf -target t -exefslogo -elf $< -icon build/$(NAME).smdh $(if $(BNR),-banner $(BNR))
build/packed: $(wildcard romfs/*) ../tools/pack3.py | build
	python3 ../tools/pack3.py romfs build/rom
	touch $@
build/$(NAME).smdh: icon.png Makefile | build
	smdhtool --create "$(TITLE)" "$(TEXT)" "2026" $< $@
build/$(NAME).elf: $(OBJ)
	$(CC) -specs=3dsx.specs -g $(ARCH) -Wl,--gc-sections $^ -L$(PORT)/lib -L$(DEVKITPRO)/libctru/lib -lcitro3d -lctru -lvorbisidec -logg -lz -lm -o $@
build/%.o: source/%.c $(wildcard $(C)/*.h source/*.h gen/*.h) | shaders
	$(CC) $(CFLAGS) -c $< -o $@
build/%.o: $(C)/%.c $(wildcard $(C)/*.h gen/*.h) | shaders
	$(CC) $(CFLAGS) -c $< -o $@
build/%.shbin: $(C)/%.v.pica | build
	picasso -o $@ $<
build/%.shbin.o: build/%.shbin
	cd build && bin2s -a 4 -H $*_shbin.h $*.shbin | arm-none-eabi-as -o $*.shbin.o -
shaders: build/skin.shbin.o build/flat.shbin.o
build:
	mkdir -p build
clean:
	rm -rf build $(NAME).3dsx $(NAME).cia
.PRECIOUS: build/%.shbin
.PHONY: all clean shaders
