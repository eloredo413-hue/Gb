# BlocksDS: https://blocksds.skylyrac.net   (assets: python3 ../tools/build.py ds)
export WONDERFUL_TOOLCHAIN ?= /opt/wonderful
export BLOCKSDS ?= $(WONDERFUL_TOOLCHAIN)/thirdparty/blocksds/core
NAME := stardrifter
GAME_TITLE := Stardrifter
GAME_SUBTITLE := Explore tiny planets
GAME_AUTHOR := 2026
GAME_ICON := gen/icon.gif
SOURCEDIRS := source ../common
INCLUDEDIRS := ../common
AUDIODIRS := gen/audio
LIBS := -lnds9 -lmm9
LIBDIRS := $(BLOCKSDS)/libs/maxmod
CFLAGS := -std=gnu17 -Wno-unused-function -ffast-math $(EXTRA)
include $(BLOCKSDS)/sys/default_makefiles/rom_arm9/Makefile
.DELETE_ON_ERROR:
$(BUILDDIR)/source/sound.c.o: | $(SOUNDBANKDIR)/soundbank.c.o
