"""Hair under a hat (Cam, 13 Dec: "Only remove hair where the hat touches"): adds a shape key, named after the hat,
to a Hair_* object. Only the hair the hat covers is removed: a hair point whose line from the middle of the head
passes through the hat's crown, band or strap, and that sticks out through the hat, is pulled in to just inside it.
Hair that already fits under the hat isn't moved. All other hair
stays exactly as built (hair below the band, hair showing through the snapback's strap opening, an afro's sides).
The bill doesn't count. Use: exec this file, then cut_key(hair_obj, hat_tree, head_tree, key_name);
hat_tree = hat_bvh(hat_obj) built in the rest pose."""
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
CC = Vector((0, 0, 1.66))
def hat_bvh(hat, back=False, bill=True):
    """BVH of the hat without its bill (bill faces: in front of the head (or behind it for a backwards cap) and
    no higher than the band). bill=False for hats with no bill (the Beanie): the whole hat counts."""
    bm = bmesh.new(); bm.from_mesh(hat.data)
    def bandz(y): return (1.672 - .14 * y) if back else (1.676 - .22 * y)
    sgn = 1 if back else -1
    kill = [] if not bill else [f for f in bm.faces if sgn * f.calc_center_median().y > .06 and f.calc_center_median().z < bandz(f.calc_center_median().y) + .006]
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    t = BVHTree.FromBMesh(bm); bm.free(); return t
def cut_key(o, THAT, THD, name):
    if not o.data.shape_keys: o.shape_key_add(name='Basis', from_mix=False)
    k = o.shape_key_add(name=name, from_mix=False); n = 0
    for i, v in enumerate(o.data.vertices):
        p = v.co.copy(); d = p - CC; r = d.length
        if r < 1e-6: continue
        d = d / r
        hh = THAT.ray_cast(CC, d, 1.0)
        if not hh[0]: continue
        lim = (hh[0] - CC).length - .005  # just inside the hat
        h = THD.ray_cast(CC + d * .4, -d, .5)
        if h[0]: lim = max(lim, (h[0] - CC).length - .004)
        if r > lim: k.data[i].co = CC + d * lim; n += 1
    return n

def removed_points(o, key):
    """Rest positions of the hair points a hat key moves, projected onto the scalp."""
    kb = o.data.shape_keys.key_blocks[key]; out = []
    for i, v in enumerate(o.data.vertices):
        if (kb.data[i].co - v.co).length > 1e-5: out.append(v.co.copy())
    return out
def sunk_points(o, key, THD):
    """Cam, 16 Dec: shoulder-length hair showed skin under hats. A hat key presses the hair's big faces down, and between their
    corners they dip under the scalp where no pressed point is near, so the hair-coloured patch missed them. These are points
    on the hair's faces (in the key's shape) that lie under the scalp; add them to the patch's points."""
    kb = o.data.shape_keys.key_blocks[key]; out = []
    W = [(1/3, 1/3, 1/3), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6), (.5, .5, 0), (0, .5, .5), (.5, 0, .5)]
    for p in o.data.polygons:
        vs = [kb.data[i].co for i in p.vertices]
        for a in range(1, len(vs) - 1):
            for w in W:
                c = vs[0] * w[0] + vs[a] * w[1] + vs[a + 1] * w[2]; d = c - CC; r = d.length
                if r < 1e-6: continue
                d = d / r; h = THD.ray_cast(CC + d * .4, -d, .5)
                if h[0] and r < (h[0] - CC).length + .0015: out.append(c.copy())
    return out
def press_clear(o, key, hat, THD, step=.003, passes=14, deep=.022):
    """Hair faces that still cut the hat (bill and strap included) after cut_key are drawn `step` closer to the head centre,
    pass after pass, until none does (never more than `deep` under the scalp). For hats a cut has no fitted key for."""
    from mathutils.bvhtree import BVHTree
    kb = o.data.shape_keys.key_blocks[key]
    TH_ = BVHTree.FromPolygons([v.co.copy() for v in hat.data.vertices], [list(q.vertices) for q in hat.data.polygons])
    polys = [list(q.vertices) for q in o.data.polygons]; n = 0
    for _ in range(passes):
        T2 = BVHTree.FromPolygons([d.co.copy() for d in kb.data], polys)
        hit = {i for a, b in T2.overlap(TH_) for i in polys[a]}
        if not hit: break
        for i in hit:
            p = kb.data[i].co; d = p - CC; r = d.length
            if r < 1e-6: continue
            d = d / r; h = THD.ray_cast(CC + d * .4, -d, .5)
            lo = (h[0] - CC).length - deep if h[0] else r - step
            kb.data[i].co = CC + d * max(lo, r - step); n += 1
    return n
def scalp_patch(head, pts, THD, name, reach=.014, lift=.0015, hair=None, that=None):
    """Cam, 13 Dec: where a hat removes hair, the scalp there turns the hair colour. A thin copy of the head's
    faces near the removed hair, lifted 1.5 mm, with material 'hair' (so it takes the hair colour), weighted to the
    head bone. Returns the new object (or None when nothing was removed)."""
    from mathutils.kdtree import KDTree
    sp = []
    for p in pts:
        d = (p - CC).normalized(); h = THD.ray_cast(CC + d * .4, -d, .5)
        if h[0]: sp.append(h[0])
    if not sp: return None
    kd = KDTree(len(sp))
    for i, p in enumerate(sp): kd.insert(p, i)
    kd.balance()
    bm = bmesh.new(); bm.from_mesh(head.data)
    keep = {f for f in bm.faces if kd.find(f.calc_center_median())[2] < reach or any(kd.find(v.co)[2] < reach * .7 for v in f.verts)}
    if hair is not None:
        # Cam, 16 Dec: "the players sideburns extend down their face" with a hat on. The head's faces at the temple are long
        # triangles that run down the cheek, so the patch showed as dark spikes below the hat. Keep a face only when every
        # corner is under the haircut itself (its rest shape) or under the hat.
        from mathutils.bvhtree import BVHTree
        THR = BVHTree.FromPolygons([v.co.copy() for v in hair.data.vertices], [list(q.vertices) for q in hair.data.polygons])
        def under(co):
            d = (co - CC).normalized()
            if THR.ray_cast(co - d * .004, d, .08)[0]: return True
            # under hair that hangs (long cuts at the nape and behind the ears): straight out from the head's upright axis
            hz = Vector((co.x, co.y, 0))
            if hz.length > 1e-4 and THR.ray_cast(co - hz.normalized() * .004, hz.normalized(), .08)[0]: return True
            return bool(that and that.ray_cast(co, d, .08)[0])
        ok = {v: under(v.co) or kd.find(v.co)[2] < reach * .7 for f in keep for v in f.verts}   # ... or right at a pressed point
        keep = {f for f in keep if all(ok[v] for v in f.verts)}
        if not keep: bm.free(); return None
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f not in keep], context='FACES')
    bm.normal_update()
    for v in bm.verts: v.co += v.normal * lift
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for poly in me.polygons: poly.material_index = 0; poly.use_smooth = True
    m = bpy.data.materials.get('hair') or bpy.data.materials.new('hair')
    me.materials.clear(); me.materials.append(m)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    vg = ob.vertex_groups.new(name='head'); vg.add(list(range(len(me.vertices))), 1.0, 'REPLACE')
    return ob
