"""Manny's gold chain (15 Dec 2026, Cam: "Manny" -> finish his gold chain). Designed by Claude from the 2D chain (gold #e0b83a
arc with a small pendant); no reference.
The chain is dropped onto Manny's heavy body in the rest pose with a small rope simulation: a closed loop of points round the neck
falls under gravity, keeps its length and is pushed out of his skin (Head with Fit_hawaii + Heavy), the Hawaiian shirt and its
collar (Top_hawaii with the game's Heavy field), so it lies on the shoulders and hangs into the open neck the way a real chain would.
Then a tube is swept along it and a pendant hung at the lowest point in front.
 DESIGN A: rope chain (round, twisted-rope texture) with a gold coin medallion.
 DESIGN B: flat curb chain (flat cross-section lying on the body, curb-link texture) with a horseshoe pendant (the Lucky Pawn).
 LEVEL hi | lo: segment and side counts.
Weights: each chain point copies the 4 strongest bone weights of the nearest skin or shirt point.
Usage: python3 -I build_chain.py <models dir> <tex dir> <out blend>   (env DESIGN, LEVEL, LEN)"""
import bpy, bmesh, math, os, sys
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree as BVH
from mathutils.kdtree import KDTree
MD, TEX, OUT = sys.argv[-3:]
DES = os.environ.get('DESIGN', 'A'); LEV = os.environ.get('LEVEL', 'hi')
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend')
RIG = bpy.data.objects['Marlowe_rig']
for o in list(bpy.data.objects):
    if o.type == 'MESH' or o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
def grab(blend, names):
    with bpy.data.libraries.load(blend, link=False) as (s, d): d.objects = names
    for o in d.objects: bpy.context.scene.collection.objects.link(o)
    return d.objects
head, = grab(MD + '/Marlowe player story parts.blend', ['Head'])
top, = grab(MD + '/Marlowe player hawaiian.blend', ['Top_hawaii'])
for o in list(bpy.data.objects):
    if o.type == 'ARMATURE' and o is not RIG: bpy.data.objects.remove(o)
# ---------------------------------------------------------------- Manny's rest surfaces (as the game shows him)
def g(d2, s): return math.exp(-d2 / (2 * s * s))
def cl(x, a=0, b=1): return max(a, min(b, x))
def sm(x): x = cl(x); return x * x * (3 - 2 * x)
def body(co):  # export3d.py's Heavy field (Top_hawaii, Bottom_jeans)
    x, y, z = co; k = g(x * x * .5 + (z - 1.08) ** 2, .14) * (1 - sm((abs(x) - .26) / .06))
    if y < .03: y -= .1 * k * cl((.03 - y) / .12)
    x *= 1 + .16 * k; y *= 1 + .06 * k
    return V((x, y, z))
kb = head.data.shape_keys.key_blocks
B = [v.co.copy() for v in kb['Basis'].data]; F = [v.co for v in kb['Fit_hawaii'].data]; H = [v.co for v in kb['Heavy'].data]
SKV = [B[i] + (F[i] - B[i]) + (H[i] - B[i]) for i in range(len(B))]
SKF = [list(p.vertices) for p in head.data.polygons]
TV = [body(v.co) for v in top.data.vertices]
TF = [list(p.vertices) for p in top.data.polygons]
SURF = [BVH.FromPolygons(SKV, SKF), BVH.FromPolygons(TV, TF)]
R = .0035 if DES == 'A' else .003   # chain half thickness (A round 7 mm, B flat 6 mm wide x 2.6 mm)
GAP = R + .0015
# ---------------------------------------------------------------- the chain's path
# The skin sits 3-4 cm inside the shirt, so a dropped rope slid under the lapels. Instead the path is laid on the outermost
# layer: round the back and sides it rests on top of the collar/yoke (rays straight down at radius RB..RS from the neck axis),
# in front it comes over the lapels and hangs into the open neck (rays straight out from the axis at a height falling to ZF).
N = 96; ZF = float(os.environ.get('ZF', '1.33')); RB, RS = float(os.environ.get('RB', '.098')), float(os.environ.get('RS', '.108'))
AX = V((0, .009, 0)); FA = math.radians(float(os.environ.get('FA', '42')))
def outer_down(x, y):
    best = None
    for T in SURF:
        hit = T.ray_cast(V((x, y, 1.53)), V((0, 0, -1)), .3)
        if hit[0] is not None and (best is None or hit[0].z > best.z): best = hit[0]
    return best
def outer_out(a, z):
    d = V((math.sin(a), -math.cos(a), 0)); o = V((0, .009, z)); far = 0
    for T in SURF:
        q = o; L = 0
        while True:
            hit = T.ray_cast(q, d, .2 - L)
            if hit[0] is None: break
            dd = (hit[0] - o).length
            if dd > .2: break
            far = max(far, dd); q = hit[0] + d * 1e-4; L = dd
    return o + d * far
P = []
for i in range(N):
    a = 2 * math.pi * i / N; a = a if a <= math.pi else a - 2 * math.pi   # 0 in front
    if abs(a) >= FA:
        t = (abs(a) - FA) / (math.pi - FA); r = RS + (RB - RS) * sm(t)
        q = outer_down(math.sin(a) * r, .009 - math.cos(a) * r); P.append(q + V((0, 0, GAP)))
    else: P.append(None)   # front, filled below
# front: from the height of the path at +-FA down to ZF in the middle (a hanging curve), on the outermost layer
zs = (P[int(N * FA / (2 * math.pi)) + 1].z + P[N - int(N * FA / (2 * math.pi)) - 1].z) / 2
for i in range(N):
    if P[i] is not None: continue
    a = 2 * math.pi * i / N; a = a if a <= math.pi else a - 2 * math.pi; t = abs(a) / FA
    z = ZF + (zs - ZF) * t ** 1.6
    q = outer_out(a, z); d = (q - V((0, .009, q.z))).normalized(); P[i] = q + d * GAP
if os.environ.get('UNDER'):
    # under the shirt (15 Dec, Cam: "put it underneath his shirt instead, so it's just visible through the chest opening"): the path
    # lies on his skin all the way round, at a height falling from ZB at the back to ZF in front; the shirt stays 3-4 cm outside it
    ZB = float(os.environ.get('ZB', '1.445')); PW = float(os.environ.get('PW', '2'))
    SURF = SURF[:1]
    for i in range(N):
        a = 2 * math.pi * i / N
        z = ZB - (ZB - ZF) * ((1 + math.cos(a)) / 2) ** PW
        q = outer_out(a, z)
        while (q - V((0, .009, q.z))).length < .03 and z < 1.48: z += .004; q = outer_out(a, z)   # no skin there (cut away under the shirt's shoulder): go up
        d = (q - V((0, .009, q.z))).normalized(); P[i] = q + d * GAP
def pushout(p):
    for T in SURF:
        c, n, i, dist = T.find_nearest(p, GAP)
        if c is not None and dist < GAP:
            dd = p - c
            if dd.length > 1e-9: p = c + dd.normalized() * GAP
    return p
for _ in range(int(os.environ.get('SMOOTH', '6'))):
    Q = [(P[i - 1] + P[i] * 2 + P[(i + 1) % N]) / 4 for i in range(N)]
    P = [pushout(Q[i]) for i in range(N)]
# keep a segment from cutting through a surface between its points (lift the pair out along the hit normal)
for _ in range(4):
    for i in range(N):
        j = (i + 1) % N
        for T in SURF:
            d = P[j] - P[i]; L = d.length
            if L < 1e-9: continue
            hit, n, k, dist = T.ray_cast(P[i], d / L, L)
            if hit is not None:
                if n.dot(V((0, .009, hit.z)) - hit) > 0: n = -n
                P[i] = P[i] + n * GAP * .6; P[j] = P[j] + n * GAP * .6
lo = 0  # the middle of the front
def zat(deg):
    a = math.radians(deg); d = V((math.sin(a), -math.cos(a), 0)); return max(P, key=lambda p: (p - V((0, .009, p.z))).normalized().dot(d))
print('front', tuple(round(c, 3) for c in zat(0)), 'side', tuple(round(c, 3) for c in zat(90)), 'back', tuple(round(c, 3) for c in zat(180)))
print('chain length %.3f  front low z %.3f y %.3f  back z %.3f' % (sum((P[(i + 1) % N] - P[i]).length for i in range(N)), P[lo].z, P[lo].y, max(P, key=lambda p: p.y).z))
# ---------------------------------------------------------------- resample, then sweep a tube
NS, SIDES = {('A', 'hi'): (56, 5), ('A', 'lo'): (36, 4), ('B', 'hi'): (56, 4), ('B', 'lo'): (36, 4)}[(DES, LEV)]
cum = [0]
for i in range(N): cum.append(cum[-1] + (P[(i + 1) % N] - P[i]).length)
TOT = cum[-1]
# start the resample at the pendant point so it sits on a ring
def at(s):
    s = (s + cum[lo]) % TOT
    for i in range(N):
        if cum[i + 1] >= s:
            t = (s - cum[i]) / max(1e-9, cum[i + 1] - cum[i]); return P[i].lerp(P[(i + 1) % N], t)
C = [at(TOT * k / NS) for k in range(NS)]
def outward(p):  # surface normal under the chain (away from the body)
    best = None
    for T in SURF:
        c, n, i, d = T.find_nearest(p, .05)
        if c is not None and (best is None or d < best[0]): best = (d, c)
    if best is None: return (p - V((0, .009, p.z))).normalized()
    v = p - best[1]; return v.normalized() if v.length > 1e-9 else (p - V((0, .009, p.z))).normalized()
bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
rings = []
for k in range(NS):
    p = C[k]; tg = (C[(k + 1) % NS] - C[k - 1]).normalized(); nrm = outward(p)
    nrm = (nrm - tg * nrm.dot(tg)).normalized(); bn = tg.cross(nrm).normalized()
    ring = []
    for s in range(SIDES):
        a = 2 * math.pi * (s + .5) / SIDES
        if DES == 'A': off = nrm * math.cos(a) * R + bn * math.sin(a) * R
        else: off = nrm * math.cos(a) * R * .42 + bn * math.sin(a) * R   # flat: wide across, thin off the body
        ring.append(bm.verts.new(p + off))
    rings.append(ring)
mat_c = bpy.data.materials.new('chain_gold')
reps = round(TOT / (.007 if DES == 'A' else .010))  # texture repeats along the chain (one twist / one link pair)
for k in range(NS):
    r0, r1 = rings[k], rings[(k + 1) % NS]
    u0 = k / NS * reps; u1 = (k + 1) / NS * reps
    for s in range(SIDES):
        s1 = (s + 1) % SIDES
        f = bm.faces.new((r0[s], r1[s], r1[s1], r0[s1]))
        for l, uv in zip(f.loops, ((u0, s / SIDES), (u1, s / SIDES), (u1, (s + 1) / SIDES), (u0, (s + 1) / SIDES))): l[uvl].uv = uv
# ---------------------------------------------------------------- pendant at the lowest front point
p0 = C[0]; tg = (C[1] - C[-1]).normalized(); nrm = outward(p0); nrm = (nrm - tg * nrm.dot(tg)).normalized()
dn = nrm.cross(tg).normalized()
if dn.z > 0: dn = -dn      # hangs down along the body
up_out = nrm
pend = []
def pv(x, y, out):  # x across, y down from the chain, out off the body
    return bm.verts.new(p0 + tg * x + dn * y + up_out * (out + R * .2))
if DES == 'A':
    # gold coin: disc on a bail; hi 10 sides, lo 8
    n = 10 if LEV == 'hi' else 8; rc = .014; cy = R + .004 + rc; th = .0028
    # bail (a small box through the chain)
    bl = [pv(-.002, R * .5, -.001), pv(.002, R * .5, -.001), pv(.002, cy - rc + .001, 0), pv(-.002, cy - rc + .001, 0)]
    fb = bm.faces.new(bl)
    front = [pv(math.sin(2 * math.pi * j / n) * rc, cy - math.cos(2 * math.pi * j / n) * rc, th) for j in range(n)]
    back = [pv(math.sin(2 * math.pi * j / n) * rc, cy - math.cos(2 * math.pi * j / n) * rc, 0) for j in range(n)]
    fc = bm.faces.new(front); fbk = bm.faces.new(list(reversed(back)))
    pend_faces = [fb, fc, fbk]
    for j in range(n):
        pend_faces.append(bm.faces.new((back[j], back[(j + 1) % n], front[(j + 1) % n], front[j])))
    coin = fc
else:
    # horseshoe (open end up, toward the chain), hung from the chain on a bail; arc of 9 (hi) / 7 (lo) steps
    n = 9 if LEV == 'hi' else 7; ro, ri = .0145, .009; cy = R + .004 + ro; th = .003
    pend_faces = []
    bl = [pv(-.002, R * .5, -.001), pv(.002, R * .5, -.001), pv(.002, R + .005, 0), pv(-.002, R + .005, 0)]
    pend_faces.append(bm.faces.new(bl))
    A0, A1 = math.radians(-125), math.radians(125)   # angle from straight down
    def arc(r, out): return [pv(math.sin(A0 + (A1 - A0) * j / (n - 1)) * r, cy + math.cos(A0 + (A1 - A0) * j / (n - 1)) * r, out) for j in range(n)]
    of, inf, ob, ib = arc(ro, th), arc(ri, th), arc(ro, 0), arc(ri, 0)
    for j in range(n - 1):
        pend_faces.append(bm.faces.new((of[j], of[j + 1], inf[j + 1], inf[j])))
        pend_faces.append(bm.faces.new((ob[j + 1], ob[j], ib[j], ib[j + 1])))
        pend_faces.append(bm.faces.new((ob[j], ob[j + 1], of[j + 1], of[j])))
        pend_faces.append(bm.faces.new((if_ := inf[j], inf[j + 1], ib[j + 1], ib[j])))
    pend_faces.append(bm.faces.new((ob[0], of[0], inf[0], ib[0])))
    pend_faces.append(bm.faces.new((of[-1], ob[-1], ib[-1], inf[-1])))
    coin = None
mat_p = bpy.data.materials.new('chain_pend')
bm.normal_update()
for f in pend_faces:
    f.material_index = 1
    for l in f.loops:   # planar UVs on the pendant (front face carries the coin's design)
        q = l.vert.co - p0; l[uvl].uv = (.5 + q.dot(tg) / .034, .5 - (q.dot(dn) - (R + .004 + .014)) / .034)
me = bpy.data.meshes.new('Chain_gold'); bm.to_mesh(me); bm.free()
me.materials.append(mat_c); me.materials.append(mat_p)
ob = bpy.data.objects.new('Chain_gold', me); bpy.context.scene.collection.objects.link(ob)
for p in me.polygons: p.use_smooth = p.material_index == 0
# ---------------------------------------------------------------- materials (textures from tex_chain.py)
import bpy as _b
def texmat(m, png, rough):
    m.use_nodes = True; nt = m.node_tree; bsdf = nt.nodes['Principled BSDF']
    im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(png); im.image.pack()
    nt.links.new(im.outputs['Color'], bsdf.inputs['Base Color']); bsdf.inputs['Roughness'].default_value = rough; bsdf.inputs['Metallic'].default_value = 0
texmat(mat_c, TEX + '/chain_%s.png' % DES, .45)
texmat(mat_p, TEX + '/pend_%s.png' % DES, .45)
# ---------------------------------------------------------------- weights
WS = []  # (co, {group: w}) from Head (Manny's shape) and the shirt
for obj, cos in ((head, SKV), (top, TV)):
    names = {g.index: g.name for g in obj.vertex_groups}
    for v in obj.data.vertices:
        w = {names[gg.group]: gg.weight for gg in v.groups if gg.weight > .001 and names[gg.group] in RIG.data.bones}
        if w: WS.append((cos[v.index], w))
kd = KDTree(len(WS))
for i, (c, w) in enumerate(WS): kd.insert(c, i)
kd.balance()
pc = p0.copy()
for v in me.vertices:
    q = v.co if v.index < NS * SIDES else pc   # the pendant moves with the point it hangs from
    acc = {}
    for c, i, d in kd.find_n(q, 4):
        k = 1 / (d + .002)
        for n_, w in WS[i][1].items(): acc[n_] = acc.get(n_, 0) + w * k
    top4 = sorted(acc.items(), key=lambda a: -a[1])[:4]; s = sum(w for n_, w in top4)
    for n_, w in top4:
        vg = ob.vertex_groups.get(n_) or ob.vertex_groups.new(name=n_); vg.add([v.index], w / s, 'REPLACE')
ob.parent = RIG; ob.modifiers.new('Armature', 'ARMATURE').object = RIG
bpy.data.objects.remove(head); bpy.data.objects.remove(top)
SH = BVH.FromPolygons(TV, TF)
worst = 1
for v in me.vertices:
    d = (v.co - V((0, .009, v.co.z))); L = d.length
    if L < 1e-6: continue
    hit = SH.ray_cast(V((0, .009, v.co.z)), d / L, .3)
    if hit[0] is not None: worst = min(worst, (hit[0] - V((0, .009, v.co.z))).length - L)
print('closest to the shirt, from inside: %.1f mm' % (worst * 1000))
print('tris', sum(len(p.vertices) - 2 for p in me.polygons), 'chain', NS * SIDES * 2)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
