"""p63d (17 Dec 2026): 3D icon (style Cd) for the titanium machete, rendered at rot [-90,0,180] so the clip point shows
(blender/icons3d/icons64/machete.png, from blender/icons3d/shot_py.py on player.glb)."""
import base64, io, json
from PIL import Image
P = 'index.html'
h = open(P, encoding='utf-8').read()
M = {}
for k in ('machete',):
    b = io.BytesIO(); Image.open('blender/icons3d/icons64/%s.png' % k).convert('RGBA').quantize(256, method=Image.Quantize.FASTOCTREE).save(b, 'PNG', optimize=True)
    M[k] = 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()
a = "\nfunction icon3d(src){"
assert h.count(a) == 1
h = h.replace(a, "\nObject.assign(ICON3D," + json.dumps(M, separators=(',', ':')) + ");   /* p63d: machete */" + a)
open(P, 'w', encoding='utf-8').write(h); print('p63d ok', sum(len(v) for v in M.values()) // 1024, 'KB')
