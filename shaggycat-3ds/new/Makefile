NAME := newshaggycat3ds
TITLE := New Shaggy Cat 3DS
TEXT := Shaggy runs and jumps in 3D
SRC := main game stages
override EXTRA += -DVIEW=320 -DMAPW=512
include ../common/common.mk
build/game.o build/main.o: $(wildcard ../../shaggycat-ds/new/source/game.*)
build/stages.o: gen/stages.c
