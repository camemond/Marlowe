# Keep the base vest under the hoodie's hood (Cam: "some clipping with the hoodie hood and vest").
# The hood lies on the upper back over the vest; the vest (Fit_hooded only) is pulled in wherever a ray from the skeleton
# out through it meets the hood within HM of it, but never closer than FLOOR to the back cloth under it.
# Relaxed + Walk + Jog with the game's arm set. python3 -I hood_tuck.py <vest blend> <rigged blend>  env FIX=<out>
import bpy, sys, math, os
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
VB, RB = sys.argv[-2:]
HM = float(os.environ.get('HM', 4)) / 1000; FLOOR = float(os.environ.get('FLOOR', 2.5)) / 1000
bpy.ops.wm.open_mainfile(filepath=VB); sc = bpy.context.scene; RIG = bpy.data.objects['Marlowe_rig']
for n in ('Walk', 'Jog', 'Relaxed'):
    if n in bpy.data.actions: bpy.data.actions[n].name = n + '_story'
with bpy.data.libraries.load(RB, link=False) as (s, d): d.actions = ['Relaxed', 'Walk', 'Jog']
vest = bpy.data.objects['Vest_base']; KB = vest.data.shape_keys.key_blocks; me = vest.data
head = bpy.data.objects['Head']; HK = head.data.shape_keys.key_blocks
top = bpy.data.objects['Top_hooded']
LIPV = {i for i, a in enumerate(me.attributes['lip'].data) if a.value}
lipof = {}
for e in me.edges:
    a, b = e.vertices
    if a in LIPV and b not in LIPV: lipof.setdefault(b, []).append(a)
    if b in LIPV and a not in LIPV: lipof.setdefault(a, []).append(b)
owner = {l: v for v, ls in lipof.items() for l in ls}
RIG.animation_data_create()
def ev(o):
    dg = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg); m = oe.to_mesh()
    vs = [o.matrix_world @ v.co for v in m.vertices]; fs = [tuple(p.vertices) for p in m.polygons]; oe.to_mesh_clear(); return vs, fs
def armset():
    for sd, sg in (('L', 1), ('R', -1)):
        ps = RIG.pose.bones['shoulder.' + sd]; M = ps.matrix.copy(); M.translation.x += sg * .01; ps.matrix = M; bpy.context.view_layer.update()
        pu = RIG.pose.bones['upper_arm.' + sd]; M = pu.matrix.copy(); h = M.translation.copy()
        pu.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(-sg * 1), 4, 'Y') @ Matrix.Translation(-h) @ M; bpy.context.view_layer.update()
for kb in KB[1:]: kb.value = 1. if kb.name == 'Fit_hooded' else 0.
for kb in HK[1:]: kb.value = 1. if kb.name == 'Fit_hooded' else 0.
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hood_faces.py')).read())
HF = hood_faces(top); NOTH = [p.index for p in top.data.polygons if p.index not in HF]
def spine():
    pb = RIG.pose.bones; W = RIG.matrix_world; return W @ pb['hips'].head, W @ pb['chest'].tail
def ax(p, a, b):
    # posed version of the fit's origins: spine axis at the point's height, shoulder line up top
    d = b - a; t = max(0, min(1, (p - a).dot(d) / d.length_squared)); c = a + d * t
    return c
SAMP = [(u, v) for u in (0, .25, .5, .75, 1) for v in (0, .25, .5, .75, 1)]
PULL = {}; worst = []; tot = 0
for act, frames in [('Relaxed', [1]), ('Walk', range(1, 28, 3)), ('Jog', range(1, 20, 3))]:
    a = bpy.data.actions[act]; RIG.animation_data.action = a
    try: RIG.animation_data.action_slot = a.slots[0]
    except Exception: pass
    for f in frames:
        sc.frame_set(f); armset()
        vv, vf = ev(vest); tv, tf = ev(top)
        hb = BVHTree.FromPolygons(tv, [tf[i] for i in HF]); bb = BVHTree.FromPolygons(tv, [tf[i] for i in NOTH])
        a_, b_ = spine(); n = 0; mx = 0
        for fv in vf:
            if len(fv) != 4 or set(fv) & LIPV: continue
            P4 = [vv[i] for i in fv]
            for u, w in SAMP:
                sp = (P4[0] * (1 - u) + P4[1] * u) * (1 - w) + (P4[3] * (1 - u) + P4[2] * u) * w
                if sp.z < 1.22: continue
                nn = (P4[1] - P4[0]).cross(P4[3] - P4[0]); 
                if nn.length < 1e-9: continue
                nn.normalize(); D = .03
                if os.environ.get('DBG') and sp.y > .05 and abs(sp.x) < .05 and f == 1: print('DBG', tuple(round(x,3) for x in sp), tuple(round(x,2) for x in nn), hb.ray_cast(sp - nn * D, nn, D + HM)[3], bb.ray_cast(sp, -nn, .05)[3])
                h = hb.ray_cast(sp - nn * D, nn, D + HM)
                if h[0] is None: continue
                c0 = bb.ray_cast(sp - nn * D, nn, D + HM)
                if c0[0] is not None and c0[3] > h[3]: continue   # this hood cloth lies under the shirt surface on this ray: not over the vest
                over = HM - (h[3] - D)
                if over <= 0: continue
                c = bb.ray_cast(sp, -nn, .05); room = (c[3] - FLOOR) if c[0] is not None else over
                pull = min(over, max(0, room))
                if os.environ.get('DBG2') and f == int(os.environ.get('DF',1)) and act == os.environ.get('DA','Relaxed'): print('W', round(over*1000,1), round(pull*1000,1), tuple(round(x,3) for x in sp), tuple(round(x,2) for x in nn))
                n += 1; mx = max(mx, over); tot += 1
                W = [(1 - u) * (1 - w), u * (1 - w), u * w, (1 - u) * w]; sw = sum(x * x for x in W)
                for vi, wi in zip(fv, W):
                    vi = owner.get(vi, vi)
                    if wi > 0 and pull > 0: PULL[vi] = max(PULL.get(vi, 0), min(2 * pull, pull * wi / sw))
        worst.append((round(mx * 1000, 1), n, act, f))
print('HOOD over (mm, samples, clip, frame)', sorted(worst, reverse=True)[:6], 'total', tot, 'verts', len(PULL))
if os.environ.get('FIX') and PULL:
    RIG.animation_data.action = None
    for pb in RIG.pose.bones: pb.matrix_basis.identity()
    sc.frame_set(1); bpy.context.view_layer.update()
    kb = KB['Fit_hooded']
    rax = lambda p: V((0, .003, p.z)) if p.z < 1.40 or abs(p.x) < .03 else V((p.x, .01, 1.33))
    for vi, o in PULL.items():
        p = kb.data[vi].co; d = (p - rax(p)).normalized(); kb.data[vi].co = p - d * (o + .0005)
        for l in lipof.get(vi, []): kb.data[l].co = kb.data[l].co - d * (o + .0005)
    bpy.ops.wm.save_as_mainfile(filepath=os.environ['FIX']); print('fixed ->', os.environ['FIX'])
