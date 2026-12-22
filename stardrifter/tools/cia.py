#!/usr/bin/env python3
"""Packs the 3DS version as a CIA, to install it on the HOME Menu:  cia.py game.elf icon.smdh romfs-level3.bin certs.bin out.cia
Unencrypted and without real signatures, so it needs custom firmware (Luma3DS), like every homebrew CIA."""
import hashlib, struct, sys

TITLE, NAME, CODE = 0x000400000F5D3A00, b'Stardrft', b'CTR-H-SDRF'
VERSION = 1 << 10                                                         # 1.0.0. Raise it for updates
MODULES = [0x24, 0x38, 0x15, 0x34, 0x16, 0x26, 0x17, 0x18, 0x27, 0x28, 0x1a, 0x32, 0x1b, 0x1c, 0x1d, 0x29, 0x1e, 0x33, 0x1f, 0x20, 0x2b, 0x35, 0x2c, 0x2d, 0x21, 0x31, 0x22, 0x37, 0x2e, 0x23, 0x2f]
SERVICES = ['APT:U', 'ac:u', 'cfg:u', 'csnd:SND', 'dsp::DSP', 'fs:USER', 'gsp::Gpu', 'hid:USER', 'ir:USER', 'ir:rst', 'ir:u', 'mic:u', 'ndm:u', 'ptm:u', 'ptm:sysm', 'y2r:u']
MU = 0x200
sha = lambda b: hashlib.sha256(b).digest()
up = lambda n, a: (n + a - 1) // a * a
pad = lambda b, a: b + bytes(up(len(b), a) - len(b))

def put(size, *fields):
    b = bytearray(size)
    for at, v in fields:
        assert at + len(v) <= size
        b[at:at + len(v)] = v
    return bytes(b)

u16, u32, u64 = (lambda v: struct.pack('<H', v)), (lambda v: struct.pack('<I', v)), (lambda v: struct.pack('<Q', v))
b16, b32, b64 = (lambda v: struct.pack('>H', v)), (lambda v: struct.pack('>I', v)), (lambda v: struct.pack('>Q', v))

def segments(elf):
    off, n = struct.unpack_from('<I', elf, 28)[0], struct.unpack_from('<H', elf, 44)[0]
    out = [struct.unpack_from('<8I', elf, off + 32 * i) for i in range(n)]
    out = [(p[2], elf[p[1]:p[1] + p[4]], p[5]) for p in out if p[0] == 1]
    assert len(out) == 3 and out[0][0] == 0x100000 and struct.unpack_from('<I', elf, 24)[0] == 0x100000, 'expected code, constants and data'
    for (a, d, _), (b, _, _) in zip(out, out[1:]): assert up(a + len(d), 4096) == b, 'gap between segments'
    return out

def rights(desc):
    """What the program may use. desc: the copy that sets the limits, where the core is a bit mask."""
    fs = 1 << 7                                                           # the SD card, for the save file
    local = put(0x170, (0, u64(TITLE)), (8, u32(2)), (0xc, b'\3\0'),       # New 3DS: fast clock and L2 cache
                (0xe, bytes([(1 if desc else 0) | 1 << 2, 0x30])), (0x48, struct.pack('<Q', fs)[:7]),
                (0x50, b''.join(s.encode().ljust(8, b'\0') for s in SERVICES)))
    calls = [0] * 3
    for c in range(1, 63): calls[c // 24] |= 1 << c % 24
    caps = [0xf0000000 | i << 24 | m for i, m in enumerate(calls)]
    caps += [0xfe000200, 0xff000100, 0xfc000221,                          # 512 handles, application memory, system 2.33 or newer
             0xff81ff00, 0xff81ff80, 0xff91f000, 0xff91f600]              # sound processor memory, video memory (read only)
    caps += [0xffffffff] * (28 - len(caps))
    return local + b''.join(map(u32, caps)) + bytes(16) + put(16, (0, u16(1 << 8)), (15, b'\2'))

def exheader(seg, bss):
    info = [u32(a) + u32(up(len(d), 4096) // 4096) + u32(len(d)) for a, d, _ in seg]
    sci = put(0x200, (0, NAME), (0xd, b'\2'), (0xe, u16(VERSION)), (0x10, info[0]), (0x1c, u32(0x40000)), (0x20, info[1]), (0x30, info[2]),
              (0x3c, u32(bss)), (0x40, b''.join(u64(0x0004013000000002 | m << 8) for m in MODULES)), (0x1c8, u64(TITLE)))
    return sci + rights(False), b'\xff' * 0x200 + rights(True)            # the second half is not part of the hash

def exefs(files):
    head, hashes, body = b'', b'', b''
    for name, d in files:
        head += name.encode().ljust(8, b'\0') + u32(len(body)) + u32(len(d))
        hashes = sha(d) + hashes
        body += pad(d, MU)
    return head.ljust(0x200 - len(hashes), b'\0') + hashes + body

def romfs(l3):
    B = 4096
    level = lambda d: b''.join(sha(pad(d[i:i + B], B)) for i in range(0, len(d), B))
    l2 = level(l3); l1 = level(l2); master = level(l1)
    at2 = up(len(l1), B); at3 = at2 + up(len(l2), B)
    head = b'IVFC' + u32(0x10000) + u32(len(master))
    for at, d in ((0, l1), (at2, l2), (at3, l3)): head += u64(at) + u64(len(d)) + u32(12) + u32(0)
    head += u32(0x5c) + u32(0)
    top = pad(head[:0x5c].ljust(0x60, b'\0') + master, B)
    return top + pad(l3, B) + pad(l1, B) + pad(l2, B)

def ncch(ex, desc, efs, rfs):
    at_e = MU + 0x800; at_r = up(at_e + len(efs), 4096); end = at_r + len(rfs)
    head = put(0x200, (0, b'\xff' * 0x100), (0x100, b'NCCH'), (0x104, u32(end // MU)), (0x108, u64(TITLE)), (0x110, b'00'), (0x112, u16(2)),
               (0x118, u64(TITLE)), (0x150, CODE), (0x160, sha(ex)), (0x180, u32(0x400)),
               (0x188, bytes([0, 0, 0, 0, 1, 3, 0, 4])),                  # old and new 3DS, program with files, not encrypted
               (0x1a0, u32(at_e // MU) + u32(len(efs) // MU) + u32(1)), (0x1b0, u32(at_r // MU) + u32(len(rfs) // MU) + u32(1)),
               (0x1c0, sha(efs[:MU])), (0x1e0, sha(rfs[:MU])))
    return pad(head + ex + desc + efs, 4096) + rfs

def cia(content, smdh, certs):
    signed = b'\0\1\0\4' + b'\xff' * 0x100 + bytes(0x3c)
    ticket = signed + put(0x210, (0, b'Root-CA00000003-XS0000000c'), (0x7c, b'\1'), (0x90, b64(TITLE)), (0x9c, b64(TITLE)), (0xa6, b16(VERSION)), (0xe1, b'\1'),
        (0x164, b''.join(map(b32, (0x10014, 0xac, 0x14, 0x10014, 0, 0x28, 1, 0x84, 0x84, 0x30000, 0))) + b'\xff' * 0x80))
    chunk = b32(0) + b16(0) + b16(0) + b64(len(content)) + sha(content)
    infos = (b16(0) + b16(1) + sha(chunk)).ljust(0x24 * 64, b'\0')
    tmd = signed + put(0xc4, (0, b'Root-CA00000003-CP0000000b'), (0x40, b'\1'), (0x4c, b64(TITLE)), (0x54, b32(0x40)), (0x9c, b16(VERSION)), (0x9e, b16(1)), (0xa4, sha(infos))) + infos + chunk
    meta = put(0x400, (0, b''.join(u64(0x0004013000000002 | m << 8) for m in MODULES)), (0x300, u32(2))) + smdh
    assert (len(certs), len(ticket), len(tmd), len(smdh), len(meta)) == (0xa00, 0x350, 0xb34, 0x36c0, 0x3ac0)
    head = put(0x2020, (0, u32(0x2020)), (8, u32(len(certs)) + u32(len(ticket)) + u32(len(tmd)) + u32(len(meta)) + u64(len(content))), (0x20, b'\x80'))
    return b''.join(pad(p, 64) for p in (head, certs, ticket, tmd, content)) + meta

if __name__ == '__main__':
    elf, smdh, l3, certs = (open(p, 'rb').read() for p in sys.argv[1:5])
    seg = segments(elf)
    ph = struct.unpack_from('<I', elf, 28)[0]
    bss = max(struct.unpack_from('<8I', elf, ph + 32 * i)[5] - len(seg[2][1]) for i in range(3) if struct.unpack_from('<8I', elf, ph + 32 * i)[2] == seg[2][0])
    code = b''.join(pad(d, 4096) for _, d, _ in seg)
    out = cia(ncch(*exheader(seg, bss), exefs([('.code', code), ('icon', smdh)]), romfs(l3)), smdh, certs)
    open(sys.argv[5], 'wb').write(out)
    print(f'{sys.argv[5]}: {len(out)} bytes')
