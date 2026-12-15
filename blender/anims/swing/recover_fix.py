"""Swing recovery fix (14 Dec 2026, Cam: "In frame 25-33ish the elbow of the weapon arm kicks out. Don't do that").
In the Swing's recovery the right elbow swung out to the side and up (12 cm further out than at either end) on its way back to
the hold. This re-keys only the right arm (shoulder.R, upper_arm.R, forearm.R, hand.R) over frames F0+1..F1-1: each bone turns
straight from its frame-F0 pose to its frame-F1 pose (slerp, eased in and out). Nothing else in the clip changes.
usage: python3 -I recover_fix.py <animations.blend> <out.blend>     env F0 F1 (24 32; the clip ends at 32), ACT (Swing)"""
import bpy, os, sys
from mathutils import Quaternion
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
F0 = int(os.environ.get('F0', 24)); F1 = int(os.environ.get('F1', 32)); ACT = os.environ.get('ACT', 'Swing')
bpy.ops.wm.open_mainfile(filepath=a[0]); act = bpy.data.actions[ACT]
def fcurves(act):
    try:
        fc = list(act.fcurves)
        if fc: return fc
    except Exception: pass
    out = []
    for L in act.layers:
        for s in L.strips:
            for cb in s.channelbags: out += list(cb.fcurves)
    return out
FC = fcurves(act); print(ACT, 'range', tuple(act.frame_range), 'fcurves', len(FC))
for b in ('shoulder.R', 'upper_arm.R', 'forearm.R', 'hand.R'):
    q = sorted([f for f in FC if f.data_path == 'pose.bones["%s"].rotation_quaternion' % b], key=lambda f: f.array_index)
    if len(q) != 4: print(b, 'no quaternion curves', len(q)); continue
    A = Quaternion([f.evaluate(F0) for f in q]).normalized(); B = Quaternion([f.evaluate(F1) for f in q]).normalized()
    if A.dot(B) < 0: B.negate()
    for f in q:
        for kp in [k for k in f.keyframe_points if F0 < k.co.x < F1][::-1]: f.keyframe_points.remove(kp)
    for fr in range(F0, F1 + 1):
        t = (fr - F0) / (F1 - F0); t = t * t * (3 - 2 * t); Q = A.slerp(B, t)
        for i, f in enumerate(q):
            kp = f.keyframe_points.insert(fr, Q[i])
            if kp: kp.interpolation = 'LINEAR'
    for f in q: f.update()
    print(b, 'turn', round(A.rotation_difference(B).angle * 57.3, 1), 'deg')
bpy.ops.wm.save_as_mainfile(filepath=a[1])
