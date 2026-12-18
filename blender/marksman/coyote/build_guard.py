"""Coyote arm guard (level-40 Marksmanship hands, 17 Dec 2026; preview). Designed by Claude, no reference.
Goes with jacket B and brush pants B. Like the marksman's gloves, `Gloves_coyote` is the approved slim Hands (exact shape, 250 tris)
with the gloves' UVs and a baked texture (GTEX), plus leather bracer tubes round the forearm, over the sleeve, in a second material
`cguard` (BTEX). A bracer is fitted from the sleeves: basis over the base long sleeve, one shape key Fit_<top> per top (the page
turns on the worn top's key, like the vests), each ring point OFF outside the farthest sleeve or body point in its sector.
Rigid to the forearm bone. Ends are folded back 3 mm so the tube has a lip.
Usage: python3 -I build_guard.py <models dir> <jacket B blend> <glove tex> <bracer tex> <out.blend>
env SIDES (L | LR), X0 X1 (bracer from/to along the arm, |x| m), N (sides round the arm, 10|8|6), OFF (mm, 4)"""
import bpy, bmesh, math, sys, os
from mathutils import Vector
from mathutils.kdtree import KDTree
MD, JB, GTEX, BTEX, OUT = sys.argv[-5:]
SIDES = os.environ.get('SIDES', 'L'); X0 = float(os.environ.get('X0', .54)); X1 = float(os.environ.get('X1', .69))
N = int(os.environ.get('N', 8)); OFF = float(os.environ.get('OFF', 4)) / 1000; K = 4
TOPS = ['longsleeve', 'plain', 'tee', 'collared', 'flannel', 'track', 'hooded', 'bomber', 'leather', 'varsity', 'puffer', 'denim']
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend')
RIG = bpy.data.objects['Marlowe_rig']; sc = bpy.context.scene
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name != 'Hands': bpy.data.objects.remove(o)
def load(blend, names):
    with bpy.data.libraries.load(blend, link=False) as (s, d): d.objects = list(names)
    return dict(zip(names, d.objects))
src = load(MD + '/Marlowe player story parts.blend', ['Head'] + ['Top_' + t for t in TOPS])
src.update(load(JB, ['Top_shooting_jacket']))
body = [v.co.copy() for v in src['Head'].data.vertices]
sleeves = {t: [v.co.copy() for v in src['Top_' + t].data.vertices] for t in TOPS}
sleeves['shooting_jacket'] = [v.co.copy() for v in src['Top_shooting_jacket'].data.vertices]
# ---- the glove: the hands as they are, with the marksman's gloves' UVs
ob = bpy.data.objects['Hands']; ob.name = 'Gloves_coyote'; ob.data = ob.data.copy(); ob.data.name = 'Gloves_coyote'
bm = bmesh.new(); bm.from_mesh(ob.data); uvl = bm.loops.layers.uv.verify(); dl = bm.verts.layers.deform.verify()
AY, AZ = -.005, 1.41
for f in bm.faces:
    uvs = []
    for lo in f.loops:
        c = lo.vert.co; a = math.atan2(c.y - AY, c.z - AZ); uvs.append([(abs(c.x) - .703) / .147, .5 + a / (2 * math.pi)])
    vs = [u[1] for u in uvs]
    if max(vs) - min(vs) > .5:
        for u in uvs:
            if u[1] < .5: u[1] += 1
    for lo, u in zip(f.loops, uvs): lo[uvl].uv = u
gi = {g.name: g.index for g in ob.vertex_groups}
# ---- bracers
def slice_pts(pts, sg, x, w=.012):
    while w < .05:   # the forearm rings are sparse: widen until the slice holds points
        q = [p for p in pts if abs(abs(p.x) - x) < w]
        if len(q) >= 4: return q
        w *= 1.5
    return q   # some meshes keep one half (mirror modifier): both arms alike
def centre(sg, x):
    ps = slice_pts(body, sg, x); return Vector((0, sum(p.y for p in ps) / len(ps), sum(p.z for p in ps) / len(ps)))
from mathutils.bvhtree import BVHTree
def bvh(o): return BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [list(p.vertices) for p in o.data.polygons])
TREES = {t: bvh(src['Top_' + t]) for t in sleeves}; TREES['_body'] = bvh(src['Head'])
def radii(t, sg, x, c):
    """outermost surface of the sleeve (or the arm) along each ring direction: a ray from 25 cm out, in towards the axis;
    three rays per sector so a flat face between ring points stays outside too"""
    r = []
    for j in range(N):
        best = 0
        for da in (-.5, 0, .5):
            a = 2 * math.pi * (j + da) / N; dvec = Vector((0, math.sin(a), math.cos(a)))
            for tr in (TREES[t], TREES['_body']):
                hit = tr.ray_cast(Vector((x * sg, c.y, c.z)) + dvec * .25, -dvec, .25)
                if hit[0] is not None: best = max(best, (hit[0] - Vector((x * sg, c.y, c.z))).length * math.cos(da * 2 * math.pi / N))
        r.append(best / math.cos(math.pi / N) + OFF)
    return r
XS = [X0 + (X1 - X0) * i / (K - 1) for i in range(K)]
fits = ['longsleeve'] + [t for t in sleeves if t != 'longsleeve']
rings = {}   # (sg, top) -> list of K rings of N points
for sg in ((1,) if SIDES == 'L' else (1, -1)):
    C = [centre(sg, x) for x in XS]
    for t in fits:
        rings[sg, t] = []
        for x, c in zip(XS, C):
            r = radii(t, sg, x, c)
            rings[sg, t].append([Vector((x * sg, c.y + r[j] * math.sin(2 * math.pi * j / N), c.z + r[j] * math.cos(2 * math.pi * j / N))) for j in range(N)])
newv = {}   # (sg, ring, j, lip) -> BMVert
bfaces = []
for sg in ((1,) if SIDES == 'L' else (1, -1)):
    R = rings[sg, 'longsleeve']
    for i in range(K):
        for j in range(N): newv[sg, i, j, 0] = bm.verts.new(R[i][j])
    for i in (0, K - 1):    # the lip, 3 mm in towards the arm
        c = sum(R[i], Vector()) / N
        for j in range(N): newv[sg, i, j, 1] = bm.verts.new(R[i][j] + (c - R[i][j]).normalized() * .003)
    fw = gi['forearm.' + ('L' if sg > 0 else 'R')]
    for key, v in newv.items():
        if key[0] == sg: v[dl][fw] = 1.0
    for i in range(K - 1):
        for j in range(N):
            a, b = newv[sg, i, j, 0], newv[sg, i, (j + 1) % N, 0]; c_, d_ = newv[sg, i + 1, (j + 1) % N, 0], newv[sg, i + 1, j, 0]
            f = bm.faces.new((a, d_, c_, b) if sg > 0 else (a, b, c_, d_)); bfaces.append((f, i, j))
    for i, s in ((0, -1), (K - 1, 1)):
        for j in range(N):
            a, b = newv[sg, i, j, 0], newv[sg, i, (j + 1) % N, 0]; c_, d_ = newv[sg, i, (j + 1) % N, 1], newv[sg, i, j, 1]
            f = bm.faces.new((a, b, c_, d_) if s * sg > 0 else (a, d_, c_, b)); bfaces.append((f, -1 if i == 0 else K, j))
bm.normal_update()
for f, i, j in bfaces:
    f.material_index = 1
    for lo in f.loops:
        key = next(k for k, v in newv.items() if v is lo.vert); _, ri, jj, lip = key
        if jj == 0 and any(next(k for k, v in newv.items() if v is w)[2] == N - 1 for w in f.verts): jj = N   # the seam
        u = jj / N; v = ri / (K - 1)
        if lip: v = -.04 if ri == 0 else 1.04
        lo[uvl].uv = (u, min(1, max(0, v)) * .96 + .02)
bmesh.ops.triangulate(bm, faces=bm.faces[:])
bm.to_mesh(ob.data); bm.free()
# shape keys: basis (long sleeve), Fit_<top> for each other top
ob.shape_key_add(name='Basis')
# lip points: find by their own positions
me = ob.data
def lip_pos(R, i, j):
    c = sum(R[i], Vector()) / N; return R[i][j] + (c - R[i][j]).normalized() * .003
pos0 = {}
for sg in ((1,) if SIDES == 'L' else (1, -1)):
    R = rings[sg, 'longsleeve']
    for i in range(K):
        for j in range(N): pos0[sg, i, j, 0] = R[i][j]
    for i in (0, K - 1):
        for j in range(N): pos0[sg, i, j, 1] = lip_pos(R, i, j)
vi = {}
for key, p in pos0.items():
    best = min(range(len(me.vertices)), key=lambda n: (me.vertices[n].co - p).length_squared); vi[key] = best
for t in fits[1:]:
    sk = ob.shape_key_add(name='Fit_' + t, from_mix=False)
    for sg in ((1,) if SIDES == 'L' else (1, -1)):
        R = rings[sg, t]
        for (s2, i, j, lip), n in vi.items():
            if s2 != sg: continue
            sk.data[n].co = lip_pos(R, i, j) if lip else R[i][j]
def mat(name, tex, rough=.85):
    m = bpy.data.materials.new(name); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    im = bpy.data.images.load(tex); im.pack(); t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im
    m.node_tree.links.new(t.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = rough; return m
me.materials.clear(); me.materials.append(mat('cglove', GTEX)); me.materials.append(mat('cguard', BTEX))
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o is not ob: bpy.data.objects.remove(o)
print('GUARD tris', sum(len(p.vertices) - 2 for p in me.polygons), 'keys', len(me.shape_keys.key_blocks))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
