export WONDERFUL_TOOLCHAIN ?= /opt/wonderful
export BLOCKSDS ?= $(WONDERFUL_TOOLCHAIN)/thirdparty/blocksds/core
SOURCEDIRS := source gen ../common
INCLUDEDIRS := ../common
LIBDIRS := $(BLOCKSDS)/libs/maxmod
CFLAGS := -std=gnu17 -O2 -Wno-unused-function $(EXTRA)
include $(BLOCKSDS)/sys/default_makefiles/rom_arm9/Makefile
.DELETE_ON_ERROR:

# the program part of the ROM goes into memory in one piece, and loaders of flash cards stop at about 2.5 MB: keep well below
all: small
small: $(NAME).nds
	@python3 -c "import struct,sys; n=struct.unpack('<I',open('$(NAME).nds','rb').read(0x40)[0x2c:0x30])[0]; print('program: %.2f MB'%(n/1048576)); sys.exit('too big for flash cards' if n>2411724 else 0)"
.PHONY: small
