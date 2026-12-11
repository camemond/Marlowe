"""Marlowe - Marksmanship pants (Cam, 11 Dec 2026), built on the final jeans.

Each pair is a copy of Bottom_jeans (same shape, rig and weights) with its own cloth and details:
  Pants_cargo   (Marks 1)   olive, a deep cargo pocket with a flap on each outer thigh
  Pants_ripstop (Marks 10)  grey ripstop (fine grid weave texture), a smaller pocket on each thigh
  Pants_dk      (Marks 20)  tan canvas work pants, a second layer over each knee with stitched edges
  Pants_padded  (Marks 30)  dark green quilted pants: horizontal quilt channels (texture), a little fuller
Details are cast onto the pants surface (rays out from the leg axis) and take the nearest pants vertex's weights.
Colours follow the 2D game's MPANTS.

Usage: python -I pants.py "Marlowe player rigged.blend" out.blend
"""
import bpy, bmesh, sys, os, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
SRC, OUT = sys.argv[1], sys.argv[2]
bpy.ops.wm.open_mainfile(filepath=SRC)
HERE = os.path.dirname(os.path.abspath(OUT))
sc = bpy.context.scene
JEANS = bpy.data.objects["Bottom_jeans"]

def srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
def hexrgb(h):
    h = h.lstrip("#"); return [int(h[i:i + 2], 16) for i in (0, 2, 4)]
def make_mat(name, hexcol, rough=0.92, tex=None):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    rgb = [srgb_to_lin(c / 255) for c in hexrgb(hexcol)]
    m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = 0.0
    if tex:
        im = nt.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(tex); im.image.pack()
        im.image.colorspace_settings.name = "sRGB"
        nt.links.new(im.outputs["Color"], b.inputs["Base Color"])
    m.diffuse_color = (*rgb, 1)
    return m

# ---- textures
from PIL import Image
def ripstop_png(path, base):
    """fine grid weave: lighter threads every 1 cm (64 px = 4 cm)"""
    b = hexrgb(base); W = 64; img = Image.new("RGB", (W, W), tuple(b)); px = img.load()
    for y in range(W):
        for x in range(W):
            line = (x % 16 in (0, 1)) or (y % 16 in (0, 1))
            k = 1.12 if line else (0.97 if (x // 2 + y // 2) % 2 else 1.0)
            px[x, y] = tuple(min(255, int(c * k)) for c in b)
    img.save(path); return path
def quilt_png(path, base):
    """horizontal quilt channels, one every 6 cm: dark stitch line, each channel lighter in the middle (puffed)"""
    b = hexrgb(base); W = 64; img = Image.new("RGB", (W, W), tuple(b)); px = img.load()
    for y in range(W):
        t = y / W
        k = 0.55 if y in (0, 1, W - 1) else 0.86 + 0.24 * math.sin(math.pi * t)
        for x in range(W):
            px[x, y] = tuple(min(255, int(c * k)) for c in b)
    img.save(path); return path
def box_uv(ob, scale):
    me = ob.data; uv = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        n = p.normal; ax = max(range(2), key=lambda i: abs(n[i])) if abs(n.z) < 0.8 else 2
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            u, v = [(co.y, co.z), (co.x, co.z), (co.x, co.y)][ax]
            uv.data[li].uv = (u * scale, v * scale)

# ---- leg axis in the rest (T) pose
AX = {1: [(Vector((0.095, 0, 0.94))), Vector((0.10, -0.012, 0.52)), Vector((0.105, 0.01, 0.10))]}
AX[-1] = [Vector((-p.x, p.y, p.z)) for p in AX[1]]
def axis(sx, z):
    h, k, a = AX[sx]
    if z >= k.z: t = (z - k.z) / (h.z - k.z); return k.lerp(h, t)
    t = (z - a.z) / (k.z - a.z); return a.lerp(k, t)

def make_pair(name, mats, base_mat, seam_mat):
    ob = JEANS.copy(); ob.data = JEANS.data.copy(); ob.name = ob.data.name = name
    sc.collection.objects.link(ob)
    for i, m in enumerate(ob.data.materials):
        ob.data.materials[i] = base_mat if m.name == "jeans" else seam_mat
    for m in mats:
        if m.name not in ob.data.materials:
            ob.data.materials.append(m)
    return ob

def add_patches(ob, patches):
    """patches: list of (sx, z0, z1, a0, a1, off, NR rows of material names (top row first), NA)
    angles: 0 = front of the leg, 90 = outer side"""
    me = ob.data
    T = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    kd = KDTree(len(me.vertices))
    for v in me.vertices: kd.insert(v.co, v.index)
    kd.balance()
    bm = bmesh.new(); bm.from_mesh(me)
    dl = bm.verts.layers.deform.verify()
    mat_i = {m.name: i for i, m in enumerate(me.materials)}
    src_w = {v.index: {g.group: g.weight for g in v.groups} for v in me.vertices}
    def nv(p):
        v = bm.verts.new(p); _, idx, _ = kd.find(p)
        for g, w in src_w[idx].items(): v[dl][g] = w
        return v
    for sx, z0, z1, a0, a1, off, rowmats, NA in patches:
        NR = len(rowmats)
        top, bot = [], []
        G = []
        for r in range(NR + 1):
            z = z1 + (z0 - z1) * r / NR
            row = []
            for c in range(NA + 1):
                a = math.radians(a0 + (a1 - a0) * c / NA)
                o = axis(sx, z); d = Vector((sx * math.sin(a), -math.cos(a), 0))
                hit = T.ray_cast(o, d, 0.3)
                loc, n = (hit[0], hit[1]) if hit[0] else (o + d * 0.08, d)
                row.append((loc, n))
            G.append(row)
        outer = [[nv(loc + n * off) for loc, n in row] for row in G]
        base = [[nv(loc + n * 0.0015) for loc, n in row] for row in G]
        for r in range(NR):
            for c in range(NA):
                f = bm.faces.new((outer[r][c], outer[r][c + 1], outer[r + 1][c + 1], outer[r + 1][c]))
                f.material_index = mat_i[rowmats[r]]
        edge = rowmats[-1] if not rowmats[-1].endswith("stitch") else rowmats[1]
        ring = [(0, c) for c in range(NA + 1)] + [(r, NA) for r in range(1, NR + 1)] + \
               [(NR, c) for c in range(NA - 1, -1, -1)] + [(r, 0) for r in range(NR - 1, 0, -1)]
        for i in range(len(ring)):
            (r0, c0), (r1, c1) = ring[i], ring[(i + 1) % len(ring)]
            f = bm.faces.new((outer[r0][c0], outer[r1][c1], base[r1][c1], base[r0][c0]))
            f.material_index = mat_i[edge]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True

def inflate(ob, d):
    me = ob.data
    for v in me.vertices:
        if v.co.z < 0.86: v.co += v.normal * d
    me.update()

def knee_layer(ob, thick=0.0025, z_bot=0.43, z_top=0.79, tilt=0.45, half=72):
    """Double-knee layer (Cam, 11 Dec 2026, from his reference photo): a thin second layer over the whole front of each
    leg, from just under the front pocket down to just below the knee. The top edge rises toward the outer side.
    Made from the pants' own faces: the region is cut out with planes, copied and lifted 2.5 mm, and its edge closed
    with a dark stitched rim, so it sits flush with no gaps or flicker."""
    me = ob.data
    bm = bmesh.new(); bm.from_mesh(me)
    for sx in (1, -1):
        a = axis(sx, 0.6)
        cuts = [(Vector((0, 0, z_bot)), Vector((0, 0, 1))),
                (Vector((a.x, 0, z_top)), Vector((-sx * tilt, 0, 1)).normalized())]
        for ang in (-half, half):
            r = math.radians(ang); d = Vector((sx * math.sin(r), -math.cos(r), 0))
            cuts.append((a, d.cross(Vector((0, 0, 1))).normalized()))
        for co, no in cuts:
            # cut only this leg's faces around the panel, so the rest of the pants keeps its triangle count
            fs = [f for f in bm.faces if (lambda c: c.x * sx > 0.01 and z_bot - 0.03 < c.z < z_top + 0.07
                  and math.degrees(math.atan2(sx * (c.x - axis(sx, c.z).x), -(c.y - axis(sx, c.z).y))) < half + 25
                  and math.degrees(math.atan2(sx * (c.x - axis(sx, c.z).x), -(c.y - axis(sx, c.z).y))) > -half - 25)(f.calc_center_median())]
            es = list({e for f in fs for e in f.edges}); vs = list({v for f in fs for v in f.verts})
            bmesh.ops.bisect_plane(bm, geom=vs + es + fs, plane_co=co, plane_no=no, dist=1e-5)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.faces.ensure_lookup_table()
    def inside(c):
        for sx in (1, -1):
            if c.x * sx < 0.02: continue
            ax = axis(sx, c.z)
            if c.z < z_bot or c.z > z_top + sx * tilt * (c.x - axis(sx, 0.6).x): continue
            d = Vector((c.x - ax.x, c.y - ax.y, 0))
            if d.length < 1e-4: continue
            ang = math.degrees(math.atan2(sx * d.x, -d.y))
            if abs(ang) <= half: return True
        return False
    bm.normal_update()
    region = [f for f in bm.faces if inside(f.calc_center_median())]
    nrm = {v: v.normal.copy() for f in region for v in f.verts}
    ret = bmesh.ops.duplicate(bm, geom=region)
    vmap = ret["vert_map"]
    knee_i = [m.name for m in me.materials].index("dk_knee"); st_i = [m.name for m in me.materials].index("dk_stitch")
    newf = [g for g in ret["geom"] if isinstance(g, bmesh.types.BMFace)]
    for f in newf: f.material_index = knee_i
    for v_old, v_new in list(vmap.items()):
        if isinstance(v_old, bmesh.types.BMVert) and v_old in nrm:
            v_new.co = v_old.co + nrm[v_old] * thick
    # rim: boundary edges of the region joined back down to the pants
    rset = set(region)
    for f in region:
        for e in f.edges:
            if sum(1 for lf in e.link_faces if lf in rset) == 1:
                a0, b0 = e.verts
                rim = bm.faces.new((a0, b0, vmap[b0], vmap[a0])); rim.material_index = st_i
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True

PAIRS = []
# ---- cargo
c_base = make_mat("cargo", "#5e6448"); c_seam = make_mat("cargo_seam", "#565c40"); c_pock = make_mat("cargo_pocket", "#565c40"); c_flap = make_mat("cargo_flap", "#3a3f2a")
ob = make_pair("Pants_cargo", [c_pock, c_flap], c_base, c_seam)
add_patches(ob, [(sx, 0.60, 0.77, 60, 118, 0.011, ["cargo_flap", "cargo_pocket", "cargo_pocket", "cargo_pocket"], 4) for sx in (1, -1)])
PAIRS.append(ob)
# ---- ripstop
r_base = make_mat("ripstop", "#5c5f62", tex=ripstop_png(os.path.join(HERE, "ripstop.png"), "#5c5f62"))
r_seam = make_mat("ripstop_seam", "#525558"); r_pock = make_mat("ripstop_pocket", "#4a4d50", tex=ripstop_png(os.path.join(HERE, "ripstop_pocket.png"), "#4a4d50"))
ob = make_pair("Pants_ripstop", [r_pock], r_base, r_seam)
add_patches(ob, [(sx, 0.63, 0.75, 65, 112, 0.008, ["ripstop_seam", "ripstop_pocket", "ripstop_pocket"], 3) for sx in (1, -1)])
box_uv(ob, 25.0)
PAIRS.append(ob)
# ---- double-knee
d_base = make_mat("dk", "#8a7448"); d_seam = make_mat("dk_seam", "#6e5c38"); d_knee = make_mat("dk_knee", "#7a6640"); d_st = make_mat("dk_stitch", "#5e4e2e")
ob = make_pair("Pants_dk", [d_knee, d_st], d_base, d_seam)
knee_layer(ob)
PAIRS.append(ob)
# ---- padded
p_base = make_mat("padded", "#2e3a2e", tex=quilt_png(os.path.join(HERE, "quilt.png"), "#2e3a2e")); p_seam = make_mat("padded_seam", "#1e281e")
ob = make_pair("Pants_padded", [], p_base, p_seam)
inflate(ob, 0.006)
box_uv(ob, 1 / 0.06)
PAIRS.append(ob)

for ob in PAIRS:
    ob.hide_render = True
    ob.data.calc_loop_triangles()
    ob["slot"] = "legs"
    print(f"{ob.name:16s} {len(ob.data.loop_triangles):4d} tris")
bpy.ops.wm.save_as_mainfile(filepath=OUT)
