"""Marlowe - Marksmanship vests (11 Dec 2026), built on the final sweatshirt.

Vest_worn    Worn leather vest (Marks 1): thin, dark brown, scuffed lighter patches, hangs open at the front
             with a deep V neck; no sleeves; ends just above the sweatshirt's hem band.
Vest_leather Leather vest (Marks 20): heavier stitched leather, closed down the front by an overlapping band with four snaps,
             lighter topstitched edges and two slit chest pockets.
Both are the sweatshirt's torso cut with planes (clean armholes, hem, V neck, front opening), lifted off it and
given a thick edge. Weights are the sweatshirt's own.
Usage: python -I vest.py "Marlowe player rigged.blend" out.blend
"""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SRC, OUT = sys.argv[1], sys.argv[2]
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
TOP = bpy.data.objects["Top_hoodie"]
HERE = os.path.dirname(os.path.abspath(OUT))

def srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
def hexrgb(h):
    h = h.lstrip("#"); return [int(h[i:i + 2], 16) for i in (0, 2, 4)]
def make_mat(name, h, rough=0.75, tex=None):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    rgb = [srgb_to_lin(c / 255) for c in hexrgb(h)]
    m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = 0.0; m.diffuse_color = (*rgb, 1); m.use_backface_culling = False
    if tex:
        im = m.node_tree.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(tex); im.image.pack()
        im.image.colorspace_settings.name = "sRGB"; m.node_tree.links.new(im.outputs["Color"], b.inputs["Base Color"])
    return m
def scuffed_png(path, base, seed=7):
    """worn leather: soft lighter scuffs and a few creases (64 px = 16 cm)"""
    from PIL import Image, ImageFilter
    rnd = random.Random(seed); W = 64; b = hexrgb(base)
    img = Image.new("RGB", (W, W), tuple(b)); px = img.load()
    G = 4; grid = [[rnd.random() for _ in range(G)] for _ in range(G)]
    def noise(x, y):
        gx, gy = x / W * G, y / W * G; ix, iy = int(gx), int(gy); fx, fy = gx - ix, gy - iy
        fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        a = grid[iy % G][ix % G] * (1 - fx) + grid[iy % G][(ix + 1) % G] * fx
        c = grid[(iy + 1) % G][ix % G] * (1 - fx) + grid[(iy + 1) % G][(ix + 1) % G] * fx
        return a * (1 - fy) + c * fy
    for y in range(W):
        for x in range(W):
            n = noise(x, y); k = 1.0 + 0.22 * max(0.0, n - 0.55) / 0.45 + 0.04 * (rnd.random() - 0.5)
            px[x, y] = tuple(min(255, int(c * k)) for c in b)
    for _ in range(5):                                   # creases
        x0, y0 = rnd.randrange(W), rnd.randrange(W); L = rnd.randrange(6, 14)
        for t in range(L):
            x, y = (x0 + t) % W, (y0 + t // 3) % W
            px[x, y] = tuple(int(c * 0.82) for c in px[x, y])
    img.filter(ImageFilter.GaussianBlur(0.5)).save(path); return path
def box_uv(me, bm, scale):
    uvl = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            co = l.vert.co; u, v = [(co.y, co.z), (co.x, co.z), (co.x, co.y)][ax]
            l[uvl].uv = (u * scale, v * scale)

HEM, ARM_Z, ARM_X = 0.985, 1.26, 0.165
def build(name, off, v_depth, v_slope, open_front, mats, snaps=False, pockets=False):
    """off: lift off the sweatshirt (m); V neck bottom at z v_depth, |x| = (z - v_depth) * v_slope"""
    bm = bmesh.new(); bm.from_mesh(TOP.data); bm.normal_update()
    nrm = {v.index: v.normal.copy() for v in bm.verts}
    dl = bm.verts.layers.deform.verify()
    # clean edges: cut the sweatshirt with planes first
    ANY = lambda c: True
    cuts = [((Vector((0, 0, HEM)), Vector((0, 0, 1))), ANY), ((Vector((0, 0, 1.49)), Vector((0, 0, 1))), lambda c: c.z > 1.44),
            ((Vector((0, 0, ARM_Z)), Vector((0, 0, 1))), lambda c: abs(c.x) > ARM_X - 0.03)]
    for sx in (1, -1):
        cuts.append(((Vector((sx * ARM_X, 0, 0)), Vector((1, 0, 0))), lambda c: c.z > ARM_Z - 0.03))
        cuts.append(((Vector((0, 0, v_depth)), Vector((1, 0, -sx * v_slope)).normalized()), lambda c: c.y < 0 and c.z > v_depth - 0.03))
        if open_front: cuts.append(((Vector((sx * open_front, 0, 0)), Vector((1, 0, 0))), lambda c: c.y < 0))
    # the sweatshirt's kangaroo pocket is a separate layer on the belly: it goes first
    pk = [f for f in bm.faces if TOP.data.materials[f.material_index].name == "hoodie_rib"
          and (lambda c: abs(c.x) < 0.16 and 1.0 < c.z < 1.25 and c.y < -0.07)(f.calc_center_median())]
    bmesh.ops.delete(bm, geom=pk, context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    # the body under the pocket was open: close that hole, or the vest gets a hole there too (Cam: green spikes)
    hole = [e for e in bm.edges if len(e.link_faces) == 1 and (lambda m: abs(m.x) < 0.17 and 0.97 < m.z < 1.28 and m.y < -0.05)((e.verts[0].co + e.verts[1].co) / 2)]
    if hole:
        r = bmesh.ops.holes_fill(bm, edges=hole, sides=0)
        bmesh.ops.triangulate(bm, faces=r["faces"])
    print("pocket hole edges closed:", len(hole))
    for (co, no), where in cuts:
        fs = [f for f in bm.faces if where(f.calc_center_median())]   # each plane only cuts where it's needed
        es = list({e for f in fs for e in f.edges}); vs = list({v for f in fs for v in f.verts})
        bmesh.ops.bisect_plane(bm, geom=vs + es + fs, plane_co=co, plane_no=no, dist=1e-5)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.normal_update()
    def keep(c):
        if c.z < HEM or c.z > 1.49: return False         # up to the base of the neck all round (no V at the back)
        if c.z >= ARM_Z and abs(c.x) > ARM_X: return False      # armholes / sleeves
        if c.z < ARM_Z and abs(c.x) > 0.25: return False        # (T-pose arms are well above)
        if c.y < 0 and c.z > v_depth and abs(c.x) < (c.z - v_depth) * v_slope: return False   # V neck
        if open_front and c.y < 0 and abs(c.x) < open_front: return False
        return True
    gone = [f for f in bm.faces if not keep(f.calc_center_median())]
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    # lift the shell off the sweatshirt along the sweatshirt's normals (new verts from the cuts take the face normal)
    bm.normal_update()
    for v in bm.verts:
        n = v.normal if v.index >= len(nrm) else nrm.get(v.index, v.normal)
        v.co += v.normal * off
    for f in bm.faces: f.material_index = 0
    # thick edge: every open edge gets a rim folding 4 mm back toward the body
    bnd = [e for e in bm.edges if len(e.link_faces) == 1]
    inner = {}
    for e in bnd:
        for v in e.verts:
            if v not in inner:
                nv = bm.verts.new(v.co - v.normal * 0.004)
                for g, w in v[dl].items(): nv[dl][g] = w
                inner[v] = nv
    for e in bnd:
        a, b = e.verts
        f = bm.faces.new((a, b, inner[b], inner[a])); f.material_index = 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); 
    box_uv(me, bm, 6.0)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
    for m in mats: me.materials.append(m)
    for g in TOP.vertex_groups: ob.vertex_groups.new(name=g.name)
    ob.parent = TOP.parent; md = ob.modifiers.new("Armature", "ARMATURE"); md.object = TOP.parent
    for p in me.polygons: p.use_smooth = True
    return ob

def add_bits(ob, parts):
    """snaps / pocket slits: small pieces cast onto the vest, weights from the nearest vest vertex"""
    me = ob.data
    T = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    from mathutils.kdtree import KDTree
    kd = KDTree(len(me.vertices))
    for v in me.vertices: kd.insert(v.co, v.index)
    kd.balance()
    W = {v.index: {g.group: g.weight for g in v.groups} for v in me.vertices}
    bm = bmesh.new(); bm.from_mesh(me); dl = bm.verts.layers.deform.verify()
    def nv(p):
        v = bm.verts.new(p); _, i, _ = kd.find(p)
        for g, w in W[i].items(): v[dl][g] = w
        return v
    def hit(x, z):
        loc, n, _, _ = T.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)), 2.0); return loc, n
    for kind, x, z, mi in parts:
        loc, n = hit(x, z) if kind != "placket" else (None, None)
        if loc is None and kind != "placket": continue
        if kind == "snap":                             # a small round stud
            S = n.cross(Vector((0, 0, 1))).normalized(); U = n.cross(S)
            ring = [nv(loc + n * 0.001 + (S * math.cos(a) + U * math.sin(a)) * 0.0055) for a in [2 * math.pi * i / 6 for i in range(6)]]
            top = nv(loc + n * 0.0035)
            for i in range(6): bm.faces.new((ring[i], ring[(i + 1) % 6], top)).material_index = mi
        elif kind == "placket":                        # the overlapping front band the snaps sit on (x = half width)
            zs = [1.30 - 0.02 * k for k in range(int((1.30 - HEM) / 0.02))] + [HEM + 0.004]   # every 2 cm, so the band follows the vest's curve over the pocket (rows 8 cm apart cut inside it)
            G = [[hit(dx, zz) for dx in (-x, x)] for zz in zs]
            out = [[nv(l + nn * 0.003) for l, nn in row] for row in G]
            base = [[nv(l - nn * 0.002) for l, nn in row] for row in G]
            for r in range(len(zs) - 1):
                bm.faces.new((out[r][0], out[r][1], out[r + 1][1], out[r + 1][0])).material_index = 0
            ring = [(0, 0), (0, 1)] + [(r, 1) for r in range(1, len(zs))] + [(len(zs) - 1, 0)] + [(r, 0) for r in range(len(zs) - 2, 0, -1)]
            for i in range(len(ring)):
                (r0, c0), (r1, c1) = ring[i], ring[(i + 1) % len(ring)]
                bm.faces.new((out[r0][c0], out[r1][c1], base[r1][c1], base[r0][c0])).material_index = mi
        else:                                          # pocket slit: a thin raised welt 7 cm wide
            pts = [hit(x + dx, z) for dx in (-0.035, 0.0, 0.035)]
            lo = [nv(l + nn * 0.0015 - Vector((0, 0, 0.004))) for l, nn in pts]
            hi = [nv(l + nn * 0.003 + Vector((0, 0, 0.004))) for l, nn in pts]
            for i in range(2):
                bm.faces.new((lo[i], lo[i + 1], hi[i + 1], hi[i])).material_index = mi
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True

W_BASE = make_mat("vest_worn", "#5a3e24", 0.95, scuffed_png(os.path.join(HERE, "vest_worn.png"), "#5a3e24"))
W_EDGE = make_mat("vest_worn_edge", "#4a3220", 0.95)
worn = build("Vest_worn", 0.008, 1.17, 0.45, 0.022, [W_BASE, W_EDGE])
L_BASE = make_mat("vest_leather", "#6a4a2a", 0.9); L_EDGE = make_mat("vest_stitch", "#7a5934", 0.9); L_SNAP = make_mat("vest_snap", "#2a241e", 0.4)
leather = build("Vest_leather", 0.01, 1.30, 0.42, 0.0, [L_BASE, L_EDGE, L_SNAP])
add_bits(leather, [("placket", 0.014, 0, 1)])   # closed front: an overlapping band down the middle
add_bits(leather, [("snap", 0.0, z, 2) for z in (1.27, 1.19, 1.11, 1.03)] + [("slit", sx * 0.085, 1.26, 1) for sx in (1, -1)])
# clipping pass (Cam, sketch board): in the relaxed pose, the walk and the jog, any point of the sweatshirt's torso
# that comes within 3 mm of the vest's surface (or through it) pushes the vest out there (rest pose, soft falloff),
# repeated until nothing pokes through
RIG = TOP.parent
def pose_frames():
    out = [("Relaxed", 1)]
    for a in ("Walk", "Jog"):
        act = bpy.data.actions.get(a)
        if act: out += [(a, f) for f in range(1, int(act.frame_range[1]) + 1, 3)]
    return out
def set_pose(name, f):
    act = bpy.data.actions.get(name); RIG.animation_data_create(); RIG.animation_data.action = act
    try: RIG.animation_data.action_slot = act.slots[0]
    except Exception: pass
    sc.frame_set(f); bpy.context.view_layer.update()
def evald(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); m = e.to_mesh()
    vs = [e.matrix_world @ v.co for v in m.vertices]; fs = [tuple(p.vertices) for p in m.polygons]; e.to_mesh_clear(); return vs, fs
TORSO_I = [v.index for v in TOP.data.vertices if HEM - 0.02 < v.co.z < 1.49 and (abs(v.co.x) < 0.2 or v.co.z < 1.25)]
def unclip(ob, rounds=4):
    from mathutils.kdtree import KDTree
    me = ob.data
    for rnd in range(rounds):
        kd = KDTree(len(me.vertices))
        for v in me.vertices: kd.insert(v.co, v.index)
        kd.balance()
        push = {}; worst = 0.0; hits = 0
        for name, f in pose_frames():
            set_pose(name, f)
            hv, _ = evald(TOP); vv, vf = evald(ob)
            base = [fs for fs, p_ in zip(vf, me.polygons) if p_.material_index == 0]
            T = BVHTree.FromPolygons(vv, base)
            tv = [hv[k] for k in TORSO_I]
            for i in TORSO_I:
                p = hv[i]
                sl = [q for q in tv if abs(q.z - p.z) < 0.05]
                # the body's centre at this height: the middle of the slice's extent (an average of its points was
                # pulled to the front where the pocket edge crowds the slice, and gave false contacts there)
                ax = Vector(((min(q.x for q in sl) + max(q.x for q in sl)) / 2, (min(q.y for q in sl) + max(q.y for q in sl)) / 2, p.z))
                d = p - ax; L = d.length
                if L < 1e-4: continue
                hit = T.ray_cast(ax, d / L, L + 0.003)           # the vest crossed before (or within 3 mm past) this point
                if hit[0] is None: continue
                pen = L + 0.003 - hit[3]
                if pen > 0.02: continue                        # the vest isn't over this point (armhole, V, open front)
                hits += 1; worst = max(worst, pen)
                for (co, vi, dd) in kd.find_range(TOP.data.vertices[i].co, 0.05):   # 5 cm (was 3.5; after the slimmer hips the
                    w = pen * (1 - dd / 0.05)                                    # vest's nearest point to the pocket edge was further off)
                    push[vi] = max(push.get(vi, 0), w)
        print(f"{ob.name} clip round {rnd}: {hits} contacts, worst {worst*1000:.1f} mm")
        if not hits: break
        for vi, w in push.items():
            v = me.vertices[vi]; v.co += v.normal * (w + 0.001)
        me.update()
    RIG.animation_data.action = None; sc.frame_set(1)
unclip(worn); unclip(leather)

# the arms (Cam, sketch board): in the relaxed pose the sleeves rest against the sides and the vest, lifted off the
# sweatshirt, stuck out through them. Wherever a sleeve comes within 1 cm of the vest (or goes into it), the vest is
# brought back in toward the sweatshirt there (to 2 mm off it), with a soft falloff.
ARM_F = [tuple(p.vertices) for p in TOP.data.polygons if abs(p.center.x) > 0.21 and p.center.z > 1.2]
def under_arms(ob):
    from mathutils.kdtree import KDTree
    me = ob.data; pull = {}
    for name, f in [("Relaxed", 1)] + [(a, f) for a in ("Walk", "Jog") for f in (1, 7, 13)]:
        set_pose(name, f)
        hv, _ = evald(TOP); vv, _ = evald(ob)
        A = BVHTree.FromPolygons(hv, ARM_F)
        for i, p in enumerate(vv):
            loc, n, fi, d = A.find_nearest(p)
            if loc is None or d > 0.02: continue
            pull[i] = max(pull.get(i, 0), 1 - max(0, d - 0.008) / 0.012)
    RIG.animation_data.action = None; sc.frame_set(1)
    T = BVHTree.FromPolygons([v.co for v in TOP.data.vertices], [tuple(p.vertices) for p in TOP.data.polygons])
    n = 0
    for i, w in pull.items():
        v = me.vertices[i]; loc, nn, _, d = T.find_nearest(v.co)
        if loc is None: continue
        tgt = loc + (v.co - loc).normalized() * 0.002
        v.co = v.co.lerp(tgt, w); n += 1
    me.update(); print(f"{ob.name}: {n} points brought in under the arms")
under_arms(worn); under_arms(leather)
for ob in (worn, leather):
    # copy the sweatshirt's weights by vertex position (bisect/duplicate kept the deform layer; this fills new verts)
    ob.data.calc_loop_triangles(); ob["slot"] = "body"; ob.hide_render = True
    print(f"{ob.name:14s} {len(ob.data.loop_triangles):4d} tris")
worn["item"] = "Worn leather vest"; leather["item"] = "Leather vest"
bpy.ops.wm.save_as_mainfile(filepath=OUT)
