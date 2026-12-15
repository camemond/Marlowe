"""Welding hood flips down on the nod, part 2 of 2 (15 Dec 2026; part 1 and the why are in hood_hinge.py).

exec'd by export3d.py right after hood_fit.py (needs RIG, PARTS, _hd, world_tris, pose, FR from there), which fitted the
hair under the whole hood DOWN, hinge parts included. This splits it:
  Held_hood   keeps the points marked hood_band (head band, knobs): stays on the head;
  Hood_shell  the shell, lens, lens frame and arms, a child of Held_hood with its origin on the pivot and local X along it.
              The page (3d-test/template.html hoodAngle) turns it round its local X: HOOD_UP degrees (up on top of the
              head) through WeldStart until frame 16, falling by 18 (the nod), down through WeldLoop.
Then it checks, every weld frame and half frames of the fall, the shell and the band against the head, the face, every beard
and every haircut (with its Hat_hood key on, as the page shows them).
Env HOODSCAN="ang:dy:dz,..." checks other up angles and pivots (moved dy back, dz up from the built one, metres)."""
import bpy, os, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import bmesh

HOOD_UP = float(os.environ.get("HOODUP", "-90"))
DROP = 18                                            # WeldStart frame where the hood is down (the nod)
FALL = 2                                             # frames it takes to fall (16 to 18), speeding up like a dropped lid


def hood_angle(clip, f, up=None):
    """the page's rule (3d-test/template.html hoodAngle): up until DROP-FALL in WeldStart, falls by DROP, down after"""
    up = HOOD_UP if up is None else up
    if clip != "WeldStart" or f >= DROP: return 0.0
    if f <= DROP - FALL: return up
    t = (f - (DROP - FALL)) / FALL; return up * (1 - t * t)


hood = bpy.data.objects["Held_hood"]
me = hood.data
hinge = Vector(hood["hinge"]); ax = Vector(hood["hinge_ax"])
keep = {i for i, d in enumerate(me.attributes["hood_band"].data) if d.value}
# Hood_shell's frame: X along the hinge, Y/Z as close to Held_hood's own as possible
yv = Vector((0, 1, 0)); yv = (yv - ax * yv.dot(ax)).normalized(); zv = ax.cross(yv)
R = Matrix((ax, yv, zv)).transposed().to_4x4()
F = Matrix.Translation(hinge) @ R
Fi = F.inverted()
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
bs = bm.copy(); bs.verts.ensure_lookup_table()
bmesh.ops.delete(bs, geom=[bs.verts[i] for i in keep], context="VERTS")
for v in bs.verts: v.co = Fi @ v.co
sme = bpy.data.meshes.new("Hood_shell")
bs.to_mesh(sme); bs.free()
for m in me.materials: sme.materials.append(m)   # the lens frame uses item_hood_band, so every slot stays
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in keep], context="VERTS")
bm.to_mesh(me); bm.free(); me.update()
for a in ("hood_band",):
    for m2 in (me, sme):
        if a in m2.attributes: m2.attributes.remove(m2.attributes[a])
shell = bpy.data.objects.new("Hood_shell", sme)
bpy.context.scene.collection.objects.link(shell)
shell.parent = hood; shell.matrix_parent_inverse.identity(); shell.matrix_basis = F
bpy.context.view_layer.update()
print("hood split: band+knobs", len(me.vertices), "verts; shell", len(sme.vertices), "verts; hinge (Held_hood frame)",
      tuple(round(a, 4) for a in hinge), "axis", tuple(round(a, 3) for a in ax))

SHIFT = Vector()   # scan only: a pivot moved from the built one, in Hood_shell's frame


def set_up(deg):
    M = Matrix.Translation(SHIFT) @ Matrix.Rotation(math.radians(deg), 4, "X") @ Matrix.Translation(-SHIFT)
    shell.matrix_basis = F @ M; bpy.context.view_layer.update()


def bvh(o):
    p, t = world_tris(o); return BVHTree.FromPolygons(p, t), p


def check(deg, label):
    """crossing triangle pairs between the hood (shell, and band with struts) and each body part: worst frame up / down"""
    ad = RIG.animation_data; mute0 = [(t, t.mute) for t in ad.nla_tracks]; act0 = ad.action
    for t, _ in mute0: t.mute = True
    others = [o for o in [_hd, bpy.data.objects.get("Face")] if o] + [o for o in PARTS if o.name.startswith("Beard_")]
    hairs = [o for o in PARTS if o.name.startswith("Hair_")]
    res = {}
    for o in others + hairs:
        old = None
        if o in hairs:
            kbs = o.data.shape_keys.key_blocks; old = {k.name: k.value for k in kbs}
            for k in kbs: k.value = 0
            kbs["Hat_hood"].value = 1
        up = dn = 0; clr = 9.0
        steps = [(a, f, hood_angle(a.name, f, deg)) for a, f in FR]
        steps += [(a, f, hood_angle(a.name, f + .5, deg)) for a, f in FR if a.name == "WeldStart" and DROP - FALL <= f < DROP]
        for a, f, ang in steps:
            set_up(ang); pose(a, f)
            B1, _ = bvh(o); B2, p2 = bvh(shell); B3, _ = bvh(hood)
            n = len(B1.overlap(B2)) + len(B1.overlap(B3))
            if ang:
                up = max(up, n)
                for q in p2[::3]:
                    h = B1.find_nearest(q)
                    if h[0] is not None: clr = min(clr, h[3])
            else: dn = max(dn, n)
        res[o.name] = (up, dn, clr)
        if old:
            for k in kbs: k.value = old.get(k.name, 0)
    for t, m in mute0: t.mute = m
    ad.action = act0; set_up(0); bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
    bad = {k: v[:2] for k, v in res.items() if v[0] or v[1]}
    print("hood %s up %d: worst crossings up/down per part:" % (label, deg), bad or "none",
          "| closest shell-to-part gap while up: %.1f mm (%s)" % min(((v[2] * 1000, k) for k, v in res.items())))
    return res


scan = os.environ.get("HOODSCAN")
if scan:
    for s in scan.split(","):
        a = [float(x) for x in s.split(":")] + [0, 0]
        SHIFT = R.inverted().to_3x3() @ Vector((0, a[1], a[2]))
        check(a[0], "scan dy %.3f dz %.3f" % (a[1], a[2]))
    SHIFT = Vector()
else:
    check(HOOD_UP, "check")
set_up(0)
