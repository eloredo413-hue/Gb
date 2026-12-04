#!/usr/bin/env python3
"""Build web/index.html: the browser version of Smashers, using the same art as the ROM."""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, 'src', 'assets.c')).read()
hdr = open(os.path.join(ROOT, 'src', 'assets.h')).read()

def arr(name):
    body = re.search(r'%s\[\d+\] = \{(.*?)\};' % name, src, re.S).group(1)
    return [int(x, 16) for x in re.findall(r'0x[0-9A-F]+', body)]

data = {
    'bg': arr('bg_tile_data'), 'spr': arr('spr_tile_data'), 'font': arr('font_map'),
    'stage': arr('stage_map'), 'title': arr('title_map'),
    'defs': {k: int(v) for k, v in re.findall(r'#define (\w+) (\d+)', hdr)},
}
tpl = open(os.path.join(ROOT, 'web', 'template.html')).read()
out = tpl.replace('/*DATA*/', json.dumps(data, separators=(',', ':')))
open(os.path.join(ROOT, 'web', 'index.html'), 'w').write(out)
print('wrote web/index.html (%d bytes)' % len(out))
