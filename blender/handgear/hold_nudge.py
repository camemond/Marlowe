"""Hand position tweaks on top of wrist_holds.py (14 Dec 2026, Cam, from the player's point of view: "shift the slingshot 2 inches",
"wrist rocket, rotate the hand 90 degrees", "glass bottle, brick, rspike, tknife, torch shift 2 inches to left").
SHIFT items move SHIFT_M along world +X (the player's own left) in their Hold_ pose; the hand stays, the grip changes.
The wrist-rocket's hand turns ROCK degrees round its own length in Hold_rocket; the rocket turns with it (grip unchanged).
Usage: python3 -I hold_nudge.py <animations blend> <held items blend> <anim out> <held out>   (env ROCK, SHIFT_M)"""
import bpy, sys, os, math
from mathutils import Matrix, Quaternion
AB, HB, AO, HO = sys.argv[-4:]
SHIFT = {'slingshot': 'L', 'bottle': 'R', 'brick': 'R', 'rspike': 'R', 'tknife': 'R', 'torch': 'R'}
D = float(os.environ.get('SHIFT_M', .0508)); ROCK = float(os.environ.get('ROCK', 90))
bpy.ops.wm.open_mainfile(filepath=AB); RIG = bpy.data.objects['Marlowe_rig']; RIG.animation_data_create()
def fcs(a): return [fc for l in a.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
def posed(a, bone):
    RIG.animation_data.action = a
    try: RIG.animation_data.action_slot = a.slots[0]
    except Exception: pass
    bpy.context.scene.frame_set(int(a.frame_range[0])); bpy.context.view_layer.update()
    l, r, s = RIG.pose.bones[bone].matrix.decompose(); return Matrix.Translation(l) @ r.to_matrix().to_4x4()
P = {it: posed(bpy.data.actions['Hold_' + it], 'hand.' + s) for it, s in SHIFT.items()}
print('hand.L x', round(posed(bpy.data.actions['Hold_slingshot'], 'hand.L').translation.x, 3))
a = bpy.data.actions['Hold_rocket']; dp = 'pose.bones["hand.L"].rotation_quaternion'
q = Quaternion([next(fc for fc in fcs(a) if fc.data_path == dp and fc.array_index == i).keyframe_points[0].co[1] for i in range(4)])
q2 = q @ Quaternion((0, 1, 0), math.radians(ROCK))
for fc in fcs(a):
    if fc.data_path == dp:
        for k in fc.keyframe_points: v = q2[fc.array_index]; k.co[1] = v; k.handle_left[1] = v; k.handle_right[1] = v
        fc.update()
bpy.ops.wm.save_as_mainfile(filepath=AO)
bpy.ops.wm.open_mainfile(filepath=HB)
def get(o): g = list(o['grip']); return Matrix([g[0:4], g[4:8], g[8:12], g[12:16]])
T = Matrix.Translation((D, 0, 0))
for o in bpy.data.objects:
    if not o.name.startswith('Held_') or 'grip' not in o: continue
    base = o.name[5:].split('_')[0]
    if base in P:
        G = P[base].inverted() @ T @ P[base] @ get(o); o['grip'] = [G[i][j] for i in range(4) for j in range(4)]
        print('moved', o.name)
bpy.ops.wm.save_as_mainfile(filepath=HO); print('saved')
