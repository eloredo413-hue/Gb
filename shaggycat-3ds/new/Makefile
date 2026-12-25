NAME := newshaggycat3ds
TITLE := New Shaggy Cat 3DS
TEXT := Who took all the fish?
SRC := main game stages
override EXTRA += -DVIEW=320 -DMAPW=512
include ../common/common.mk
build/game.o build/main.o: $(wildcard ../../shaggycat-ds/new/source/game.*)
build/stages.o: gen/stages.c
