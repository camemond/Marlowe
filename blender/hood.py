"""Marlowe - Hoodie (Ida's racks, 11 Dec 2026), after the 2D one: the hood lies down on the upper back, two white
drawstrings hang at the front, the kangaroo pocket stays.

Built from scratch on the base sweatshirt (which stays the body of the hoodie): Hoodie_hood is one piece worn with it.
  hood       a soft fold round the back of the neck: it starts on the neckline (6 mm off the neck), rolls up 2-4.5 cm
             and over, and its body drapes down onto the upper back (16 cm at the centre back, a few cm at the sides),
             12 mm off the sweatshirt; open at the front, where it thins out into the neckline. 20 columns x 5 rows.
  strings    two flat cords from the neckline down the chest (15 cm), with darker tips
Weights from the nearest sweatshirt point. Materials: hoodie / hood_in (the hood's inside) / hood_string.
Usage: python -I hood.py "Marlowe player rigged.blend" out.blend
"""
import bpy, bmesh, sys, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
SRC, OUT = sys.argv[1], sys.argv[2]
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
TOP = bpy.data.objects["Top_hoodie"]; HEAD = bpy.data.objects["Head"]; RIG = TOP.parent
def srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
def make_mat(name, h, rough=0.95):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    h = h.lstrip("#"); rgb = [srgb_to_lin(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)]
    m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough; m.diffuse_color = (*rgb, 1)
    return m
HOOD = bpy.data.materials["hoodie"]; INSIDE = make_mat("hood_in", "#3f472f"); STR = make_mat("hood_string", "#e8e4dc"); TIP = make_mat("hood_tip", "#3a3a3a", 0.5)
TV = [v.co.copy() for v in TOP.data.vertices]
T = BVHTree.FromPolygons(TV, [tuple(p.vertices) for p in TOP.data.polygons])
HT = BVHTree.FromPolygons([v.co for v in HEAD.data.vertices], [tuple(p.vertices) for p in HEAD.data.polygons])
kd = KDTree(len(TV))
for i, p in enumerate(TV): kd.insert(p, i)
kd.balance()
W = {v.index: {TOP.vertex_groups[g.group].name: g.weight for g in v.groups} for v in TOP.data.vertices}
RIB = [p for p in TV if p.z > 1.47 and abs(p.x) < 0.2 and abs(p.y) < 0.2]
NC = Vector((sum(p.x for p in RIB) / len(RIB), sum(p.y for p in RIB) / len(RIB), 0)); Z0 = max(p.z for p in RIB) - 0.012
def neck_r(d, z):
    loc, _, _, dist = HT.ray_cast(Vector((NC.x, NC.y, z)), d, 0.3); return dist if loc is not None else 0.06
def shirt_r(d, z):
    """outermost shirt surface along d at height z (ray from outside in)"""
    o = Vector((NC.x, NC.y, z)) + d * 0.5
    loc, _, _, dist = T.ray_cast(o, -d, 0.5); return 0.5 - dist if loc is not None else None
def sstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)

ob = bpy.data.objects.new("Hoodie_hood", bpy.data.meshes.new("Hoodie_hood")); sc.collection.objects.link(ob)
for m in (HOOD, INSIDE, STR, TIP): ob.data.materials.append(m)
bm = bmesh.new(); dl = bm.verts.layers.deform.verify()
for g in TOP.vertex_groups: ob.vertex_groups.new(name=g.name)
GI = {g.name: g.index for g in ob.vertex_groups}
def nv(p):
    v = bm.verts.new(p); _, i, _ = kd.find(p)
    for name, w in W[i].items(): v[dl][GI[name]] = w
    return v
# the hood: columns round the neck from the front-left (25 deg) round the back to the front-right (335 deg)
ANG = [math.radians(25 + 310 * k / 19) for k in range(20)]
cols = []
for a in ANG:
    d = Vector((math.sin(a), -math.cos(a), 0)); back = (1 - math.cos(a)) / 2
    edge = sstep(0.0, 0.25, min(a, 2 * math.pi - a) / math.pi)     # thins out into the neckline at the front ends
    h = (0.015 + 0.03 * back) * edge; drop = 0.13 * back ** 2 * edge; th = 0.006 + 0.022 * back * edge
    rn = neck_r(d, Z0) + 0.006
    def rs(z, add):
        r = shirt_r(d, z); r = rn if r is None else min(r, rn + 0.09); return max(r, rn) + add
    r1 = max(rn + 0.012 * edge, rs(Z0 + h * 0.6, 0.006))
    pts = [NC + d * rn + Vector((0, 0, Z0)),                                    # on the neckline
           NC + d * r1 + Vector((0, 0, Z0 + h * 0.8)),                          # rising
           NC + d * (r1 + th) + Vector((0, 0, Z0 + h)),                         # the rolled top
           NC + d * rs(Z0 - drop * 0.4, th) + Vector((0, 0, Z0 - drop * 0.4)),
           NC + d * rs(Z0 - drop, 0.008 + 0.006 * back) + Vector((0, 0, Z0 - drop))]   # lying on the upper back
    cols.append([nv(p) for p in pts])
for k in range(len(cols) - 1):
    for r in range(4):
        f = bm.faces.new((cols[k][r], cols[k + 1][r], cols[k + 1][r + 1], cols[k][r + 1])); f.material_index = 0 if r >= 1 else 1
# the drawstrings: flat cords cast down the front from the neckline, with darker tips
def hit_front(x, z):
    loc, n, _, _ = T.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)), 2.0); return loc, n
for x0 in (-0.03, 0.03):
    zs = [1.475 - 0.03 * k for k in range(6)]
    rows = []
    for j, z in enumerate(zs):
        x = x0 * (1 + 0.15 * j / 5)
        L = [hit_front(x + dx, z) for dx in (-0.0028, 0.0028)]
        if any(l is None for l, _ in L): break
        rows.append([nv(l + n * 0.004) for l, n in L])
    for j in range(len(rows) - 1):
        bm.faces.new((rows[j][0], rows[j][1], rows[j + 1][1], rows[j + 1][0])).material_index = 3 if j == len(rows) - 2 else 2
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
for f in bm.faces:                       # every face points away from the neck axis (outside of the hood shows)
    c = f.calc_center_median(); out = Vector((c.x - NC.x, c.y - NC.y, 0))
    if f.material_index >= 2: out = Vector((0, -1, 0))
    if f.normal.dot(out) < 0: f.normal_flip()
bm.to_mesh(ob.data); bm.free()
for p in ob.data.polygons: p.use_smooth = True
ob.parent = RIG; md = ob.modifiers.new("Armature", "ARMATURE"); md.object = RIG
ob["slot"] = "top"; ob.hide_render = True
ob.data.calc_loop_triangles(); print("Hoodie_hood", len(ob.data.loop_triangles), "tris")
bpy.ops.wm.save_as_mainfile(filepath=OUT)
