import bpy, sys, math
from mathutils import Vector as V
bpy.ops.wm.open_mainfile(filepath=sys.argv[-2]); v = bpy.data.objects['Vest_base']; KB = v.data.shape_keys.key_blocks
lip = [a.value for a in v.data.attributes['lip'].data]
U = bpy.data.objects
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1])
K = {kb.name: [d.co.copy() for d in kb.data] for kb in bpy.data.objects['Vest_base'].data.shape_keys.key_blocks}
ref = K['Fit_longsleeve']
for t in ('tee', 'hooded', 'bomber', 'puffer', 'leather'):
    P = K['Fit_' + t]; rows = []
    for i, (p, r) in enumerate(zip(P, ref)):
        if lip[i]: continue
        if 1.15 < p.z < 1.36 and abs(p.x) > .12:
            rp = math.hypot(p.x, p.y - .003); rr = math.hypot(r.x, r.y - .003)
            rows.append((round((rp - rr) * 1000), i, tuple(round(c, 3) for c in p)))
    rows.sort(reverse=True); print(t, rows[:5])
