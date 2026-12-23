export WONDERFUL_TOOLCHAIN ?= /opt/wonderful
export BLOCKSDS ?= $(WONDERFUL_TOOLCHAIN)/thirdparty/blocksds/core
SOURCEDIRS := source gen ../common
INCLUDEDIRS := ../common
LIBDIRS := $(BLOCKSDS)/libs/maxmod
CFLAGS := -std=gnu17 -O2 -Wno-unused-function $(EXTRA)
include $(BLOCKSDS)/sys/default_makefiles/rom_arm9/Makefile
.DELETE_ON_ERROR:
