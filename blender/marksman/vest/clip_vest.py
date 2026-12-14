# Does any top poke out through the base vest? Each top worn with its own Fit_<top> key on the vest (and on the body),
# Relaxed + Walk + Jog with the game's arm set. A top point counts when a ray from the skeleton out through it meets the
# vest before it (plus MARG). Points the vest doesn't cover (sleeves out of the armholes, below the hem) never meet it.
# python3 -I clip_vest.py <vest blend> <rigged blend with Walk/Jog>   env FIX=<out blend> pushes the vest out and saves
import bpy, sys, math, os
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
VB, RB = sys.argv[-2:]
MARG = float(os.environ.get("MARG", 3.5)) / 1000
ARMSKIP = float(os.environ.get('ARMSKIP', .45))
bpy.ops.wm.open_mainfile(filepath=VB); sc = bpy.context.scene; RIG = bpy.data.objects['Marlowe_rig']
for n in ('Walk', 'Jog', 'Relaxed'):
    if n in bpy.data.actions: bpy.data.actions[n].name = n + '_story'
with bpy.data.libraries.load(RB, link=False) as (s, d): d.actions = ['Relaxed', 'Walk', 'Jog']
vest = bpy.data.objects['Vest_base']; KB = vest.data.shape_keys.key_blocks
TOPS = [kb.name[4:] for kb in KB if kb.name.startswith('Fit_')]
if os.environ.get('ONLY'): TOPS = os.environ['ONLY'].split(',')
head = bpy.data.objects['Head']; HK = head.data.shape_keys.key_blocks
LIPV = {i for i, a in enumerate(vest.data.attributes['lip'].data) if a.value}
BODYF = [p.index for p in vest.data.polygons if not (set(p.vertices) & LIPV)]
BNDV = {v for p in vest.data.polygons if set(p.vertices) & LIPV for v in p.vertices if v not in LIPV}
EDGEF = {tuple(p.vertices) for p in vest.data.polygons if p.index in set(BODYF) and set(p.vertices) & BNDV}
RIG.animation_data_create()
def rest():
    RIG.animation_data.action = None
    for pb in RIG.pose.bones: pb.matrix_basis.identity()
    sc.frame_set(1); bpy.context.view_layer.update()
def segs():
    pb = RIG.pose.bones; W = RIG.matrix_world
    return [(W @ pb['hips'].head, W @ pb['chest'].tail)] + [(W @ pb['shoulder.' + s].head, W @ pb['upper_arm.' + s].head) for s in 'LR']
def near(p, a, b):
    d = b - a; t = max(0, min(1, (p - a).dot(d) / d.length_squared)); return t, a + d * t
def ev(o):
    dg = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg); me = oe.to_mesh()
    vs = [o.matrix_world @ v.co for v in me.vertices]; fs = [tuple(p.vertices) for p in me.polygons]; oe.to_mesh_clear(); return vs, fs
def armset():
    for sd, sg in (('L', 1), ('R', -1)):
        ps = RIG.pose.bones['shoulder.' + sd]; M = ps.matrix.copy(); M.translation.x += sg * .01; ps.matrix = M; bpy.context.view_layer.update()
        pu = RIG.pose.bones['upper_arm.' + sd]; M = pu.matrix.copy(); h = M.translation.copy()
        pu.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(-sg * 1), 4, 'Y') @ Matrix.Translation(-h) @ M; bpy.context.view_layer.update()
def setkeys(t):
    for kb in KB[1:]: kb.value = 1. if t and kb.name == 'Fit_' + t else 0.
    for kb in HK[1:]: kb.value = 1. if t and kb.name == 'Fit_' + t else 0.
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hood_faces.py')).read())
HOODF = {t: hood_faces(bpy.data.objects['Top_' + t]) for t in TOPS}
HOODV = {t: {i for p in bpy.data.objects['Top_' + t].data.polygons if p.index in HOODF[t] for i in p.vertices} for t in TOPS}
# cloth right round the hood (within HOODNEAR of it) is left to the hood: the vest is cut clear of the hood there
HNEAR = float(os.environ.get('HOODNEAR', 15)) / 1000
for t in TOPS:
    if not HOODF[t]: continue
    o_ = bpy.data.objects['Top_' + t]; rv_ = [o_.matrix_world @ v.co for v in o_.data.vertices]
    hb_ = BVHTree.FromPolygons(rv_, [tuple(p.vertices) for p in o_.data.polygons if p.index in HOODF[t]])
    near_ = {i for i, p in enumerate(rv_) if hb_.find_nearest(p, HNEAR)[0] is not None}
    HOODF[t] = set(HOODF[t]) | {p.index for p in o_.data.polygons if set(p.vertices) & near_}
    HOODV[t] = HOODV[t] | near_
rest(); R = segs(); ASG = {}; RCOV = {}
for t in TOPS:
    setkeys(t); vv, vf = ev(vest); RCOV[t] = BVHTree.FromPolygons(vv, [vf[i] for i in BODYF])
for t in TOPS:
    o = bpy.data.objects['Top_' + t]; rv = [o.matrix_world @ v.co for v in o.data.vertices]; A = []
    gname = {g.index: g.name for g in o.vertex_groups}
    for i, p in enumerate(rv):
        if not (.99 < p.z < 1.56 and abs(p.x) < .30): continue  # the rest-pose cover test below drops what the vest does not reach (collars, sleeves)
        # only cloth the vest covers in the rest pose (sleeves out of the armholes swing over the edge, as real sleeves do;
        # shoulder caps under the straps stay in)
        org = V((0, .003, p.z)) if p.z < 1.40 or abs(p.x) < .03 else V((p.x, .01, 1.33))
        dv = p - org; L = dv.length
        if L < 1e-6: continue
        h = RCOV[t].ray_cast(org, dv.normalized(), L + .08)
        if h[0] is None or h[3] < L - .04: continue
        if sum(g.weight for g in o.data.vertices[i].groups if gname[g.group] == 'neck') > .1: continue   # collar: the vest is cut round it
        if i in HOODV.get(t, ()): continue
        vg = o.data.vertices[i].groups; tot = sum(g.weight for g in vg) or 1
        if p.z < 1.36 and sum(g.weight for g in vg if gname[g.group].startswith(('upper_arm', 'forearm', 'shoulder'))) / tot > ARMSKIP: continue
        best = None
        for k, (a, b) in enumerate(R):
            tt, c = near(p, a, b)
            if k == 0: c = V((c.x, c.y, p.z)) if a.z <= p.z <= b.z else c
            L = (p - c).length
            if best is None or L < best[0]: best = (L, k, tt)
        A.append((i, best[1], best[2]))
    ASG[t] = A
FMASK = {}
for t in TOPS:
    o = bpy.data.objects['Top_' + t]; gname = {g.index: g.name for g in o.vertex_groups}
    nk = [sum(g.weight for g in v.groups if gname[g.group] == 'neck') for v in o.data.vertices]
    rv = [o.matrix_world @ v.co for v in o.data.vertices]; ok = []
    for p in o.data.polygons:
        if max(nk[i] for i in p.vertices) > .1 or p.index in HOODF[t]: continue
        aw = [sum(g.weight for g in o.data.vertices[i].groups if gname[g.group].startswith(('upper_arm', 'forearm', 'shoulder'))) / (sum(g.weight for g in o.data.vertices[i].groups) or 1) for i in p.vertices]
        if sum(aw) / len(aw) > ARMSKIP and c.z < 1.36: continue   # the jacket's side under the arm swings with it (bomber, puffer); the arm hides it
        c = sum((rv[i] for i in p.vertices), V()) / len(p.vertices)
        if not (.98 < c.z < 1.56 and abs(c.x) < .32): continue
        org = V((0, .003, c.z)) if c.z < 1.40 or abs(c.x) < .03 else V((c.x, .01, 1.33))
        dv = c - org; L = dv.length
        if L < 1e-6: continue
        h = RCOV[t].ray_cast(org, dv.normalized(), L + .08)
        if h[0] is None or h[3] < L - .04: continue
        ok.append(p.index)
    FMASK[t] = ok
SAMP = [(u, v) for u in (.15, .5, .85) for v in (.15, .5, .85)]
res = {}; PUSH = {}; DBGL = []; DBGS = []
print('tops', TOPS, 'tested points', {t: len(a) for t, a in ASG.items()})
for act, frames in [('Relaxed', [1]), ('Walk', range(1, 28, 3)), ('Jog', range(1, 20, 3))]:
    a = bpy.data.actions[act]; RIG.animation_data.action = a
    try: RIG.animation_data.action_slot = a.slots[0]
    except Exception: pass
    for f in frames:
        sc.frame_set(f); armset(); S = segs()
        for t in TOPS:
            setkeys(t); vv, vf = ev(vest); bv = BVHTree.FromPolygons(vv, [vf[i] for i in BODYF])
            tv, _ = ev(bpy.data.objects['Top_' + t]); n = 0; mx = 0
            for i, k, tt in ASG[t]:
                p = tv[i]; q, nn, fi, dd = bv.find_nearest(p, .04)
                if q is None: continue
                f = vf[BODYF[fi]]
                foot = p - nn * (p - q).dot(nn)
                if (foot - q).length > .003 and f in EDGEF: continue   # past the vest's edge: not covered
                over = (p - q).dot(nn) + MARG
                if over > 0:
                    n += 1; mx = max(mx, over)
                    if os.environ.get('DBG') and over > .008: DBGL.append((round(over*1000), t, act, f[0], k, tuple(round(x, 3) for x in bpy.data.objects['Top_' + t].data.vertices[i].co)))
                    from mathutils.interpolate import poly_3d_calc
                    w = poly_3d_calc([vv[vi] for vi in f], q); sw = sum(x * x for x in w) or 1
                    for vi, wi in zip(f, w):
                        if wi > 0: PUSH[(t, vi)] = max(PUSH.get((t, vi), 0), min(2 * over, over * wi / sw))
            tvv, tff = ev(bpy.data.objects['Top_' + t]); tb = BVHTree.FromPolygons(tvv, [tff[i] for i in FMASK[t]])
            for fi in BODYF:
                fv = vf[fi]
                if len(fv) != 4: continue
                P4 = [vv[i] for i in fv]
                for u, w_ in SAMP:
                    sp = (P4[0] * (1 - u) + P4[1] * u) * (1 - w_) + (P4[3] * (1 - u) + P4[2] * u) * w_
                    q, nn, tfi, dd = tb.find_nearest(sp, .03)
                    if q is None: continue
                    over = MARG - (sp - q).dot(nn)
                    if over > 0 and os.environ.get('DBGS') == t and over > float(os.environ.get('DBGMIN', .01)):
                        po = bpy.data.objects['Top_' + t]; pp = po.data.polygons[FMASK[t][tfi]]
                        cc = sum((po.matrix_world @ po.data.vertices[i].co for i in pp.vertices), V()) / len(pp.vertices)
                        DBGS.append((round(over * 1000), act, f, fi, FMASK[t][tfi], tuple(round(x, 3) for x in cc)))
                    if over > 0:
                        n += 1; mx = max(mx, over)
                        W = [(1 - u) * (1 - w_), u * (1 - w_), u * w_, (1 - u) * w_]; sw = sum(x * x for x in W)
                        for vi, wi in zip(fv, W):
                            PUSH[(t, vi)] = max(PUSH.get((t, vi), 0), min(2 * over, over * wi / sw))
            if n and (t not in res or mx > res[t][1]): res[t] = (n, mx, act, f)
setkeys(None)
print('VEST CLIP', {k: (v[0], round(v[1] * 1000, 1), v[2], v[3]) for k, v in res.items()} or 'none')
print('points', len(PUSH))
if DBGS:
    import collections
    print('DBGS', sorted(DBGS, reverse=True)[:12])
    print('DBGF', collections.Counter(d[4] for d in DBGS).most_common(10))
if DBGL:
    import collections
    print(sorted(DBGL, reverse=True)[:25])
    print(collections.Counter((d[4], round(d[5][2], 1), round(abs(d[5][0]), 1)) for d in DBGL).most_common(12))
if os.environ.get('FIX') and PUSH:
    rest(); me = vest.data
    # neighbours, so a push spreads a little and the surface stays smooth
    nb = {i: set() for i in range(len(me.vertices))}
    for e in me.edges: nb[e.vertices[0]].add(e.vertices[1]); nb[e.vertices[1]].add(e.vertices[0])
    ax = lambda p: V((0, .003, p.z)) if p.z < 1.40 or abs(p.x) < .03 else V((p.x, .01, 1.33))
    for t in TOPS:
        kb = KB['Fit_' + t]; mv = {}
        for (tt, vi), o in PUSH.items():
            if tt != t: continue
            mv[vi] = max(mv.get(vi, 0), o + .0005)
        lipof = {}
        for e in me.edges:
            a, b = e.vertices
            if a in LIPV and b not in LIPV: lipof.setdefault(b, []).append(a)
            if b in LIPV and a not in LIPV: lipof.setdefault(a, []).append(b)
        for vi, o in mv.items():
            if vi in LIPV: continue
            p = kb.data[vi].co; d = (p - ax(p)).normalized(); kb.data[vi].co = p + d * o
            for l in lipof.get(vi, []): kb.data[l].co = kb.data[l].co + d * o
            if t == 'longsleeve':
                me.vertices[vi].co = kb.data[vi].co
                for l in lipof.get(vi, []): me.vertices[l].co = kb.data[l].co
        if t == 'longsleeve': KB['Basis'].data.foreach_set('co', [c for v in kb.data for c in v.co])
    RIG.animation_data.action = None
    bpy.ops.wm.save_as_mainfile(filepath=os.environ['FIX']); print('fixed ->', os.environ['FIX'])
