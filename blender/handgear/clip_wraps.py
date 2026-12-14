"""Do the hand wraps poke out through any shirt's sleeve cuff? Every regular top, Relaxed / Walk / Jog / Punch / Hold_wraps with the arm set.
A wrap point the sleeve covers (a ray from the forearm bone line out through the point crosses the sleeve within 6 cm) is a poke when
the sleeve is crossed before the point. Usage: python3 -I clip_wraps.py <models dir> <blend with Held_wraps>"""
import bpy, sys, math
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
MD, WB = sys.argv[-2:]
TOPS = ['tee', 'plain', 'longsleeve', 'collared', 'flannel', 'track', 'hooded', 'bomber', 'leather', 'varsity', 'puffer', 'denim']
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend'); sc = bpy.context.scene; RIG = bpy.data.objects['Marlowe_rig']
def grab(f, ns):
    with bpy.data.libraries.load(f, link=False) as (s, d): d.objects = ns
    for o in d.objects:
        sc.collection.objects.link(o); o.parent = RIG; o.matrix_parent_inverse.identity()
        for m in o.modifiers:
            if m.type == 'ARMATURE': m.object = RIG
    return d.objects
T = grab(MD + '/Marlowe player story parts.blend', ['Top_' + t for t in TOPS]); W = grab(WB, ['Held_wraps'])[0]
with bpy.data.libraries.load(MD + '/Marlowe player animations.blend', link=False) as (s, d2): d2.actions = [a for a in ('Punch', 'Hold_wraps') if a not in bpy.data.actions]
for a in list(bpy.data.objects):
    if a.type == 'ARMATURE' and a is not RIG: bpy.data.objects.remove(a)
def ev(o):
    dg = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg); me = oe.to_mesh()
    vs = [o.matrix_world @ v.co for v in me.vertices]; fs = [tuple(p.vertices) for p in me.polygons]; oe.to_mesh_clear(); return vs, fs
def armset():
    for sd, sg in (('L', 1), ('R', -1)):
        ps = RIG.pose.bones['shoulder.' + sd]; M = ps.matrix.copy(); M.translation.x += sg * .01; ps.matrix = M; bpy.context.view_layer.update()
        pu = RIG.pose.bones['upper_arm.' + sd]; M = pu.matrix.copy(); h = M.translation.copy()
        pu.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(-sg), 4, 'Y') @ Matrix.Translation(-h) @ M; bpy.context.view_layer.update()
rest = [v.co.copy() for v in W.data.vertices]
res = {}
for act in ('Relaxed', 'Walk', 'Jog', 'Punch', 'Hold_wraps'):
    a = bpy.data.actions[act]; RIG.animation_data_create(); RIG.animation_data.action = a
    try: RIG.animation_data.action_slot = a.slots[0]
    except Exception: pass
    f0, f1 = int(a.frame_range[0]), int(a.frame_range[1])
    for f in range(f0, f1 + 1, 3):
        sc.frame_set(f); armset(); wv, _ = ev(W)
        segs = {}
        for sd in 'LR':
            pb = RIG.pose.bones['forearm.' + sd]; segs[sd] = (RIG.matrix_world @ pb.head, RIG.matrix_world @ pb.tail)
        for t in T:
            tv, tf = ev(t); B = BVHTree.FromPolygons(tv, tf); n = 0; mx = 0
            for i, p in enumerate(wv):
                if abs(rest[i].x) > .72: continue
                a_, b_ = segs['L' if rest[i].x > 0 else 'R']; ab = b_ - a_; tt = max(0, min(1, (p - a_).dot(ab) / ab.length_squared)); c = a_ + ab * tt
                d = p - c; L = d.length
                if L < 1e-5: continue
                h = B.ray_cast(c, d.normalized(), L + .06)
                if h[0] is not None and h[3] < L - .0005:
                    n += 1; mx = max(mx, L - h[3])
            if n and (t.name not in res or mx > res[t.name][1]): res[t.name] = (n, mx, act, f)
print('WRAPS CLIP', {k: (v[0], round(v[1] * 1000, 1), v[2], v[3]) for k, v in res.items()} or 'none')
