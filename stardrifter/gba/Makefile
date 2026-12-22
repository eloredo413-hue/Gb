# Stardrifter for Game Boy Advance. Needs devkitARM with libgba and maxmod; run tools/gba.py first.
DEVKITPRO ?= /opt/devkitpro
P := $(DEVKITPRO)/devkitARM/bin/arm-none-eabi-
NAME ?= stardrifter
CFLAGS := -O2 -Wall -mcpu=arm7tdmi -mtune=arm7tdmi -fomit-frame-pointer -ffast-math -mthumb-interwork -I gen -I source -I $(DEVKITPRO)/libgba/include $(DEFS)
O := build/$(NAME)
$(NAME).gba: $(O).elf
	$(P)objcopy -O binary $< $@
	$(DEVKITPRO)/tools/bin/gbafix $@ -tSTARDRIFTER -cSDRE -m01 > /dev/null
$(O).elf: $(O)-main.o $(O)-draw.iwram.o $(O)-voxel.o build/assets.o
	$(P)gcc -specs=gba.specs -mthumb -mthumb-interwork $^ -L$(DEVKITPRO)/libgba/lib -lmm -lgba -lm -Wl,-Map,$(O).map -o $@
$(O)-main.o: source/main.c source/menu.c source/text.h source/engine.h gen/assets.h | build
	$(P)gcc $(CFLAGS) -mthumb -c $< -o $@
$(O)-draw.iwram.o: source/draw.iwram.c source/engine.h gen/assets.h | build
	$(P)gcc $(CFLAGS) -marm -O3 -c $< -o $@
$(O)-voxel.o: source/voxel.s | build
	$(P)gcc -mcpu=arm7tdmi -c $< -o $@
build/assets.o: gen/assets.s $(wildcard gen/*.bin) | build
	$(P)gcc -c $< -o $@
build:
	mkdir -p $@
clean:
	rm -rf build *.gba
.DELETE_ON_ERROR:
