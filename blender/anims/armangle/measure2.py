import bpy, sys, math
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1])
rig = bpy.data.objects['Marlowe_rig']; sc = bpy.context.scene
def fcs(a):
    return list(a.layers[0].strips[0].channelbag(a.slots[0]).fcurves)
def setact(a):
    rig.animation_data.action = a
    if a.slots: rig.animation_data.action_slot = a.slots[0]
def local(f):
    sc.frame_set(f); ch = rig.pose.bones['chest']; Ri = ch.matrix.to_3x3().inverted()
    out = []
    for s in ('L', 'R'):
        ua = rig.pose.bones['upper_arm.' + s]; sh = rig.pose.bones['shoulder.' + s]
        d = (Ri @ (ua.tail - ua.head)).normalized(); p = Ri @ (ua.head - ch.head)
        out.append((math.degrees(math.atan2(abs(d.x), -d.y)), p.x * 1000, p.y * 1000, p.z * 1000, sh.rotation_mode))
    return out
for n in ('Relaxed', 'Walk', 'Jog'):
    a = bpy.data.actions[n]; setact(a); f0, f1 = map(int, a.frame_range)
    abd = {'L': [], 'R': []}; pos = None
    for f in range(f0, f1 + 1):
        r = local(f); abd['L'].append(r[0][0]); abd['R'].append(r[1][0]); pos = pos or r
    print(n, 'abd L min/mean/max %.1f %.1f %.1f' % (min(abd['L']), sum(abd['L'])/len(abd['L']), max(abd['L'])),
          'R %.1f %.1f %.1f' % (min(abd['R']), sum(abd['R'])/len(abd['R']), max(abd['R'])),
          'shoulder joint in chest frame L (%.1f %.1f %.1f) R (%.1f %.1f %.1f)' % (pos[0][1], pos[0][2], pos[0][3], pos[1][1], pos[1][2], pos[1][3]))
    fr = sorted({int(k.co.x) for fc in fcs(a) if 'upper_arm' in fc.data_path or 'shoulder' in fc.data_path for k in fc.keyframe_points})
    print('  arm/shoulder keys at', fr, sorted({fc.data_path.split('"')[1] for fc in fcs(a) if '"' in fc.data_path}))
print('rotation modes', {b.name: b.rotation_mode for b in rig.pose.bones if 'arm' in b.name or 'shoulder' in b.name})
