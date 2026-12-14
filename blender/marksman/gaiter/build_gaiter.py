"""Neck gaiter (Marksmanship head item `gaiter`, 14 Dec 2026), built on the new head and body, pulled up over the nose and mouth
like the item text says. A tube of rings round the neck/head axis: each point is cast from the axis onto the outermost of the head,
face, every beard and every haircut, GAP off, then each column's side profile is drawn tight like cloth (upper hull: it hangs
straight from the chin and nose instead of dipping under them). The top edge rides over the nose bridge in front and drops
below the ears at the sides and back; the bottom tucks into the shirt's neckline. A turned edge on top and bottom.
Shape keys Fit_<top>: where a top's collar comes up round the neck the gaiter is held inside it (3 mm), never closer than
2 mm to the skin. Weights from the nearest Head (head + body) vertices.
env DESIGN A (knit jersey) | B (rag wrap: looser, uneven top edge); LEVEL hi | lo.
Usage: python3 -I build_gaiter.py <models dir> <texture.png> <out.blend>"""
import bpy, bmesh, math, os, sys, random
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
MD, TEX, OUT = sys.argv[-3:]
DESIGN = os.environ.get('DESIGN', 'A'); LEVEL = os.environ.get('LEVEL', 'hi')
TOPS = ['longsleeve', 'plain', 'tee', 'collared', 'flannel', 'track', 'hooded', 'bomber', 'leather', 'varsity', 'puffer', 'denim']
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend')
RIG = bpy.data.objects['Marlowe_rig']
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name not in ('Hands', 'Shoes'): bpy.data.objects.remove(o)
with bpy.data.libraries.load(MD + '/Marlowe player story parts.blend', link=False) as (s, d):
    d.objects = [n for n in s.objects if n in ('Head', 'Face') or n.startswith(('Hair_', 'Beard_')) or n in ['Top_' + t for t in TOPS]]
for o in d.objects:
    bpy.context.scene.collection.objects.link(o); o.parent = RIG; o.matrix_parent_inverse.identity()
    for m in o.modifiers:
        if m.type == 'ARMATURE': m.object = RIG
RIG.data.pose_position = 'REST'; bpy.context.view_layer.update()
def bvh(o):
    if o.data.shape_keys:
        for kb in o.data.shape_keys.key_blocks: kb.value = 0
    dg = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg); me = oe.to_mesh()
    vs = [o.matrix_world @ v.co for v in me.vertices]; fs = [tuple(p.vertices) for p in me.polygons]; oe.to_mesh_clear()
    return BVHTree.FromPolygons(vs, fs)
SOLID = [bvh(o) for o in d.objects if not o.name.startswith('Top_')]
TB = {t: bvh(bpy.data.objects['Top_' + t]) for t in TOPS}
GAP = .010 if DESIGN == 'B' else .007
AX = V((0, .009, 0))
if LEVEL == 'hi': NA, TS = 24, [0, .14, .30, .46, .62, .78, .90, 1]
else: NA, TS = 16, [0, .25, .5, .75, 1]
Z0 = 1.445
def ztop(ph):
    c = max(0, math.cos(ph)); return 1.578 + .07 * c ** 1.6
rr = random.Random(11)
JIT = [rr.uniform(-.008, .008) if DESIGN == 'B' else 0 for _ in range(NA)]
def skin(z, ph):
    # first surface out from the neck axis (rays from inside, so the shoulders further out never count)
    dvec = V((math.sin(ph), -math.cos(ph), 0)); o = V((AX.x, AX.y, z)); best = None
    for b in SOLID:
        h = b.ray_cast(o + dvec * .015, dvec, .2)
        if h[0] is not None:
            r = .015 + h[3]
            if best is None or r < best: best = r
    return best if best is not None else .06
# rings: per column, heights from the bottom to the top edge, radius = envelope + GAP, then the cloth profile (upper hull in z/r).
# With a top on, the gaiter sits OVER the top's neckline and collar (Cam's tops all have their collar right up on the neck):
# its bottom starts where the top's outer surface comes within 15 mm of the gaiter, and it stays 4 mm outside the top above that.
def top_r(tb, z, ph):
    # the top's collar or neckline round the neck: first cloth hit out from the axis, then out through its layers (within 3 cm)
    dvec = V((math.sin(ph), -math.cos(ph), 0)); o = V((AX.x, AX.y, z)); r0 = .02; last = None
    while r0 < .17:
        h = tb.ray_cast(o + dvec * r0, dvec, .17 - r0)
        if h[0] is None: break
        r = r0 + h[3]
        if last is not None and r - last > .03: break
        last = r; r0 = r + .0005
    return last
def profile(a, tb=None):
    ph = 2 * math.pi * a / NA; zt = ztop(ph) + JIT[a]; dl = math.pi / NA
    def env(z):
        r = max(skin(z, ph + dl * f) for f in (-1, -.5, 0, .5, 1)) / math.cos(dl) + GAP
        if tb is not None:
            ts = [top_r(tb, z, ph + dl * f) for f in (-1, 0, 1)]; ts = [x for x in ts if x is not None]
            if ts: r = max(r, max(ts) / math.cos(dl) + .004)
        return r
    zb = Z0
    if tb is not None:
        # the bottom sits just above the highest shirt cloth that stands off the neck (shoulder, open neckline edge);
        # cloth that hugs the neck (collars, crew necks) is gone over instead
        zb = Z0 - .02; z = zb
        while z < zt - .06:
            t_ = top_r(tb, z, ph)
            if t_ is not None and t_ > env_skin(z, ph) + .015: zb = z + .004
            z += .003
    zs = [zb + (zt - zb) * t for t in TS]
    fine = [zb + (zt - zb) * i / 30 for i in range(31)]
    pts = [(z, env(z)) for z in fine]
    hull = []
    for p in pts:
        while len(hull) >= 2:
            (z1, r1), (z2, r2) = hull[-2], hull[-1]
            if (z2 - z1) * (p[1] - r1) - (r2 - r1) * (p[0] - z1) >= 0: hull.pop()
            else: break
        hull.append(p)
    def rat(z):
        for (z1, r1), (z2, r2) in zip(hull, hull[1:]):
            if z1 <= z <= z2: return r1 + (r2 - r1) * (z - z1) / (z2 - z1)
        return hull[-1][1]
    rs = [rat(z) for z in zs]
    for k in range(len(zs) - 1):
        za, zb_ = zs[k], zs[k + 1]
        need = max(rat(za + (zb_ - za) * i / 12) - (rs[k] + (rs[k + 1] - rs[k]) * i / 12) for i in range(13))
        if need > 0: rs[k] += need; rs[k + 1] += need
    return [(z, r, skin(z, ph)) for z, r in zip(zs, rs)]
def env_skin(z, ph):
    dl = math.pi / NA; return max(skin(z, ph + dl * f) for f in (-1, -.5, 0, .5, 1)) / math.cos(dl) + GAP
def finish(C):
    for k in range(len(TS)):
        rs = [C[a][k][1] for a in range(NA)]
        sm = [max(rs[a], .5 * rs[a] + .25 * (rs[a - 1] + rs[(a + 1) % NA])) for a in range(NA)]
        for a in range(NA): C[a][k] = (C[a][k][0], sm[a], C[a][k][2])
    if DESIGN == 'B':
        for a in range(NA):
            for k in range(1, len(TS) - 1):
                z, r, s_ = C[a][k]; C[a][k] = (z, r + .0035 * math.sin(a * 2.4 + k * 1.7), s_)
    return C
CT = {t: finish([profile(a, TB[t]) for a in range(NA)]) for t in TOPS}
COL = CT['longsleeve']
def pos(a, k, r=None, C=None):
    C = C or COL; ph = 2 * math.pi * a / NA; z, rr_, s = C[a][k]; r = rr_ if r is None else r
    return V((AX.x + r * math.sin(ph), AX.y - r * math.cos(ph), z))
bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
NR = len(TS)
VS = [[bm.verts.new(pos(a, k)) for k in range(NR)] for a in range(NA)]
LIP = .006
TOPL = [bm.verts.new(pos(a, NR - 1, COL[a][NR - 1][1] - LIP) - V((0, 0, .004))) for a in range(NA)]
BOTL = [bm.verts.new(pos(a, 0, COL[a][0][1] - LIP) + V((0, 0, .004))) for a in range(NA)]
uvz = lambda z: (z - 1.43) / .25
def quad(vs, uvs, mat=0):
    f = bm.faces.new(vs); f.material_index = mat
    for lo, uv in zip(f.loops, uvs): lo[uvl].uv = uv
for a in range(NA):
    b = (a + 1) % NA; u0, u1 = a / NA, (a + 1) / NA
    for k in range(NR - 1):
        quad([VS[a][k], VS[b][k], VS[b][k + 1], VS[a][k + 1]], [(u0, uvz(VS[a][k].co.z)), (u1, uvz(VS[b][k].co.z)), (u1, uvz(VS[b][k + 1].co.z)), (u0, uvz(VS[a][k + 1].co.z))])
    quad([VS[a][NR - 1], VS[b][NR - 1], TOPL[b], TOPL[a]], [(u0, .98), (u1, .98), (u1, .995), (u0, .995)], 1)
    quad([BOTL[a], BOTL[b], VS[b][0], VS[a][0]], [(u0, .005), (u1, .005), (u1, .02), (u0, .02)], 1)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
# outward check (recalc can flip a whole tube inside out)
f0 = bm.faces[0]; f0.normal_update(); c = f0.calc_center_median()
if f0.normal.dot(V((c.x - AX.x, c.y - AX.y, 0))) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
me = bpy.data.meshes.new('Neck_gaiter'); bm.to_mesh(me); bm.free()
ob = bpy.data.objects.new('Neck_gaiter', me); bpy.context.scene.collection.objects.link(ob)
mat = bpy.data.materials.new('gaiter'); mat.use_nodes = True; bs = mat.node_tree.nodes['Principled BSDF']
img = bpy.data.images.load(TEX); img.pack(); tx = mat.node_tree.nodes.new('ShaderNodeTexImage'); tx.image = img
mat.node_tree.links.new(tx.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .95
m2 = bpy.data.materials.new('gaiter_edge'); m2.use_nodes = True; m2.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.045, .05, .03, 1)
me.materials.append(mat); me.materials.append(m2)
for p in me.polygons: p.use_smooth = True
# shape keys: basis = plain fit; Fit_<top> holds the gaiter inside that top's collar
ob.shape_key_add(name='Basis')
NV = NA * NR
def idx(a, k): return a * NR + k
lip_of = {}
for a in range(NA): lip_of[idx(a, NR - 1)] = NV + a; lip_of[idx(a, 0)] = NV + NA + a
for t in TOPS:
    kb = ob.shape_key_add(name='Fit_' + t, from_mix=False); C = CT[t]
    for a in range(NA):
        for k in range(NR): kb.data[idx(a, k)].co = pos(a, k, C=C)
        kb.data[NV + a].co = pos(a, NR - 1, C[a][NR - 1][1] - LIP, C) - V((0, 0, .004))
        kb.data[NV + NA + a].co = pos(a, 0, C[a][0][1] - LIP, C) + V((0, 0, .004))
# weights: nearest Head vertex (head + body carry the neck, head and chest weights)
H = bpy.data.objects['Head']; hv = [H.matrix_world @ v.co for v in H.data.vertices]
from mathutils.kdtree import KDTree
kd = KDTree(len(hv))
for i, p in enumerate(hv): kd.insert(p, i)
kd.balance(); gn = {g.index: g.name for g in H.vertex_groups}; G = {}
for v in me.vertices:
    acc = {}
    for (co, i, dist) in kd.find_n(ob.matrix_world @ v.co, 4):
        w = 1 / max(dist, 1e-4)
        for g in H.data.vertices[i].groups: acc[gn[g.group]] = acc.get(gn[g.group], 0) + w * g.weight
    top = sorted(acc.items(), key=lambda kv: -kv[1])[:4]; tot = sum(x for _, x in top)
    for n, x in top:
        if n not in G: G[n] = ob.vertex_groups.new(name=n)
        G[n].add([v.index], x / tot, 'REPLACE')
ob.parent = RIG; md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = RIG
print('TRIS', sum(len(p.vertices) - 2 for p in me.polygons), 'VERTS', len(me.vertices))
RIG.data.pose_position = 'POSE'
bpy.ops.wm.save_as_mainfile(filepath=OUT)
