"""The camp brute's gas mask (15 Dec 2026, Cam: "Start brute"; designed by Claude from the 2D brute: black full-face mask, two grey
lenses, one round filter canister low on the front, a dark strap over the head). Fitted to the approved Head + Face + Hair_buzz.
Facepiece: a grid of columns round the face (azimuth) and rows from under the chin to above the brows, each point cast from
outside onto the outermost of head and face, GAP off, then made convex per column and per row so it bridges the nose and chin,
a snout bulge over the mouth, and a turned-in rim. Two lens rings with dark glass, a filter canister with a connector, and a
three-strap harness cast on the hair. Everything on the head bone. python3 -I build_gasmask.py <models dir> <out blend>
env LEVEL hi|lo"""
import bpy, bmesh, sys, os, math
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
MD, OUT = A[0], A[1]; LV = os.environ.get('LEVEL', 'hi')
NA, NR, NS, NC, NSTR = (17, 10, 10, 12, 10) if LV == 'hi' else (11, 7, 8, 8, 7)   # columns, rows, lens sides, canister sides, strap segs
GAP = .007
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend'); sc = bpy.context.scene
rig = bpy.data.objects['Marlowe_rig']
for o in list(sc.objects):
    if o.type == 'MESH': bpy.data.objects.remove(o)
with bpy.data.libraries.load(MD + '/Marlowe player story parts.blend', link=False) as (a, b): b.objects = ['Head', 'Face', 'Hair_buzz']
def bvh(o):
    m = o.data; return BVHTree.FromPolygons([v.co.copy() for v in m.vertices], [tuple(p.vertices) for p in m.polygons])
HEAD = {o.name: bvh(o) for o in b.objects}
def outer(p0, d, objs=('Head', 'Face')):
    """outermost hit along -d coming in from far out along d from p0"""
    best = None
    for n in objs:
        h = HEAD[n].ray_cast(p0 + d * .4, -d, .4)
        if h[0] is not None and (best is None or h[3] < best[3]): best = h
    return best
# ---- facepiece grid --------------------------------------------------------------------------------------------------------
AM = math.radians(74)
def zb(t): return 1.528 + .055 * t ** 2       # bottom edge: under the chin, rising toward the jaw angle
def zt(t): return 1.708 - .028 * t ** 2       # top edge: above the brows, lower at the temples
Y0 = .005
R = [[0] * NA for _ in range(NR)]; P = [[None] * NA for _ in range(NR)]
for j in range(NA):
    a = -AM + 2 * AM * j / (NA - 1); t = abs(a) / AM
    for i in range(NR):
        z = zb(t) + (zt(t) - zb(t)) * i / (NR - 1)
        d = V((math.sin(a), -math.cos(a), 0)); c = V((0, Y0, z))
        h = outer(c, d); r = ((h[0] - c).length if h else .08) + GAP
        # snout: the mouth and nose sit in a rounded dome
        sn = math.exp(-((a / math.radians(34)) ** 2)) * math.exp(-(((z - 1.585) / .05) ** 2))
        R[i][j] = r + .016 * sn
# convex per column (no dips under the nose or the chin) and per row (no dips beside the nose)
for _ in range(3):
    for j in range(NA):
        for i in range(1, NR - 1): R[i][j] = max(R[i][j], .5 * (R[i - 1][j] + R[i + 1][j]) - .002)
    for i in range(NR):
        for j in range(1, NA - 1): R[i][j] = max(R[i][j], .5 * (R[i][j - 1] + R[i][j + 1]) - .002)
# the bottom row tucks a little under the chin instead of following the neck in
for j in range(NA): R[0][j] = max(R[0][j], R[1][j] - .012)
bm = bmesh.new()
for j in range(NA):
    a = -AM + 2 * AM * j / (NA - 1); t = abs(a) / AM
    for i in range(NR):
        z = zb(t) + (zt(t) - zb(t)) * i / (NR - 1)
        if i == 0: z += .006   # the chin edge curls up under the jaw
        P[i][j] = bm.verts.new(V((0, Y0, z)) + V((math.sin(a), -math.cos(a), 0)) * R[i][j])
for i in range(NR - 1):
    for j in range(NA - 1): bm.faces.new((P[i][j], P[i][j + 1], P[i + 1][j + 1], P[i + 1][j]))
bm.normal_update()
for f in bm.faces:
    c = f.calc_center_median()
    if f.normal.dot(V((c.x, c.y - Y0, 0))) < 0: f.normal_flip()
bm.normal_update()
face_f = list(bm.faces)
# turned-in rim on every open edge
rim = []
bverts = [v for v in bm.verts if v.is_boundary]
inn = {v: bm.verts.new(v.co - v.normal * .007) for v in bverts}
for e in [e for e in bm.edges if e.is_boundary]:
    v1, v2 = e.verts; f = e.link_faces[0]
    # keep the face winding: the rim continues the outside surface inward
    loop = [l for l in f.loops if l.edge == e][0]
    a_, b_ = (loop.vert, loop.link_loop_next.vert)
    rim.append(bm.faces.new((b_, a_, inn[a_], inn[b_])))
MAT = {}
def mi(n): return MAT.setdefault(n, len(MAT))
for f in face_f + rim: f.material_index = mi('gmask_rubber')
# ---- helpers: a point on the facepiece and its outward normal ----------------------------------------------------------------
bm.faces.ensure_lookup_table()
FB = BVHTree.FromBMesh(bm)
def onmask(a, z):
    d = V((math.sin(a), -math.cos(a), 0)); c = V((0, Y0, z)); h = FB.ray_cast(c + d * .4, -d, .4)
    n = h[1] if h[1].dot(d) > 0 else -h[1]
    return h[0], n.normalized()
def frame(n):
    u = n.cross(V((0, 0, 1))).normalized(); v = u.cross(n).normalized(); return u, v
def ring(c, n, r, k, off=0., rot=0.):
    u, v = frame(n)
    return [bm.verts.new(c + n * off + (u * math.cos(rot + 2 * math.pi * q / k) + v * math.sin(rot + 2 * math.pi * q / k)) * r) for q in range(k)]
def bridge(r1, r2, m):
    k = len(r1)
    for q in range(k): bm.faces.new((r1[q], r1[(q + 1) % k], r2[(q + 1) % k], r2[q])).material_index = mi(m)
def cap(rg, m, flip=False):
    f = bm.faces.new(list(reversed(rg)) if flip else rg); f.material_index = mi(m)
    bmesh.ops.triangulate(bm, faces=[f])
# ---- lenses --------------------------------------------------------------------------------------------------------------------
for s in (-1, 1):
    a = s * math.atan2(.046, .118); c, n = onmask(a, 1.648)
    n = (n + V((0, -1, 0)) * .6).normalized()   # lenses face mostly forward
    r0 = ring(c, n, .025, NS, -.004); r1 = ring(c, n, .025, NS, .006); r2 = ring(c, n, .019, NS, .006); r3 = ring(c, n, .019, NS, .002)
    bridge(r0, r1, 'gmask_ring'); bridge(r1, r2, 'gmask_ring'); bridge(r2, r3, 'gmask_ring'); cap(r3, 'gmask_lens')
# ---- filter canister, low on the front, a little to his left ----------------------------------------------------------------
a = math.radians(14); c, n = onmask(a, 1.572)
ax = (n + V((0, 0, -.55)) + V((.25, 0, 0))).normalized()
k0 = ring(c, ax, .017, NC, -.006); k1 = ring(c, ax, .017, NC, .010)      # threaded connector
k2 = ring(c, ax, .029, NC, .010); k3 = ring(c, ax, .029, NC, .042)       # canister body
k4 = ring(c, ax, .021, NC, .045)                                          # rounded face
bridge(k0, k1, 'gmask_rubber'); bridge(k1, k2, 'gmask_can'); bridge(k2, k3, 'gmask_can'); bridge(k3, k4, 'gmask_can'); cap(k4, 'gmask_cap')
# exhale valve, small, under the other side of the snout
if LV == 'hi':
    a = math.radians(-12); c, n = onmask(a, 1.566); ax = (n + V((0, 0, -.4))).normalized()
    e0 = ring(c, ax, .012, 8, -.004); e1 = ring(c, ax, .012, 8, .012); bridge(e0, e1, 'gmask_can'); cap(e1, 'gmask_can')
# ---- head harness: two bands round the back, one over the crown -------------------------------------------------------------
C = V((0, .008, 1.655))
def onhead(dirv):
    h = outer(C, dirv, ('Head', 'Hair_buzz')); return h[0] + dirv * .003
def band(pts, w, m):
    vs = []
    for q, p in enumerate(pts):
        tg = (pts[min(q + 1, len(pts) - 1)] - pts[max(q - 1, 0)]).normalized(); nn = (p - C).normalized()
        side = tg.cross(nn).normalized() * w / 2
        vs.append((bm.verts.new(p + side), bm.verts.new(p - side)))
    for q in range(len(vs) - 1):
        f = bm.faces.new((vs[q][0], vs[q + 1][0], vs[q + 1][1], vs[q][1])); f.material_index = mi(m)
        f.normal_update()
        if f.normal.dot(f.calc_center_median() - C) < 0: f.normal_flip()
def sph(az, el): return V((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
# side ends start under the mask edge at the temples and jaw
upper = [onhead(sph(math.radians(68 + (292 - 68) * q / (NSTR * 2)), math.radians(16 + 14 * math.sin(math.pi * q / (NSTR * 2))))) for q in range(NSTR * 2 + 1)]
lower = [onhead(sph(math.radians(74 + (286 - 74) * q / (NSTR * 2)), math.radians(-30 + 8 * math.sin(math.pi * q / (NSTR * 2))))) for q in range(NSTR * 2 + 1)]
crown = [onhead(sph(0, math.radians(30 + (138 - 30) * q / NSTR))) for q in range(NSTR + 1)]
band(upper, .016, 'gmask_strap'); band(lower, .016, 'gmask_strap'); band(crown, .016, 'gmask_strap')
bmesh.ops.triangulate(bm, faces=bm.faces)
me = bpy.data.meshes.new('Gas_mask'); bm.to_mesh(me); bm.free()
COL = {'gmask_rubber': ('#1a1a1c', .7), 'gmask_ring': ('#2a2a2c', .5), 'gmask_lens': ('#5e6c6e', .15),
       'gmask_can': ('#38383a', .45), 'gmask_cap': ('#565658', .5), 'gmask_strap': ('#2a2a2c', .85)}
for n in sorted(MAT, key=MAT.get):
    m = bpy.data.materials.new(n); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    h = COL[n][0].lstrip('#'); bs.inputs['Base Color'].default_value = tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)) + (1,)
    bs.inputs['Roughness'].default_value = COL[n][1]; me.materials.append(m)
for p in me.polygons: p.use_smooth = True
me.set_sharp_from_angle(angle=math.radians(40))
ob = bpy.data.objects.new('Gas_mask', me); sc.collection.objects.link(ob); ob.parent = rig
ob.vertex_groups.new(name='head').add(list(range(len(me.vertices))), 1, 'REPLACE'); ob.modifiers.new('a', 'ARMATURE').object = rig
print('GASMASK', LV, sum(len(p.vertices) - 2 for p in me.polygons), 'tris')
bpy.ops.wm.save_as_mainfile(filepath=OUT)
