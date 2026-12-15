"""The old punk hood (Cam's pick), cleaned up (15 Dec 2026, Cam: "Smooth out jagged edges at hoodie edge. Reduce triangles if possible
without removing any of the hood itself"). Takes the old Hood_up (696 tris, solidified 8 mm), keeps only its outer shell, smooths each
open edge (face opening and bottom) along the loop so the stair-steps left by cutting whole faces become even curves, Collapse-
decimates the shell (X symmetry, the edge loops held), then gives it its 8 mm thickness and the dark inside again and the same
head/neck/chest weights. Nothing is cut away: the edges only move along the surface.
python3 -I hood_smooth.py <old punk blend> <out blend>   env TRIS (shell triangles before thickness; default 230), ITER (edge smoothing)"""
import bpy, bmesh, sys, os, math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = A[:2]; TRIS = int(os.environ.get('TRIS', 230)); ITER = int(os.environ.get('ITER', 12))
bpy.ops.wm.open_mainfile(filepath=SRC); sc = bpy.context.scene
ho = bpy.data.objects['Hood_up']; me = ho.data
for o in list(sc.objects):
    if o.type == 'MESH' and o is not ho: bpy.data.objects.remove(o)
MO, MI = me.materials[0], me.materials[1]
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
inner = {v for f in bm.faces if f.material_index == 1 for v in f.verts}
outer_faces = [f for f in bm.faces if f.material_index == 0 and not any(v in inner for v in f.verts)]
T0 = len(bm.faces)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f not in set(outer_faces)], context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
REF = BVHTree.FromBMesh(bm)   # the original outer surface: smoothed edges stay on it
print('outer shell', len(bm.faces), 'faces of', T0)
# open edge loops
def loops():
    be = {e for e in bm.edges if e.is_boundary}; out = []
    while be:
        e = be.pop(); lp = [e.verts[0], e.verts[1]]
        while True:
            nx = [x for x in lp[-1].link_edges if x in be]
            if not nx: break
            x = nx[0]; be.discard(x); w = x.other_vert(lp[-1])
            if w is lp[0]: break
            lp.append(w)
        out.append(lp)
    return out
for lp in loops():
    n = len(lp)
    for _ in range(ITER):   # move each edge point toward the middle of its neighbours, back onto the surface
        P = [v.co.copy() for v in lp]
        for i, v in enumerate(lp):
            m = (P[i - 1] + P[(i + 1) % n]) * .5; q = P[i].lerp(m, .6)
            loc, nrm, fi, d = REF.find_nearest(q); v.co = loc if loc is not None else q
    print('edge loop', n, 'points, z', round(min(v.co.z for v in lp), 3), '-', round(max(v.co.z for v in lp), 3))
# inner points next to the edge follow a little, so no thin sliver faces are left at the rim
for _ in range(3):
    for v in bm.verts:
        if v.is_boundary: continue
        nb = [e.other_vert(v) for e in v.link_edges]
        if any(w.is_boundary for w in nb):
            m = sum((w.co for w in nb), V()) / len(nb); q = v.co.lerp(m, .35)
            loc = REF.find_nearest(q)[0]; v.co = loc if loc is not None else q
bmesh.ops.triangulate(bm, faces=bm.faces)
for v in list(ho.vertex_groups): ho.vertex_groups.remove(v)
for md in list(ho.modifiers): ho.modifiers.remove(md)
bm.to_mesh(me); bm.free()
me.materials.clear(); me.materials.append(MO); me.materials.append(MI)
for p in me.polygons: p.material_index = 0; p.use_smooth = True
# decimate, holding the edge loops
kg = ho.vertex_groups.new(name='_keep')
for v in me.vertices: kg.add([v.index], 0., 'REPLACE')
bmk = bmesh.new(); bmk.from_mesh(me)
edge = {v.index for v in bmk.verts if v.is_boundary}; bmk.free()
for i in edge: kg.add([i], 1., 'REPLACE')
t0 = len(me.polygons)
if TRIS < t0:
    dm = ho.modifiers.new('dec', 'DECIMATE'); dm.decimate_type = 'COLLAPSE'; dm.ratio = TRIS / t0; dm.use_symmetry = True; dm.symmetry_axis = 'X'
    dm.vertex_group = '_keep'; dm.invert_vertex_group = True; dm.vertex_group_factor = 4
    bpy.context.view_layer.objects.active = ho; bpy.ops.object.modifier_apply(modifier='dec')
ho.vertex_groups.remove(ho.vertex_groups['_keep'])
mo = ho.modifiers.new('s', 'SOLIDIFY'); mo.thickness = .008; mo.offset = -1; mo.material_offset = 1
bpy.context.view_layer.objects.active = ho; ho.select_set(True); bpy.ops.object.modifier_apply(modifier='s')
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.object.mode_set(mode='OBJECT')
for p in me.polygons: p.use_smooth = True
me.set_sharp_from_angle(angle=math.radians(60))
# weights as the old hood: head, easing into neck and chest at the bottom
for n in ('head', 'neck', 'chest'): ho.vertex_groups.new(name=n)
for v in me.vertices:
    z = v.co.z; t = max(0, min(1, (z - 1.46) / .07))
    ho.vertex_groups['head'].add([v.index], t, 'REPLACE')
    if t < 1:
        u = max(0, min(1, (z - 1.43) / .04))
        ho.vertex_groups['neck'].add([v.index], (1 - t) * u, 'REPLACE')
        if u < 1: ho.vertex_groups['chest'].add([v.index], (1 - t) * (1 - u), 'REPLACE')
ho.modifiers.new('a', 'ARMATURE').object = bpy.data.objects['Marlowe_rig']
print('HOOD', len(me.polygons), 'tris (was 696)')
bpy.ops.wm.save_as_mainfile(filepath=OUT)
