"""Boots vs every pants: in Relaxed and every 2nd Walk/Jog frame, a boot point pokes when a ray from the pants leg's centre (at the
point's height) out to the point crosses the pants first (by more than MARG 1.5 mm): the boot is outside cloth that is there. Usage: python3 -I clip_boots.py <models dir> <boots blend> [obj]"""
import bpy, sys, os
from mathutils.bvhtree import BVHTree
MD, BB = sys.argv[1], sys.argv[2]; OBJ = sys.argv[3] if len(sys.argv) > 3 else 'Boots_work'; MARG = float(os.environ.get('MARG', '.0015'))
bpy.ops.wm.open_mainfile(filepath=BB); RIG = bpy.data.objects['Marlowe_rig']; boot = bpy.data.objects[OBJ]
PANTS = {'thrift pants': 'Bottom_jeans', 'thrift chinos': 'Bottom_chinos', 'thrift cargo pants': 'Bottom_cargo', 'thrift track pants': 'Bottom_track',
         'thrift ripped jeans': 'Bottom_ripped', 'marksman cargo': 'Pants_cargo', 'ripstop pants': 'Pants_ripstop', 'double-knee pants': 'Pants_dk', 'padded pants': 'Pants_padded'}
objs = []
for f, n in PANTS.items():
    with bpy.data.libraries.load(MD + '/Marlowe player %s.blend' % f, link=False) as (s, d): d.objects = [n]
    o = d.objects[0]; bpy.context.scene.collection.objects.link(o); o.parent = RIG
    for m in o.modifiers:
        if m.type == 'ARMATURE': m.object = RIG
    o.name = n + '_chk'; objs.append(o)
for o in list(bpy.data.objects):
    if o.type == 'ARMATURE' and o is not RIG: bpy.data.objects.remove(o)
with bpy.data.libraries.load(MD + '/Marlowe player animations.blend', link=False) as (s, d): d.actions = [a for a in ('Walk', 'Jog') if a not in bpy.data.actions]
RIG.animation_data_create()
def frames():
    yield 'Relaxed', 1
    for a in ('Walk', 'Jog'):
        act = bpy.data.actions[a]
        for fr in range(int(act.frame_range[0]), int(act.frame_range[1]) + 1, 2): yield a, fr
def mesh(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); m = e.to_mesh()
    vs = [e.matrix_world @ v.co for v in m.vertices]; fs = [list(p.vertices) for p in m.polygons]; e.to_mesh_clear(); return vs, fs
bad = {}; WH = {}
for a, fr in frames():
    RIG.animation_data.action = bpy.data.actions[a]; bpy.context.scene.frame_set(fr)
    bv, _ = mesh(boot)
    for o in objs:
        pv, pf = mesh(o); T = BVHTree.FromPolygons(pv, pf)
        for sd in (1, -1):
            leg = [v for v in pv if v.x * sd > .02 and v.z < .45]
            if not leg: continue
            for p in bv:
                if p.x * sd < .02 or p.z > .4: continue
                band = [v for v in leg if abs(v.z - p.z) < .012]
                if len(band) < 6: continue
                from mathutils import Vector
                c = sum(band, Vector()) / len(band); c.z = p.z
                d = p - c; L = d.length
                if L < .005: continue
                hit = T.ray_cast(c, d / L, L)
                lowc = c - Vector((0, 0, .015)); low = T.ray_cast(lowc, d / L, .3)   # cloth also 1.5 cm lower: the point is well up inside the leg
                if hit[0] is not None and low[0] is not None and (hit[0] - c).length < L - MARG:
                    k = o.name[:-4]; v = round((L - (hit[0] - c).length) * 1000, 1)
                    if v > bad.get(k, 0): bad[k] = v; WH[k] = (a, fr, tuple(round(q, 3) for q in p), tuple(round(q, 3) for q in c))
    print(a, fr, dict(bad), flush=True) if fr % 8 == 1 else None
print('BOOT CLIP', bad or 'none')
for k, w in WH.items(): print(' ', k, w)
