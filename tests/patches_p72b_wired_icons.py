"""p72b (18 Dec 2026): 3D icons (style C / Cd) for the eye chip, wired machete and wired compound bow
(blender/icons3d/icons64/{eyechip,wmachete,wcbow}.png, from blender/icons3d/shot_py.py on the wired_icons.glb
that blender/innolugu/chip_game.py writes; chip rot [60,20,0], machete [90,0,0], bow [-20,35,0] mirrored to match cbow)."""
import base64, io, json
from PIL import Image
P = 'index.html'
h = open(P, encoding='utf-8').read()
M = {}
for k in ('eyechip', 'wmachete', 'wcbow'):
    b = io.BytesIO(); Image.open('blender/icons3d/icons64/%s.png' % k).convert('RGBA').quantize(256, method=Image.Quantize.FASTOCTREE).save(b, 'PNG', optimize=True)
    M[k] = 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()
a = "\nfunction icon3d(src){"
assert h.count(a) == 1
h = h.replace(a, "\nObject.assign(ICON3D," + json.dumps(M, separators=(',', ':')) + ");   /* p72b: eye chip, wired weapons */" + a)
open(P, 'w', encoding='utf-8').write(h); print('p72b ok', sum(len(v) for v in M.values()) // 1024, 'KB')
