# Needs `pip install ziglang` for the WebAssembly compiler. `make assets` paints everything again, `make serve` tries it locally.
all: site/game.wasm
site/game.wasm: source/phone.c ../common/game.c ../common/ui.c ../common/sphere.c ../common/game.h
	python3 -m ziglang cc -target wasm32-wasi -mexec-model=reactor -O3 -ffast-math -Wall -Wno-unused -Wl,--strip-all -o $@ source/phone.c
assets:
	cd ../tools && python3 web.py && python3 sizes.py
sounds:
	cd ../tools && python3 sounds.py && python3 sizes.py
serve: all
	cd site && python3 -m http.server 8000
.PHONY: all assets sounds serve
