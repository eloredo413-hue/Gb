# Shaggy Cat Advance. Needs devkitARM with libgba and maxmod; run tools/build.py and tools/audio.py first.
DEVKITPRO ?= /opt/devkitpro
P := $(DEVKITPRO)/devkitARM/bin/arm-none-eabi-
CFLAGS := -O2 -Wall -Wno-misleading-indentation -mcpu=arm7tdmi -mtune=arm7tdmi -fomit-frame-pointer -mthumb-interwork -I gen -I source -I $(DEVKITPRO)/libgba/include $(DEFS)
B := build
O := $(addprefix $(B)/,save.o main.o game.o ui.o sdsave.iwram.o assets.o)
shaggycat-advance.gba: $(B)/game.elf
	$(P)objcopy -O binary $< $@
	$(DEVKITPRO)/tools/bin/gbafix $@ -tSHAGGYCAT -cSCAE -m01 > /dev/null
$(B)/game.elf: $(O)
	$(P)gcc -specs=gba.specs -mthumb -mthumb-interwork $^ -L$(DEVKITPRO)/libgba/lib -lmm -lgba -Wl,-Map,$(B)/game.map -o $@
$(B)/%.o: source/%.c source/game.h source/debug.h source/hw.h source/types.h gen/assets.h gen/soundbank.h | $(B)
	$(P)gcc $(CFLAGS) -mthumb -c $< -o $@
# all of it in RAM, its constants too: the cartridge is partly out of reach while it runs
$(B)/sdsave.iwram.o: source/sdsave.c source/sdsave.h | $(B)
	$(P)gcc $(CFLAGS) -marm -Os -fno-jump-tables -fno-tree-loop-distribute-patterns -c $< -o $@
	$(P)objcopy --rename-section .rodata=.iwram,contents,alloc,load,readonly,code $@
	! $(P)nm -u $@ | grep .
$(B)/assets.o: gen/assets.s gen/soundbank.bin | $(B)
	(cat gen/assets.s; printf '.global soundbank_bin\n.balign 4\nsoundbank_bin: .incbin "gen/soundbank.bin"\n') > $(B)/assets.s
	$(P)gcc -c $(B)/assets.s -o $@
gen/soundbank.h gen/soundbank.bin &: $(wildcard gen/audio/*)
	$(DEVKITPRO)/tools/bin/mmutil $(sort $(wildcard gen/audio/*.xm)) $(sort $(wildcard gen/audio/*.wav)) -ogen/soundbank.bin -hgen/soundbank.h > /dev/null
$(B):
	mkdir -p $@
clean:
	rm -rf build shaggycat-advance.gba
