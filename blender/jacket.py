"""Marlowe - Canvas work jacket (Marksmanship 10), built on the final sweatshirt (Cam, 11 Dec 2026).

The 2D game's look: tan canvas (#8a7448), a corduroy collar, a dark centre front placket, two chest pockets.
A copy of Top_hoodie (same shape, rig and weights) with the kangaroo pocket removed, recoloured, plus:
  collar    a fold-down corduroy collar lying on the shoulders round the neck, open at the front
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
def make_mat(name, h, rough=0.92):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    h = h.lstrip("#"); rgb = [srgb_to_lin(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)]
    m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = 0.0; m.diffuse_color = (*rgb, 1); return m

CANVAS = make_mat("canvas", "#8a7448"); CANVAS2 = make_mat("canvas_band", "#7a6640")
CORD = make_mat("corduroy", "#5a3e24"); PLACK = make_mat("placket", "#5e4e2e")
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
# chest pockets with flaps
for cx in (-0.075, 0.075):
    xs = [cx - 0.036, cx - 0.012, cx + 0.012, cx + 0.036]
    zs = [1.335, 1.318, 1.29, 1.255, 1.235]
    G = [[hit_front(x, z) for x in xs] for z in zs]
    slab(G, 0.006, ["pocket_flap", "chest_pocket", "chest_pocket", "chest_pocket"], "pocket_flap")
# collar: the sweatshirt's neck rib becomes corduroy, and a fold-down band hugs the neckline just below it,
# open at the front with the points coming a little down the chest
for f in bm.faces:
    c = f.calc_center_median()
    if f.material_index == MI["canvas_band"] and c.z > 1.46 and abs(c.x) < 0.14:
        f.material_index = MI["corduroy"]
NECK = Vector((0, 0.02, 0))
cols = [math.radians(a) for a in list(range(-16, -181, -15)) + list(range(179, 15, -15))]
rows = [1.502, 1.488, 1.472]
G = []
for z in rows:
    r = []
    for a in cols:
        l, n = hit_radial(NECK, a, z)
        if l is None: l, n = Vector((0, 0, z)), Vector((0, 0, 1))
        r.append((l, n))
    G.append(r)
for k in (0, len(cols) - 1):                       # collar points
    l, n = G[-1][k]; G[-1][k] = (l + Vector((0, -0.006, -0.022)), n)
    l, n = G[-2][k]; G[-2][k] = (l + Vector((0, -0.003, -0.01)), n)
slab(G, 0.007, ["corduroy", "corduroy"], "corduroy")

bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = True
ob["slot"] = "body"; ob["item"] = "Canvas work jacket"; ob.hide_render = True
me.calc_loop_triangles(); print("Top_canvas_jacket", len(me.loop_triangles), "tris (sweatshirt", len(TOP.data.polygons), "faces)")
bpy.ops.wm.save_as_mainfile(filepath=OUT)
