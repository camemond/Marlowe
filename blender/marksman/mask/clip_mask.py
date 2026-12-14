# Posed check of the ski mask (from clip_gaiter.py): the head and face it covers must stay inside it (hair and beards are hidden while it's worn); tops' collars must stay outside it.
# Relaxed + every 3rd Walk/Jog frame, each top with its Fit_ key on the gaiter (and the body's Fit_ key on Head).
# python3 -I clip_mask.py <mask blend> <rigged blend>
import bpy, sys, math
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
GB, RB = sys.argv[-2:]
bpy.ops.wm.open_mainfile(filepath=GB); sc = bpy.context.scene; RIG = bpy.data.objects['Marlowe_rig']
with bpy.data.libraries.load(RB, link=False) as (s, d): d.actions = ['Relaxed', 'Walk', 'Jog']
G = bpy.data.objects['Ski_mask']; KB = G.data.shape_keys.key_blocks
TOPS = [k.name[4:] for k in KB if k.name.startswith('Fit_')]
H = bpy.data.objects['Head']
SOL = [o for o in bpy.data.objects if o.type == 'MESH' and o.name in ('Head', 'Face')]
RIG.animation_data_create()
MAT0 = None
def ev(o):
    dg = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg); me = oe.to_mesh()
    vs = [o.matrix_world @ v.co for v in me.vertices]; fs = [tuple(p.vertices) for p in me.polygons]; oe.to_mesh_clear(); return vs, fs
def keys(t):
    for k in KB[1:]: k.value = 1. if k.name == 'Fit_' + t else 0.
    if H.data.shape_keys:
        for k in H.data.shape_keys.key_blocks[1:]: k.value = 1. if k.name == 'Fit_' + t else 0.
def armset():
    for sd, sg in (('L', 1), ('R', -1)):
        ps = RIG.pose.bones['shoulder.' + sd]; M = ps.matrix.copy(); M.translation.x += sg * .01; ps.matrix = M; bpy.context.view_layer.update()
        pu = RIG.pose.bones['upper_arm.' + sd]; M = pu.matrix.copy(); h = M.translation.copy()
        pu.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(-sg * 1), 4, 'Y') @ Matrix.Translation(-h) @ M; bpy.context.view_layer.update()
# rest: which solid points the gaiter covers (between its bottom and top edge, within 3 cm of it)
RIG.animation_data.action = None
for pb in RIG.pose.bones: pb.matrix_basis.identity()
sc.frame_set(1); keys('longsleeve'); gv, gf = ev(G); gb = BVHTree.FromPolygons(gv, gf)
zmin = min(v.z for v in gv) + .006
def covered(o, gb):
    vs, _ = ev(o); sel = []
    for i, p in enumerate(vs):
        r0 = o.data.vertices[i].co
        if p.z < zmin or r0.z < 1.40 or (r0.x ** 2 + (r0.y - .009) ** 2) ** .5 > .17: continue
        dvec = V((p.x, p.y - .009, 0))
        if dvec.length < 1e-6: continue
        h = gb.ray_cast(V((0, .009, p.z)), dvec.normalized(), .3)
        if h[0] is not None and h[3] > dvec.length - .002 and h[3] < dvec.length + .03:
            up = gb.ray_cast(p + V((0, 0, .004)), dvec.normalized(), .03)
            if up[0] is not None: sel.append(i)
    return sel
COV = {o.name: covered(o, gb) for o in SOL}
TCOV = {}
for t in TOPS:
    keys(t); gv2, gf2 = ev(G); gb2 = BVHTree.FromPolygons(gv2, gf2)
    TCOV[t] = covered(bpy.data.objects['Top_' + t], gb2)
print('covered points', {k: len(v) for k, v in COV.items() if v})
res = {}; WHO = {}; PUSH = {}
import os
from mathutils.interpolate import poly_3d_calc
F0 = [f for f, p in zip(ev(G)[1], G.data.polygons) if p.material_index == 0]
for act, frames in [('Relaxed', [1]), ('Walk', range(1, 28, 3)), ('Jog', range(1, 20, 3))]:
    a = bpy.data.actions[act]; RIG.animation_data.action = a
    try: RIG.animation_data.action_slot = a.slots[0]
    except Exception: pass
    for f in frames:
        sc.frame_set(f); armset()
        for t in TOPS:
            keys(t); gv, gf = ev(G); gb = BVHTree.FromPolygons(gv, [f for f, p in zip(gf, G.data.polygons) if p.material_index == 0])
            worst = 0; n = 0
            for o in SOL:
                if not COV[o.name]: continue
                vs, _ = ev(o)
                for i in COV[o.name]:
                    q, nn, fi, dd = gb.find_nearest(vs[i], .05)
                    if q is None: continue
                    over = (vs[i] - q).dot(nn) + .001
                    if over > 0:
                        n += 1; worst = max(worst, over); WHO[(o.name, round(vs[i].z, 2))] = WHO.get((o.name, round(vs[i].z, 2)), 0) + 1
                        fc = F0[fi]; w = poly_3d_calc([gv[j] for j in fc], q); sw = sum(x * x for x in w) or 1
                        for j, wj in zip(fc, w):
                            if wj > 0: PUSH[(t, j)] = max(PUSH.get((t, j), 0), min(2 * over, over * wj / sw))
                        if os.environ.get('DBGS'): print('SOLHIT', o.name, i, tuple(round(c,3) for c in o.data.vertices[i].co), act, f, round(over*1000,1))
            tv, _ = ev(bpy.data.objects['Top_' + t])
            for i in TCOV[t]:
                q, nn, fi, dd = gb.find_nearest(tv[i], .05)
                if q is None: continue
                over = (tv[i] - q).dot(nn) + .001
                if over > 0:
                    n += 1; worst = max(worst, over); WHO[('Top_' + t, round(tv[i].z, 2))] = WHO.get(('Top_' + t, round(tv[i].z, 2)), 0) + 1
                    if os.environ.get('DBGS'): print('TOPHIT', t, i, tuple(round(c,3) for c in bpy.data.objects['Top_' + t].data.vertices[i].co), act, f, round(over*1000,1), fi)
                    fc = F0[fi]; w = poly_3d_calc([gv[j] for j in fc], q); sw = sum(x * x for x in w) or 1
                    for j, wj in zip(fc, w):
                        if wj > 0: PUSH[(t, j)] = max(PUSH.get((t, j), 0), min(2 * over, over * wj / sw))
            if n and (t not in res or worst > res[t][1]): res[t] = (n, worst, act, f)
import collections
print('WHO', sorted(WHO.items(), key=lambda kv: -kv[1])[:20])
print('MASK CLIP', {k: (v[0], round(v[1] * 1000, 1), v[2], v[3]) for k, v in res.items()} or 'none')

if os.environ.get('FIX') and PUSH:
    RIG.animation_data.action = None
    for pb in RIG.pose.bones: pb.matrix_basis.identity()
    sc.frame_set(1)
    me = G.data; NAv = len(me.vertices)
    # turned edges follow their edge point: map lip vertex -> its edge vertex by nearest in the basis
    for (t, j), o in PUSH.items():
        kb = KB['Fit_' + t]; p = kb.data[j].co; d = V((p.x, p.y - .009, 0)).normalized()
        kb.data[j].co = p + d * (o + .0005)
        if t == 'longsleeve': KB['Basis'].data[j].co = kb.data[j].co; me.vertices[j].co = kb.data[j].co
    bpy.ops.wm.save_as_mainfile(filepath=os.environ['FIX']); print('fixed ->', os.environ['FIX'], len(PUSH))
