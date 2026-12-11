"""Marlowe - Canvas work jacket (Marksmanship 10), built on the final sweatshirt (Cam, 11 Dec 2026).

Tan canvas, a brown corduroy collar (modelled from scratch), a dark centre front placket, two chest pockets.
A copy of Top_hoodie (same shape, rig and weights) with the kangaroo pocket removed, recoloured, plus:
  collar    a stand round the neck and a fold-down leaf over the shoulders, open at the front, corduroy texture
  placket   the closed front: a dark strip down the middle from the collar to the hem
  pockets   two chest pockets with flaps
Details are cast onto the jacket (rays) and take the nearest jacket vertex's weights.

Usage: python -I jacket.py "Marlowe player rigged.blend" out.blend
"""
import bpy, bmesh, sys, os, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
SRC, OUT = sys.argv[1], sys.argv[2]
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
TOP = bpy.data.objects["Top_hoodie"]

def srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
def make_mat(name, h, rough=0.92, tex=None):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    h = h.lstrip("#"); rgb = [srgb_to_lin(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)]
    m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = 0.0; m.diffuse_color = (*rgb, 1)
    if tex:
        im = m.node_tree.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(tex); im.image.pack()
        im.image.colorspace_settings.name = "sRGB"; m.node_tree.links.new(im.outputs["Color"], b.inputs["Base Color"])
    return m
def cord_png():
    """brown corduroy: soft raised wales, one per 8 px (the UVs put about 3 wales per cm round the collar)"""
    from PIL import Image
    path = os.path.join(os.path.dirname(os.path.abspath(OUT)), "corduroy.png")
    base = (107, 74, 46); W = 32; img = Image.new("RGB", (W, 8), base); px = img.load()
    for x in range(W):
        t = (x % 8) / 8; k = 0.72 + 0.4 * math.sin(math.pi * t) ** 0.7
        for y in range(8): px[x, y] = tuple(min(255, int(c * k)) for c in base)
    img.save(path); return path

CANVAS = make_mat("canvas", "#8a7448"); CANVAS2 = make_mat("canvas_band", "#7a6640")
CORD = make_mat("corduroy", "#6b4a2e", tex=cord_png()); PLACK = make_mat("placket", "#5e4e2e")
POCK = make_mat("chest_pocket", "#7a6640"); FLAP = make_mat("pocket_flap", "#5e4e2e")

ob = TOP.copy(); ob.data = TOP.data.copy(); ob.name = ob.data.name = "Top_canvas_jacket"
sc.collection.objects.link(ob)
me = ob.data
for i, m in enumerate(me.materials):
    me.materials[i] = CANVAS if m.name == "hoodie" else CANVAS2
for m in (CORD, PLACK, POCK, FLAP):
    me.materials.append(m)
MI = {m.name: i for i, m in enumerate(me.materials)}

bm = bmesh.new(); bm.from_mesh(me)
# remove the sweatshirt's kangaroo pocket (band-coloured faces on the belly, front, away from the hem)
pocket = [f for f in bm.faces if f.material_index == MI["canvas_band"]
          and (lambda c: abs(c.x) < 0.16 and 1.0 < c.z < 1.25 and c.y < -0.07)(f.calc_center_median())]
bmesh.ops.delete(bm, geom=pocket, context="FACES")
loose = [v for v in bm.verts if not v.link_faces]
bmesh.ops.delete(bm, geom=loose, context="VERTS")
bm.to_mesh(me); bm.free()
print("removed pocket faces:", len(pocket))

T = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
kd = KDTree(len(me.vertices))
for v in me.vertices: kd.insert(v.co, v.index)
kd.balance()
W = {v.index: {g.group: g.weight for g in v.groups} for v in me.vertices}

bm = bmesh.new(); bm.from_mesh(me); dl = bm.verts.layers.deform.verify()
def nv(p):
    v = bm.verts.new(p); _, idx, _ = kd.find(p)
    for g, w in W[idx].items(): v[dl][g] = w
    return v
def hit_front(x, z):
    loc, n, _, _ = T.ray_cast(Vector((x, -1.0, z)), Vector((0, 1, 0)), 2.0)
    return loc, n
def hit_radial(c, a, z, rmax=0.105):
    """round the neck: horizontal ray out from the neck axis; where that runs far out over the sloping
    shoulder, drop onto the shoulder from above at rmax instead (keeps the collar close to the neck)"""
    d = Vector((math.sin(a), -math.cos(a), 0)); o = Vector((c.x, c.y, z))
    loc, n, _, dist = T.ray_cast(o, d, 0.4)
    if loc is None or dist > rmax:
        p = o + d * rmax
        loc, n, _, _ = T.ray_cast(p + Vector((0, 0, 0.15)), Vector((0, 0, -1)), 0.4)
    return loc, n
def slab(G, off, rowmats, edge):
    """G: rows of (loc, normal); builds a raised slab with closed edges"""
    NR, NC = len(G) - 1, len(G[0]) - 1
    out = [[nv(l + n * off) for l, n in r] for r in G]
    base = [[nv(l + n * 0.0012) for l, n in r] for r in G]
    for r in range(NR):
        for c in range(NC):
            bm.faces.new((out[r][c], out[r][c + 1], out[r + 1][c + 1], out[r + 1][c])).material_index = MI[rowmats[r]]
    ring = [(0, c) for c in range(NC + 1)] + [(r, NC) for r in range(1, NR + 1)] + \
           [(NR, c) for c in range(NC - 1, -1, -1)] + [(r, 0) for r in range(NR - 1, 0, -1)]
    for i in range(len(ring)):
        (r0, c0), (r1, c1) = ring[i], ring[(i + 1) % len(ring)]
        bm.faces.new((out[r0][c0], out[r1][c1], base[r1][c1], base[r0][c0])).material_index = MI[edge]

# placket: centre front, collar to hem
ZS = [1.455, 1.38, 1.28, 1.18, 1.08, 1.0, 0.95]
G = [[hit_front(x, z) for x in (-0.013, 0.013)] for z in ZS]
slab(G, 0.004, ["placket"] * (len(ZS) - 1), "placket")
# chest pockets: true rectangles on a flat plane fitted to the chest (Cam: the cast-on pocket followed the
# sweatshirt's bumps and came out jagged). The plane sits just in front of the most forward point under the
# pocket, and the pocket's sides run back into the jacket, so it never floats or clips.
def flat_box(x0, x1, z0, z1, flap, gap=0.004):
    S = [hit_front(x0 + (x1 - x0) * i / 4, z0 + (z1 - z0) * k / 4) for i in range(5) for k in range(5)]
    S = [(l, n) for l, n in S if l is not None]
    n = sum((nn for _, nn in S), Vector()).normalized()
    c = sum((l for l, _ in S), Vector()) / len(S)
    d = max((l - c).dot(n) for l, _ in S) + gap
    def on_plane(x, z):
        l, _ = hit_front(x, z); return l - n * ((l - c).dot(n) - d)
    zf = z1 - (z1 - z0) * flap
    rows = [z1, zf, z0]
    F = [[nv(on_plane(x, z)) for x in (x0, x1)] for z in rows]
    B = [[nv(on_plane(x, z) - n * (d + 0.012)) for x in (x0, x1)] for z in rows]
    for r, m in ((0, "pocket_flap"), (1, "chest_pocket")):
        bm.faces.new((F[r][0], F[r][1], F[r + 1][1], F[r + 1][0])).material_index = MI[m]
    ring = [(0, 0), (0, 1), (1, 1), (2, 1), (2, 0), (1, 0)]
    for k in range(len(ring)):
        (r0, c0), (r1, c1) = ring[k], ring[(k + 1) % len(ring)]
        m = "pocket_flap" if max(r0, r1) <= 1 and min(r0, r1) == 0 else "chest_pocket"
        bm.faces.new((F[r0][c0], F[r1][c1], B[r1][c1], B[r0][c0])).material_index = MI[m]
for cx in (-0.075, 0.075):
    flat_box(cx - 0.036, cx + 0.036, 1.235, 1.335, 0.25)

# collar (Cam, 11 Dec 2026: made from scratch, brown corduroy). A modelled shirt-style collar, not cast onto the
# jacket: a stand that rises 2.4 cm round the neck from the jacket's neckline, and a leaf that folds over it and
# lies out and down 4.2 cm over the shoulders, open at the front where the leaf ends in two points. Every leaf point
# is then held at least 6 mm above the jacket and every stand point clear of the neck, so nothing clips.
# Corduroy: a striped texture whose wales run across the collar (UVs follow the collar round).
HT = BVHTree.FromPolygons([v.co for v in bpy.data.objects["Head"].data.vertices],
                          [tuple(p.vertices) for p in bpy.data.objects["Head"].data.polygons])
RIB = [v.co for v in bm.verts if v.co.z > 1.49 and abs(v.co.x) < 0.2 and abs(v.co.y) < 0.2]
NC = Vector((sum(p.x for p in RIB) / len(RIB), sum(p.y for p in RIB) / len(RIB), 0))
# Cam: a narrower collar. The jacket's neckline is drawn in 1.6 cm toward the neck first (fading out over the
# shoulders and upper chest, never closer than 5 mm to the neck), so the collar that sits on it is narrower too.
def sstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
for v in bm.verts:
    q = Vector((v.co.x - NC.x, v.co.y - NC.y, 0)); r = q.length
    if r < 1e-4 or v.co.z < 1.43 or r > 0.15:
        continue
    w = sstep(1.43, 1.49, v.co.z) * (1 - sstep(0.10, 0.15, r))
    d = q / r; loc, _, _, dist = HT.ray_cast(Vector((NC.x, NC.y, v.co.z)), d, 0.3)
    rmin = (dist + 0.005) if loc is not None else 0.05
    nr = max(rmin, r - 0.016 * w) if r > rmin else r
    v.co.x, v.co.y = NC.x + d.x * nr, NC.y + d.y * nr
bm.normal_update()
T = BVHTree.FromBMesh(bm)
RIB = [v.co for v in bm.verts if v.co.z > 1.49 and abs(v.co.x) < 0.2 and abs(v.co.y) < 0.2]
def rib_at(a):
    d = Vector((math.sin(a), -math.cos(a), 0))
    sec = [p for p in RIB if (Vector((p.x, p.y, 0)) - NC).normalized().dot(d) > math.cos(math.radians(22))] or RIB
    return max((Vector((p.x, p.y, 0)) - NC).dot(d) for p in sec), max(p.z for p in sec)
ANG = [math.radians(a) for a in range(22, 339, 12)]
RR = [rib_at(a) for a in ANG]
rr = [r for r, _ in RR]; zz = [z for _, z in RR]
for _ in range(4):                                   # a smooth neckline, no single sample sticks out
    rr = [rr[0]] + [(rr[k - 1] + 2 * rr[k] + rr[k + 1]) / 4 for k in range(1, len(rr) - 1)] + [rr[-1]]
    zz = [zz[0]] + [(zz[k - 1] + 2 * zz[k] + zz[k + 1]) / 4 for k in range(1, len(zz) - 1)] + [zz[-1]]
def jacket_z(p):
    loc, _, _, _ = T.ray_cast(p + Vector((0, 0, 0.25)), Vector((0, 0, -1)), 0.6)
    return loc.z if loc else -9
def clear_neck(p, d, gap=0.005):
    loc, _, _, dist = HT.ray_cast(Vector((NC.x, NC.y, p.z)), d, 0.3)
    r = (Vector((p.x, p.y, 0)) - NC).length
    return p if loc is None or dist + gap <= r else Vector((NC.x, NC.y, p.z)) + d * (dist + gap)
STAND, LEAF = 0.018, 0.038
def neck_r(d, z):
    """distance from the neck axis to the neck surface at height z (the jacket's neckline if no neck is hit)"""
    loc, _, _, dist = HT.ray_cast(Vector((NC.x, NC.y, z)), d, 0.3)
    return dist if loc is not None else 0.06
rows = {k: [] for k in ("sb", "st", "lm", "lo", "lo2")}
n = len(ANG)
for k, a in enumerate(ANG):
    d = Vector((math.sin(a), -math.cos(a), 0)); z0 = zz[k] - 0.004
    end = 1.0 if k in (0, n - 1) else 0.0
    # Cam: the inside of the collar sits close to the neck (6-7 mm off it), not out at the jacket's neckline
    nb, nt = neck_r(d, z0), neck_r(d, z0 + STAND)
    r = min(rr[k] + 0.003, nb + 0.005)
    sb = NC + d * r + Vector((0, 0, z0))
    st = NC + d * (nt + 0.004) + Vector((0, 0, z0 + STAND))
    # the fold passes just over the jacket's own neckline rib, then the leaf drapes 1.8 cm past it (Cam: smaller)
    lm = NC + d * (rr[k] + 0.004) + Vector((0, 0, zz[k] + 0.009))
    lo = NC + d * (rr[k] + 0.018) + Vector((0, 0, z0 - 0.018 - 0.008 * end))   # drapes down; lifted back to the jacket below if needed
    # Cam: at the back the leaf's bottom edge stood off the jacket; it is brought 50% of the way in to the back
    back = sstep(0.0, 0.5, -math.cos(a))             # 0 at the sides, 1 at the centre back
    if back > 0:
        hit = T.ray_cast(Vector((NC.x, NC.y, lo.z)), d, 0.4)
        if hit[0] is not None:
            jr = hit[3]; cur = (Vector((lo.x, lo.y, 0)) - NC).length
            if cur > jr:
                nr = max(jr + 0.004, cur - (cur - jr) * 0.5 * back)
                lo = NC + d * nr + Vector((0, 0, lo.z))
    if end:                                          # the collar points reach forward and down the chest
        lo += Vector((0, -0.008, -0.008))
    for key, p in (("lm", lm), ("lo", lo)):
        z = jacket_z(p)
        if p.z < z + 0.006: p.z = z + 0.006
    # Cam: at the back the leaf's lower edge stood off the jacket; there it comes in to half its gap (min 3 mm)
    wb = sstep(70, 130, abs(math.degrees(math.atan2(math.sin(a), -math.cos(a)))))
    if wb > 0:
        near, _, _, gap = T.find_nearest(lo)
        if near is not None and gap > 0.003:
            lo = near + (lo - near).normalized() * max(0.003, gap * (1 - 0.5 * wb))
    lo2 = lo - Vector((0, 0, 0.005))                 # the leaf's edge thickness
    rows["sb"].append(sb); rows["st"].append(st); rows["lm"].append(lm); rows["lo"].append(lo); rows["lo2"].append(lo2)
uvl = bm.loops.layers.uv.verify()
V = {key: [nv(p) for p in pts] for key, pts in rows.items()}
arc = [0.0]
for k in range(1, n):
    arc.append(arc[-1] + (rows["lo"][k] - rows["lo"][k - 1]).length)
VCOORD = {"sb": 0.0, "st": 0.3, "lm": 0.55, "lo": 1.0, "lo2": 1.05}
def quad(a, b, ka, kb):
    """face between row a and row b, from column ka to kb; corduroy wales run across (u along the collar)"""
    f = bm.faces.new((V[a][ka], V[a][kb], V[b][kb], V[b][ka])); f.material_index = MI["corduroy"]
    for loop in f.loops:
        for key, vs in V.items():
            if loop.vert in vs:
                kk = vs.index(loop.vert); loop[uvl].uv = (arc[kk] * 120.0, VCOORD[key]); break
for k in range(n - 1):
    quad("sb", "st", k, k + 1)       # stand
    quad("st", "lm", k, k + 1)       # fold
    quad("lm", "lo", k, k + 1)       # leaf
    quad("lo", "lo2", k, k + 1)      # leaf edge
for k in (0, n - 1):                 # close the two front ends
    f = bm.faces.new((V["sb"][k], V["st"][k], V["lm"][k], V["lo"][k], V["lo2"][k])); f.material_index = MI["corduroy"]

# clipping pass (Cam): every collar point is pushed out of the neck (4 mm gap), and any jacket point that sits
# above the collar is pulled down under it (3 mm), so neither shows through the other
cfaces = [f for f in bm.faces if f.material_index == MI["corduroy"]]
cverts = {v for f in cfaces for v in f.verts}
for v in cverts:
    p = v.co; o = Vector((NC.x, NC.y, p.z)); q = Vector((p.x - o.x, p.y - o.y, 0)); r = q.length
    if r < 1e-4: continue
    d = q / r
    loc, _, _, dist = HT.ray_cast(o, d, 0.3)
    if loc is not None and dist + 0.004 > r:
        v.co = o + d * (dist + 0.004) + Vector((0, 0, p.z - o.z))
bm.normal_update()
cbvh = BVHTree.FromPolygons([v.co for v in bm.verts], [tuple(v.index for v in f.verts) for f in cfaces]) if bm.verts.index_update() is None else None
for v in bm.verts:
    if v in cverts or not v.link_faces: continue
    loc, _, _, dist = cbvh.ray_cast(v.co + Vector((0, 0, 0.0005)), Vector((0, 0, -1)), 0.04)
    if loc is not None:
        v.co.z = loc.z - 0.003
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = True
ob["slot"] = "body"; ob["item"] = "Canvas work jacket"; ob.hide_render = True
me.calc_loop_triangles(); print("Top_canvas_jacket", len(me.loop_triangles), "tris (sweatshirt", len(TOP.data.polygons), "faces)")
bpy.ops.wm.save_as_mainfile(filepath=OUT)
