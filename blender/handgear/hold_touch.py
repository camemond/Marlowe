"""Round 5 hand positions (14 Dec 2026, Cam: "glass bottle, rspike, throwing knife, welding torch should move to touch palm of hand",
"slingshot should be moved to touch other side of hand", "wrist rocket should flip upside down from its current position").
Works in each item's Hold_ pose on the slim Hands (rigged base), in the hand bone's frame (palm = local -Z).
Palm items: slide along local +Z (toward the palm) until the item is GAP from the hand.
Slingshot: slide across the hand (from its side to the opposite side, perpendicular to its handle) until it clears the hand by GAP.
Wrist-rocket: turned 180 degrees round its own Y axis through the middle of its foam handle, so the handle stays in the fist,
the fork points the other way along the handle (upside down) and the wrist brace still runs back along the forearm.
Usage: python3 -I hold_touch.py <rigged blend> <animations blend> <held items blend> <held out>"""
import bpy, sys, os, math
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
RB, AB, HB, HO = sys.argv[-4:]
GAP = float(os.environ.get('GAP', .0015))
bpy.ops.wm.open_mainfile(filepath=HB)
IT = {}
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith('Held_') and 'grip' in o:
        g = list(o['grip']); IT[o.name[5:]] = (o['bone'], Matrix([g[0:4], g[4:8], g[8:12], g[12:16]]), [v.co.copy() for v in o.data.vertices])
bpy.ops.wm.open_mainfile(filepath=RB)
with bpy.data.libraries.load(AB) as (s, d): d.actions = [a for a in s.actions if a.startswith('Hold_')]
RIG = bpy.data.objects['Marlowe_rig']; RIG.animation_data_create(); H = bpy.data.objects['Hands']
def setup(it):
    a = bpy.data.actions['Hold_' + it]; RIG.animation_data.action = a
    try: RIG.animation_data.action_slot = a.slots[0]
    except Exception: pass
    bpy.context.scene.frame_set(int(a.frame_range[0])); bpy.context.view_layer.update()
    b = IT[it][0]; l, r, s = RIG.pose.bones[b].matrix.decompose(); P = RIG.matrix_world @ Matrix.Translation(l) @ r.to_matrix().to_4x4()
    me = H.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); MW = P.inverted() @ H.matrix_world
    sx = 1 if b.endswith('L') else -1
    keep = {i for i, v in enumerate(me.vertices) if sx * (H.matrix_world @ v.co).x > 0}
    vs = [MW @ v.co for v in me.vertices]; fs = [tuple(p.vertices) for p in me.polygons if all(i in keep for i in p.vertices)]
    return P, vs, fs, [vs[i] for i in keep]
def dmin(bvh, pts): return min(bvh.find_nearest(p)[3] for p in pts)
def axis(pts):
    c = sum(pts, Vector()) / len(pts); C = Matrix(((0,) * 3,) * 3)
    for p in pts:
        q = p - c
        for i in range(3):
            for j in range(3): C[i][j] += q[i] * q[j]
    v = Vector((1, .3, .2))
    for _ in range(60): v = (C @ v).normalized()
    return c, v
NEW = {}
def palmc(hv):
    band = [v for v in hv if .015 < v.y < .075]; zs = sorted(v.z for v in band); zq = zs[len(zs) // 4]
    low = [v for v in band if v.z <= zq]; return sum(low, Vector()) / len(low)
def slide(pts, d, bvh, stop):
    t = 0
    while not stop([p + d * t for p in pts]) and t < .2: t += .0005
    return t
for it in ['bottle', 'rspike', 'tknife', 'torch']:
    b, G, lv = IT[it]; P, vs, fs, hv = setup(it); bvh = BVHTree.FromPolygons(vs, fs)
    pts = [G @ v for v in lv]; pc = palmc(hv); c, ax = axis(pts)
    q = c + ax * (pc - c).dot(ax); d = pc - q; d.normalize()
    d0 = dmin(bvh, pts); t = slide(pts, d, bvh, lambda ps: dmin(bvh, ps) <= GAP)
    NEW[it] = Matrix.Translation(d * t); print(it, 'was %.1f mm off, moved %.1f mm toward the palm %s' % (d0 * 1000, t * 1000, [round(x, 2) for x in d]))
b, G, lv = IT['slingshot']; P, vs, fs, hv = setup('slingshot'); bvh = BVHTree.FromPolygons(vs, fs)
pts = [G @ v for v in lv]; hc = sum(hv, Vector()) / len(hv)
d = Vector((0, 0, -1))
hand_pts = [p for p in pts if any((Vector((p.x, p.y, 0)) - Vector((v.x, v.y, 0))).length < .012 for v in hv)]
def clear(ps):
    for p in ps:
        ws = [v.z for v in hv if (Vector((p.x, p.y, 0)) - Vector((v.x, v.y, 0))).length < .012]
        if ws and p.z > min(ws) - GAP: return False
    return True
t = slide(hand_pts, d, bvh, clear)
NEW['slingshot'] = Matrix.Translation(d * t)
print('slingshot: %d points over the hand, moved %.1f mm to the palm side' % (len(hand_pts), t * 1000))
b, G, lv = IT['rocket']
c = Vector((0, 0, -.0175))  # middle of the foam handle (item_rocket_foam runs along the rocket's own Z, -.075 to .04)
NEW['rocket'] = G @ Matrix.Translation(c) @ Matrix.Rotation(math.pi, 4, 'Y') @ Matrix.Translation(-c) @ G.inverted()
print('rocket turned 180 round its own Y through the middle of its handle')
bpy.ops.wm.open_mainfile(filepath=HB)
def get(o): g = list(o['grip']); return Matrix([g[0:4], g[4:8], g[8:12], g[12:16]])
for o in bpy.data.objects:
    if not o.name.startswith('Held_') or 'grip' not in o: continue
    base = o.name[5:].split('_')[0]
    if base in NEW: G = NEW[base] @ get(o); o['grip'] = [G[i][j] for i in range(4) for j in range(4)]; print('grip', o.name)
bpy.ops.wm.save_as_mainfile(filepath=HO); print('saved')
