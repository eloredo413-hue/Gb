@ The inner loop of the terrain renderer: one line of the world at a fixed distance, 120 columns.
@ Runs from fast internal RAM in ARM code.
    .section .iwram, "ax", %progbits
    .arm
    .align 2

@ struct Row { u, v, du, dv, base, -scale, map, ybuf, roll, lut, dst }
@ u, v: position on the map with the wrap in the top bit; the map holds height << 8 | colour
@ screen line = (base - height * scale) >> 16; base also takes a small step per column, which banks the horizon
@ ybuf ends on a 128 byte boundary, which doubles as the loop counter; dst = screen - 2 * (ybuf + 1)

    .macro ROW name, sh, bits, kind      @ kind 0: near, both pixels alike, no fog; 1: no fog; 2: with fog
    .global \name
    .type \name, %function
\name:
    stmfd sp!, {r4-r11, lr}
    ldmia r0, {r1-r11}              @ r1 u, r2 v, r3 du, r4 dv, r5 base, r6 -scale, r7 map, r8 ybuf, r9 roll, r10 lut, r11 dst
    stmfd sp!, {r10, r11}
    b     2f
1:  add   r1, r1, r3
    add   r2, r2, r4
    add   r5, r5, r9
    tst   r8, #127
    beq   9f
2:  mov   r0, r2, lsr #\sh
    add   r0, r7, r0, lsl #(\bits + 1)
    mov   r11, r1, lsr #\sh
    mov   r11, r11, lsl #1
    ldrh  r0, [r0, r11]             @ height and colour
    ldrb  r12, [r8], #1             @ lowest free line of this column
    mov   r11, r0, lsr #8
    mla   lr, r6, r11, r5
    cmp   r12, lr, asr #16
    ble   1b                        @ hidden behind something nearer
    movs  lr, lr, asr #16
    movmi lr, #0
    cmp   r12, lr
    beq   1b                        @ this column is already full to the top
    strb  lr, [r8, #-1]
    .if \kind == 0
    and   r0, r0, #0xff
    orr   r0, r0, r0, lsl #8
    .else
    add   r11, r2, r4, asr #1       @ second pixel of the pair, half a column further along
    mov   r11, r11, lsr #\sh
    add   r11, r7, r11, lsl #(\bits + 1)
    add   r10, r1, r3, asr #1
    mov   r10, r10, lsr #\sh
    ldrb  r11, [r11, r10, lsl #1]
    and   r0, r0, #0xff
    .if \kind == 2
    ldr   r10, [sp]
    ldrb  r0, [r10, r0]
    ldrb  r11, [r10, r11]
    .endif
    orr   r0, r0, r11, lsl #8
    .endif
    ldr   r10, [sp, #4]
    add   r10, r10, r8, lsl #1
    rsb   r11, r12, r12, lsl #4     @ line * 240
    add   r10, r10, r11, lsl #4
    sub   r12, r12, lr
    strh  r0, [r10, #-240]!
    subs  r12, r12, #1
    ble   1b
3:  strh  r0, [r10, #-240]!
    subs  r12, r12, #2
    strgeh r0, [r10, #-240]!
    bgt   3b
    b     1b
9:  add   sp, sp, #8
    ldmfd sp!, {r4-r11, lr}
    bx    lr
    .endm

    ROW rown, 22, 10, 0
    ROW rowm, 22, 10, 1
    ROW row0, 22, 10, 2
    ROW row1, 23, 9, 2
    ROW row2, 24, 8, 2

@ very close ground: texels are wider than four pixels here, so half the columns are enough
    .global roww
    .type roww, %function
roww:
    stmfd sp!, {r4-r11, lr}
    ldmia r0, {r1-r11}
    b     2f
1:  add   r1, r1, r3
    add   r2, r2, r4
    add   r5, r5, r9
    tst   r8, #127
    beq   9f
2:  mov   r0, r2, lsr #22
    add   r0, r7, r0, lsl #11
    mov   r10, r1, lsr #22
    mov   r10, r10, lsl #1
    ldrh  r0, [r0, r10]
    ldrb  r12, [r8], #2
    mov   r10, r0, lsr #8
    mla   lr, r6, r10, r5
    cmp   r12, lr, asr #16
    ble   1b
    movs  lr, lr, asr #16
    movmi lr, #0
    cmp   r12, lr
    beq   1b                        @ this column is already full to the top
    orr   r10, lr, lr, lsl #8
    strh  r10, [r8, #-2]
    and   r0, r0, #0xff
    orr   r0, r0, r0, lsl #8
    orr   r0, r0, r0, lsl #16
    add   r10, r11, r8, lsl #1
    sub   lr, r12, lr
    rsb   r12, r12, r12, lsl #4
    add   r10, r10, r12, lsl #4
3:  str   r0, [r10, #-240]!
    subs  lr, lr, #1
    bgt   3b
    b     1b
9:  ldmfd sp!, {r4-r11, lr}
    bx    lr
