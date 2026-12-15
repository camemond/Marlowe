"""Round 6 (14 Dec 2026, Cam: "slingshot move up 3 inches and move inch closer to hand, wrist rocket needs to shift 1 inch closer to
the palm and its arm brace is clipping into the sleeve").
Slingshot: 3 in straight up (world), then 1 in toward the hand (square to its handle).
Wrist-rocket: 1 in toward the middle of the palm (square to its handle), then turned round its own handle (smallest turn either way,
1 degree steps) until no point of its brace/cuff is within CLR of the long sleeve in Hold_rocket.
Usage: python3 -I hold_touch2.py <rigged blend> <story parts blend> <animations blend> <held items blend> <held out>"""
import bpy, sys, os, math
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
RB, SB, AB, HB, HO = sys.argv[-5:]
IN = .0254; CLR = float(os.environ.get('CLR', .004))
bpy.ops.wm.open_mainfile(filepath=HB)
IT = {}
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith('Held_') and 'grip' in o:
        g = list(o['grip']); IT[o.name[5:]] = (o['bone'], Matrix([g[0:4], g[4:8], g[8:12], g[12:16]]), [v.co.copy() for v in o.data.vertices],
                                               [p.material_index for p in o.data.polygons], [tuple(p.vertices) for p in o.data.polygons])
bpy.ops.wm.open_mainfile(filepath=RB)
with bpy.data.libraries.load(AB) as (s, d): d.actions = [a for a in s.actions if a.startswith('Hold_')]
with bpy.data.libraries.load(SB) as (s, d): d.objects = ['Top_longsleeve']
RIG = bpy.data.objects['Marlowe_rig']; RIG.animation_data_create(); H = bpy.data.objects['Hands']; TOP = bpy.data.objects['Top_longsleeve']
bpy.context.scene.collection.objects.link(TOP)
for m in TOP.modifiers:
    if m.type == 'ARMATURE': m.object = RIG
def setup(it, objs):
    a = bpy.data.actions['Hold_' + it]; RIG.animation_data.action = a
    try: RIG.animation_data.action_slot = a.slots[0]
    except Exception: pass
    bpy.context.scene.frame_set(int(a.frame_range[0])); bpy.context.view_layer.update()
    b = IT[it][0]; l, r, s = RIG.pose.bones[b].matrix.decompose(); P = RIG.matrix_world @ Matrix.Translation(l) @ r.to_matrix().to_4x4()
    dg = bpy.context.evaluated_depsgraph_get(); out = []
    for o in objs:
        me = o.evaluated_get(dg).to_mesh(); MW = P.inverted() @ o.matrix_world
        out.append(([MW @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]))
    return P, out
NEW = {}
b, G, lv, mi, pf = IT['slingshot']; P, ((hv, hf),) = setup('slingshot', [H])
sx = 1 if b.endswith('L') else -1
up = P.inverted().to_3x3() @ Vector((0, 0, 1))
pts = [G @ v for v in lv]; hc = sum((v for v in hv if v.y > -.01), Vector()) / len([v for v in hv if v.y > -.01])
M = Matrix.Translation(up * 3 * IN); pts = [M @ p for p in pts]
hb = BVHTree.FromPolygons(hv, hf); hand = [v for v in hv if v.y > -.01]
best = min(((p, hb.find_nearest(p)) for p in pts), key=lambda t: t[1][3]); p0, (loc, n, i, dist) = best
ax = (G.to_3x3() @ Vector((0, 0, 1))).normalized()
d = loc - p0; d -= ax * d.dot(ax); d.normalize()
NEW['slingshot'] = Matrix.Translation(d * IN) @ M
g1 = min(hb.find_nearest(p + d * IN)[3] for p in pts)
print('slingshot up 3 in (now %.1f mm from the hand), then 1 in toward the hand %s, now %.1f mm off' % (dist * 1000, [round(x, 2) for x in d], g1 * 1000))
b, G, lv, mi, pf = IT['rocket']; P, ((hv, hf), (tv, tf)) = setup('rocket', [H, TOP])
band = [v for v in hv if .015 < v.y < .075]; zs = sorted(v.z for v in band); pc = sum((v for v in band if v.z <= zs[len(zs) // 4]), Vector()) / len([v for v in band if v.z <= zs[len(zs) // 4]])
hcen = G @ Vector((0, 0, -.0175)); hax = (G.to_3x3() @ Vector((0, 0, 1))).normalized()
d = pc - hcen; d -= hax * d.dot(hax); d.normalize(); T = Matrix.Translation(d * IN)
sl = BVHTree.FromPolygons(tv, tf)
brace = sorted({v for p, m in zip(pf, mi) if m in (1, 2) for v in p})
def gap(ang):
    R = Matrix.Translation(hcen) @ Matrix.Rotation(ang, 4, hax) @ Matrix.Translation(-hcen)
    return min(sl.find_nearest(T @ R @ G @ lv[i])[3] for i in brace), R
best = None
for k in range(0, 181):
    for sgn in (1, -1):
        g, R = gap(math.radians(k * sgn))
        if g >= CLR: best = (k * sgn, g, R); break
    if best: break
g0, _ = gap(0)
print('rocket 1 in toward the palm', [round(x, 2) for x in d], 'brace gap before turn %.1f mm' % (g0 * 1000))
if best: print('turned %d deg round the handle, brace now %.1f mm off the sleeve' % (best[0], best[1] * 1000)); NEW['rocket'] = T @ best[2] @ G @ G.inverted()
else: print('no clear turn found'); NEW['rocket'] = T
bpy.ops.wm.open_mainfile(filepath=HB)
def get(o): g = list(o['grip']); return Matrix([g[0:4], g[4:8], g[8:12], g[12:16]])
for o in bpy.data.objects:
    if not o.name.startswith('Held_') or 'grip' not in o: continue
    base = o.name[5:].split('_')[0]
    if base in NEW: G = NEW[base] @ get(o); o['grip'] = [G[i][j] for i in range(4) for j in range(4)]; print('grip', o.name)
bpy.ops.wm.save_as_mainfile(filepath=HO); print('saved')
