#!/usr/bin/env python3
"""Generate Game Boy tile data for Pocket Brawl from ASCII art.

Pixel characters:  '.' = colour 0 (transparent for sprites)
                   'o' = colour 1 (light)
                   'x' = colour 2 (dark)
                   '#' = colour 3 (black)

Writes src/assets.c and src/assets.h.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CMAP = {'.': 0, 'o': 1, 'x': 2, '#': 3}


def tile_bytes(rows):
    assert len(rows) == 8, rows
    out = []
    for r in rows:
        assert len(r) == 8, r
        lo = hi = 0
        for i, ch in enumerate(r):
            c = CMAP[ch]
            lo |= (c & 1) << (7 - i)
            hi |= ((c >> 1) & 1) << (7 - i)
        out += [lo, hi]
    return out


def mirror(rows):
    return [r[::-1] for r in rows]


def blank(w, h):
    return [['.'] * w for _ in range(h)]


def grid_rows(g):
    return [''.join(r) for r in g]


# --------------------------------------------------------------------------
# Font (5x7 glyphs in an 8x8 cell)
# --------------------------------------------------------------------------
FONT = {
    'A': [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    'B': ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    'C': [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."],
    'D': ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    'E': ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    'F': ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    'G': [".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".####"],
    'H': ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    'I': [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    'J': ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    'K': ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    'L': ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    'M': ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    'N': ["#...#", "#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#"],
    'O': [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    'P': ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    'Q': [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    'R': ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    'S': [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    'T': ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    'U': ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    'V': ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    'W': ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."],
    'X': ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    'Y': ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    'Z': ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    '0': [".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."],
    '1': ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    '2': [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    '3': ["#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."],
    '4': ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    '5': ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    '6': ["..##.", ".#...", "#....", "####.", "#...#", "#...#", ".###."],
    '7': ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
    '8': [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    '9': [".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."],
    '%': ["##...", "##..#", "...#.", "..#..", ".#...", "#..##", "...##"],
    '!': ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    '-': [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    ':': [".....", "..#..", "..#..", ".....", "..#..", "..#..", "....."],
    '.': [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    '?': [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    '>': [".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."],
    '<': ["...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."],
    '/': ["....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."],
    '+': [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    # '*' renders as a heart (stock icon)
    '*': [".#.#.", "#x#x#", "#xxx#", "#xxx#", ".#x#.", "..#..", "....."],
}


def font_tile(glyph):
    rows = []
    for r in glyph:
        rows.append('.' + r + '..')
    rows.append('........')
    return rows


# --------------------------------------------------------------------------
# Background tiles
# --------------------------------------------------------------------------
SKY = ["........"] * 8
SKY_DOT = ["........", "........", "...o....", "........",
           "........", "........", "......o.", "........"]
CLOUD_L = ["........", "........", ".....ooo", "...ooooo",
           "..oooooo", ".ooooooo", "oooooooo", "........"]
CLOUD_M = ["..ooo...", ".ooooo..", "oooooooo", "oooooooo",
           "oooooooo", "oooooooo", "oooooooo", "........"]
CLOUD_R = mirror(CLOUD_L)
HILL_TOP = ["........", "........", "...oo...", "..oooo..",
            ".oooooo.", "oooooooo", "oooooooo", "oooooooo"]
HILL = ["oooooooo"] * 8
HILL_DOT = ["oooooooo", "oooooooo", "ooooxooo", "oooooooo",
            "oooooooo", "oooooooo", "oxoooooo", "oooooooo"]
GROUND_TOP = ["########", "oooooooo", "oxooxooo", "xxxxxxxx",
              "#xxx#xxx", "#xxx#xxx", "########", "xx#xxx#x"]
EDGE_L = ["..######", ".#oooooo", "#oxooxoo", "#xxxxxxx",
          "#xxx#xxx", "#xxx#xxx", "########", "#x#xxx#x"]
EDGE_R = mirror(EDGE_L)
BRICK = ["xx#xxx#x", "xx#xxx#x", "########", "xxxx#xxx",
         "xxxx#xxx", "xxxx#xxx", "########", "xx#xxx#x"]


def under_l():
    rows = []
    for y in range(8):
        r = ''
        for x in range(8):
            if x > y:
                r += BRICK[y][x]
            elif x == y:
                r += '#'
            else:
                r += 'o'
        rows.append(r)
    return rows


UNDER_L = under_l()
UNDER_R = mirror(UNDER_L)
PLAT_M = ["########", "oooooooo", "xxxxxxxx", "########",
          "........", "........", "........", "........"]
PLAT_L = [".#######", "#ooooooo", "#xxxxxxx", ".#######",
          "........", "........", "........", "........"]
PLAT_R = mirror(PLAT_L)
BAR = ["########", "xxxxxxxx", "oooooooo", "........",
       "........", "........", "........", "........"]

bg_tiles = []
bg_names = {}


def add_bg(name, rows):
    bg_names[name] = len(bg_tiles)
    bg_tiles.append(rows)


add_bg('BLANK', SKY)
FONT_CHARS = sorted(FONT.keys())
for ch in FONT_CHARS:
    add_bg('CH_' + ch, font_tile(FONT[ch]))
for name, rows in [('SKY_DOT', SKY_DOT), ('CLOUD_L', CLOUD_L), ('CLOUD_M', CLOUD_M),
                   ('CLOUD_R', CLOUD_R), ('HILL_TOP', HILL_TOP), ('HILL', HILL),
                   ('HILL_DOT', HILL_DOT), ('GROUND_TOP', GROUND_TOP), ('EDGE_L', EDGE_L),
                   ('EDGE_R', EDGE_R), ('BRICK', BRICK), ('UNDER_L', UNDER_L),
                   ('UNDER_R', UNDER_R), ('PLAT_L', PLAT_L), ('PLAT_M', PLAT_M),
                   ('PLAT_R', PLAT_R), ('BAR', BAR)]:
    add_bg(name, rows)


# Big 2x title letters (16x16 each = 4 tiles) with a drop shadow
def big_letter(ch):
    g = blank(16, 16)
    glyph = FONT[ch]
    for y, r in enumerate(glyph):
        for x, c in enumerate(r):
            if c != '.':
                for dy in range(2):
                    for dx in range(2):
                        X, Y = 3 + x * 2 + dx, 1 + y * 2 + dy
                        # shadow first
                        if X + 1 < 16 and Y + 1 < 16 and g[Y + 1][X + 1] == '.':
                            g[Y + 1][X + 1] = 'o'
    for y, r in enumerate(glyph):
        for x, c in enumerate(r):
            if c != '.':
                for dy in range(2):
                    for dx in range(2):
                        X, Y = 3 + x * 2 + dx, 1 + y * 2 + dy
                        g[Y][X] = '#' if dy == 0 else 'x'
    rows = grid_rows(g)
    tl = [r[:8] for r in rows[:8]]
    tr = [r[8:] for r in rows[:8]]
    bl = [r[:8] for r in rows[8:]]
    br = [r[8:] for r in rows[8:]]
    return tl, tr, bl, br


for ch in sorted(set("POCKETBRAWL")):
    tl, tr, bl, br = big_letter(ch)
    add_bg('BIG_%s_TL' % ch, tl)
    add_bg('BIG_%s_TR' % ch, tr)
    add_bg('BIG_%s_BL' % ch, bl)
    add_bg('BIG_%s_BR' % ch, br)

assert len(bg_tiles) <= 128, len(bg_tiles)


def ch_tile(c):
    if c == ' ':
        return bg_names['BLANK']
    return bg_names['CH_' + c]


# --------------------------------------------------------------------------
# Maps (20x18)
# --------------------------------------------------------------------------
def new_map():
    return [[bg_names['BLANK']] * 20 for _ in range(18)]


def put_text(m, x, y, s):
    for i, c in enumerate(s):
        m[y][x + i] = ch_tile(c)


def stage_background(m, ground_full=False):
    T = bg_names
    for (x, y) in [(2, 1), (17, 3), (9, 2), (14, 7), (1, 6), (6, 0), (18, 9), (11, 8)]:
        m[y][x] = T['SKY_DOT']
    for (x, y) in [(2, 3), (14, 1)]:
        m[y][x] = T['CLOUD_L']
        m[y][x + 1] = T['CLOUD_M']
        m[y][x + 2] = T['CLOUD_M']
        m[y][x + 3] = T['CLOUD_R']
    for x in range(20):
        m[10][x] = T['HILL_TOP'] if x % 3 != 1 else T['BLANK']
        m[11][x] = T['HILL_TOP'] if x % 3 == 1 else T['HILL']
        for y in range(12, 16):
            m[y][x] = T['HILL_DOT'] if (x * 7 + y * 3) % 5 == 0 else T['HILL']


def make_stage_map():
    T = bg_names
    m = new_map()
    stage_background(m)
    # Main platform: x 24..135 (cols 3..16), top at y=104 (row 13)
    m[13][3] = T['EDGE_L']
    for x in range(4, 16):
        m[13][x] = T['GROUND_TOP']
    m[13][16] = T['EDGE_R']
    m[14][3] = T['UNDER_L']
    for x in range(4, 16):
        m[14][x] = T['BRICK']
    m[14][16] = T['UNDER_R']
    m[15][4] = T['UNDER_L']
    for x in range(5, 15):
        m[15][x] = T['BRICK']
    m[15][15] = T['UNDER_R']
    # Soft platforms (y=72 -> row 9, y=40 -> row 5)
    for (x0, x1, row) in [(4, 7, 9), (12, 15, 9), (8, 11, 5)]:
        m[row][x0] = T['PLAT_L']
        for x in range(x0 + 1, x1):
            m[row][x] = T['PLAT_M']
        m[row][x1] = T['PLAT_R']
    # HUD rows 16-17 stay blank (drawn at runtime)
    return m


def make_title_map():
    T = bg_names
    m = new_map()
    stage_background(m)
    for y in range(10, 13):
        for x in range(20):
            m[y][x] = T['BLANK'] if y < 12 else m[y][x]
    for x in range(20):
        m[10][x] = T['HILL_TOP'] if x % 3 != 1 else T['BLANK']
        m[11][x] = T['HILL_TOP'] if x % 3 == 1 else T['HILL']
        m[13][x] = T['GROUND_TOP']
        m[14][x] = T['BRICK']
    for y in range(15, 18):
        for x in range(20):
            m[y][x] = T['BLANK']

    def big(word, col, row):
        for i, ch in enumerate(word):
            c = col + i * 2
            m[row][c] = T['BIG_%s_TL' % ch]
            m[row][c + 1] = T['BIG_%s_TR' % ch]
            m[row + 1][c] = T['BIG_%s_BL' % ch]
            m[row + 1][c + 1] = T['BIG_%s_BR' % ch]
    # clear the area behind the logo
    for y in range(1, 7):
        for x in range(20):
            m[y][x] = T['BLANK']
    big("POCKET", 4, 1)
    big("BRAWL", 5, 4)
    put_text(m, 2, 7, "PLATFORM FIGHTER")
    put_text(m, 4, 16, "PRESS START")
    return m


stage_map = make_stage_map()
title_map = make_title_map()

# --------------------------------------------------------------------------
# Sprites
# --------------------------------------------------------------------------
HEADS = {
    'VOLT': ["..#.....",
             "..##....",
             ".######.",
             "#oooooo#",
             "#ooo####",
             "#ooo#o##",
             "#oooooo#",
             ".######."],
    'MOSS': ["##....##",
             "#x####x#",
             "#xxxxxx#",
             "#xxxxo##",
             "#xxxxxx#",
             "#xxx####",
             "#xxxxxx#",
             ".######."],
    'PIP': ["..####..",
            ".#oooo#.",
            "#oooo#o#",
            "########",
            "#oooo###",
            "#oooooo#",
            ".#oooo#.",
            "..####.."],
}
BODY = {'VOLT': 'x', 'MOSS': 'x', 'PIP': 'o'}

E = "................"
POSES = [
    # 0 IDLE
    ((4, 0), [E] * 8 + [
        "....#BBBBBB#....",
        "...##BBBBBB##...",
        "..#.#BBBBBB#.#..",
        "..##.#BBBB#.##..",
        ".....#BBBB#.....",
        "....#B#..#B#....",
        "....#B#..#B#....",
        "...###...###...."]),
    # 1 WALK
    ((5, 0), [E] * 8 + [
        ".....#BBBBBB#...",
        "....##BBBBBB##..",
        "...#.#BBBBBB#.#.",
        "...##.#BBBB#.##.",
        "......#BBBB#....",
        ".....#B#..#B#...",
        "....#B#....#B#..",
        "...###......###."]),
    # 2 JUMP
    ((4, 0), [E] * 7 + [
        ".##..........##.",
        "..###BBBBBB###..",
        "....#BBBBBB#....",
        ".....#BBBB#.....",
        ".....#BBBB#.....",
        "....#B#BB#B#....",
        "...#B#....#B#...",
        "...###.....###..",
        E]),
    # 3 JAB
    ((3, 0), [E] * 8 + [
        "....#BBBBBB#.###",
        "....#BBBBBB###o#",
        "...##BBBBBB#.###",
        "..#.#BBBBBB#....",
        "..##.#BBBB#.....",
        "....#B#..#B#....",
        "...#B#....#B#...",
        "..###......###.."]),
    # 4 SMASH (lunge)
    ((7, 2), [E] * 10 + [
        "..#####BBBBB####",
        ".#BBBBBBBBBB#oo#",
        "#B##BBBBBBBB####",
        "##..#BBB#.......",
        ".....#B#........",
        ".....###........"]),
    # 5 UP attack
    ((3, 3), [
        "............###.",
        "............#o#.",
        "............###.",
        ".............#..",
        ".............#..",
        ".............#..",
        ".............#..",
        ".............#..",
        ".............#..",
        ".............#..",
        "...........###..",
        "....#BBBBBB#....",
        "...##BBBBBB#....",
        "....#B#..#B#....",
        "....#B#..#B#....",
        "...###...###...."]),
    # 6 SHIELD / crouch
    ((4, 4), [E] * 12 + [
        "...#BBBBBBBB#...",
        "..#BBBBBBBBBB#..",
        "..#BB#....#BB#..",
        ".###........###."]),
]


def compose(fighter, pose):
    (hx, hy), rows = pose
    assert len(rows) == 16, (fighter, rows)
    g = []
    for r in rows:
        assert len(r) == 16, r
        g.append(list(r.replace('B', BODY[fighter])))
    head = HEADS[fighter]
    for y, r in enumerate(head):
        for x, c in enumerate(r):
            if c != '.':
                g[hy + y][hx + x] = c
    return grid_rows(g)


def sprite16_tiles(rows):
    """16x16 -> 4 tiles in 8x16 order: TL, BL, TR, BR."""
    tl = [r[:8] for r in rows[:8]]
    bl = [r[:8] for r in rows[8:]]
    tr = [r[8:] for r in rows[:8]]
    br = [r[8:] for r in rows[8:]]
    return [tl, bl, tr, br]


def ring():
    g = blank(16, 16)
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) ** 2 + (y - 7.5) ** 2) ** 0.5
            if 6.6 <= d < 7.6:
                g[y][x] = 'x'
            elif 5.6 <= d < 6.6 and (x + y) % 2 == 0:
                g[y][x] = 'o'
    return grid_rows(g)


def spark():
    g = blank(16, 16)
    for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)]:
        n = 7 if dx == 0 or dy == 0 else 5
        for r in range(2, n + 1):
            x, y = 7 + dx * r, 7 + dy * r
            if 0 <= x < 16 and 0 <= y < 16:
                g[y][x] = '#' if r < 5 else 'x'
    for y in range(6, 9):
        for x in range(6, 9):
            g[y][x] = 'o'
    return grid_rows(g)


PROJ = {
    'VOLT': ["........",
             "..###...",
             ".#ooo###",
             "#oooooo#",
             "#oooooo#",
             ".#ooo###",
             "..###...",
             "........"],
    'MOSS': ["..####..",
             ".#xxxx#.",
             "#xx#xxx#",
             "#xxxxxx#",
             "#xxxx#x#",
             "#x#xxxx#",
             ".#xxxx#.",
             "..####.."],
    'PIP': ["...#....",
            "...##...",
            "##.#o#..",
            ".#oxo###",
            "###oxo#.",
            "..#o#.##",
            "...##...",
            "....#..."],
}
ARROW = ["...##...",
         "..####..",
         ".######.",
         "########",
         "...##...",
         "...##...",
         "...##...",
         "........"]
EMPTY8 = ["........"] * 8

FIGHTERS = ['VOLT', 'MOSS', 'PIP']
spr_tiles = []
spr_defs = {}
SPR_BASE = 128
for i, name in enumerate(FIGHTERS):
    spr_defs['SPR_FIGHTER%d' % i] = SPR_BASE + len(spr_tiles)
    for pose in POSES:
        spr_tiles += sprite16_tiles(compose(name, pose))
spr_defs['SPR_BUBBLE'] = SPR_BASE + len(spr_tiles)
spr_tiles += sprite16_tiles(ring())
spr_defs['SPR_SPARK'] = SPR_BASE + len(spr_tiles)
spr_tiles += sprite16_tiles(spark())
spr_defs['SPR_PROJ'] = SPR_BASE + len(spr_tiles)
for name in FIGHTERS:
    spr_tiles += [PROJ[name], EMPTY8]
spr_defs['SPR_ARROW'] = SPR_BASE + len(spr_tiles)
spr_tiles += [ARROW, EMPTY8]
assert SPR_BASE + len(spr_tiles) <= 256, len(spr_tiles)
for k, v in spr_defs.items():
    assert v % 2 == 0, k

# --------------------------------------------------------------------------
# Output
# --------------------------------------------------------------------------
font_map = []
for code in range(32, 96):
    c = chr(code)
    if c == ' ' or c in FONT:
        font_map.append(ch_tile(c))
    else:
        font_map.append(bg_names['BLANK'])


def c_array(name, data, per_line=16):
    lines = []
    for i in range(0, len(data), per_line):
        lines.append('    ' + ', '.join('0x%02X' % b for b in data[i:i + per_line]) + ',')
    return 'const uint8_t %s[%d] = {\n%s\n};\n' % (name, len(data), '\n'.join(lines))


bg_bytes = [b for t in bg_tiles for b in tile_bytes(t)]
spr_bytes = [b for t in spr_tiles for b in tile_bytes(t)]
flat = lambda m: [t for row in m for t in row]

with open(os.path.join(ROOT, 'src', 'assets.c'), 'w') as f:
    f.write('/* Generated by tools/gen_assets.py - do not edit by hand. */\n')
    f.write('#include <stdint.h>\n#include "assets.h"\n\n')
    f.write(c_array('bg_tile_data', bg_bytes))
    f.write(c_array('spr_tile_data', spr_bytes))
    f.write(c_array('font_map', font_map))
    f.write(c_array('stage_map', flat(stage_map), 20))
    f.write(c_array('title_map', flat(title_map), 20))

with open(os.path.join(ROOT, 'src', 'assets.h'), 'w') as f:
    f.write('/* Generated by tools/gen_assets.py - do not edit by hand. */\n')
    f.write('#ifndef ASSETS_H\n#define ASSETS_H\n#include <stdint.h>\n\n')
    f.write('#define BG_TILE_COUNT %d\n' % len(bg_tiles))
    f.write('#define SPR_TILE_COUNT %d\n' % len(spr_tiles))
    f.write('#define SPR_TILE_BASE %d\n' % SPR_BASE)
    for k, v in spr_defs.items():
        f.write('#define %s %d\n' % (k, v))
    f.write('#define SPR_FIGHTER_STRIDE %d\n' % (len(POSES) * 4))
    for k in ['BLANK', 'BAR']:
        f.write('#define T_%s %d\n' % (k, bg_names[k]))
    f.write('\nextern const uint8_t bg_tile_data[];\n')
    f.write('extern const uint8_t spr_tile_data[];\n')
    f.write('extern const uint8_t font_map[];\n')
    f.write('extern const uint8_t stage_map[];\n')
    f.write('extern const uint8_t title_map[];\n')
    f.write('\n#endif\n')

print('bg tiles: %d, sprite tiles: %d' % (len(bg_tiles), len(spr_tiles)))
