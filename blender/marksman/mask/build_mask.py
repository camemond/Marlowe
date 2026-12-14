"""Ski mask (Marksmanship 20 head item `mask`, 14 Dec 2026; "A black ski mask"). Cam: "Make sure the ski mask hides hair and beards
completely": the page already hides every haircut and beard while it's worn (HIDE_HAIR / HIDE_BEARD have 'mask'), so the mask is
fitted to the bare head and face only, snug like a knit balaclava, with one eye slot.
Built like the neck gaiter: columns round the neck/head axis; ring rows from the neckline up past the brows, each point cast from
the axis onto the outermost of Head and Face, GAP off, each column's side profile drawn tight like cloth (upper hull: it hangs straight
from the chin and nose and bridges the eye sockets); above that a dome of rows cast from the middle of the head to a single top point.
The eye slot: the front faces between the slot rows are left open, with an inward turned edge; the bottom gets a turned edge too.
Shape keys Fit_<top>: the bottom goes over collars and crew necks that hug the neck and stops above cloth that stands off it
(same rule as the gaiter). Weights from the nearest Head (head + body) vertices.
env LEVEL hi | lo. Usage: python3 -I build_mask.py <models dir> <texture.png> <out.blend>"""
import bpy, bmesh, math, os, sys
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
MD, TEX, OUT = sys.argv[-3:]
LEVEL = os.environ.get('LEVEL', 'hi')
TOPS = ['longsleeve', 'plain', 'tee', 'collared', 'flannel', 'track', 'hooded', 'bomber', 'leather', 'varsity', 'puffer', 'denim']
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend')
RIG = bpy.data.objects['Marlowe_rig']
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name not in ('Hands', 'Shoes'): bpy.data.objects.remove(o)
with bpy.data.libraries.load(MD + '/Marlowe player story parts.blend', link=False) as (s, d):
    d.objects = ['Head', 'Face'] + ['Top_' + t for t in TOPS]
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
SOLID = [bvh(bpy.data.objects['Head']), bvh(bpy.data.objects['Face'])]
TB = {t: bvh(bpy.data.objects['Top_' + t]) for t in TOPS}
GAP = .0045
AX = V((0, .009, 0)); C = V((0, -.008, 1.665))
NA = 24 if LEVEL == 'hi' else 16
ZE0, ZE1 = 1.627, 1.676          # eye slot (eyes z 1.640-1.651, brows 1.666-1.677)
ZR = 1.700                       # last ring row; the dome starts above it
NECK = [.5] if LEVEL == 'hi' else []
FIXZ = [1.545, 1.585, 1.610, ZE0, ZE1, ZR] if LEVEL == 'hi' else [1.570, ZE0, ZE1, ZR]
ELEV = [38, 56, 74] if LEVEL == 'hi' else [45, 70]
SLOT = 46                        # eye slot half width, degrees round the axis
def skin(z, ph):
    dvec = V((math.sin(ph), -math.cos(ph), 0)); o = V((AX.x, AX.y, z)); best = None
    for b in SOLID:
        h = b.ray_cast(o + dvec * .012, dvec, .25)
        if h[0] is not None:
            r = .012 + h[3]
            if best is None or r < best: best = r
    return best if best is not None else .06
def top_r(tb, z, ph):
    dvec = V((math.sin(ph), -math.cos(ph), 0)); o = V((AX.x, AX.y, z)); r0 = .02; last = None
    while r0 < .17:
        h = tb.ray_cast(o + dvec * r0, dvec, .17 - r0)
        if h[0] is None: break
        r = r0 + h[3]
        if last is not None and r - last > .03: break
        last = r; r0 = r + .0005
    return last
dl = math.pi / NA
def env_skin(z, ph): return max(skin(z, ph + dl * f) for f in (-1, -.5, 0, .5, 1)) / math.cos(dl) + GAP
def ring_profile(a, tb=None):
    ph = 2 * math.pi * a / NA; Z0 = 1.445
    def env(z):
        r = env_skin(z, ph)
        if tb is not None and z < 1.56:
            ts = [top_r(tb, z, ph + dl * f) for f in (-1, 0, 1)]; ts = [x for x in ts if x is not None]
            if ts: r = max(r, max(ts) / math.cos(dl) + .004)
        return r
    zb = Z0
    if tb is not None:
        zb = Z0 - .02; z = zb
        while z < 1.53:
            t_ = top_r(tb, z, ph)
            if t_ is not None and t_ > env_skin(z, ph) + .015: zb = z + .004
            z += .003
    zs = [zb + (1.545 - zb) * t for t in [0] + NECK] + FIXZ if LEVEL == 'hi' else [zb] + FIXZ
    fine = sorted(set([zb + (ZR - zb) * i / 40 for i in range(41)] + zs))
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
            if z1 <= z <= z2: return r1 + (r2 - r1) * (z - z1) / (z2 - z1) if z2 > z1 else max(r1, r2)
        return hull[-1][1]
    rs = [rat(z) for z in zs]
    for k in range(len(zs) - 1):
        za, zb_ = zs[k], zs[k + 1]
        need = max(rat(za + (zb_ - za) * i / 12) - (rs[k] + (rs[k + 1] - rs[k]) * i / 12) for i in range(13))
        if need > 0: rs[k] += need; rs[k + 1] += need
    return [V((AX.x + r * math.sin(ph), AX.y - r * math.cos(ph), z)) for z, r in zip(zs, rs)]
def dome_pt(a, e):
    ph = 2 * math.pi * a / NA; el = math.radians(e)
    dvec = V((math.cos(el) * math.sin(ph), -math.cos(el) * math.cos(ph), math.sin(el))).normalized(); best = None
    for f in (-1, 0, 1):
        ph2 = ph + dl * f * .8; d2 = V((math.cos(el) * math.sin(ph2), -math.cos(el) * math.cos(ph2), math.sin(el))).normalized()
        for b in SOLID:
            h = b.ray_cast(C, d2, .3)
            if h[0] is not None and (best is None or h[3] > best): best = h[3]
    return C + dvec * ((best or .1) + GAP)
TOPZ = max(SOLID[0].ray_cast(C, V((0, 0, 1)), .3)[3], .1) + GAP
DOME = [[dome_pt(a, e) for e in ELEV] for a in range(NA)]
POLE = C + V((0, 0, TOPZ))
def smooth_rings(R):
    for k in range(len(R[0])):
        rs = [(R[a][k] - V((AX.x, AX.y, R[a][k].z))).length for a in range(NA)]
        sm = [max(rs[a], .5 * rs[a] + .25 * (rs[a - 1] + rs[(a + 1) % NA])) for a in range(NA)]
        for a in range(NA):
            ph = 2 * math.pi * a / NA; R[a][k] = V((AX.x + sm[a] * math.sin(ph), AX.y - sm[a] * math.cos(ph), R[a][k].z))
    return R
RT = {t: smooth_rings([ring_profile(a, TB[t]) for a in range(NA)]) for t in TOPS}
RB = RT['longsleeve']
NRR = len(RB[0]); NDR = len(ELEV); NR = NRR + NDR
def col_pts(R, a): return R[a] + DOME[a]
kslot0 = NRR - 3; kslot1 = NRR - 2          # rows ZE0 and ZE1
def in_slot(a):  # face between column a and a+1 is in the eye slot
    ph0 = math.degrees(2 * math.pi * a / NA); ph0 = (ph0 + 180) % 360 - 180; ph1 = ph0 + 360 / NA
    return ph0 >= -SLOT - .1 and ph1 <= SLOT + .1
bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
VS = [[bm.verts.new(p) for p in col_pts(RB, a)] for a in range(NA)]
PV = bm.verts.new(POLE)
def vz(z): return (z - 1.40) / .42
def quad(vs, uvs, mat=0):
    f = bm.faces.new(vs); f.material_index = mat
    for lo, uv in zip(f.loops, uvs): lo[uvl].uv = uv
    return f
for a in range(NA):
    b = (a + 1) % NA; u0, u1 = a / NA, (a + 1) / NA
    for k in range(NR - 1):
        if k == kslot0 and in_slot(a): continue
        quad([VS[a][k], VS[b][k], VS[b][k + 1], VS[a][k + 1]], [(u0, vz(VS[a][k].co.z)), (u1, vz(VS[b][k].co.z)), (u1, vz(VS[b][k + 1].co.z)), (u0, vz(VS[a][k + 1].co.z))])
    quad([VS[a][NR - 1], VS[b][NR - 1], PV], [(u0, vz(VS[a][NR - 1].co.z)), (u1, vz(VS[b][NR - 1].co.z)), ((u0 + u1) / 2, 1)])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
f0 = bm.faces[0]; f0.normal_update(); c = f0.calc_center_median()
if f0.normal.dot(V((c.x - AX.x, c.y - AX.y, 0))) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
# turned edges: every open edge (bottom and eye slot) gets a 5 mm lip folded in towards the head
LIP = .005; lipmap = {}
bedges = [e for e in bm.edges if e.is_boundary]
bverts = {v for e in bedges for v in e.verts}
for v in bverts:
    n = V((v.co.x - AX.x, v.co.y - AX.y, 0)).normalized()
    lipmap[v] = bm.verts.new(v.co - n * LIP + V((0, 0, .003 if v.co.z < 1.55 else 0)))
for e in bedges:
    a_, b_ = e.verts; f = e.link_faces[0]
    # keep the face winding consistent with the neighbour
    lo = [l for l in f.loops if l.edge == e][0]
    v0, v1 = (lo.vert, lo.link_loop_next.vert)
    nf = bm.faces.new([v1, v0, lipmap[v0], lipmap[v1]]); nf.material_index = 1
    for l in nf.loops: l[uvl].uv = (.5, .01)
me = bpy.data.meshes.new('Ski_mask'); bm.to_mesh(me); bm.free()
ob = bpy.data.objects.new('Ski_mask', me); bpy.context.scene.collection.objects.link(ob)
mat = bpy.data.materials.new('smask'); mat.use_nodes = True; bs = mat.node_tree.nodes['Principled BSDF']
img = bpy.data.images.load(TEX); img.pack(); tx = mat.node_tree.nodes.new('ShaderNodeTexImage'); tx.image = img
mat.node_tree.links.new(tx.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .95
m2 = bpy.data.materials.new('smask_edge'); m2.use_nodes = True; m2.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.012, .012, .013, 1)
m2.use_backface_culling = False
me.materials.append(mat); me.materials.append(m2)
for p in me.polygons: p.use_smooth = p.material_index == 0
# shape keys: basis = fit over the long sleeve; Fit_<top> moves the ring rows (the dome and pole are the same for every top)
ob.shape_key_add(name='Basis')
NV0 = NA * NR + 1
# vertex order: column-major VS then PV then lips (in bverts iteration order); rebuild the lip list from positions
src_idx = {}
for i in range(NV0, len(me.vertices)):
    p = me.vertices[i].co; best = None
    for j in range(NA * NR):
        q = me.vertices[j].co; dd = (V((q.x, q.y, q.z)) - p).length
        if best is None or dd < best[0]: best = (dd, j)
    src_idx[i] = best[1]
for t in TOPS:
    kb = ob.shape_key_add(name='Fit_' + t, from_mix=False); R = RT[t]
    for a in range(NA):
        pts = col_pts(R, a)
        for k in range(NR): kb.data[a * NR + k].co = pts[k]
    for i, j in src_idx.items():
        q0 = me.vertices[j].co; q1 = kb.data[j].co; kb.data[i].co = me.vertices[i].co + (q1 - q0)
H = bpy.data.objects['Head']; hv = [H.matrix_world @ v.co for v in H.data.vertices]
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
print('MASK', LEVEL, 'TRIS', sum(len(p.vertices) - 2 for p in me.polygons), 'VERTS', len(me.vertices), 'slot faces', sum(in_slot(a) for a in range(NA)))
RIG.data.pose_position = 'POSE'
bpy.ops.wm.save_as_mainfile(filepath=OUT)
