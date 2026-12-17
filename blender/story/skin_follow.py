# Marlowe: haircuts, scalp patches, beards and hats move with the skin under them (17 Dec 2026, Cam: "as the player does
# these animations the hair comes off the back of their head").
# The approved head is not rigid: its head-bone weight falls from 1.0 at the crown to 0.8 at ear height and 0.5 at the jaw
# (the rest follows the neck), but the short haircuts, their scalp patches, the beards and the hats were all 100% on the
# head bone. When he leans over a bench or a bin the head turns 30-40 degrees on the neck, the skin at the back of the head
# lags behind and came out through the hair (bare skin over the whole back of the head).
# exec'd by export3d.py just before the export: every point of those pieces that is fully on the head bone takes the
# weights of the head's surface right under it (nearest point on the Head, blended between that face's corners, 4 bones).
# Pieces that already follow the skin (the long cuts, the long beard) keep their weights. Needs PARTS, items, RIG.
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc
def _skin_follow():
    hd = bpy.data.objects["Head"]; me = hd.data; mw = hd.matrix_world
    co = [mw @ v.co for v in me.vertices]
    me.calc_loop_triangles(); tris = [tuple(t.vertices) for t in me.loop_triangles]
    bvh = BVHTree.FromPolygons(co, tris)
    gn = {g.index: g.name for g in hd.vertex_groups}; bones = set(b.name for b in RIG.data.bones)
    W = [{gn[g.group]: g.weight for g in v.groups if gn.get(g.group) in bones and g.weight > 0} for v in me.vertices]
    done = []
    for o in [o for o in PARTS + items if o.type == "MESH" and o.name.startswith(("Hair_", "Scalp_", "Beard_", "Hat_"))]:
        if "head" not in o.vertex_groups: continue
        on = {g.index: g.name for g in o.vertex_groups}; ow = o.matrix_world; n = 0
        for v in o.data.vertices:
            w = {on[g.group]: g.weight for g in v.groups if on.get(g.group) in bones and g.weight > 1e-4}
            if set(w) != {"head"}: continue                      # already follows the skin
            p, _, fi, _ = bvh.find_nearest(ow @ v.co)
            if p is None: continue
            t = tris[fi]; bw = poly_3d_calc([co[i] for i in t], p); mix = {}
            for i, b in zip(t, bw):
                for k, x in W[i].items(): mix[k] = mix.get(k, 0) + x * b
            top = sorted(mix.items(), key=lambda kv: -kv[1])[:4]; s = sum(x for _, x in top)
            if s <= 0: continue
            for g in o.vertex_groups:
                if g.name in bones: g.remove([v.index])
            for k, x in top:
                (o.vertex_groups.get(k) or o.vertex_groups.new(name=k)).add([v.index], x / s, "REPLACE")
            n += 1
        if n: done.append(o.name)
    print("skin follow:", len(done), "pieces")
_skin_follow()
