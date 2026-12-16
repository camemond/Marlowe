"""The player's gold chain (16 Dec 2026, the 2D look option `chain`: a gold arc at the collar). Designed by Claude from the 2D drawing;
a plain rope chain, no pendant. Unlike Manny's (under his Hawaiian shirt, heavy body only) this one is worn OVER the top:
the path is laid on the outermost layer of each thrift top in the rest pose (round the back and sides it rests on the shoulders,
collar or hood: rays straight down; in front it hangs to ZF: rays out from the neck axis), smoothed and pushed clear.
The basis fits the plain long sleeve; a shape key Fit_<top> per top holds that top's path (same point order, so the page turns on
the worn top's key like the body's). LEVEL hi | mid | lo: 32x4, 24x3, 16x3 tube. Texture: Manny's rope chain (chain_A.png).
Weights: the 4 nearest skin / long-sleeve points.
Usage: python3 -I build_pchain.py <models dir> <chain texture> <out blend>   (env LEVEL, NAME, ZF)"""
import bpy, bmesh, math, os, sys
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree as BVH
from mathutils.kdtree import KDTree
MD, TEX, OUT = sys.argv[-3:]
LEV = os.environ.get('LEVEL', 'hi'); NAME = os.environ.get('NAME', 'Chain_neck')
FOLD = {'collared', 'flannel', 'leather', 'denim', 'hooded'}; STAND = {'track', 'puffer', 'bomber', 'varsity'}
TOPS = ['longsleeve', 'plain', 'tee', 'collared', 'flannel', 'track', 'hooded', 'bomber', 'leather', 'varsity', 'puffer', 'denim']
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend')
RIG = bpy.data.objects['Marlowe_rig']
for o in list(bpy.data.objects):
    if o.type == 'MESH' or o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
with bpy.data.libraries.load(MD + '/Marlowe player story parts.blend', link=False) as (s, d): d.objects = ['Head'] + ['Top_' + t for t in TOPS]
for o in d.objects: bpy.context.scene.collection.objects.link(o)
head = d.objects[0]; TOPO = dict(zip(TOPS, d.objects[1:]))
for o in list(bpy.data.objects):
    if o.type == 'ARMATURE' and o is not RIG: bpy.data.objects.remove(o)
def sm(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
kb = head.data.shape_keys.key_blocks
HF = [list(p.vertices) for p in head.data.polygons]
R = .003 if LEV == 'hi' else .0034; GAP = R + .0015
N = 96; ZF = float(os.environ.get('ZF', '1.365')); RB, RS = .074, .092; FA = math.radians(50); AXY = .009
def path(top):
    HV = [v.co.copy() for v in kb['Fit_' + top].data]
    t = TOPO[top]; TV = [v.co.copy() for v in t.data.vertices]; TF = [list(p.vertices) for p in t.data.polygons]
    # collars and the hood (16 Dec, Cam: "can the chain go under collars and hoods?"): collar cloth = points on the neck bone, the hood =
    # the hoodie's loose parts lying wholly above z 1.25. FOLD tops (fold-down collars, the hood): that cloth is left out, so the chain
    # lies on the shirt under it. STAND tops (stand-up collars): the chain runs round the outside of the collar's base.
    gi = t.vertex_groups.get('neck'); gi = gi.index if gi else -1
    col = set(v.index for v in t.data.vertices if any(g.group == gi and g.weight > .1 for g in v.groups))
    if top in FOLD:   # a collar or hood built as its own loose piece: every loose part lying wholly above ZC
        ZC = 1.25 if top == 'hooded' else 1.40
        bmh = bmesh.new(); bmh.from_mesh(t.data); bmh.verts.ensure_lookup_table(); seen = set()
        for v0 in bmh.verts:
            if v0.index in seen: continue
            isl = [v0]; seen.add(v0.index); k = 0
            while k < len(isl):
                for e in isl[k].link_edges:
                    o2 = e.other_vert(isl[k])
                    if o2.index not in seen: seen.add(o2.index); isl.append(o2)
                k += 1
            if min(v.co.z for v in isl) > ZC: col |= set(v.index for v in isl)
        bmh.free()
    CR = {}
    if top in FOLD: TF = [f for f in TF if not all(i in col for i in f)]
    elif top in STAND:
        for i in col:
            c = TV[i]; a = math.atan2(c.x, -(c.y - AXY)); b = round(a / (2 * math.pi) * 48) % 48
            CR[b] = max(CR.get(b, 0), math.hypot(c.x, c.y - AXY))
    print('  %s: %d collar/hood points, %s' % (top, len(col), 'under' if top in FOLD else 'outside' if top in STAND else 'none'))
    SURF = [BVH.FromPolygons(HV, HF), BVH.FromPolygons(TV, TF)]
    def down(x, y):
        best = None
        for T in SURF:      # the highest upward-facing surface below the head (the ray starts inside or beside the skull)
            q = V((x, y, 1.56))
            while True:
                h = T.ray_cast(q, V((0, 0, -1)), q.z - 1.2)
                if h[0] is None: break
                if h[0].z < 1.515 and h[1].z > .2:
                    if best is None or h[0].z > best.z: best = h[0]
                    break
                q = h[0] - V((0, 0, 1e-4))
        return best
    def out(a, z):
        dr = V((math.sin(a), -math.cos(a), 0)); o = V((0, AXY, z)); far = 0
        for T in SURF:
            q = o; L = 0
            while True:
                h = T.ray_cast(q, dr, .2 - L)
                if h[0] is None: break
                dd = (h[0] - o).length
                if dd > .2: break
                far = max(far, dd); q = h[0] + dr * 1e-4; L = dd
        return o + dr * far
    P = [None] * N
    for i in range(N):
        a = 2 * math.pi * i / N; a = a if a <= math.pi else a - 2 * math.pi
        if abs(a) >= FA:
            tt = (abs(a) - FA) / (math.pi - FA); r = RS + (RB - RS) * sm(tt)
            if CR:
                b = round(a / (2 * math.pi) * 48) % 48; r = max(r, max(CR.get((b + d) % 48, 0) for d in (-1, 0, 1)) + .008)
            q = down(math.sin(a) * r, AXY - math.cos(a) * r); P[i] = q + V((0, 0, GAP))
    k = int(N * FA / (2 * math.pi)) + 1; zs = (P[k].z + P[N - k].z) / 2
    for i in range(N):
        if P[i] is not None: continue
        a = 2 * math.pi * i / N; a = a if a <= math.pi else a - 2 * math.pi; tt = abs(a) / FA
        z = ZF + (zs - ZF) * tt ** 2.3
        q = out(a, z); dr = (q - V((0, AXY, q.z))).normalized(); P[i] = q + dr * GAP
    def push(p):
        for T in SURF:
            c, n, i, dist = T.find_nearest(p, GAP)
            if c is not None and dist < GAP:
                dd = p - c
                if dd.length > 1e-9: p = c + dd.normalized() * GAP
        return p
    for _ in range(24):
        Q = [(P[i - 1] + P[i] * 2 + P[(i + 1) % N]) / 4 for i in range(N)]
        P = [push(Q[i]) for i in range(N)]
    for _ in range(4):
        for i in range(N):
            j = (i + 1) % N
            for T in SURF:
                dv = P[j] - P[i]; L = dv.length
                if L < 1e-9: continue
                h, n, kk, dist = T.ray_cast(P[i], dv / L, L)
                if h is not None:
                    if n.dot(V((0, AXY, h.z)) - h) > 0: n = -n
                    P[i] = P[i] + n * GAP * .6; P[j] = P[j] + n * GAP * .6
    def outward(p):
        best = None
        for T in SURF:
            c, n, i, dd = T.find_nearest(p, .05)
            if c is not None and (best is None or dd < best[0]): best = (dd, c)
        v = (p - best[1]) if best else V((0, 0, 0))
        return v.normalized() if v.length > 1e-9 else (p - V((0, AXY, p.z))).normalized()
    return P, outward, (HV, TV)
NS, SIDES = {'hi': (32, 4), 'mid': (24, 3), 'lo': (16, 3)}[LEV]
def tube(top):
    P, outward, surf = path(top)
    C = [P[i * N // NS] for i in range(NS)]; co = []
    for k in range(NS):
        p = C[k]; tg = (C[(k + 1) % NS] - C[k - 1]).normalized(); nrm = outward(p)
        nrm = (nrm - tg * nrm.dot(tg)).normalized(); bn = tg.cross(nrm).normalized()
        for s in range(SIDES):
            a = 2 * math.pi * (s + .5) / SIDES
            co.append(p + nrm * (math.cos(a) * R + R * .15) + bn * math.sin(a) * R)
    L = sum((C[(k + 1) % NS] - C[k]).length for k in range(NS))
    print('%-11s length %.3f  front z %.3f y %.3f  back z %.3f' % (top, L, C[0].z, C[0].y, C[NS // 2].z))
    return co, L, surf
base, TOT, surf0 = tube('longsleeve')
bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
vs = [bm.verts.new(c) for c in base]; reps = round(TOT / .007)
for k in range(NS):
    k1 = (k + 1) % NS; u0, u1 = k / NS * reps, (k + 1) / NS * reps
    for s in range(SIDES):
        s1 = (s + 1) % SIDES
        f = bm.faces.new((vs[k * SIDES + s], vs[k1 * SIDES + s], vs[k1 * SIDES + s1], vs[k * SIDES + s1]))
        for l, uv in zip(f.loops, ((u0, s / SIDES), (u1, s / SIDES), (u1, (s + 1) / SIDES), (u0, (s + 1) / SIDES))): l[uvl].uv = uv
bmesh.ops.triangulate(bm, faces=bm.faces[:])
me = bpy.data.meshes.new(NAME); bm.to_mesh(me); bm.free()
m = bpy.data.materials.new('chain_gold'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(TEX); im.image.pack()
nt.links.new(im.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .45; b.inputs['Metallic'].default_value = 0
me.materials.append(m)
for p in me.polygons: p.use_smooth = True
ob = bpy.data.objects.new(NAME, me); bpy.context.scene.collection.objects.link(ob)
ob.shape_key_add(name='Basis')
for t in TOPS[1:]:
    co, _, _ = tube(t); k = ob.shape_key_add(name='Fit_' + t)
    for i, c in enumerate(co): k.data[i].co = c
# weights
WS = []
lsv = TOPO['longsleeve']
for obj, cos in ((head, surf0[0]), (lsv, surf0[1])):
    names = {g.index: g.name for g in obj.vertex_groups}
    for v in obj.data.vertices:
        w = {names[gg.group]: gg.weight for gg in v.groups if gg.weight > .001 and names[gg.group] in RIG.data.bones}
        if w: WS.append((cos[v.index], w))
kd = KDTree(len(WS))
for i, (c, w) in enumerate(WS): kd.insert(c, i)
kd.balance()
for v in me.vertices:
    ring = base[(v.index // SIDES) * SIDES]; acc = {}     # a whole ring moves as one
    for c, i, dd in kd.find_n(ring, 4):
        kk = 1 / (dd + .002)
        for n_, w in WS[i][1].items(): acc[n_] = acc.get(n_, 0) + w * kk
    top4 = sorted(acc.items(), key=lambda a: -a[1])[:4]; s_ = sum(w for _, w in top4)
    for n_, w in top4: (ob.vertex_groups.get(n_) or ob.vertex_groups.new(name=n_)).add([v.index], w / s_, 'REPLACE')
ob.parent = RIG; ob.modifiers.new('Armature', 'ARMATURE').object = RIG
for o in [head] + list(TOPO.values()): bpy.data.objects.remove(o)
print(NAME, 'tris', len(me.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
