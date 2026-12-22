    .section .data
    .balign 4
    .global planet0_bin
    .global planet0_end
    .balign 32
planet0_bin:
    .incbin "gen/planet0.bin"
planet0_end:
    .global planet1_bin
    .global planet1_end
    .balign 32
planet1_bin:
    .incbin "gen/planet1.bin"
planet1_end:
    .global planet2_bin
    .global planet2_end
    .balign 32
planet2_bin:
    .incbin "gen/planet2.bin"
planet2_end:
    .global planet3_bin
    .global planet3_end
    .balign 32
planet3_bin:
    .incbin "gen/planet3.bin"
planet3_end:
    .global planet4_bin
    .global planet4_end
    .balign 32
planet4_bin:
    .incbin "gen/planet4.bin"
planet4_end:
    .global planet5_bin
    .global planet5_end
    .balign 32
planet5_bin:
    .incbin "gen/planet5.bin"
planet5_end:
    .global models_bin
    .global models_end
    .balign 32
models_bin:
    .incbin "gen/models.bin"
models_end:
    .global textures_bin
    .global textures_end
    .balign 32
textures_bin:
    .incbin "gen/textures.bin"
textures_end:
    .global icons_bin
    .global icons_end
    .balign 32
icons_bin:
    .incbin "gen/icons.bin"
icons_end:
    .balign 4
