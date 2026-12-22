"""Number tables for the GBA version, worked out here so that the game starts at once. Prints a C header."""
import math
sin = [round(math.sin(i * 2 * math.pi / 2048) * 16384) for i in range(2048)]
half = [int(math.sqrt(1 - ((i + .5) / 64 - 1) ** 2) * 64 + .5) for i in range(128)]
def steps(z, end, R, g0, g1, coarse):
    out = []
    while z < end and len(out) < 112:
        u = z / 7
        out.append((int(z * 256), int(z * 256 * 16 / 75), int(150 / 18 / u * 65536), int(u * u / (2 * R) * 18 * 16)))
        z += max(.5, z * (g0 + g1 * z / end)) * coarse
    return out
V = [(13, 290, 60, .035, .022), (20, 440, 75, .032, .018)]                       # on foot, flying: first and last distance, curve of the ground, growth of the steps
T = [[steps(*v, c) for c in (1, 1.2, 1.45, 1.75, 2.1)] for v in V]                     # five levels of detail
print('// made by tools/gba_tables.py')
print('static EWD s16 sintab[2048] = {', ','.join(map(str, sin)), '};')
print('static u8 half[128] = {', ','.join(map(str, half)), '};')
print('typedef struct { s32 z, dz, scale, drop; } Step;')
print('static EWD Step steps[2][5][112] = {', ','.join('{' + ','.join('{' + ','.join('{%d,%d,%d,%d}' % s for s in l) + '}' for l in v) + '}' for v in T), '};')
print('static const u8 nsteps[2][5] = {', ','.join('{' + ','.join(str(len(l)) for l in v) + '}' for v in T), '};')
print('static const s32 zend[2] = {', ','.join(str(v[1] * 256) for v in V), '};')
