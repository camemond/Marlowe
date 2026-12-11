"""Marlowe - neck gaiter (Marksmanship 1) and Marksman's gloves (Marksmanship 10), 11 Dec 2026.

Neck_gaiter: an olive knit tube worn pulled up over the nose and mouth. The top edge sits across the bridge of
  the nose and dips under the ears at the sides; the bottom covers the neck down onto the collarbone. Built as rings
  round the head and neck: each point sits 9 mm outside the head (or the sweatshirt, lower down), and below the
  nose and chin the cloth hangs instead of following the face in, the way knit fabric drapes. The top edge has a
  folded hem. Takes the head's own neck/head weights.
Gloves_marksman: dark brown leather gloves: the final hands, 2.5 mm larger, with a darker wrist strap.

Usage: python -I gear.py "Marlowe player rigged.blend" out.blend
"""
import bpy, bmesh, sys, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
SRC, OUT = sys.argv[1], sys.argv[2]
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
RIG = bpy.data.objects["Marlowe_rig"]

def srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
def make_mat(name, h, rough=0.95):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    h = h.lstrip("#"); rgb = [srgb_to_lin(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)]
    m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = 0.0; m.diffuse_color = (*rgb, 1); m.use_backface_culling = False
    return m
def sstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def bvh(o):
    return BVHTree.FromPolygons([v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
def outer(tree, o, d, far=0.3):
    """distance to the outermost surface along d"""
    best, p, trav = None, o.copy(), 0.0
    for _ in range(8):
        loc, _, _, dist = tree.ray_cast(p, d, far - trav)
        if loc is None: break
        trav += dist + 1e-5; best = trav; p = loc + d * 1e-5
    return best

def near_w(src):
    kd = KDTree(len(src.data.vertices))
    for v in src.data.vertices: kd.insert(v.co, v.index)
    kd.balance()
    names = {g.index: g.name for g in src.vertex_groups}
    def get(co):
        _, idx, _ = kd.find(co)
        return {names[g.group]: g.weight for g in src.data.vertices[idx].groups}
    return get
def finish(name, bm, mats, src, low=None, z0=0.0, z1=0.0):
    """mesh from bm; weights copied from the nearest vertex of src (blending to the nearest vertex of `low`
    below z1 and fully below z0); parented to the rig with an armature modifier"""
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
    for m in mats: me.materials.append(m)
    hi_w = near_w(src); lo_w = near_w(low) if low else None
    groups = {}
    for v in me.vertices:
        w = hi_w(v.co)
        if lo_w and v.co.z < z1:
            t = sstep(z0, z1, v.co.z); wl = lo_w(v.co)
            w = {k: w.get(k, 0) * t + wl.get(k, 0) * (1 - t) for k in set(w) | set(wl)}
            tot = sum(w.values()) or 1; w = {k: x / tot for k, x in w.items() if x > 1e-4}
        for n, x in w.items():
            if n not in groups: groups[n] = ob.vertex_groups.new(name=n)
            groups[n].add([v.index], x, "REPLACE")
    ob.parent = RIG
    md = ob.modifiers.new("Armature", "ARMATURE"); md.object = RIG
    for p in me.polygons: p.use_smooth = True
    me.calc_loop_triangles(); print(f"{name:18s} {len(me.loop_triangles):4d} tris")
    return ob

# ================================================================ neck gaiter
HEAD = bpy.data.objects["Head"]; TOPO = bpy.data.objects["Top_hoodie"]
HT, ST = bvh(HEAD), bvh(TOPO)
G_KNIT = make_mat("gaiter", "#5a6040"); G_HEM = make_mat("gaiter_hem", "#4c5236")
NA, NR = 22, 8
Z_BOT = 1.485
def z_top(a):                                   # a = 0 straight ahead
    return 1.578 + 0.057 * max(0.0, math.cos(a)) ** 2
bm = bmesh.new()
cols = [2 * math.pi * k / NA for k in range(NA)]
RRm, FLOOR, OD = [], [], []
prev = [None] * NA
for r in range(NR + 1):
    rrow, frow, orow = [], [], []
    for k, a in enumerate(cols):
        zt = z_top(a); z = zt + (Z_BOT - zt) * (r / NR) ** 0.9
        ay = -0.02 + 0.02 * sstep(1.62, 1.5, z)       # axis drifts back from the head centre to the neck
        o = Vector((0, ay, z)); d = Vector((math.sin(a), -math.cos(a), 0))
        rh = outer(HT, o, d) or 0.05
        rs = outer(ST, o, d) if z < 1.53 else None
        if rs is not None: rs = min(rs, 0.098)          # sit on the sweatshirt's neckline, not out on the shoulders
        fl = max(rh, rs or 0) + 0.009
        rr = fl
        if prev[k] is not None:                       # drape: from nose to chin it hangs; under the chin it pulls in
            slope = 0.3 if z > 1.535 else 1.4
            rr = max(rr, prev[k][0] - slope * (prev[k][1] - z))
        prev[k] = (rr, z)
        rrow.append(rr); frow.append(fl); orow.append((o, d))
    RRm.append(rrow); FLOOR.append(frow); OD.append(orow)
# smooth the cloth (no crumpled faces where it turns under the chin), never closer than 9 mm to the head
for _ in range(4):
    new = [row[:] for row in RRm]
    for r in range(1, NR):
        for k in range(NA):
            avg = (RRm[r - 1][k] + RRm[r + 1][k] + RRm[r][k - 1] + RRm[r][(k + 1) % NA] + 4 * RRm[r][k]) / 8
            new[r][k] = max(FLOOR[r][k], avg)
    RRm = new
grid = [[o + d * RRm[r][k] for k, (o, d) in enumerate(OD[r])] for r in range(NR + 1)]
# Cam (sketch board): low on the back the gaiter dipped under the sweatshirt and a patch of it poked out.
# Any gaiter point inside the sweatshirt is lifted out onto it (8 mm, so it stays out while he moves).
def inside_shirt(p):
    votes = 0
    for d in (Vector((1, 0, 0)), Vector((-1, 0, 0)), Vector((0, 1, 0)), Vector((0, -1, 0)), Vector((0, 0, 1))):
        n, o = 0, p.copy()
        for _ in range(12):
            loc, _, _, _ = ST.ray_cast(o, d, 1.0)
            if loc is None: break
            n += 1; o = loc + d * 1e-5
        votes += n % 2
    return votes >= 3
for r in range(NR + 1):
    for k in range(NA):
        p = grid[r][k]
        near_, _, _, dist_ = ST.find_nearest(p)
        if p.z < 1.56 and (inside_shirt(p) or dist_ < 0.006):
            loc, nrm, _, _ = ST.find_nearest(p)
            grid[r][k] = loc + nrm * 0.008

V_ = [[bm.verts.new(p) for p in row] for row in grid]
for r in range(NR):
    for k in range(NA):
        k2 = (k + 1) % NA
        f = bm.faces.new((V_[r][k], V_[r][k2], V_[r + 1][k2], V_[r + 1][k])); f.material_index = 1 if r == 0 else 0
# folded hem at the top edge: a lip turned inward 5 mm, dropping 1.2 cm inside
lip = []
for k, a in enumerate(cols):
    p = grid[0][k]; d = Vector((math.sin(a), -math.cos(a), 0))
    lip.append(bm.verts.new(p - d * 0.005 - Vector((0, 0, 0.012))))
for k in range(NA):
    k2 = (k + 1) % NA
    bm.faces.new((V_[0][k], V_[0][k2], lip[k2], lip[k])).material_index = 1
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
gaiter = finish("Neck_gaiter", bm, [G_KNIT, G_HEM], HEAD, TOPO, 1.50, 1.56)   # the bottom moves with the sweatshirt, the top with the head
gaiter["slot"] = "head"; gaiter["item"] = "Neck gaiter"; gaiter["hides"] = "facial hair"

# ================================================================ Marksman's gloves
HANDS = bpy.data.objects["Hands"]
L_GLOVE = make_mat("glove_leather", "#3e2c1e", 0.8); L_STRAP = make_mat("glove_strap", "#2a1d13", 0.8)
bm = bmesh.new(); bm.from_mesh(HANDS.data); bm.normal_update()
for v in bm.verts: v.co += v.normal * 0.0025
for f in bm.faces: f.material_index = 0
# wrist strap: a ring round each wrist, just where the sleeve ends
for sx in (1, -1):
    xs = 0.703
    sec = [v.co for v in bm.verts if abs(v.co.x - sx * xs) < 0.008 and v.co.x * sx > 0]
    cy = sum(p.y for p in sec) / len(sec); cz = sum(p.z for p in sec) / len(sec)
    ry = max(abs(p.y - cy) for p in sec) + 0.004; rz = max(abs(p.z - cz) for p in sec) + 0.004
    ring = []
    for dx in (-0.009, 0.009):
        ring.append([bm.verts.new((sx * xs + dx, cy + ry * math.cos(t), cz + rz * math.sin(t)))
                     for t in [2 * math.pi * i / 10 for i in range(10)]])
    for i in range(10):
        j = (i + 1) % 10
        bm.faces.new((ring[0][i], ring[0][j], ring[1][j], ring[1][i])).material_index = 1
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
gloves = finish("Gloves_marksman", bm, [L_GLOVE, L_STRAP], HANDS)
gloves["slot"] = "hands"; gloves["item"] = "Marksman's gloves"
for o in (gaiter, gloves): o.hide_render = True
bpy.ops.wm.save_as_mainfile(filepath=OUT)
