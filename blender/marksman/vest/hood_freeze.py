# keep the vest's points near the hood where the cut put them (the clip passes push whole faces out over the hood edge)
# python3 -I hood_freeze.py <cut blend> <fixed blend> <out> ; env NEAR mm (default 25)
import bpy, sys, os
from mathutils.bvhtree import BVHTree
A, B, OUT = sys.argv[-3:]; NEAR = float(os.environ.get('NEAR', 25)) / 1000
bpy.ops.wm.open_mainfile(filepath=A); a = [v.co.copy() for v in bpy.data.objects['Vest_base'].data.shape_keys.key_blocks['Fit_hooded'].data]
bpy.ops.wm.open_mainfile(filepath=B)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hood_faces.py')).read())
o = bpy.data.objects['Top_hooded']; HF = hood_faces(o); rv = [o.matrix_world @ v.co for v in o.data.vertices]
hb = BVHTree.FromPolygons(rv, [tuple(p.vertices) for p in o.data.polygons if p.index in HF])
kb = bpy.data.objects['Vest_base'].data.shape_keys.key_blocks['Fit_hooded']; n = 0
for i, d in enumerate(kb.data):
    if hb.find_nearest(a[i], NEAR)[0] is not None and (d.co - a[i]).length > 1e-6: d.co = a[i]; n += 1
print('frozen', n); bpy.ops.wm.save_as_mainfile(filepath=OUT)
