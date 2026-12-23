#!/bin/sh
# the assets as an object for the PC
cd "$(dirname "$0")/.." && sed 's/\.section \.rodata/.section .rodata,"a"/' gen/assets.s > host/assets.s && clang -c host/assets.s -o host/assets.o && clang -O2 -w -Isource host/solve.c host/assets.o -o host/solve
