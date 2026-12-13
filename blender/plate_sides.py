"""Plate sides down to the carrier (12 Dec 2026, Cam: "Give the plates sides so they don't look like they're floating").
Runs last on the brass set, after armor_refit.py and carrier_clipfix.py. For the carrier basis and every Fit_<top> key:
  - each plate's back face (the brass_shadow-only corner points) sits flat just outside the outermost carrier fabric behind
    it, and the plate is THICK thick (its front sits THICK in front of the back face) (both whole plates move out if needed);
  - a side wall (brass_shadow) runs round each plate from its back edge down onto the fabric, following the carrier's
    curve point by point (SIDE_N points per edge), so there is no see-through gap under the plate from any angle.
The side wall is added once (new verts skinned like the nearest plate corner); running again only re-places it.
Usage: python -I plate_sides.py "Marlowe player brass set.blend"   (saves in place)"""
import bpy, bmesh, sys, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
THICK, SINK, NX, NZ = 0.010, 0.0005, 8, 6
OUT = 0.01   # plates stand 1 cm off the fabric (Cam: "Put plates in 1 cm" after 2 cm)
MAXWALL = OUT + 0.03   # at a plate corner over the panel's edge the fabric turns back; the wall stops 3 cm past the plate gap
BS = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=BS)
ob = bpy.data.objects["Brass_plate_carrier"]; me = ob.data
mats = [m.name.split(".")[0] for m in me.materials]; SH = mats.index("brass_shadow")
vm = {}
for p in me.polygons:
    for v in p.vertices: vm.setdefault(v, set()).add(mats[p.material_index])
if "plate_side" not in ob.vertex_groups:
    ob.vertex_groups.new(name="plate_side")   # marks the side-wall points (weight 0, deform only via the bone groups)
SG = ob.vertex_groups["plate_side"].index
side_old = {v.index for v in me.vertices if any(g.group == SG for g in v.groups)}
PLATE = {"brass", "brass_hi", "brass_shadow"}
PV = [i for i, m in vm.items() if m <= PLATE and i not in side_old]
BACK = [i for i in PV if vm[i] == {"brass_shadow"}]; FRONT = [i for i in PV if i not in BACK]
CARF = [tuple(p.vertices) for p in me.polygons if mats[p.material_index] == "carrier"]
# pouches: each one is the set of points joined by pouch faces
_pf = [set(p.vertices) for p in me.polygons if mats[p.material_index] == "pouch"]; POUCHES = []
while _pf:
    g = _pf.pop(); grow = True
    while grow:
        grow = False
        for f in list(_pf):
            if f & g: g |= f; _pf.remove(f); grow = True
    POUCHES.append(sorted(g))
keys = [k.name for k in me.shape_keys.key_blocks]
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
dl = bm.verts.layers.deform.verify(); SL = {k: bm.verts.layers.shape[k] for k in keys}
basis = keys[0]
SIDE = {i: (1 if bm.verts[i][SL[basis]].y > 0 else -1) for i in PV}
def side(i): return SIDE[i]
# build the walls once: per side a ring of (NX+NZ)*2 points on the back rectangle's edge, two layers (top at the plate,
# bottom on the fabric), stored as {side: [(top, bottom), ...]}
ring = {}
if not side_old:
    for sy in (1, -1):
        bm.verts.ensure_lookup_table(); bk = [i for i in BACK if side(i) == sy]; ref = bm.verts[bk[0]]
        n = 2 * (NX + NZ); pairs = []
        for k in range(n):
            a = bm.verts.new(); b = bm.verts.new()
            for v in (a, b):
                for g, w in ref[dl].items(): v[dl][g] = w
                v[dl][SG] = 0.0
            pairs.append((a, b))
        for k in range(n):
            (a, b), (c, d) = pairs[k], pairs[(k + 1) % n]
            f = bm.faces.new((a, c, d, b)); f.material_index = SH
        ring[sy] = pairs
    bm.verts.index_update(); bm.verts.ensure_lookup_table()
else:
    for sy in (1, -1):
        ids = sorted(i for i in side_old if (bm.verts[i][SL[basis]].y > 0) == (sy > 0))
        ring[sy] = [(bm.verts[ids[2 * k]], bm.verts[ids[2 * k + 1]]) for k in range(len(ids) // 2)]
def perim(x0, x1, z0, z1):   # NX points along the bottom, NZ up the right, NX along the top, NZ down the left
    out = []
    for k in range(NX): out.append((x0 + (x1 - x0) * k / NX, z0))
    for k in range(NZ): out.append((x1, z0 + (z1 - z0) * k / NZ))
    for k in range(NX): out.append((x1 - (x1 - x0) * k / NX, z1))
    for k in range(NZ): out.append((x0, z1 - (z1 - z0) * k / NZ))
    return out
TILT = {}
for key in keys:
    L = SL[key]; co = [v[L].copy() for v in bm.verts[:len(me.vertices)]]
    BC = BVHTree.FromPolygons(co, CARF)
    def hit(x, z, sy):
        h = BC.ray_cast(Vector((x, sy * 0.45, z)), Vector((0, -sy, 0)), 0.6)[0]
        return abs(h.y) if h is not None and h.y * sy > 0 else None
    for sy in (1, -1):
        bk = [i for i in BACK if side(i) == sy]; fr = [i for i in FRONT if side(i) == sy]; al = bk + fr
        xs = [co[i].x for i in bk]; zs = [co[i].z for i in bk]; x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
        zc = (z0 + z1) / 2; d0 = sum(abs(co[i].y) for i in bk) / len(bk)
        # plate frame from the basis shape (an upright plate): s up the plate, t out from its back face
        loc = {i: (bm.verts[i][SL[basis]].x, bm.verts[i][SL[basis]].z - zc,
                   abs(bm.verts[i][SL[basis]].y) - sum(abs(bm.verts[j][SL[basis]].y) for j in bk) / len(bk)) for i in al}
        # plate thickness (Cam: "Front and back plates stick out too much bring them in 8 cm"): the back face stays on the
        # fabric, so the front comes in by thinning the plate to THICK; its grooves and bolt heads scale with it
        tf = sorted(loc[i][2] for i in fr)[len(fr) // 2]
        if tf > 1e-4:
            for i in fr: loc[i] = (loc[i][0], loc[i][1], loc[i][2] * THICK / tf)
        hs = [(z, h) for gx in range(9) for gz in range(9)
              for x, z in [(x0 + (x1 - x0) * gx / 8, z0 + (z1 - z0) * gz / 8)] if (h := hit(x, z, sy)) is not None]
        b = 0.0   # plates stay upright (a tilt for the heavy body was dropped: Cam, the heavy body is NPC-only, no carrier)
        th = math.atan(b); cs, sn = math.cos(th), math.sin(th)
        D = max((h - (z - zc) * b + 0.001 / cs for z, h in hs), default=d0) + OUT
        for i in al:
            x, sv, tv = loc[i]
            bm.verts[i][L] = Vector((x, sy * (D + sv * sn + tv * cs), zc + sv * cs - tv * sn))
        # side walls: round the back face's edge, straight back (along y) onto the fabric
        bz0, bz1 = min(loc[i][1] for i in bk), max(loc[i][1] for i in bk)
        for (a, bb), (x, sv) in zip(ring[sy], perim(x0, x1, bz0, bz1)):
            top = Vector((x, D + sv * sn, zc + sv * cs))
            h = hit(x, top.z, sy); yl = max(h - SINK, top.y - MAXWALL) if h is not None else top.y
            a[L] = Vector((x, sy * top.y, top.z)); bb[L] = Vector((x, sy * min(yl, top.y), top.z))
        TILT[key, sy] = math.degrees(th)
        # pouches on this plate: their back face sits on the plate's front face, depth kept (Cam: "Pockets are now
        # disconnected from the plate. Put the back of the pockets on the surface of the plate")
        fy = sorted(abs(bm.verts[i][L].y) for i in fr)[len(fr) // 2]
        for grp in POUCHES:
            if co[grp[0]].y * sy <= 0: continue
            ds = sorted(grp, key=lambda i: abs(co[i].y)); back, front = ds[:len(ds) // 2], ds[len(ds) // 2:]
            depth = sum(abs(co[i].y) for i in front) / len(front) - sum(abs(co[i].y) for i in back) / len(back)
            for i in back: bm.verts[i][L] = Vector((co[i].x, sy * (fy + 0.0005), co[i].z))
            for i in front: bm.verts[i][L] = Vector((co[i].x, sy * (fy + 0.0005 + depth), co[i].z))
    print(f"{key}: plates and side walls set")
for v in bm.verts: v.co = v[SL[basis]]
# wall normals face away from the plate's middle
for sy in (1, -1):
    pts = [a[SL[basis]] for a, b in ring[sy]]; c = sum(pts, Vector()) / len(pts)
    for a, b in ring[sy]:
        for f in a.link_faces:
            f.normal_update()
            if f.normal.dot(f.calc_center_median() - c) < 0: f.normal_flip()
bm.to_mesh(me); bm.free(); me.update()
print("tris", sum(len(p.vertices) - 2 for p in me.polygons))
bpy.ops.wm.save_mainfile()
