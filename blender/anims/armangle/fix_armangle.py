# Walk and Jog: turn each upper arm out round the chest's forward axis so its average angle out from the body
# matches the Relaxed (standing) pose (Cam, 14 Dec 2026). Swing, elbows, hands and everything else stay as keyed.
# python3 -I fix_armangle.py <in.blend> <out.blend>
import bpy, sys, math
from mathutils import Matrix, Vector
IN, OUT = sys.argv[-2:]
bpy.ops.wm.open_mainfile(filepath=IN)
rig = bpy.data.objects['Marlowe_rig']; sc = bpy.context.scene
def setact(a):
    rig.animation_data.action = a
    if a.slots: rig.animation_data.action_slot = a.slots[0]
def abd(s):
    ch = rig.pose.bones['chest']; ua = rig.pose.bones['upper_arm.' + s]
    d = (ch.matrix.to_3x3().inverted() @ (ua.tail - ua.head)).normalized()
    return math.degrees(math.atan2(abs(d.x), -d.y))
# keep NLA from overriding the active action while editing
saved = [(t, t.mute) for t in rig.animation_data.nla_tracks]
for t, _ in saved: t.mute = True
setact(bpy.data.actions['Relaxed']); sc.frame_set(1); TARGET = abd('L')
for name in ('Walk', 'Jog'):
    a = bpy.data.actions[name]; setact(a); f0, f1 = map(int, a.frame_range)
    vals = []
    for f in range(f0, f1 + 1):
        sc.frame_set(f); vals.append((abd('L') + abd('R')) / 2)
    delta = TARGET - sum(vals) / len(vals)
    prev = {}
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        for s in ('L', 'R'):
            ch = rig.pose.bones['chest']; ua = rig.pose.bones['upper_arm.' + s]
            fwd = (ch.matrix.to_3x3() @ Vector((0, 0, 1))).normalized()
            before = abd(s); M = ua.matrix.copy(); h = M.translation.copy()
            for sg in (1, -1):
                R = Matrix.Rotation(math.radians(sg * delta), 4, fwd)
                ua.matrix = Matrix.Translation(h) @ R @ Matrix.Translation(-h) @ M
                bpy.context.view_layer.update()
                if abs(abd(s) - (before + delta)) < .05: break
            else:
                raise SystemExit('could not turn %s %s f%d' % (name, s, f))
            q = ua.rotation_quaternion.copy()
            if s in prev and prev[s].dot(q) < 0: q.negate(); ua.rotation_quaternion = q
            prev[s] = q.copy()
            ua.keyframe_insert('rotation_quaternion', frame=f, group='upper_arm.' + s)
        sc.frame_set(f)
    after = []
    for f in range(f0, f1 + 1):
        sc.frame_set(f); after.append((abd('L'), abd('R')))
    print(name, 'delta %.2f' % delta, 'before mean %.2f' % (sum(vals) / len(vals)),
          'after L %.1f-%.1f mean %.2f' % (min(x[0] for x in after), max(x[0] for x in after), sum(x[0] for x in after) / len(after)),
          'R mean %.2f' % (sum(x[1] for x in after) / len(after)))
for t, m in saved: t.mute = m
rig.animation_data.action = None
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('target', TARGET, 'saved', OUT)
