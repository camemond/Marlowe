"""Armpit helper bones (14 Dec 2026, Cam: "at the furthest extention of punches/swings/etc the tricep of the shirt sags way down
and the armpit clips").
Cause: every sleeve has a deep web under the arm (in the T-pose its underside hangs 15-19 cm below the arm out to |x| .40), and
that web is weighted 35-60% to the chest so it folds into the armpit when the arm hangs down. With the arm raised (punch, swing,
throw) the chest share holds the web back, so it sags far below the arm, and the body's armpit (other weights) shows through.
Fix: a helper bone pit.L / pit.R (child of chest, at the shoulder joint). The chest share of every sleeve point moves onto it:
share moved = smoothstep(X0, X1, |x|) (torso side stays on the chest, the web goes to the helper). At rest the helper IS the
chest, so Relaxed/Walk/Jog and every clip check are exactly as before. The 3D page turns the helper with the upper arm once the
arm is raised (pitPost in 3d-test/template.html), so the web follows a raised arm.
usage: python3 -I pit_bones.py <in.blend> <out.blend> [<object> ...]   (adds the bones to Marlowe_rig; reweights the listed meshes)
env X0, X1 (default .20 .30)"""
import bpy, os, sys
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
src, out, names = a[0], a[1], a[2:]
X0 = float(os.environ.get('X0', .20)); X1 = float(os.environ.get('X1', .30))
bpy.ops.wm.open_mainfile(filepath=src)
rig = bpy.data.objects['Marlowe_rig']
if 'pit.L' not in rig.data.bones:
    hid = rig.hide_get(); rig.hide_set(False); rig.hide_viewport = False
    if rig.name not in bpy.context.view_layer.objects: bpy.context.scene.collection.objects.link(rig)
    for o in bpy.context.selected_objects: o.select_set(False)
    bpy.context.view_layer.objects.active = rig; rig.select_set(True)
    pos = rig.data.pose_position; rig.data.pose_position = 'REST'
    bpy.ops.object.mode_set(mode='EDIT'); eb = rig.data.edit_bones
    for sd in 'LR':
        ua = eb['upper_arm.' + sd]; b = eb.new('pit.' + sd); b.head = ua.head.copy(); b.tail = ua.head + (ua.tail - ua.head) * .3
        b.roll = ua.roll; b.parent = eb['chest']; b.use_connect = False; b.use_deform = True
    bpy.ops.object.mode_set(mode='OBJECT'); rig.data.pose_position = pos; rig.hide_set(hid)
    print('added pit.L / pit.R')
def ss(x):
    t = min(1, max(0, (x - X0) / (X1 - X0))); return t * t * (3 - 2 * t)
for nm in names:
    o = bpy.data.objects[nm]; me = o.data; g = {vg.name: vg for vg in o.vertex_groups}; ch = g.get('chest'); n = 0
    if not ch: print(nm, 'no chest group'); continue
    for sd, sg in (('L', 1), ('R', -1)):
        up = g.get('upper_arm.' + sd)
        if not up: continue
        pit = g.get('pit.' + sd) or o.vertex_groups.new(name='pit.' + sd)
        for v in me.vertices:
            x = sg * v.co.x
            if x <= X0: continue
            w = {gr.group: gr.weight for gr in v.groups if gr.weight > 1e-4}
            if w.get(up.index, 0) <= 0 or w.get(ch.index, 0) <= 0: continue
            k = ss(x)
            if len(w) >= 4 and 0 < k < 1: k = 1.0 if k >= .5 else 0.0     # glTF keeps 4 bones a point: never add a fifth
            if k <= 0: continue
            c = w[ch.index]; pit.add([v.index], c * k + w.get(pit.index, 0), 'REPLACE')
            if k >= 1: ch.remove([v.index])
            else: ch.add([v.index], c * (1 - k), 'REPLACE')
            n += 1
    print(nm, 'points moved to the helper', n)
bpy.ops.wm.save_as_mainfile(filepath=out)
