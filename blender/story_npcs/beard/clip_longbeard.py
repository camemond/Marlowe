"""Posed check of the long beards: python3 -I clip_longbeard.py <models dir> <beard blend>   (env FIX=<out blend>, ACTS=a,b,.., STEP=3)
Each thrift top with its Fit_ key on the beard and the body; a hanging beard point clips when it is behind the surface of
the head/neck/body or the top (MARG 1.5 mm). FIX pushes the point forward (-y) in that top's key (longsleeve = basis too)."""
import bpy, sys, os, math
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
MOD, BB = sys.argv[-2:]; MARG = float(os.environ.get('MARG', 1.5)) / 1000; STEP = int(os.environ.get('STEP', 3))
ACTS = os.environ.get('ACTS', 'Relaxed,Walk,Jog').split(',')
bpy.ops.wm.open_mainfile(filepath=os.path.join(MOD, 'Marlowe player story parts.blend')); sc = bpy.context.scene; RIG = bpy.data.objects['Marlowe_rig']
with bpy.data.libraries.load(BB, link=False) as (s, d): d.objects = [n for n in s.objects if n.startswith('Beard_long')]
BEARDS = d.objects
for o in BEARDS:
    sc.collection.objects.link(o); o.parent = RIG; o.matrix_parent_inverse.identity()
    for m in o.modifiers:
        if m.type == 'ARMATURE': m.object = RIG
with bpy.data.libraries.load(os.path.join(MOD, 'Marlowe player animations.blend'), link=False) as (s, d):
    if ACTS == ['all']: ACTS = [a for a in s.actions if not a.endswith('_old')]
    d.actions = ACTS
H = bpy.data.objects['Head']; TOPS = [k.name[4:] for k in BEARDS[0].data.shape_keys.key_blocks if k.name.startswith('Fit_')]
RIG.animation_data_create()
def ev(o):
    dg = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg); me = oe.to_mesh()
    vs = [o.matrix_world @ v.co for v in me.vertices]; fs = [tuple(p.vertices) for p in me.polygons]; oe.to_mesh_clear(); return vs, fs
def keys(t):
    for o in BEARDS + [H]:
        for k in o.data.shape_keys.key_blocks[1:]: k.value = 1. if k.name == 'Fit_' + t else 0.
def armset():
    for sd, sg in (('L', 1), ('R', -1)):
        ps = RIG.pose.bones['shoulder.' + sd]; M = ps.matrix.copy(); M.translation.x += sg * .01; ps.matrix = M; bpy.context.view_layer.update()
        pu = RIG.pose.bones['upper_arm.' + sd]; M = pu.matrix.copy(); h = M.translation.copy()
        pu.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(-sg * 1), 4, 'Y') @ Matrix.Translation(-h) @ M; bpy.context.view_layer.update()
HANG = {o.name: [v.index for v in o.data.vertices if v.co.z < 1.522 and any(o.vertex_groups[g.group].name == 'chest' or True for g in v.groups) and v.index >= len(o.data.vertices) - HN] for o, HN in [(o, sum(1 for v in o.data.vertices if any(k.data[v.index].co != o.data.shape_keys.key_blocks[0].data[v.index].co for k in o.data.shape_keys.key_blocks[1:]) or v.co.z < 1.52)) for o in BEARDS]}
res = {}; PUSH = {}
for act in ACTS:
    a = bpy.data.actions[act]; RIG.animation_data.action = a
    try: RIG.animation_data.action_slot = a.slots[0]
    except Exception: pass
    f0, f1 = [int(x) for x in a.frame_range]
    for f in ([f0] if act == 'Relaxed' else range(f0, f1 + 1, STEP)):
        sc.frame_set(f); armset()
        for t in TOPS:
            keys(t); vs = []; fs = []
            for o in (H, bpy.data.objects['Top_' + t]):
                v, fc = ev(o); n = len(vs); vs += v; fs += [tuple(n + i for i in p) for p in fc]
            sb = BVHTree.FromPolygons(vs, fs)
            for o in BEARDS:
                bv, _ = ev(o)
                for i in HANG[o.name]:
                    q, nn, fi, dd = sb.find_nearest(bv[i], .03)
                    if q is None: continue
                    over = MARG - (bv[i] - q).dot(nn)
                    if over > 0 and dd < .025:
                        k = (o.name, t); r = res.get(k, [0, 0, '', 0]); r[0] += 1
                        if over > r[1]: r[1:] = [over, act, f]
                        res[k] = r; PUSH[(o.name, t, i)] = max(PUSH.get((o.name, t, i), 0), over)
if not res: print('BEARD CLIP none', ACTS)
for k, r in sorted(res.items()): print('CLIP', k, 'hits', r[0], 'worst mm', round(r[1] * 1000, 1), r[2], r[3])
if os.environ.get('FIX'):
    for (on, t, i), ov in PUSH.items():
        o = bpy.data.objects[on]; KB = o.data.shape_keys.key_blocks
        for k in ([KB['Fit_' + t]] + ([KB[0]] if t == 'longsleeve' else [])): k.data[i].co.y -= min(ov, .012) + .001
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and o not in BEARDS: bpy.data.objects.remove(o)
    bpy.ops.wm.save_as_mainfile(filepath=os.environ['FIX']); print('fixed', len(PUSH))
