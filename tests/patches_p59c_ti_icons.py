"""p59c (17 Dec 2026): 3D icons (style C) for the titanium items: titan, grinder, mh_ti, pc_ti, lg_ti
(blender/icons3d/icons64/, rendered with blender/icons3d/shot_py.py from player.glb; the scrap from the grinder preview)."""
import base64, io, json
from PIL import Image
P = 'index.html'
h = open(P, encoding='utf-8').read()
M = {}
for k in ('titan', 'grinder', 'mh_ti', 'pc_ti', 'lg_ti'):
    b = io.BytesIO(); Image.open('blender/icons3d/icons64/%s.png' % k).convert('RGBA').quantize(256, method=Image.Quantize.FASTOCTREE).save(b, 'PNG', optimize=True)
    M[k] = 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()
a = "\nfunction icon3d(src){"
assert h.count(a) == 1
h = h.replace(a, "\nObject.assign(ICON3D," + json.dumps(M, separators=(',', ':')) + ");   /* p59c: titanium */" + a)
open(P, 'w', encoding='utf-8').write(h); print('p59c ok', sum(len(v) for v in M.values()) // 1024, 'KB')
