# Stardrifter for Game Boy Advance. Needs devkitARM with libgba and maxmod; run tools/gba.py first.
DEVKITPRO ?= /opt/devkitpro
P := $(DEVKITPRO)/devkitARM/bin/arm-none-eabi-
NAME ?= stardrifter
CFLAGS := -O2 -Wall -mcpu=arm7tdmi -mtune=arm7tdmi -fomit-frame-pointer -ffast-math -mthumb-interwork -I gen -I source -I $(DEVKITPRO)/libgba/include $(DEFS)
O := build/$(NAME)
$(NAME).gba: $(O).elf
	$(P)objcopy -O binary $< $@
	$(DEVKITPRO)/tools/bin/gbafix $@ -tSTARDRIFTER -cSDRE -m01 > /dev/null
$(O).elf: $(O)-main.o $(O)-draw.iwram.o $(O)-voxel.o $(O)-sdsave.iwram.o build/divs.o build/divu.o build/assets.o
	$(P)gcc -specs=gba.specs -mthumb -mthumb-interwork $^ -L$(DEVKITPRO)/libgba/lib -lmm -lgba -lm -Wl,-Map,$(O).map -o $@
$(O)-main.o: source/main.c source/menu.c source/text.h source/engine.h gen/assets.h gen/tables.h source/sdsave.h | build
	$(P)gcc $(CFLAGS) -mthumb -c $< -o $@
$(O)-draw.iwram.o: source/draw.iwram.c source/engine.h gen/assets.h | build
	$(P)gcc $(CFLAGS) -marm -O3 -c $< -o $@
# all of it in RAM, its constants too: the cartridge is partly out of reach while it runs
$(O)-sdsave.iwram.o: source/sdsave.c source/sdsave.h | build
	$(P)gcc $(CFLAGS) -marm -Os -fno-jump-tables -fno-tree-loop-distribute-patterns -c $< -o $@
	$(P)objcopy --rename-section .rodata=.iwram,contents,alloc,load,readonly,code $@
	! $(P)nm -u $@ | grep .
$(O)-voxel.o: source/voxel.s | build
	$(P)gcc -mcpu=arm7tdmi -c $< -o $@
gen/tables.h: ../tools/gba_tables.py
	python3 $< > $@
# the compiler's division routines, moved from the cartridge into internal RAM
build/divs.o: | build
	cd build && $(P)ar x $$($(P)gcc -marm -mcpu=arm7tdmi -mthumb-interwork -print-libgcc-file-name) _divsi3.o && $(P)objcopy --rename-section .text=.iwram,contents,alloc,load,readonly,code _divsi3.o divs.o
build/divu.o: | build
	cd build && $(P)ar x $$($(P)gcc -marm -mcpu=arm7tdmi -mthumb-interwork -print-libgcc-file-name) _udivsi3.o && $(P)objcopy --rename-section .text=.iwram,contents,alloc,load,readonly,code _udivsi3.o divu.o
build/assets.o: gen/assets.s $(wildcard gen/*.bin) | build
	$(P)gcc -c $< -o $@
build:
	mkdir -p $@
clean:
	rm -rf build *.gba
.DELETE_ON_ERROR:
