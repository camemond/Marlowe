"""Straight wrists in the item holds (14 Dec 2026, Cam: "slingshot, wrist rocket, glass bottle, brick, railroad spike, throwing knife,
has the players wrist twisted to hold it, fix", "welding torch has players wrist wrenched down and contorted", "baseball bat, lead pipe,
rebar can stay the old grip", "move steel nut and brass ball bearing so their on the palm side of the hand, same location as tin washer").
In Hold_<item> for those 7 items the holding hand gets the Relaxed pose's hand rotation (no roll, no bend) and the holding forearm loses
its twist round its own length (its bend is kept). Each item's grip (and its _tip/_rest points) is turned by the same change, so the item
stays exactly where it was in the hold; only the hand and wrist under it move. Other clips (throws, shots, welding) use the same grips and
will need their hands looked at next (Cam: "once we get the proper hand positions we'll work on the animations").
Grips: bat/pipe/rebar unchanged; washers, nuts and bearings at WASH on the palm side of the fingertips; brick +.08 along the hand.
Usage: python3 -I wrist_holds.py <animations blend> <held items blend> <anim out> <held out>"""
import bpy, sys, os
from mathutils import Matrix, Vector, Quaternion
AB, HB, AO, HO = sys.argv[-4:]
ITEMS = {'slingshot': 'L', 'rocket': 'L', 'bottle': 'R', 'brick': 'R', 'rspike': 'R', 'tknife': 'R', 'torch': 'R'}
WASH = Vector(tuple(float(x) for x in os.environ.get('WASH', '.004,.112,-.016').split(',')))
BRICK = float(os.environ.get('BRICK', .08))
bpy.ops.wm.open_mainfile(filepath=AB); RIG = bpy.data.objects['Marlowe_rig']; RIG.animation_data_create()
def fcs(a):
    out = []
    for l in a.layers:
        for s in l.strips:
            for cb in s.channelbags: out += list(cb.fcurves)
    return out
def quat(a, bone):
    q = [1, 0, 0, 0]
    for fc in fcs(a):
        if fc.data_path == 'pose.bones["%s"].rotation_quaternion' % bone: q[fc.array_index] = fc.keyframe_points[0].co[1]
    return Quaternion(q)
def setq(a, bone, q):
    for fc in fcs(a):
        if fc.data_path == 'pose.bones["%s"].rotation_quaternion' % bone:
            for k in fc.keyframe_points: k.co[1] = q[fc.array_index]; k.handle_left[1] = q[fc.array_index]; k.handle_right[1] = q[fc.array_index]
            fc.update()
def posed(a, bone):
    RIG.animation_data.action = a
    try: RIG.animation_data.action_slot = a.slots[0]
    except Exception: pass
    bpy.context.scene.frame_set(int(a.frame_range[0])); bpy.context.view_layer.update()
    M = RIG.pose.bones[bone].matrix.copy(); l, r, s = M.decompose(); return Matrix.Translation(l) @ r.to_matrix().to_4x4()
REL = bpy.data.actions['Relaxed']; DELTA = {}
for it, s in ITEMS.items():
    a = bpy.data.actions['Hold_' + it]; hb, fb = 'hand.' + s, 'forearm.' + s
    P0 = posed(a, hb)
    q = quat(a, fb); tw = Quaternion((q.w, 0, q.y, 0)); tw.normalize(); setq(a, fb, q @ tw.inverted())
    setq(a, hb, quat(REL, hb))
    P1 = posed(a, hb); DELTA[it] = P1.inverted() @ P0
    print(it, 'hand', [round(v, 2) for v in quat(a, hb)], 'forearm twist removed %.0f deg' % (2 * __import__('math').degrees(__import__('math').acos(min(1, abs(tw.w))))))
bpy.ops.wm.save_as_mainfile(filepath=AO)
bpy.ops.wm.open_mainfile(filepath=HB)
def get(o, k): g = list(o[k]); return Matrix([g[0:4], g[4:8], g[8:12], g[12:16]])
def put(o, k, M): o[k] = [M[i][j] for i in range(4) for j in range(4)]
for o in bpy.data.objects:
    if not o.name.startswith('Held_') or 'grip' not in o: continue
    n = o.name[5:]; base = n.split('_')[0]
    if base in DELTA:
        G = DELTA[base] @ get(o, 'grip')
        if n == 'brick': G = Matrix.Translation((0, BRICK, 0)) @ G
        put(o, 'grip', G)
    if n in ('washers', 'nuts', 'bearings'):
        G = get(o, 'grip'); G.translation = WASH; put(o, 'grip', G)
bpy.ops.wm.save_as_mainfile(filepath=HO); print('saved')
