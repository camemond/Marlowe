# For each vest point: how far it stands off the top under it (ray from the same origin the builder used), before and after the fix passes.
import bpy, sys, math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
A, B, MD = sys.argv[-3:]
def load(p):
    bpy.ops.wm.open_mainfile(filepath=p); v = bpy.data.objects['Vest_base']
    return {kb.name: [d.co.copy() for d in kb.data] for kb in v.data.shape_keys.key_blocks}, [a.value for a in v.data.attributes['lip'].data]
KA, lip = load(A); KB_, _ = load(B)
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player story parts.blend')
for t in ('longsleeve', 'leather', 'puffer', 'denim', 'bomber'):
    o = bpy.data.objects['Top_' + t]; vs = [o.matrix_world @ v.co for v in o.data.vertices]
    bv = BVHTree.FromPolygons(vs, [tuple(p.vertices) for p in o.data.polygons])
    rows = []
    for i, (pa, pb) in enumerate(zip(KA['Fit_' + t], KB_['Fit_' + t])):
        if lip[i]: continue
        org = V((0, .003, pb.z)) if pb.z < 1.40 or abs(pb.x) < .03 else V((pb.x, .01, 1.33))
        q, n, fi, dd = bv.find_nearest(pb)
        gap = (pb - q).length; push = (pb - pa).length
        side = 'back' if pb.y > .03 else ('front' if pb.y < -.03 else 'side')
        rows.append((round(gap * 1000), round(push * 1000), side, round(pb.x, 3), round(pb.y, 3), round(pb.z, 3)))
    rows.sort(reverse=True)
    import statistics
    bk = [r[0] for r in rows if r[2] == 'back']; fr = [r[0] for r in rows if r[2] == 'front']
    print(t, 'gap mm back median', statistics.median(bk), 'max', max(bk), '| front median', statistics.median(fr), 'max', max(fr))
    print('   worst', rows[:6])
