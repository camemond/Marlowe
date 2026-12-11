"""Marlowe - Ida's tops in 3D, batch 1 (11 Dec 2026): graphic tee, tank top, and the bare skin under them.

All built from the final sweatshirt (same rig and weights), in the T-pose:
  Body_skin  (under the tank) the arms and upper body in skin: the sweatshirt shrunk onto the body (torso 9 mm in, sleeves drawn in
             to arm size, tapering to the wrist), only shown under the tee and the tank. Below the chest it is cut
             away (always covered).
  Top_tee    short sleeves cut straight at 36 cm from the middle (about half the upper arm), 4 mm slimmer than the
             same fit as the sweatshirt (slimming it opened the armpit seams), no kangaroo pocket, ribbed crew
             neck, a print on the chest in the trim colour (alpha-clipped: a solid patch with MARLOWE and three
             canal lines cut out of it, lightly worn).
  Top_tank   sleeves and shoulder caps cut away along the armhole (a plane from the strap down to the armpit),
             a binding round the armholes in the trim colour, ribbed crew neck.
Materials are named for the 3D page's recolouring: tee / tee_rib / tee_print, tank / tank_rib, skin.
Usage: python -I tops.py "Marlowe player rigged.blend" out.blend
"""
import bpy, bmesh, sys, os, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
SRC, OUT = sys.argv[1], sys.argv[2]
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
TOP = bpy.data.objects["Top_hoodie"]
HERE = os.path.dirname(os.path.abspath(OUT))

def srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
def make_mat(name, h, rough=0.95, tex=None, clip=False):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    h = h.lstrip("#"); rgb = [srgb_to_lin(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)]
    m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = 0.0; m.diffuse_color = (*rgb, 1)
    if tex:
        im = m.node_tree.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(tex); im.image.pack()
        im.image.colorspace_settings.name = "sRGB"; m.node_tree.links.new(im.outputs["Color"], b.inputs["Base Color"])
        if clip:
            m.node_tree.links.new(im.outputs["Alpha"], b.inputs["Alpha"])
            try: m.blend_method = "CLIP"
            except Exception: pass
    return m

def copy_top(name):
    ob = TOP.copy(); ob.data = TOP.data.copy(); ob.name = ob.data.name = name
    sc.collection.objects.link(ob); return ob
def no_pocket(bm, ribi):
    pk = [f for f in bm.faces if f.material_index == ribi
          and (lambda c: abs(c.x) < 0.16 and 1.0 < c.z < 1.25 and c.y < -0.07)(f.calc_center_median())]
    bmesh.ops.delete(bm, geom=pk, context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
def cut(bm, co, no):
    """split along a plane and delete the side the normal points to"""
    g = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=g, plane_co=co, plane_no=no, clear_outer=True)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
def sstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
AXZ, AXY = 1.41, 0.01          # the arm axis in the T-pose (bones run along x at y 0.01, z 1.41)
def lerp_prof(prof, x):
    for (x0, r0), (x1, r1) in zip(prof, prof[1:]):
        if x <= x1: return r0 + (r1 - r0) * max(0.0, (x - x0) / (x1 - x0))
    return prof[-1][1]
# arm radius along the arm (from the middle): shoulder, upper arm, elbow, forearm, wrist
ARM = [(0.22, 0.058), (0.30, 0.050), (0.40, 0.046), (0.47, 0.039), (0.54, 0.041), (0.62, 0.034), (0.70, 0.026), (0.72, 0.025)]

# ---------------- Body_skin
SKIN = bpy.data.materials.get("skin") or make_mat("skin", "#c99a76", 0.9)
sk = copy_top("Body_skin"); me = sk.data
for i in range(len(me.materials)): me.materials[i] = SKIN
bm = bmesh.new(); bm.from_mesh(me)
# sleeve radius per slice, to scale each sleeve ring down to the arm profile
bins = {}
for v in bm.verts:
    ax = abs(v.co.x)
    if ax > 0.2:
        k = round(ax / 0.02); r = math.hypot(v.co.y - AXY, v.co.z - AXZ); bins.setdefault(k, []).append(r)
avg = {k: sum(rs) / len(rs) for k, rs in bins.items()}
bm.normal_update()
moves = []
for v in bm.verts:
    ax = abs(v.co.x); w = sstep(0.2, 0.27, ax)              # 0 on the torso, 1 on the sleeve
    p = v.co.copy()
    torso = p - v.normal * 0.009 if p.z < 1.47 else p.copy()  # torso: 9 mm in (the neck stays)
    k = round(ax / 0.02); ra = avg.get(k) or avg.get(k - 1) or 0.06
    d = Vector((0, p.y - AXY, p.z - AXZ)); r = d.length
    sleeve = p.copy()
    if r > 1e-5:
        nr = r / ra * lerp_prof(ARM, ax); sleeve = Vector((p.x, AXY, AXZ)) + d / r * nr
    if ax > 0.70: sleeve.x = math.copysign(min(ax, 0.705), p.x)
    moves.append((v, torso.lerp(sleeve, w)))
for v, p in moves: v.co = p
# cut away what's always covered: everything below the chest, the inside of the neck rib
dead = [f for f in bm.faces if f.calc_center_median().z < 1.17 and abs(f.calc_center_median().x) < 0.24]
bmesh.ops.delete(bm, geom=dead, context="FACES")
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = True
sk["slot"] = "skin"; sk.hide_render = True
# Arms_skin: just the arms (under the tee; the sweatshirt base has small seams at the armpits that would show skin)
ar = sk.copy(); ar.data = sk.data.copy(); ar.name = ar.data.name = "Arms_skin"; sc.collection.objects.link(ar)
bm = bmesh.new(); bm.from_mesh(ar.data)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.calc_center_median().x) < 0.30], context="FACES")
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
bm.to_mesh(ar.data); bm.free()

# ---------------- Top_tee
def print_png(path):
    """a solid patch with MARLOWE and three canal lines cut out of it (the shirt shows through), lightly worn;
    white on clear, the 3D page tints it with the trim colour"""
    from PIL import Image, ImageDraw, ImageFont
    import random
    random.seed(7)
    W, H = 256, 192; img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(img)
    g.rounded_rectangle((6, 6, W - 6, H - 6), 18, fill=(255, 255, 255, 255))
    try: f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 36)
    except Exception: f = ImageFont.load_default()
    tw = g.textlength("MARLOWE", font=f); g.text(((W - tw) / 2, 34), "MARLOWE", font=f, fill=(0, 0, 0, 0))
    for k in range(3):
        y0 = 110 + k * 22; pts = [(x, y0 + 7 * math.sin(x / 17 + k * 0.8)) for x in range(26, W - 26, 3)]
        g.line(pts, fill=(0, 0, 0, 0), width=8)
    px = img.load()
    for _ in range(500):                                    # lightly worn
        x, y = random.randrange(W), random.randrange(H)
        if px[x, y][3]: px[x, y] = (0, 0, 0, 0)
    img.save(path); return path
TEE = make_mat("tee", "#556040"); TEER = make_mat("tee_rib", "#47513a")
TEEP = make_mat("tee_print", "#e8e4dc", 0.9, tex=print_png(os.path.join(HERE, "tee_print.png")), clip=True)
te = copy_top("Top_tee"); me = te.data
old = [m.name for m in me.materials]
me.materials[0] = TEE; me.materials[1] = TEER; me.materials.append(TEEP)
MI = {"tee": 0, "tee_rib": 1, "tee_print": 2}
bm = bmesh.new(); bm.from_mesh(me)
no_pocket(bm, 1)
for s in (1, -1): cut(bm, Vector((0.36 * s, 0, 0)), Vector((s, 0, 0)))
for f in bm.faces:                                          # only the neck keeps the rib colour (tees have no hem band)
    if f.material_index == 1 and f.calc_center_median().z < 1.4: f.material_index = 0
bm.normal_update()
# a sleeve hem: the last 2.5 cm of each sleeve in the rib colour
for f in bm.faces:
    c = f.calc_center_median()
    if abs(c.x) > 0.335 and c.z > 1.3: f.material_index = 1
bm.verts.index_update()
T = BVHTree.FromBMesh(bm)
kd = KDTree(len(bm.verts))
for v in bm.verts: kd.insert(v.co, v.index)
kd.balance()
dl = bm.verts.layers.deform.verify(); WT = {v.index: dict(v[dl].items()) for v in bm.verts}
uvl = bm.loops.layers.uv.verify()
def nv(p):
    v = bm.verts.new(p); _, i, _ = kd.find(p)
    for g_, w in WT[i].items(): v[dl][g_] = w
    return v
# the print: an 8 x 6 grid cast onto the chest, 2 mm off it
NX, NZ = 8, 6; X0, X1, Z0, Z1 = -0.085, 0.085, 1.225, 1.35
grid = []
for j in range(NZ + 1):
    row = []
    for i in range(NX + 1):
        x = X0 + (X1 - X0) * i / NX; z = Z1 - (Z1 - Z0) * j / NZ
        loc, n, _, _ = T.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)), 2.0)
        row.append((nv(loc + n * 0.002), (i / NX, 1 - j / NZ)))
    grid.append(row)
for j in range(NZ):
    for i in range(NX):
        q = (grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i])
        f = bm.faces.new([a for a, _ in q]); f.material_index = MI["tee_print"]
        for loop, (_, uv) in zip(f.loops, q): loop[uvl].uv = uv
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = True
te["slot"] = "top"; te.hide_render = True

# ---------------- Top_tank
TANK = make_mat("tank", "#556040"); TANKR = make_mat("tank_rib", "#47513a")
ta = copy_top("Top_tank"); me = ta.data
me.materials[0] = TANK; me.materials[1] = TANKR
bm = bmesh.new(); bm.from_mesh(me)
no_pocket(bm, 1)
for s in (1, -1):                                           # armhole: from the strap (x 0.16 at the top) down to the armpit
    p0 = Vector((0.16 * s, 0, 1.50)); n = Vector((0.20 * s, 0, 0.045)).normalized()   # strap top to the armpit at z 1.30
    cut(bm, p0, n)
for f in bm.faces:
    if f.material_index == 1 and f.calc_center_median().z < 1.4: f.material_index = 0
bm.normal_update()
# armhole binding: faces touching the cut edge take the rib colour
edge = {v for e in bm.edges if e.is_boundary for v in e.verts if v.co.z > 1.2}
for f in bm.faces:
    if any(v in edge for v in f.verts) and f.calc_center_median().z > 1.2: f.material_index = 1
bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = True
ta["slot"] = "top"; ta.hide_render = True

for o in (sk, ar, te, ta):
    o.data.calc_loop_triangles(); print(o.name, len(o.data.loop_triangles), "tris")
bpy.ops.wm.save_as_mainfile(filepath=OUT)
