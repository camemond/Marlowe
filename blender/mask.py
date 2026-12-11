"""Marlowe - Ski mask (Marksmanship 20), 11 Dec 2026. A black knit balaclava with one eye opening.

Rings round the crown (by elevation) and round the head at fixed heights, each point 9 mm outside the head (over the ears and nose), from a small cap
on the crown down past the chin onto the neck; below the nose and the chin the knit hangs rather than following the
face in (like the neck gaiter). A slot across both eyes with a turned-in edge. Fine vertical knit ribs (texture).
Hides hair and facial hair. Top follows the head, bottom the torso, blended over the neck.
Usage: python -I mask.py "Marlowe player rigged.blend" out.blend
"""
import bpy, bmesh, sys, os, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
SRC, OUT = sys.argv[1], sys.argv[2]
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene; RIG = bpy.data.objects["Marlowe_rig"]
HEAD = bpy.data.objects["Head"]; TOPO = bpy.data.objects["Top_hoodie"]
HERE = os.path.dirname(os.path.abspath(OUT))
def srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
def make_mat(name, h, rough=0.97, tex=None):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    hh = h.lstrip("#"); rgb = [srgb_to_lin(int(hh[i:i + 2], 16) / 255) for i in (0, 2, 4)]
    m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = 0.0; m.diffuse_color = (*rgb, 1); m.use_backface_culling = False
    if tex:
        im = m.node_tree.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(tex); im.image.pack()
        im.image.colorspace_settings.name = "sRGB"; m.node_tree.links.new(im.outputs["Color"], b.inputs["Base Color"])
    return m
def rib_png(path):
    from PIL import Image
    base = (30, 30, 32); W = 32; img = Image.new("RGB", (W, 8), base); px = img.load()
    for x in range(W):
        k = 0.8 + 0.35 * math.sin(math.pi * (x % 4) / 4)
        for y in range(8): px[x, y] = tuple(min(255, int(c * k)) for c in base)
    img.save(path); return path
def sstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def bvh(o):
    return BVHTree.FromPolygons([v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
def outer(tree, o, d, far=0.3):
    best, p, trav = None, o.copy(), 0.0
    for _ in range(8):
        loc, _, _, dist = tree.ray_cast(p, d, far - trav)
        if loc is None: break
        trav += dist + 1e-5; best = trav; p = loc + d * 1e-5
    return best
HT, ST = bvh(HEAD), bvh(TOPO)
KNIT = make_mat("skimask", "#1e1e20", tex=rib_png(os.path.join(HERE, "skimask_rib.png")))
EDGE = make_mat("skimask_edge", "#121214")
NA = 16   # Cam: ~250 tris (was 32 columns / 1,000 tris, then 22 / 478)
ZTOP = max(v.co.z for v in HEAD.data.vertices)
C = Vector((0, -0.03, 1.63))                    # head centre, for the crown rings
CAP = [72, 45]                      # crown: rings by elevation from the head centre (degrees)
ROWS = [1.69, 1.665, 1.622, 1.585, 1.545, 1.505]   # then rings at fixed heights
EYE_T, EYE_B, EYE_A = 1.665, 1.622, 50   # Cam: slot moved down to frame the eyes (eyes 1.628-1.662), brows covered          # eye slot between these rows, |angle| < EYE_A from the front
OFF = 0.014
cols = [2 * math.pi * k / NA for k in range(NA)]
bm = bmesh.new()
G = []
for el in CAP:
    row = []
    for a in cols:
        e = math.radians(el); d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        r = (outer(HT, C, d) or 0.1) + OFF; row.append(C + d * r)
    G.append(row)
prev = [None] * NA
for z in ROWS:
    row = []
    for k, a in enumerate(cols):
        ay = -0.03 + 0.045 * sstep(1.58, 1.49, z)
        o = Vector((0, ay, z)); d = Vector((math.sin(a), -math.cos(a), 0))
        ear = math.exp(-((abs(math.sin(a)) - 1) / 0.12) ** 2) * sstep(1.57, 1.61, z) * (1 - sstep(1.69, 1.72, z))
        r = (outer(HT, o, d) or 0.02) + OFF + 0.006 * ear   # a little extra over the ears; tucks into the neckline at the bottom
        if prev[k] is not None and z < 1.63:            # below the nose and the chin the knit hangs
            slope = 0.3 if z > 1.535 else 1.4
            r = max(r, prev[k][0] - slope * (prev[k][1] - z))
        prev[k] = (r, z); row.append(o + d * r)
    G.append(row)
ALL = CAP + ROWS
V_ = [[bm.verts.new(p) for p in row] for row in G]
pole = bm.verts.new(C + Vector((0, 0, (outer(HT, C, Vector((0, 0, 1))) or 0.15) + OFF)))
for k in range(NA):
    bm.faces.new((pole, V_[0][k], V_[0][(k + 1) % NA])).material_index = 0
eye = lambda a: abs(((math.degrees(a) + 180) % 360) - 180) < EYE_A
ri_t, ri_b = ALL.index(EYE_T), ALL.index(EYE_B)
slot_edges = []
for r in range(len(ALL) - 1):
    for k in range(NA):
        k2 = (k + 1) % NA; am = (cols[k] + (2 * math.pi / NA) / 2)
        if ri_t <= r < ri_b and eye(am):              # the eye opening
            continue
        bm.faces.new((V_[r][k], V_[r][k2], V_[r + 1][k2], V_[r + 1][k])).material_index = 0
# turned-in edge round the eye slot
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
bnd = [e for e in bm.edges if len(e.link_faces) == 1 and min(v.co.z for v in e.verts) > 1.6]
inner = {}
for e in bnd:
    for v in e.verts:
        if v not in inner:
            d = Vector((v.co.x, v.co.y + 0.03, 0)).normalized()
            inner[v] = bm.verts.new(v.co - d * 0.005)
for e in bnd:
    a, b = e.verts; bm.faces.new((a, b, inner[b], inner[a])).material_index = 1
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
uvl = bm.loops.layers.uv.verify()
for f in bm.faces:
    for l in f.loops:
        co = l.vert.co; l[uvl].uv = (math.atan2(co.x, -(co.y + 0.03)) * 0.11 / 0.008, co.z / 0.008)
me = bpy.data.meshes.new("Ski_mask"); bm.to_mesh(me); bm.free()
ob = bpy.data.objects.new("Ski_mask", me); sc.collection.objects.link(ob)
me.materials.append(KNIT); me.materials.append(EDGE)
# weights: head above, torso below, blended over the neck (as the gaiter)
def near_w(src):
    kd = KDTree(len(src.data.vertices))
    for v in src.data.vertices: kd.insert(v.co, v.index)
    kd.balance(); names = {g.index: g.name for g in src.vertex_groups}
    def get(co):
        _, i, _ = kd.find(co); return {names[g.group]: g.weight for g in src.data.vertices[i].groups}
    return get
hw, lw = near_w(HEAD), near_w(TOPO); groups = {}
for v in me.vertices:
    w = hw(v.co)
    if v.co.z < 1.56:
        t = sstep(1.50, 1.56, v.co.z); wl = lw(v.co)
        w = {k: w.get(k, 0) * t + wl.get(k, 0) * (1 - t) for k in set(w) | set(wl)}
        tot = sum(w.values()) or 1; w = {k: x / tot for k, x in w.items() if x > 1e-4}
    for n, x in w.items():
        if n not in groups: groups[n] = ob.vertex_groups.new(name=n)
        groups[n].add([v.index], x, "REPLACE")
ob.parent = RIG; md = ob.modifiers.new("Armature", "ARMATURE"); md.object = RIG
for p in me.polygons: p.use_smooth = True
ob["slot"] = "head"; ob["item"] = "Ski mask"; ob["hides"] = "hair, facial hair"; ob.hide_render = True
me.calc_loop_triangles(); print("Ski_mask", len(me.loop_triangles), "tris")
bpy.ops.wm.save_as_mainfile(filepath=OUT)
