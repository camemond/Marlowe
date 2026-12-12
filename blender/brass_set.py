"""Marlowe - Brass armor set (level 30).

Builds four skinned meshes over the base player and binds them to Marlowe_rig:
  Brass_plated_helmet, Brass_plate_carrier, Brass_leg_guards, Brass_knuckles

Usage (Blender 4.2+ / bpy module):
  blender -b Marlowe_player_3D.blend -P brass_set.py -- out.blend
  python -I brass_set.py Marlowe_player_3D.blend out.blend

Everything is built in rest (T-pose) space. Shapes are fitted to the clothes by
ray casting, and weights are copied from the garment underneath (barycentric
interpolation of the nearest face), so each piece bends exactly like the cloth
it sits on. Helmet is 100% head, knuckles 100% hand.R.
"""
import bpy, math, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc

# ---------------------------------------------------------------- args
argv = sys.argv
if "--" in argv:
    args = argv[argv.index("--") + 1:]
    SRC, OUT = None, args[0]
else:
    SRC, OUT = argv[1], argv[2]
if SRC:
    bpy.ops.wm.open_mainfile(filepath=SRC)

RIG = bpy.data.objects["Marlowe_rig"]

# ---------------------------------------------------------------- materials
def srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def make_mat(name, hexcol, rough=0.88):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    h = hexcol.lstrip("#")
    rgb = [srgb_to_lin(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)]
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = 0.0
    m.diffuse_color = (*rgb, 1)
    m.use_backface_culling = False          # exported as doubleSided
    return m

M = {
    "brass":        make_mat("brass",        "#c9a23a", 0.5),
    "brass_shadow": make_mat("brass_shadow", "#9a7a26", 0.6),
    "brass_hi":     make_mat("brass_hi",     "#efd27a", 0.45),
    "strap":        make_mat("strap",        "#2e3229"),
    "carrier":      make_mat("carrier",      "#343b2d"),
    "pouch":        make_mat("pouch",        "#2b3125"),
    "shell":        make_mat("helmet_shell", "#1a1b1d", 0.55),
}

# ---------------------------------------------------------------- helpers
def bvh_of(name):
    me = bpy.data.objects[name].data
    verts = [v.co.copy() for v in me.vertices]
    polys = [tuple(p.vertices) for p in me.polygons]
    return BVHTree.FromPolygons(verts, polys), verts, polys

def outer_hit(tree, origin, d, maxd=0.45):
    """Distance to the outermost surface along a ray (skips inner layers like pockets)."""
    d = d.normalized(); best = None; o = origin.copy(); travelled = 0.0
    for _ in range(8):
        loc, n, i, dist = tree.ray_cast(o, d, maxd - travelled)
        if loc is None:
            break
        travelled += dist + 1e-4
        best = travelled
        o = loc + d * 1e-4
    return best

class MB:
    """Tiny mesh builder: verts, faces, per-face material slot."""
    def __init__(self, mats):
        self.v, self.f, self.m, self.flat = [], [], [], []
        self.mats = mats
    def vert(self, p):
        self.v.append(Vector(p)); return len(self.v) - 1
    def face(self, idx, mat, out=None, flat=False):
        idx = list(idx); self.flat.append(flat)
        if out is not None:
            a, b, c = (self.v[i] for i in idx[:3])
            if (b - a).cross(c - a).dot(out) < 0:
                idx.reverse()
        self.f.append(idx); self.m.append(self.mats.index(mat))
    def build(self, name, sharp_deg=40):
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(v) for v in self.v], [], self.f)
        for k in self.mats:
            me.materials.append(M[k])
        for p, mi, fl in zip(me.polygons, self.m, self.flat):
            p.material_index = mi
            p.use_smooth = not fl
        me.set_sharp_from_angle(angle=math.radians(sharp_deg))
        me.validate(); me.update()
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob

def frame(T, N):
    T = T.normalized(); S = T.cross(N).normalized(); N2 = S.cross(T).normalized()
    return S, N2

def tangents(pts):
    out = []
    for i in range(len(pts)):
        a = pts[max(i - 1, 0)]; b = pts[min(i + 1, len(pts) - 1)]
        out.append((b - a).normalized())
    return out

def ridge(mb, pts, nrm, w, h, mat):
    """Open 3-vert ridge strip (a raised bar/band lying on a surface)."""
    T = tangents(pts); rows = []
    for p, t, n in zip(pts, T, nrm):
        S, N = frame(t, n)
        rows.append((mb.vert(p - S * w), mb.vert(p + N * h), mb.vert(p + S * w), N))
    for r0, r1 in zip(rows, rows[1:]):
        for k in (0, 1):
            mb.face([r0[k], r0[k + 1], r1[k + 1], r1[k]], mat, out=r0[3])

def ribbon(mb, pts, nrm, w, mat):
    T = tangents(pts); rows = []
    for p, t, n in zip(pts, T, nrm):
        S, N = frame(t, n)
        rows.append((mb.vert(p - S * w), mb.vert(p + S * w), N))
    for r0, r1 in zip(rows, rows[1:]):
        mb.face([r0[0], r0[1], r1[1], r1[0]], mat, out=r0[2])

def tube3(mb, pts, nrm, r, mat):
    """Closed triangular-section bar; one edge points outward (reads round when smoothed)."""
    T = tangents(pts); rings = []
    for p, t, n in zip(pts, T, nrm):
        S, N = frame(t, n)
        ring = []
        for k in range(3):
            a = math.radians(90 + 120 * k)
            ring.append(mb.vert(p + (N * math.sin(a) + S * math.cos(a)) * r))
        rings.append((ring, p))
    for (ra, pa), (rb, pb) in zip(rings, rings[1:]):
        for k in range(3):
            k2 = (k + 1) % 3
            mid = (mb.v[ra[k]] + mb.v[ra[k2]]) / 2
            mb.face([ra[k], ra[k2], rb[k2], rb[k]], mat, out=mid - pa)

def rivet(mb, p, n, size=0.0075, mat="brass_hi"):
    n = n.normalized()
    S = n.cross(Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))).normalized()
    U = n.cross(S)
    base = []
    for k in range(3):
        a = math.radians(90 + 120 * k)
        base.append(mb.vert(p - n * 0.002 + (S * math.cos(a) + U * math.sin(a)) * size))
    top = mb.vert(p + n * size * 0.45)
    for k in range(3):
        mb.face([base[k], base[(k + 1) % 3], top], mat, out=n)

def bind(ob, src_name=None, bone=None, radial=False, allowed=None, fallback=None):
    """Parent to rig + armature modifier; weights from a garment or one bone.
    radial=True: take weights from the cloth point straight under each vertex
    (ray from the body axis), not the nearest point - keeps a loose layer
    moving exactly with the cloth it was fitted to."""
    ob.parent = RIG
    mod = ob.modifiers.new("Armature", "ARMATURE"); mod.object = RIG
    if bone:
        g = ob.vertex_groups.new(name=bone)
        g.add(list(range(len(ob.data.vertices))), 1.0, "REPLACE")
        return
    src = bpy.data.objects[src_name]
    tree, sv, sp = bvh_of(src_name)
    names = {g.index: g.name for g in src.vertex_groups}
    sw = [{names[e.group]: e.weight for e in v.groups if e.weight > 0} for v in src.data.vertices]
    groups = {}
    for v in ob.data.vertices:
        loc = fi = None
        if radial and not (callable(allowed) and allowed(v.index) is None):
            o = Vector((0, 0, v.co.z)); dv = Vector((v.co.x, v.co.y, 0))
            if dv.length > 1e-4:
                dv.normalize(); q = o.copy()
                for _ in range(8):                 # outermost cloth layer under the vertex
                    l2, n2, f2, d2 = tree.ray_cast(q, dv, 0.4)
                    if l2 is None or (l2 - o).length > (Vector((v.co.x, v.co.y, 0))).length + 0.005:
                        break
                    loc, fi = l2, f2; q = l2 + dv * 1e-4
        if loc is None:
            loc, n, fi, d = tree.find_nearest(v.co)
        poly = sp[fi]
        bw = poly_3d_calc([sv[i] for i in poly], loc)
        acc = {}
        for vi, b in zip(poly, bw):
            for g, w in sw[vi].items():
                ok = allowed(v.index) if callable(allowed) else allowed
                if ok is None or g in ok:
                    acc[g] = acc.get(g, 0) + w * b
        if not acc and fallback:
            acc = {fallback: 1.0}
        # keep the 3 strongest influences, normalise
        top = sorted(acc.items(), key=lambda kv: -kv[1])[:3]
        tot = sum(w for _, w in top) or 1
        for g, w in top:
            if w / tot < 0.02:
                continue
            if g not in groups:
                groups[g] = ob.vertex_groups.new(name=g)
            groups[g].add([v.index], w / tot, "REPLACE")

# ================================================================ HELMET
# The Brass-plated helmet is the sport motorcycle helmet (moto_helmet.py, same
# folder) with the brass crown band, cheek plates, brow bar and face cage.
# The tinted visor is always down and is part of the helmet mesh.
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import moto_helmet as mh
helmet = mh.build_brass_helmet("Brass_plated_helmet")

# ================================================================ PLATE CARRIER
hood_tree, _, _ = bvh_of("Top_hoodie")
TORSO = {"hips", "spine", "chest", "neck", "shoulder.L", "shoulder.R"}

def build_carrier(EXTRA):
    """Builds the carrier. EXTRA maps a fit tag -> extra outward offset (m),
    filled in by the clip-fix pass below."""
    cm = MB(["carrier", "strap", "brass", "brass_shadow", "brass_hi", "pouch"])
    tag_of = {}                                        # carrier vertex index -> fit tag (for clip fixing)
    N_AROUND = 12
    # ring angles (0 = front): extra vertices sit on the sweatshirt's side corners
    # so the thin mesh sides can hug the cloth instead of cutting across it
    RING_TH = [math.radians(a) for a in (0, 30, 66, 90, 114, 150, 180, 210, 246, 270, 294, 330)]
    Z_BOT, Z_MID = 1.08, 1.26
    def z_top(th):
        c = abs(math.cos(th))
        return 1.33 + 0.11 * c ** 1.5

    def torso_pt(th, z, off, tag=None, thin=False):
        """Outermost cloth distance, taken as the max over a small patch so bumps
        between samples (hood, pocket) can't poke through the carrier."""
        d = Vector((math.sin(th), -math.cos(th), 0))
        side = abs(math.sin(th)) > 0.6
        best = 0.0
        for dth in (-0.13, 0.0, 0.13):
            for dz in (-0.045, 0.0, 0.045):
                zz = z + dz
                if side and zz > 1.31:                 # stay under the sleeves
                    zz = min(zz, 1.31)
                dd = Vector((math.sin(th + dth), -math.cos(th + dth), 0))
                h = outer_hit(hood_tree, Vector((0, 0, zz)), dd, 0.3)
                if h:
                    best = max(best, h * math.cos(dth))
        o = Vector((0, 0, z))
        bulk = 0.0 if thin else 0.014 * math.cos(th) ** 2   # thick front/back panels
        return o + d * ((best or 0.15) + off + bulk + EXTRA.get(tag, 0.0)), d

    ring_idx = []
    for zfun in (lambda th: Z_BOT, lambda th: Z_MID, z_top):
        ring = []
        for k in range(N_AROUND):
            th = RING_TH[k]
            tag = ("ring", len(ring_idx), k)
            side = abs(math.sin(th)) > 0.8         # stretchy mesh sides: hug the cloth
            p, d = torso_pt(th, zfun(th), 0.003 if side else 0.016, tag, thin=side)
            vi = cm.vert(p); tag_of[vi] = tag
            ring.append(vi)
        ring_idx.append(ring)
    for r in range(2):
        for k in range(N_AROUND):
            k2 = (k + 1) % N_AROUND
            th = (RING_TH[k] + RING_TH[k2] + (2 * math.pi if k2 == 0 else 0)) / 2
            out = Vector((math.sin(th), -math.cos(th), 0))
            cm.face([ring_idx[r][k], ring_idx[r][k2], ring_idx[r + 1][k2], ring_idx[r + 1][k]], "carrier", out=out)

    # brass plates, front and back: slightly bowed slabs with grooves, riveted at the
    # corners. Depth is measured against the carrier body just built, so they
    # always sit on it (and lean with the chest / back).
    body_tree = BVHTree.FromPolygons(list(cm.v), [tuple(f) for f in cm.f])
    def face_y(sgn, x, z):
        """y of the carrier's front (sgn=-1) or back (sgn=+1) surface."""
        hit = outer_hit(body_tree, Vector((x, 0, z)), Vector((0, sgn, 0)), 0.4)
        return sgn * (hit or 0.15)
    def front_y(x, z):
        return face_y(-1, x, z)
    PX, PZ0, PZ1 = 0.118, Z_BOT + 0.004, 1.405
    PLATE_OUT = 0.040                                # plate stands 40 mm off the carrier (Cam, Dec 2026: 11 -> 28 -> 48 -> 40; front pouches move out with it)
    plate_rows = [PZ0, 1.262, 1.275, 1.333, 1.346, PZ1 - 0.012, PZ1]
    row_mat = ["brass", "brass_shadow", "brass", "brass_shadow", "brass", "brass_hi"]

    def make_plate(sgn, bottom_edge, low_rivet_z):
        out_y = Vector((0, sgn, 0))
        ext = max if sgn > 0 else min
        row_y = [ext(face_y(sgn, x, z) for x in (-PX, 0.0, PX)) + sgn * PLATE_OUT for z in plate_rows]
        for i in range(1, len(row_y) - 1):             # light smoothing keeps it flat-ish
            mid = (row_y[i - 1] + row_y[i + 1]) / 2
            row_y[i] = ext(row_y[i], mid)
        grid = []
        for z, yr in zip(plate_rows, row_y):
            grid.append([cm.vert((x, yr, z)) for x in (-PX, PX)])
        for r in range(len(plate_rows) - 1):
            for c in range(1):
                cm.face([grid[r][c], grid[r][c + 1], grid[r + 1][c + 1], grid[r + 1][c]], row_mat[r], out=out_y, flat=True)
        def inward(i):                                 # edge runs back into the carrier
            p = cm.v[i]; return cm.vert((p.x, p.y - sgn * (PLATE_OUT + 0.029), p.z))
        edges = [(grid[-1], Vector((0, 0, 1)))]
        if bottom_edge:
            edges.append((grid[0], Vector((0, 0, -1))))
        for (a, b), out in edges:
            cm.face([a, b, inward(b), inward(a)], "brass_shadow", out=out)
        for side, col in ((-1, 0), (1, 1)):
            a, b = grid[0][col], grid[-1][col]
            cm.face([a, b, inward(b), inward(a)], "brass_shadow", out=Vector((side, 0, 0)))
        for x in (-PX + 0.016, PX - 0.016):
            for z in (low_rivet_z, PZ1 - 0.026):
                k = max(i for i in range(len(plate_rows)) if plate_rows[i] <= z)
                k = min(k, len(plate_rows) - 2)
                t = (z - plate_rows[k]) / (plate_rows[k + 1] - plate_rows[k])
                yr = row_y[k] + (row_y[k + 1] - row_y[k]) * t
                rivet(cm, Vector((x, yr + sgn * 0.004, z)), out_y, 0.0068)
        return row_y

    # front: bottom edge is hidden by the pouches, rivets sit just above them
    row_y = make_plate(-1, bottom_edge=False, low_rivet_z=1.205)
    # back: same plate, full edges, rivets near the bottom corners
    make_plate(+1, bottom_edge=True, low_rivet_z=PZ0 + 0.02)

    # pouches along the bottom
    for cx in (-0.083, 0.0, 0.083):
        w, z0, z1 = 0.036, Z_BOT + 0.012, 1.185
        yplate = min(row_y[0], row_y[1])
        yf = yplate - 0.036
        yback = yplate + 0.004
        f = [cm.vert(p) for p in ((cx - w, yf, z0), (cx + w, yf, z0), (cx + w, yf + 0.004, z1), (cx - w, yf + 0.004, z1))]
        b = [cm.vert(p) for p in ((cx - w, yback, z0), (cx + w, yback, z0), (cx + w, yback, z1), (cx - w, yback, z1))]
        cm.face(f, "pouch", out=Vector((0, -1, 0)))
        cm.face([f[3], f[2], b[2], b[3]], "pouch", out=Vector((0, 0, 1)))
        cm.face([f[0], f[3], b[3], b[0]], "pouch", out=Vector((-1, 0, 0)))
        cm.face([f[1], f[2], b[2], b[1]], "pouch", out=Vector((1, 0, 0)))

    # shoulder straps
    for sx in (-0.112, 0.112):
        SW = 0.026                                 # strap half-width
        across = (sx - SW, sx, sx + SW)
        ZEND = 1.39                                # strap ends sit on the panels, tucked behind the plates' top edge
        pts = []
        pts.append(Vector((sx, min(face_y(-1, x, ZEND) for x in across) - 0.003, ZEND)))
        for yy in (-0.08, -0.027, 0.027, 0.08):
            # highest cloth anywhere under the strap's width, so neither edge sinks in
            top = max((outer_hit(hood_tree, Vector((x, yy + dy, 1.38)), Vector((0, 0, 1)), 0.3) or 0.1)
                      for x in across for dy in (-0.02, 0.0, 0.02))
            pts.append(Vector((sx, yy, 1.38 + top + 0.008)))
        pts.append(Vector((sx, max(face_y(1, x, ZEND) for x in across) + 0.003, ZEND)))
        ns = [(p - Vector((sx * 0.5, 0, 1.36))).normalized() for p in pts]
        pts = [p + n * EXTRA.get(("strap", sx, i), 0.0) for i, (p, n) in enumerate(zip(pts, ns))]
        first = len(cm.v)
        ribbon(cm, pts, ns, SW, "strap")
        for i in range(len(pts)):                      # ribbon adds 2 verts per point
            tag_of[first + 2 * i] = tag_of[first + 2 * i + 1] = ("strap", sx, i)

    carrier = cm.build("Brass_plate_carrier", sharp_deg=35)
    # torso bones only: the sweatshirt's side seams carry upper-arm weight, which
    # made the carrier's sides swing with the arms and open gaps
    # straps sit on the shoulder tops, so they keep the cloth's full weights
    # (the two ends are sewn to the panels, so they follow the torso like the body)
    straps = {vi for vi, t in tag_of.items() if t[0] == "strap" and t[2] not in (0, 5)}
    bind(carrier, src_name="Top_hoodie", radial=True,
         allowed=lambda vi: None if vi in straps else TORSO, fallback="chest")
    return carrier, tag_of


# ---------------------------------------------------------------- clip fix
# Pose the rig through every frame of every animation (plus the rest pose) and
# look for sweatshirt vertices that come within MARGIN of, or poke through, the
# carrier body or its shoulder straps. Each offending spot pushes the fitted
# carrier vertices out a little; the carrier (plate, pouches, straps included)
# is then rebuilt from scratch. Repeat until nothing clips.
DEBUG = False
MARGIN = 0.005

def pose_frames():
    ad = RIG.animation_data
    yield "REST", None
    for act in bpy.data.actions:
        if act.name not in ("Relaxed", "Walk", "Jog"):
            continue
        a, b = int(act.frame_range[0]), int(act.frame_range[1])
        for f in range(a, b + 1):
            yield act.name, f

def set_pose(name, f):
    ad = RIG.animation_data
    sc = bpy.context.scene
    if name == "REST":
        RIG.data.pose_position = "REST"; sc.frame_set(1); return
    RIG.data.pose_position = "POSE"
    if ad:
        ad.action = None
        for t in ad.nla_tracks:
            t.mute = not any(st.action and st.action.name == name for st in t.strips)
    sc.frame_set(f)

def clip_scan(carrier, tag_of):
    hood = bpy.data.objects["Top_hoodie"]
    gidx = {g.index: g.name for g in hood.vertex_groups}
    rest = hood.data.vertices
    ARM = {"upper_arm.L", "upper_arm.R", "forearm.L", "forearm.R", "hand.L", "hand.R"}
    torso_v, strap_v = [], []
    for v in rest:
        ws = {gidx[g.group]: g.weight for g in v.groups}
        tot = sum(ws.values()) or 1
        tw = sum(w for g, w in ws.items() if g in TORSO) / tot
        aw = sum(w for g, w in ws.items() if g in ARM) / tot
        if tw >= 0.6 and 1.04 <= v.co.z <= 1.50:
            torso_v.append(v.index)
        if aw < 0.75 and v.co.z >= 1.36 and abs(v.co.x) < 0.22:
            strap_v.append(v.index)
    m_body = carrier.data.materials.find("carrier")
    m_strap = carrier.data.materials.find("strap")
    need = {}; worst = 0.0; hits = 0
    for name, f in pose_frames():
        set_pose(name, f)
        dg = bpy.context.evaluated_depsgraph_get()
        he = hood.evaluated_get(dg).to_mesh()
        ce = carrier.evaluated_get(dg)
        cme = ce.to_mesh()
        for group, mat in ((torso_v, m_body), (strap_v, m_strap)):
            polys = [p for p in cme.polygons if p.material_index == mat]
            tree = BVHTree.FromPolygons([v.co.copy() for v in cme.vertices], [tuple(p.vertices) for p in polys])
            for vi in group:
                vp = he.vertices[vi].co
                loc, n, fi, dd = tree.find_nearest(vp)
                if loc is None or dd > 0.08:
                    continue
                rel = vp - loc
                side = rel.dot(n)                  # > 0: cloth is outside the carrier
                if (rel - n * side).length > 0.004:  # cloth is past an edge, not under a face
                    continue
                pen = side + MARGIN
                if pen <= 0:
                    continue
                hits += 1; worst = max(worst, pen)
                if DEBUG and pen > 0.008:
                    print("  clip", name, f, "hoodie v", vi, "pen mm", round(pen * 1000, 1))
                # spread the push over the face's corners by how close the
                # contact is to each (minimum total movement), not all equally
                pv = list(polys[fi].vertices)
                bw = poly_3d_calc([cme.vertices[i].co for i in pv], loc)
                ss = sum(w * w for w in bw) or 1.0
                for cv, w in zip(pv, bw):
                    t = tag_of.get(cv)
                    if t is not None and w > 0:
                        need[t] = max(need.get(t, 0.0), pen * w / ss)
        ce.to_mesh_clear(); hood.evaluated_get(dg).to_mesh_clear()
    set_pose("REST", 1); RIG.data.pose_position = "POSE"
    return need, worst, hits

EXTRA = {}
for it in range(6):
    carrier, tag_of = build_carrier(EXTRA)
    need, worst, hits = clip_scan(carrier, tag_of)
    print(f"carrier clip pass {it}: {hits} contacts, worst {worst*1000:.1f} mm, {len(need)} spots")
    if not need or it == 5:      # last pass keeps its carrier (it was removed with nothing left: puffer, 12 Dec 2026)
        break
    for t, pen in need.items():
        EXTRA[t] = EXTRA.get(t, 0.0) + pen + 0.001
    me = carrier.data
    bpy.data.objects.remove(carrier); bpy.data.meshes.remove(me)
print("carrier extra offsets (mm):", {str(k): round(v * 1000, 1) for k, v in sorted(EXTRA.items(), key=lambda kv: -kv[1])[:8]})

# ================================================================ LEG GUARDS
jean_tree, _, _ = bvh_of("Bottom_jeans")
lm = MB(["brass", "brass_shadow", "brass_hi", "strap"])
def leg_axis(sx, z):
    # follow the thigh/shin bones
    if z >= 0.52:
        t = (z - 0.52) / (0.94 - 0.52); a, b = Vector((0.1, -0.012, 0.52)), Vector((0.095, 0, 0.94))
    else:
        t = (0.52 - z) / (0.52 - 0.10); a, b = Vector((0.1, -0.012, 0.52)), Vector((0.105, 0.01, 0.10))
    p = a.lerp(b, t); p.x *= sx
    return p

def leg_pt(sx, z, ang, off):
    """ang: 0 = front of leg, + towards the outside of that leg."""
    a = math.radians(ang)
    d = Vector((sx * math.sin(a), -math.cos(a), 0))
    o = leg_axis(sx, z)
    hit = outer_hit(jean_tree, o, d, 0.11) or 0.07
    return o + d * (hit + off), d

for sx in (1, -1):
    # knee pad: shallow 8-sided dome
    zk = 0.535
    centre, nk = leg_pt(sx, zk, 0, 0.0)
    rim = []
    for k in range(8):
        a = 2 * math.pi * k / 8
        ang = 44 * math.sin(a)
        z = zk + 0.06 * math.cos(a)
        rim.append(lm.vert(leg_pt(sx, z, ang, 0.004)[0]))
    apex = lm.vert(centre + nk * 0.024)
    for k in range(8):
        lm.face([rim[k], rim[(k + 1) % 8], apex], "brass", out=nk)
    rivet(lm, centre + nk * 0.022, nk, 0.009)

    # shin plate: pillowed 3x2 plate, outer column highlighted
    rows_z = (0.465, 0.335, 0.2)
    cols = (-52, -17, 17, 52)
    g = []
    for ri, z in enumerate(rows_z):
        row = []
        for ci, ang in enumerate(cols):
            inner = 0 < ci < 3 and ri == 1
            off = 0.016 if inner else (0.009 if 0 < ci < 3 else 0.003)
            row.append(lm.vert(leg_pt(sx, z, ang, off)[0]))
        g.append(row)
    for r in range(2):
        for c in range(3):
            mat = "brass_hi" if c == 2 else "brass"
            out = Vector((0, -1, 0))
            lm.face([g[r][c], g[r][c + 1], g[r + 1][c + 1], g[r + 1][c]], mat, out=out)

    # strap around the shin, over the plate
    zs, hs = 0.335, 0.012
    angs = [0, 60, 120, 180, 240, 300]
    lo, hi = [], []
    for ang in angs:
        a2 = ang if ang <= 180 else ang - 360
        off = 0.022 if abs(a2) <= 20 else 0.015
        lo.append(lm.vert(leg_pt(sx, zs - hs, a2, off)[0]))
        hi.append(lm.vert(leg_pt(sx, zs + hs, a2, off)[0]))
    for k in range(6):
        k2 = (k + 1) % 6
        a = math.radians(angs[k] + 30)
        out = Vector((sx * math.sin(a), -math.cos(a), 0))
        lm.face([lo[k], lo[k2], hi[k2], hi[k]], "strap", out=out)

legs = lm.build("Brass_leg_guards", sharp_deg=40)
bind(legs, src_name="Bottom_jeans")

# ================================================================ BRASS KNUCKLES (right hand)
km = MB(["brass", "brass_shadow", "brass_hi"])
# Rebuilt on the final hand (Cam, 11 Dec 2026; the old outline was fitted to the earlier hand and ended up under the fist).
# In the rest pose the right fist points along -x; its curled fingers make a flat front from y -0.018 to 0.040
# (the thumb is further toward -y). The duster is a curved slab laid on that front: each point is found by a ray
# along +x onto the hand, the inner face sits 2.5 mm off it, the outer face 8 mm further out with a raised bump
# over each of the four fingers.
HAND_T = BVHTree.FromPolygons([bpy.data.objects["Hands"].matrix_world @ v.co for v in bpy.data.objects["Hands"].data.vertices],
                              [tuple(p.vertices) for p in bpy.data.objects["Hands"].data.polygons])
KY = [-0.018 + 0.058 * k / 12 for k in range(13)]
KZ = [1.381, 1.396, 1.410]
FING = [-0.011, 0.004, 0.019, 0.033]              # finger centres across the fist
def fist_x(y, z):
    loc = HAND_T.ray_cast(Vector((-1.0, y, z)), Vector((1, 0, 0)), 0.5)[0]
    return loc.x if loc else -0.84
inner, outer = [], []
for z in KZ:
    ri, ro = [], []
    for y in KY:
        x = fist_x(y, z)
        bump = max(0.0, 1 - min(abs(y - f) for f in FING) / 0.0065) ** 2 * (1 if z == KZ[1] else 0.55)
        ri.append(km.vert((x - 0.0025, y, z)))
        ro.append(km.vert((x - 0.0105 - 0.004 * bump, y, z)))
    inner.append(ri); outer.append(ro)
NY = len(KY)
for r in range(len(KZ) - 1):
    for c in range(NY - 1):
        km.face([outer[r][c], outer[r][c + 1], outer[r + 1][c + 1], outer[r + 1][c]], "brass" if r == 0 else "brass_hi", out=Vector((-1, 0, 0)))
        km.face([inner[r][c], inner[r][c + 1], inner[r + 1][c + 1], inner[r + 1][c]], "brass_shadow", out=Vector((1, 0, 0)))
for c in range(NY - 1):                            # top and bottom edges
    km.face([outer[-1][c], outer[-1][c + 1], inner[-1][c + 1], inner[-1][c]], "brass_hi", out=Vector((0, 0, 1)))
    km.face([outer[0][c], outer[0][c + 1], inner[0][c + 1], inner[0][c]], "brass_shadow", out=Vector((0, 0, -1)))
for c, sgn in ((0, -1), (NY - 1, 1)):              # the two ends
    for r in range(len(KZ) - 1):
        km.face([outer[r][c], outer[r + 1][c], inner[r + 1][c], inner[r][c]], "brass_shadow", out=Vector((0, sgn, 0)))
knuckles = km.build("Brass_knuckles", sharp_deg=50)
bind(knuckles, bone="hand.R")

# ================================================================ tags + save
info = {
    "Brass_plated_helmet": "head",
    "Brass_plate_carrier": "body",
    "Brass_leg_guards": "legs",
    "Brass_knuckles": "weapon",
}
for name, slot in info.items():
    ob = bpy.data.objects[name]
    ob["item"] = name.replace("_", " ").replace("Brass ", "Brass ", 1)
    ob["slot"] = slot
    ob["level"] = 30
    ob.data.calc_loop_triangles()
    print(f"{name:22s} {len(ob.data.loop_triangles):4d} tris")

total = 0
for ob in bpy.data.objects:
    if ob.type == "MESH" and ob.parent == RIG:
        ob.data.calc_loop_triangles(); total += len(ob.data.loop_triangles)
print("TOTAL with full brass set:", total)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
