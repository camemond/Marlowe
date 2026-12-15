"""Round 6 (14 Dec 2026, Cam: "slingshot move up 3 inches and move inch closer to hand, wrist rocket needs to shift 1 inch closer to
the palm and its arm brace is clipping into the sleeve"; round 7: "rotate slingshot to the right from the players pov 7 degrees",
"wrist rocket is now not on the players arm at all"; round 8: "flip the welding torch 180 degrees", "wrist rocket bring the horseshoe
portion of the arm brace 1 inch closer to the players arm", "rotate slingshot 4 degrees in the same direction" (SLTIP 11); round 9: "rotate the welder another 45 degrees in the same\ndirection, then move it forward away from the player 4 inches" (TORCHROT 225, TORCHFWD 4 in, world forward); round 10: "rotate the welder 15 degrees the same direction" (TORCHROT 240); round 11: "move the welder 1 inch towards the players palm. rotate the low end of the welder 15 degrees to the\nright from the models pov" (TORCHPALM 1 in toward the middle of the palm, square to the torch; TORCHLOW 15 round world Y through the\npoint of the torch nearest the middle of the hand); round 12: "move the torch the other direction 3 inches" (TORCHPALM -2: 3 in back
from the 1 in toward the palm); round 13: "move it back 1/2 inch" (TORCHPALM -1.5)).
Torch: turned 180 degrees round the palm's normal (made square to the torch) through the point of its length nearest the middle of the hand (ends swap, it stays
against the palm). Rocket cuff: after resting it on the sleeve, the turn/tilt is changed (smallest change) until the cuff's middle is
CUFFIN nearer the forearm's line.
Slingshot: 3 in straight up (world), then 1 in toward the hand (square to its handle), then tipped SLTIP degrees to the player's right\n(round world Y, the front-back line) about the point of it nearest the hand.
Wrist-rocket: 1 in toward the middle of the palm (square to its handle), then turned round its own handle (smallest turn either way,
1 degree steps) to where its cuff rests on the sleeve: no brace/cuff point inside the sleeve and the cuff within REST of it.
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
TIP = math.radians(-float(os.environ.get('SLTIP', 11)))  # minus: the top goes toward world -X, the player's right
fy = P.inverted().to_3x3() @ Vector((0, 1, 0)); piv = loc
NEW['slingshot'] = Matrix.Translation(piv) @ Matrix.Rotation(TIP, 4, fy.normalized()) @ Matrix.Translation(-piv) @ NEW['slingshot']
g1 = min(hb.find_nearest(p + d * IN)[3] for p in pts)
print('slingshot up 3 in (now %.1f mm from the hand), then 1 in toward the hand %s, now %.1f mm off' % (dist * 1000, [round(x, 2) for x in d], g1 * 1000))
b, G, lv, mi, pf = IT['rocket']; P, ((hv, hf), (tv, tf)) = setup('rocket', [H, TOP])
band = [v for v in hv if .015 < v.y < .075]; zs = sorted(v.z for v in band); pc = sum((v for v in band if v.z <= zs[len(zs) // 4]), Vector()) / len([v for v in band if v.z <= zs[len(zs) // 4]])
hcen = G @ Vector((0, 0, -.0175)); hax = (G.to_3x3() @ Vector((0, 0, 1))).normalized()
d = pc - hcen; d -= hax * d.dot(hax); d.normalize(); T = Matrix.Translation(d * IN)
sl = BVHTree.FromPolygons(tv, tf)
brace = sorted({v for p, m in zip(pf, mi) if m in (1, 2) for v in p})
cuff = sorted({v for p, m in zip(pf, mi) if m == 2 for v in p}); REST = float(os.environ.get('REST', .003))
def fit(ang):
    R = Matrix.Translation(hcen) @ Matrix.Rotation(ang, 4, hax) @ Matrix.Translation(-hcen)
    ins = 0
    for i in brace:
        loc, n, _, dd = sl.find_nearest(T @ R @ G @ lv[i])
        if (T @ R @ G @ lv[i] - loc).dot(n) < 0 and dd < .03: ins += 1
    cd = min(sl.find_nearest(T @ R @ G @ lv[i])[3] for i in cuff)
    return ins, cd, R
# the brace (rocket's own +Y, handle to cuff) should run back along the forearm: aim it at the forearm's middle, then find the
# nearest turn round the handle where the cuff rests on the sleeve
fb = RIG.pose.bones['forearm.L']; Pi = P.inverted()
fmid = Pi @ (RIG.matrix_world @ ((fb.head + fb.tail) / 2)); fdir = (Pi.to_3x3() @ (RIG.matrix_world.to_3x3() @ (fb.head - fb.tail))).normalized()
def ydir(ang):
    R = Matrix.Translation(hcen) @ Matrix.Rotation(ang, 4, hax) @ Matrix.Translation(-hcen)
    return (R.to_3x3() @ G.to_3x3() @ Vector((0, 1, 0))).normalized()
tgt = (fmid - (T @ hcen)).normalized()
a0 = max((math.radians(k) for k in range(-180, 180)), key=lambda a: ydir(a).dot(tgt))
print('brace aimed at the forearm at %.0f deg (lines up %.2f with the forearm, %.2f with the line to its middle)' % (math.degrees(a0), ydir(a0).dot(-fdir), ydir(a0).dot(tgt)))
if os.environ.get('SCAN'):
    for k in range(-180, 180, 10):
        ins, cd, R = fit(a0 + math.radians(k)); cc = T @ R @ G @ Vector((0, .17, -.0025)); fh = Pi @ (RIG.matrix_world @ fb.head); ft = Pi @ (RIG.matrix_world @ fb.tail)
        u = (fh - ft).normalized(); w = cc - ft; dl = (w - u * w.dot(u)).length
        print('  %+d deg: %d brace points inside the sleeve, cuff %.1f mm, cuff centre %.0f mm from the forearm bone' % (k, ins, cd * 1000, dl * 1000))
# two turns about the middle of the handle: round the handle (al) and tilting the handle in the fist (be, round the axis square to
# the handle and the brace); smallest total turn from the aimed pose where nothing of the brace is inside the sleeve and the cuff rests
# on it
kax = hax.cross(ydir(a0)).normalized()
def fit2(al, be):
    R = (Matrix.Translation(hcen) @ Matrix.Rotation(be, 4, kax) @ Matrix.Rotation(a0 + al, 4, hax) @ Matrix.Translation(-hcen))
    ins = 0; cd = 9
    for i in brace:
        q = T @ R @ G @ lv[i]; loc, n, _, dd = sl.find_nearest(q)
        if (q - loc).dot(n) < 0 and dd < .03: ins += 1
        if i in cuffs: cd = min(cd, dd)
    return ins, cd, R
cuffs = set(cuff); cand = []
for al in range(-40, 41, 2):
    for be in range(-30, 31, 2):
        if abs(al) + abs(be) > 45: continue
        cand.append((abs(al) + abs(be), al, be))
best = None
for tot, al, be in sorted(cand):
    ins, cd, R = fit2(math.radians(al), math.radians(be))
    if ins == 0 and cd <= REST: best = (al, be, cd, R); break
print('rocket 1 in toward the palm', [round(x, 2) for x in d])
CUFFIN = float(os.environ.get('CUFFIN', .0254))
fh = Pi @ (RIG.matrix_world @ fb.head); ft = Pi @ (RIG.matrix_world @ fb.tail); u = (fh - ft).normalized()
def cdist(R):
    cc = T @ R @ G @ Vector((0, .17, -.0025)); w = cc - ft; return (w - u * w.dot(u)).length
if best and CUFFIN > 0:
    al0, be0 = best[0], best[1]; d0 = cdist(best[3]); want = d0 - CUFFIN; opt = None
    for dal in range(-40, 41):
        for dbe in range(-40, 41):
            al, be = al0 + dal * .5, be0 + dbe * .5
            R = (Matrix.Translation(hcen) @ Matrix.Rotation(math.radians(be), 4, kax) @ Matrix.Rotation(a0 + math.radians(al), 4, hax) @ Matrix.Translation(-hcen))
            if abs(cdist(R) - want) < .001:
                c = abs(dal) + abs(dbe)
                if opt is None or c < opt[0]: opt = (c, al, be, R)
    if opt:
        ins, cd, _ = fit2(math.radians(opt[1]), math.radians(opt[2]))
        print('cuff middle %.0f mm from the forearm line, moved to %.0f: turn %.1f, tilt %.1f deg (%d brace points now inside the sleeve)' % (d0 * 1000, cdist(opt[3]) * 1000, opt[1], opt[2], ins))
        best = (opt[1], opt[2], cd, opt[3])
if best: print('brace along the forearm, then turned %d deg round the handle and the handle tilted %d deg: cuff %.1f mm off the sleeve' % (best[0], best[1], best[2] * 1000)); NEW['rocket'] = T @ best[3]
else: print('none found'); NEW['rocket'] = T
b, G, lv, mi, pf = IT['torch']; P, ((hv, hf),) = setup('torch', [H])
pts = [G @ v for v in lv]; hc = sum((v for v in hv if .0 < v.y < .08), Vector()) / len([v for v in hv if .0 < v.y < .08])
c = sum(pts, Vector()) / len(pts); C = Matrix(((0,) * 3,) * 3)
for p_ in pts:
    q_ = p_ - c
    for i in range(3):
        for j in range(3): C[i][j] += q_[i] * q_[j]
tax = Vector((1, .3, .2))
for _ in range(60): tax = (C @ tax).normalized()
piv = c + tax * (hc - c).dot(tax)
zz = Vector((0, 0, 1)); fa = (zz - tax * zz.dot(tax)).normalized()  # palm normal, square to the torch, so it stays on its own line
TROT = math.radians(float(os.environ.get('TORCHROT', 240))); TFWD = float(os.environ.get('TORCHFWD', 4)) * IN
fwd = P.inverted().to_3x3() @ Vector((0, -1, 0))  # world -Y: the way he faces
NEW['torch'] = Matrix.Translation(fwd * TFWD) @ Matrix.Translation(piv) @ Matrix.Rotation(TROT, 4, fa) @ Matrix.Translation(-piv)
band = [v for v in hv if .015 < v.y < .075]; zs = sorted(v.z for v in band); low = [v for v in band if v.z <= zs[len(zs) // 4]]
pc = sum(low, Vector()) / len(low)
M0 = NEW['torch']; ax2 = (M0.to_3x3() @ tax).normalized(); c2 = M0 @ c
q2 = c2 + ax2 * (pc - c2).dot(ax2); dpm = pc - q2; dpm -= ax2 * dpm.dot(ax2); dpm.normalize()
TPALM = float(os.environ.get('TORCHPALM', -1.5)) * IN; M1 = Matrix.Translation(dpm * TPALM) @ M0
c3 = M1 @ c; piv2 = c3 + ax2 * (hc - c3).dot(ax2)
TLOW = math.radians(float(os.environ.get('TORCHLOW', 15)))  # + round world +Y swings the lower end toward world -X, the player's right
wy = (P.inverted().to_3x3() @ Vector((0, 1, 0))).normalized()
NEW['torch'] = Matrix.Translation(piv2) @ Matrix.Rotation(TLOW, 4, wy) @ Matrix.Translation(-piv2) @ M1
lo_end = max((M1 @ p_ for p_ in pts), key=lambda v: -(P @ v).z); lo_new = NEW['torch'] @ (M1.inverted() @ lo_end)
print('torch 1 in toward the palm', [round(x, 2) for x in dpm], '; lower end moved %.0f mm in world x (minus = his right)' % (((P @ lo_new) - (P @ lo_end)).x * 1000))
print('torch turned 180 round the palm normal through', [round(x, 3) for x in piv])
bpy.ops.wm.open_mainfile(filepath=HB)
def get(o): g = list(o['grip']); return Matrix([g[0:4], g[4:8], g[8:12], g[12:16]])
for o in bpy.data.objects:
    if not o.name.startswith('Held_') or 'grip' not in o: continue
    base = o.name[5:].split('_')[0]
    if base in NEW: G = NEW[base] @ get(o); o['grip'] = [G[i][j] for i in range(4) for j in range(4)]; print('grip', o.name)
bpy.ops.wm.save_as_mainfile(filepath=HO); print('saved')
