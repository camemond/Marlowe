"""Sleeves without the under-arm fold (14 Dec 2026, Cam: "Remove this entirely. It's just causing issues").
Every sleeve was modelled with a deep web of cloth under the arm, held partly by the chest. This makes the sleeve a plain tube for good:
tops:  the ArmUp_L / ArmUp_R shapes (arm_up_keys.py: the underside drawn up into a tube) become the basis, the keys are removed;
all:   the armpit helper weights (pit.L / pit.R from pit_bones.py) go onto the upper arm, so the sleeve simply follows the arm;
rig:   the helper bones pit.L / pit.R are deleted.
Head (the body) keeps its ArmUp keys (its armpit drawn in under the shirt when the arm is raised; the page drives them).
usage: python3 -I sleeve_tube.py <in.blend> <out.blend> [<object> ...]"""
import bpy, sys
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
for nm in a[2:]:
    o = bpy.data.objects[nm]; me = o.data
    if nm != 'Head' and me.shape_keys:
        kb = me.shape_keys.key_blocks; base = kb[0]; ks = [kb.get('ArmUp_L'), kb.get('ArmUp_R')]; n = 0
        for v in me.vertices:
            p = base.data[v.index].co.copy(); d = p * 0
            for k in ks:
                if k: d += k.data[v.index].co - p
            if d.length > 1e-7:
                n += 1
                for k2 in kb:
                    if k2 not in ks: k2.data[v.index].co = k2.data[v.index].co + d
                v.co = p + d
        for k in ks:
            if k: o.shape_key_remove(k)
        if len(me.shape_keys.key_blocks) == 1: o.shape_key_clear()
        print(nm, 'fold removed, points moved', n)
    for sd in 'LR':
        pit = o.vertex_groups.get('pit.' + sd); up = o.vertex_groups.get('upper_arm.' + sd)
        if not pit: continue
        for v in me.vertices:
            w = [g.weight for g in v.groups if g.group == pit.index]
            if w and w[0] > 0: up.add([v.index], w[0], 'ADD')
        o.vertex_groups.remove(pit)
rig = bpy.data.objects['Marlowe_rig']
if 'pit.L' in rig.data.bones:
    hid = rig.hide_get(); rig.hide_set(False)
    if rig.name not in bpy.context.view_layer.objects: bpy.context.scene.collection.objects.link(rig)
    for o in bpy.context.selected_objects: o.select_set(False)
    bpy.context.view_layer.objects.active = rig; rig.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
    for sd in 'LR': rig.data.edit_bones.remove(rig.data.edit_bones['pit.' + sd])
    bpy.ops.object.mode_set(mode='OBJECT'); rig.hide_set(hid); print('helper bones removed')
bpy.ops.wm.save_as_mainfile(filepath=a[1])
