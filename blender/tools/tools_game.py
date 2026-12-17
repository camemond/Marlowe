"""Put the picked hand tools (16 Dec 2026, Cam: "They all look good in the less triangles version") into the game's held items:
python3 -I tools_game.py <models dir> <tools preview blend>
Adds Held_hammer, Held_pliers, Held_crowbar, Held_hacksaw, Held_knife (hand.R), Held_pan (hand.L) and Held_shovel (no bone: the
page lays it along both hands while digging) to "Marlowe held items.blend". Grips: the fist's centre and axis come from the bat's
approved grip; a tool's length (+Z) runs along the fist's axis toward the thumb side, its +X toward the knuckles. The pan's roll
is set so its open face is up in CookLoop (left hand on the handle)."""
import bpy, sys, os, math
import numpy as np
from mathutils import Matrix, Vector
MD, TB = sys.argv[-2:]
bpy.ops.wm.open_mainfile(filepath=os.path.join(MD, 'Marlowe player animations.blend'))
rig = bpy.data.objects['Marlowe_rig']; act0 = rig.animation_data.action if rig.animation_data else None
rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
with bpy.data.libraries.load(os.path.join(MD, 'Marlowe held items.blend'), link=False) as (a_, b_): b_.objects = ['Held_bat']
hb = b_.objects[0]; g = list(hb['grip']); G = Matrix([g[0:4], g[4:8], g[8:12], g[12:16]])
def rest(bn):
    l, r, _ = (rig.matrix_world @ rig.data.bones[bn].matrix_local).decompose(); return Matrix.Translation(l) @ r.to_matrix().to_4x4()
BR = rest('hand.R'); W = BR @ G
P = np.array([tuple(W @ v.co) for v in hb.data.vertices]); c = P.mean(0); _, _, vt = np.linalg.svd(P - c); a = vt[0]; t = (P - c) @ a
def rad(q): m = np.abs(t - q) < .03; return np.linalg.norm((P[m] - c) - np.outer(t[m], a), axis=1).max()
if rad(t.min() + .02) > rad(t.max() - .02): a = -a; t = -t          # a points from the knob (pinky side) to the barrel (thumb side)
hd = rig.data.bones['hand.R']; HM = (rig.matrix_world @ hd.head_local + rig.matrix_world @ hd.tail_local) / 2
FC = Vector(tuple(c + a * float((np.array(HM) - c) @ a))); D = Vector(tuple(a)).normalized()
bY = (BR.to_3x3() @ Vector((0, 1, 0))); K = (bY - D * bY.dot(D)).normalized()     # toward the knuckles
print('fist', tuple(round(x, 3) for x in FC), 'axis', tuple(round(x, 3) for x in D), 'knuckles', tuple(round(x, 3) for x in K))
def frame(X, Z, O):
    X = (X - Z * X.dot(Z)).normalized(); Y = Z.cross(X); M = Matrix.Identity(4)
    for i in range(3): M[i][0], M[i][1], M[i][2], M[i][3] = X[i], Y[i], Z[i], O[i]
    return M
def grip(bn, Wm): return [x for row in (rest(bn).inverted() @ Wm) for x in row]
OFF = {'hammer': 0, 'pliers': .035, 'crowbar': -.10, 'hacksaw': 0, 'knife': 0}     # slide along the fist axis (tool +Z)
GR = {}
for n, o in OFF.items():
    Wm = frame(K, D, FC + D * o)
    if n == 'hacksaw': Wm = Wm @ Matrix.Translation((.04, 0, 0))    # its pistol grip sits at x -.04
    GR[n] = ('hand.R', grip('hand.R', Wm))
# 17 Dec 2026, Cam: "Pocket knife could shift an inch forward from the player model": an inch along the model's forward
# direction as the hand holds it through WorkLoop (averaged over the loop, in the hand's own frame)
rig.data.pose_position = 'POSE'; rig.animation_data.action = bpy.data.actions['WorkLoop']; fw = Vector((0, 0, 0))
for f in range(1, 49, 4):
    bpy.context.scene.frame_set(f); bpy.context.view_layer.update(); pb = rig.pose.bones['hand.R']
    fw += (rig.matrix_world @ pb.matrix @ rig.data.bones['hand.R'].matrix_local.inverted() @ rig.matrix_world.inverted()).to_3x3().normalized().inverted() @ Vector((0, -1, 0))
fw.normalize(); print('knife forward in the rest frame', tuple(round(x, 2) for x in fw))
GR['knife'] = ('hand.R', grip('hand.R', frame(K, D, FC + fw * .0254)))
# pan, left hand: mirror the fist, then pick the end and the roll from CookLoop
mir = lambda v: Vector((-v.x, v.y, v.z)); FCL, DL = mir(FC), mir(D)
rig.data.pose_position = 'POSE'; rig.animation_data.action = bpy.data.actions['CookLoop']; bpy.context.scene.frame_set(10); bpy.context.view_layer.update()
pb = rig.pose.bones['hand.L']; MP = (rig.matrix_world @ pb.matrix @ rig.data.bones['hand.L'].matrix_local.inverted() @ rig.matrix_world.inverted()).to_3x3().normalized()
best = None
for s in (1, -1):
    zp = (MP @ (DL * s)).normalized(); fwd = zp.dot(Vector((0, -1, 0)))
    if best is None or fwd > best[0]: best = (fwd, s, zp)
_, s, zp = best; up = Vector((0, 0, 1)); n_p = (up - zp * up.dot(zp)).normalized()      # open face (local -Y) up
Yr = MP.inverted() @ (-n_p); Zr = DL * s; Xr = Yr.cross(Zr)
GR['pan'] = ('hand.L', grip('hand.L', frame(Xr, Zr, FCL)))
print('pan: handle end', s, 'forward', round(best[0], 2), 'handle tilt up', round(zp.z, 2))
rig.animation_data.action = act0
# write into the held items blend
bpy.ops.wm.open_mainfile(filepath=os.path.join(MD, 'Marlowe held items.blend'))
names = ['shovel', 'hammer', 'pliers', 'crowbar', 'hacksaw', 'knife', 'pan']
for n in names:
    old = bpy.data.objects.get('Held_' + n)
    if old: bpy.data.objects.remove(old)
with bpy.data.libraries.load(TB, link=False) as (src, dst): dst.objects = ['Tool_%s_lo' % n for n in names]
for n, o in zip(names, dst.objects):
    bpy.context.scene.collection.objects.link(o); o.name = 'Held_' + n; o.data.name = 'Held_' + n; o.matrix_world = Matrix.Identity(4)
    if n in GR: o['bone'], o['grip'] = GR[n]
    print('Held_' + n, len(o.data.polygons), 'tris', GR.get(n, ('both hands',))[0])
# 17 Dec 2026, Cam: the bobby pins are too tiny to see from the game's camera: twice as long, five times as thick (once)
for n in ('Held_pick', 'Held_tension'):
    o = bpy.data.objects.get(n)
    if o and not o.get('big'):
        for v in o.data.vertices: v.co = Vector((v.co.x * 2.0, v.co.y * 5, v.co.z * 5))
        o['big'] = 1; print(n, 'made bigger')
bpy.ops.wm.save_mainfile()
