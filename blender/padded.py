"""Marlowe - Padded jacket (Marksmanship 30 + Defence 30), 11 Dec 2026. Matches the padded pants.

A copy of the final sweatshirt (same shape, rig and weights), kangaroo pocket removed, puffed out 1.2 cm, in the
padded pants' dark green with the same horizontal quilt channels (6 cm apart; rings round the sleeves). A quilted
stand-up collar round the neck (inside 11 mm off the neck, so it clears it in every pose), a dark zip strip down the front, darker cuffs and hem.
Worn instead of the sweatshirt (the 3D test hides Top_hoodie).
Usage: python -I padded.py "Marlowe player rigged.blend" out.blend
"""
import bpy, bmesh, sys, os, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
SRC, OUT = sys.argv[1], sys.argv[2]
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
TOP = bpy.data.objects["Top_hoodie"]; HEAD = bpy.data.objects["Head"]
HERE = os.path.dirname(os.path.abspath(OUT))
def srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
def hexrgb(h):
    h = h.lstrip("#"); return [int(h[i:i + 2], 16) for i in (0, 2, 4)]
def make_mat(name, h, rough=0.92, tex=None):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    rgb = [srgb_to_lin(c / 255) for c in hexrgb(h)]
    m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = 0.0; m.diffuse_color = (*rgb, 1)
    if tex:
        im = m.node_tree.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(tex); im.image.pack()
        im.image.colorspace_settings.name = "sRGB"; m.node_tree.links.new(im.outputs["Color"], b.inputs["Base Color"])
    return m
def quilt_png(path, base):
    """the padded pants' quilt: a dark stitch line every 6 cm, each channel lighter in the middle"""
    from PIL import Image
    b = hexrgb(base); W = 64; img = Image.new("RGB", (W, W), tuple(b)); px = img.load()
    for y in range(W):
        k = 0.55 if y in (0, 1, W - 1) else 0.86 + 0.24 * math.sin(math.pi * y / W)
        for x in range(W): px[x, y] = tuple(min(255, int(c * k)) for c in b)
    img.save(path); return path

Q = make_mat("padj", "#2e3a2e", tex=quilt_png(os.path.join(HERE, "padj_quilt.png"), "#2e3a2e"))
RIB = make_mat("padj_band", "#1e281e"); ZIP = make_mat("padj_zip", "#151a15", 0.6)
ob = TOP.copy(); ob.data = TOP.data.copy(); ob.name = ob.data.name = "Top_padded_jacket"
sc.collection.objects.link(ob); me = ob.data
for i, m in enumerate(me.materials): me.materials[i] = Q if m.name == "hoodie" else RIB
me.materials.append(ZIP)
MI = {m.name: i for i, m in enumerate(me.materials)}
bm = bmesh.new(); bm.from_mesh(me)
pk = [f for f in bm.faces if f.material_index == MI["padj_band"]
      and (lambda c: abs(c.x) < 0.16 and 1.0 < c.z < 1.25 and c.y < -0.07)(f.calc_center_median())]
bmesh.ops.delete(bm, geom=pk, context="FACES")
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
bm.normal_update()
HT = BVHTree.FromPolygons([v.co for v in HEAD.data.vertices], [tuple(p.vertices) for p in HEAD.data.polygons])
NC = Vector((0, 0.02, 0))
def neck_r(d, z):
    loc, _, _, dist = HT.ray_cast(Vector((NC.x, NC.y, z)), d, 0.3)
    return dist if loc is not None else 0.06
# puff: 1.2 cm out (less near the neck so it doesn't close on the throat)
for v in bm.verts:
    near_neck = max(0.0, min(1.0, (v.co.z - 1.44) / 0.06)) * (1.0 if abs(v.co.x) < 0.12 else 0.0)
    v.co += v.normal * (0.012 * (1 - 0.7 * near_neck))
# quilt UVs: channels run round the body (v = height) and round the sleeves (v = distance along the arm)
uvl = bm.loops.layers.uv.verify()
for f in bm.faces:
    c = f.calc_center_median(); sleeve = abs(c.x) > 0.22 and c.z > 1.25
    for l in f.loops:
        co = l.vert.co
        if sleeve: u, v = math.atan2(co.y, co.z - 1.41) * 0.08, abs(co.x)
        else: u, v = math.atan2(co.x, -co.y) * 0.15, co.z
        l[uvl].uv = (u / 0.06, v / 0.06)
bm.verts.index_update()
T = BVHTree.FromBMesh(bm)
kd = KDTree(len(bm.verts))
for v in bm.verts: kd.insert(v.co, v.index)
kd.balance()
dl = bm.verts.layers.deform.verify()
WT = {v.index: dict(v[dl].items()) for v in bm.verts}
def nv(p):
    v = bm.verts.new(p); _, i, _ = kd.find(p)
    for g, w in WT[i].items(): v[dl][g] = w
    return v
def hit_front(x, z):
    loc, n, _, _ = T.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)), 2.0); return loc, n
# zip strip down the front
zs = [1.47 - 0.0225 * i for i in range(25)]   # dense, so the puffed panels never cover the zip
G = [[hit_front(x, z) for x in (-0.009, 0.009)] for z in zs]
out = [[nv(l + n * 0.004) for l, n in row] for row in G]; base = [[nv(l - n * 0.002) for l, n in row] for row in G]
for r in range(len(zs) - 1):
    bm.faces.new((out[r][0], out[r][1], out[r + 1][1], out[r + 1][0])).material_index = MI["padj_zip"]
for c in (0, 1):
    for r in range(len(zs) - 1):
        bm.faces.new((out[r][c], out[r + 1][c], base[r + 1][c], base[r][c])).material_index = MI["padj_zip"]
# stand-up collar: a quilted ring from the neckline up 5 cm, its inside 6 mm off the neck, 1.2 cm thick
RIBV = [v.co for v in bm.verts if v.co.z > 1.47 and abs(v.co.x) < 0.2 and abs(v.co.y) < 0.2]
z0 = sum(p.z for p in RIBV) / len(RIBV) - 0.01
ANG = [2 * math.pi * k / 20 for k in range(20)]
rows = []
for dz in (0.0, 0.025, 0.05):
    inner, outer = [], []
    for a in ANG:
        d = Vector((math.sin(a), -math.cos(a), 0)); z = z0 + dz
        r = neck_r(d, z) + 0.011
        inner.append(nv(NC + d * r + Vector((0, 0, z))))
        outer.append(nv(NC + d * (r + 0.012 - 0.003 * (dz / 0.05)) + Vector((0, 0, z))))
    rows.append((inner, outer))
for k in range(20):
    k2 = (k + 1) % 20
    for r in range(2):
        for side in (0, 1):
            a, b = rows[r][side], rows[r + 1][side]
            f = bm.faces.new((a[k], a[k2], b[k2], b[k])); f.material_index = MI["padj"] if r == 0 else MI["padj_band"]
    bm.faces.new((rows[2][0][k], rows[2][0][k2], rows[2][1][k2], rows[2][1][k])).material_index = MI["padj_band"]   # top edge
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = True
ob["slot"] = "body"; ob["item"] = "Padded jacket"; ob.hide_render = True
me.calc_loop_triangles(); print("Top_padded_jacket", len(me.loop_triangles), "tris")
bpy.ops.wm.save_as_mainfile(filepath=OUT)
