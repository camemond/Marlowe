"""Round 4 hand tweaks (14 Dec 2026, Cam, player's point of view: "glass bottle, rspike, throwing knife, welding torch, left 1 inch",
"slingshot right 2 inches", wrist-rocket: hand angle of rocket B is right, "put the wrist rocket into the palm of the hand in position b").
Moves along world X in the Hold_ pose (+ = the player's left); the rocket gets its original in-the-palm grip back (from the game's held
items blend), so it sits in the fist the way it did before the wrist was straightened, with rocket B's hand angle.
Usage: python3 -I hold_nudge2.py <animations blend (rocket B)> <held items blend (round 3)> <game held items blend> <held out>"""
import bpy, sys
from mathutils import Matrix
AB, HB, GB, HO = sys.argv[-4:]
MOVE = {'bottle': ('R', .0254), 'rspike': ('R', .0254), 'tknife': ('R', .0254), 'torch': ('R', .0254), 'slingshot': ('L', -.0508)}
bpy.ops.wm.open_mainfile(filepath=AB); RIG = bpy.data.objects['Marlowe_rig']; RIG.animation_data_create()
def posed(a, bone):
    RIG.animation_data.action = a
    try: RIG.animation_data.action_slot = a.slots[0]
    except Exception: pass
    bpy.context.scene.frame_set(int(a.frame_range[0])); bpy.context.view_layer.update()
    l, r, s = RIG.pose.bones[bone].matrix.decompose(); return Matrix.Translation(l) @ r.to_matrix().to_4x4()
P = {it: posed(bpy.data.actions['Hold_' + it], 'hand.' + s) for it, (s, d) in MOVE.items()}
bpy.ops.wm.open_mainfile(filepath=GB)
ORIG = {o.name: list(o['grip']) for o in bpy.data.objects if o.name.startswith('Held_rocket') and 'grip' in o}
bpy.ops.wm.open_mainfile(filepath=HB)
def get(o): g = list(o['grip']); return Matrix([g[0:4], g[4:8], g[8:12], g[12:16]])
for o in bpy.data.objects:
    if not o.name.startswith('Held_') or 'grip' not in o: continue
    base = o.name[5:].split('_')[0]
    if base in MOVE:
        G = P[base].inverted() @ Matrix.Translation((MOVE[base][1], 0, 0)) @ P[base] @ get(o)
        o['grip'] = [G[i][j] for i in range(4) for j in range(4)]; print('moved', o.name)
    if o.name in ORIG: o['grip'] = ORIG[o.name]; print('rocket grip back', o.name)
bpy.ops.wm.save_as_mainfile(filepath=HO); print('saved')
