import json, struct, io
import numpy as np
from PIL import Image
CT = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
def load(path):
    d = open(path, 'rb').read()
    jl = struct.unpack('<I', d[12:16])[0]
    g = json.loads(d[20:20 + jl])
    bl = struct.unpack('<I', d[20 + jl:24 + jl])[0]
    binc = d[28 + jl:28 + jl + bl]
    def view(i):
        bv = g['bufferViews'][i]; o = bv.get('byteOffset', 0)
        return binc[o:o + bv['byteLength']]
    def acc(i):
        a = g['accessors'][i]; b = view(a['bufferView'])
        arr = np.frombuffer(b, CT[a['componentType']], a['count'] * NC[a['type']], a.get('byteOffset', 0))
        return arr.reshape(a['count'], NC[a['type']]) if NC[a['type']] > 1 else arr
    img = Image.open(io.BytesIO(view(g['images'][0]['bufferView']))).convert('RGBA')
    chars = []
    for n in g['nodes']:
        p = g['meshes'][n['mesh']]['primitives'][0]
        chars.append(dict(name=n['name'], t=np.array(n.get('translation', [0, 0, 0])),
                          v=acc(p['attributes']['POSITION']).astype(float),
                          n=acc(p['attributes']['NORMAL']).astype(float),
                          uv=acc(p['attributes']['TEXCOORD_0']).astype(float),
                          i=acc(p['indices']).reshape(-1, 3).astype(int)))
    return g, img, chars
