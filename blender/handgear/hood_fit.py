"""Welding hood over the hair (15 Dec 2026, Cam: "go ahead" on fitting the hood over every haircut).
exec'd by export3d.py after the held items are on the rig (needs cut_key, scalp_patch, gone_points, CC, THD, _hd, PARTS, RIG).
The hood (Held_hood: shell, lens, head band) is rigid on the head bone and only shows while welding. Like the hats, every
Hair_* gets a shape key Hat_hood that draws in the hair the hood passes through (rest pose, the hats' rule), then any hair
face that still cuts the hood in a WeldStart/WeldLoop frame is drawn 3 mm closer to the scalp until none does (the hair is
weighted like the skin under it, the hood is rigid, so they move a little apart in the nod). Scalp_hood_<cut> is the
hair-coloured scalp under hair pressed down to it. The page turns the key and the patch on while the hood shows."""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HOOD = bpy.data.objects["Held_hood"]
dg = bpy.context.evaluated_depsgraph_get()


def world_tris(o):
    e = o.evaluated_get(dg); me = e.to_mesh(); mw = e.matrix_world
    pts = [mw @ v.co for v in me.vertices]; tris = []
    me.calc_loop_triangles()
    for t in me.loop_triangles: tris.append(tuple(t.vertices))
    e.to_mesh_clear(); return pts, tris


def weld_frames():
    out = []
    for an in ("WeldStart", "WeldLoop"):
        a = bpy.data.actions[an]; f0, f1 = map(int, a.frame_range)
        out += [(a, f) for f in range(f0, f1 + 1)]
    return out


ad = RIG.animation_data; mute0 = [(t, t.mute) for t in ad.nla_tracks]; act0 = ad.action
for t, _ in mute0: t.mute = True
FR = weld_frames()


def pose(a, f):
    ad.action = a
    if hasattr(ad, "action_slot") and a.slots: ad.action_slot = a.slots[0]
    bpy.context.scene.frame_set(f); bpy.context.view_layer.update()


RIG.data.pose_position = "REST"; bpy.context.view_layer.update()
hp, ht = world_tris(HOOD)
TH = BVHTree.FromPolygons(hp, ht)
RIG.data.pose_position = "POSE"
# how far pressed hair stays off the scalp: the long cuts' crowns are a few big faces that dip under the curved scalp
# between their corners (skin showed through at 1 mm), the short cuts are dense
FLOOR = {'Hair_shoulder': .005, 'Hair_swept': .008, 'Hair_pony': .005, 'Hair_bun': .005}
for _c in ('shoulder', 'swept', 'pony'):  # the fringe cuts (16 Dec 2026) are those cuts with bangs added
    for _s in 'ABC': FLOOR['Hair_%sfr%s' % (_c, _s)] = FLOOR['Hair_' + _c]
HAIRS = [o for o in PARTS if o.name.startswith("Hair_")]
for o in HAIRS:
    if not (o.data.shape_keys and "Hat_hood" in o.data.shape_keys.key_blocks): cut_key(o, TH, THD, "Hat_hood")
# big hair faces can pass over the thin band without crossing it (their corners are not over the band): a face whose
# middle or edge middles lie outside the band along the ray from the head centre has all its corners drawn in to the band
for o in HAIRS:
    kb = o.data.shape_keys.key_blocks["Hat_hood"]; n = 0
    for _ in range(6):
        moved = 0; co = [k.co.copy() for k in kb.data]
        for pg in o.data.polygons:
            vs = list(pg.vertices); smp = [sum((co[i] for i in vs), Vector()) / len(vs)] + [(co[vs[k]] + co[vs[(k + 1) % len(vs)]]) / 2 for k in range(len(vs))]
            lim = None
            for q in smp:
                d = q - CC; r = d.length; hh = TH.ray_cast(CC, d / r, 1.0)
                if hh[0] and (hh[0] - CC).length - .005 < r: lim = (hh[0] - CC).length - .005 if lim is None else min(lim, (hh[0] - CC).length - .005)
            if lim is None: continue
            for i in vs:
                d = co[i] - CC; r = d.length; dn = d / r; l2 = lim
                h = THD.ray_cast(CC + dn * .4, -dn, .5)
                if h[0]: l2 = max(l2, (h[0] - CC).length + FLOOR.get(o.name, .001))
                if r > l2 + 1e-4: kb.data[i].co = CC + dn * l2; moved += 1
        n += moved
        if not moved: break
    print("hood cover", o.name, "points drawn in", n)
# frames: hair (with only Hat_hood on) against the hood
for o in HAIRS:
    kbs = o.data.shape_keys.key_blocks; old = {k.name: k.value for k in kbs}
    for k in kbs: k.value = 0
    kb = kbs["Hat_hood"]; kb.value = 1
    for it in range(40):
        hit = set()
        for a, f in FR[::2]:
            pose(a, f)
            p1, t1 = world_tris(o); p2, t2 = world_tris(HOOD)
            B1 = BVHTree.FromPolygons(p1, t1); B2 = BVHTree.FromPolygons(p2, t2)
            for i, j in B1.overlap(B2): hit.update(t1[i])
        if not hit: break
        for i in hit:
            c = kb.data[i].co; d = c - CC; r = d.length
            lim = r - .003
            h = THD.ray_cast(CC + d.normalized() * .4, -d.normalized(), .5)
            if h[0]: lim = max(lim, (h[0] - CC).length + FLOOR.get(o.name, .001))  # 5 mm off the scalp, so big hair faces never dip under it (the band is 10 mm clear of the head in every frame)
            kb.data[i].co = CC + d.normalized() * lim
        o.data.update()
    print("hood fit", o.name, "passes", it + 1, "left", len(hit))
    left = 0  # every frame, not every 2nd
    for a, f in FR:
        pose(a, f); p1, t1 = world_tris(o); p2, t2 = world_tris(HOOD)
        left += len(BVHTree.FromPolygons(p1, t1).overlap(BVHTree.FromPolygons(p2, t2)))
    print("hood check", o.name, "crossings over all weld frames", left)
    for k in kbs: k.value = old.get(k.name, 0)
# report: the head itself against the hood band in the weld frames (the hood is rigid, the head's skin is not)
worst = 0
for a, f in FR[::2]:
    pose(a, f)
    p1, t1 = world_tris(_hd); p2, t2 = world_tris(HOOD)
    n = len(BVHTree.FromPolygons(p1, t1).overlap(BVHTree.FromPolygons(p2, t2))); worst = max(worst, n)
print("hood vs head: most crossing triangle pairs in a frame", worst)
for t, m in mute0: t.mute = m
ad.action = act0; bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
for o in HAIRS:
    # the patch covers the whole scalp under the cut (not only under the points the key moved): the key draws in whole big
    # faces behind the band too, and the long cuts' faces then dip under the scalp between their corners
    me = o.data; me.calc_loop_triangles(); BHR = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(t.vertices) for t in me.loop_triangles])
    under = [v.co.copy() for v in _hd.data.vertices if 1.5 < v.co.z and (v.co - CC).length < .16 and BHR.ray_cast(CC, (v.co - CC).normalized(), .3)[0] is not None]
    if gone_points(o, "Hat_hood"): under += gone_points(o, "Hat_hood")
    sp = scalp_patch(_hd, under if gone_points(o, "Hat_hood") else [], THD, "Scalp_hood_" + o.name[5:], reach=.02)
    if sp:  # the head's skin is not rigid on the head bone: the patch takes the weights of the skin under it
        from mathutils.kdtree import KDTree
        kd = KDTree(len(_hd.data.vertices))
        for v in _hd.data.vertices: kd.insert(v.co, v.index)
        kd.balance(); gn = {g.index: g.name for g in _hd.vertex_groups}
        for g in list(sp.vertex_groups): sp.vertex_groups.remove(g)
        for v in sp.data.vertices:
            for ge in _hd.data.vertices[kd.find(v.co)[1]].groups:
                vg = sp.vertex_groups.get(gn[ge.group]) or sp.vertex_groups.new(name=gn[ge.group]); vg.add([v.index], ge.weight, "REPLACE")
    if sp: print("hood patch", sp.name, "under", len(under), "faces", len(sp.data.polygons), "z", round(min(v.co.z for v in sp.data.vertices), 3), round(max(v.co.z for v in sp.data.vertices), 3))
    if sp:
        sp.parent = RIG; sp.modifiers.new("Armature", "ARMATURE").object = RIG
        if "hair" in bpy.data.materials: sp.data.materials[0] = bpy.data.materials["hair"]
        PARTS.append(sp)
