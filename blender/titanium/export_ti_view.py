# glb for the titanium armor viewer (17 Dec 2026): body, face, long sleeve, jeans, the titanium previews from ti_build.py,
# and the brass and steel sets to compare. Relaxed/Walk/Jog.
# blender -b --factory-startup --python blender/run_bpy.py -- blender/titanium/export_ti_view.py <models dir> <ti.blend> <out.glb>
import bpy, sys
MD, TI, OUT = sys.argv[-3:]
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend')
RIG = bpy.data.objects['Marlowe_rig']
for o in list(bpy.data.objects):
    if o.type in ('LIGHT', 'CAMERA') or (o.type == 'MESH' and o.name not in ('Hands', 'Shoes')): bpy.data.objects.remove(o)
def grab(blend, names):
    with bpy.data.libraries.load(blend, link=False) as (s, d): d.objects = [n for n in names if n in s.objects]
    for o in d.objects:
        bpy.context.scene.collection.objects.link(o); o.parent = RIG; o.matrix_parent_inverse.identity(); o.hide_render = False
        for m in o.modifiers:
            if m.type == 'ARMATURE': m.object = RIG
        if o.data.shape_keys:   # carriers: basis is the long-sleeve fit, so drop the other tops' keys
            for kb in list(o.data.shape_keys.key_blocks)[1:]:
                if kb.name != 'Fit_longsleeve': o.shape_key_remove(kb)
grab(MD + '/Marlowe player story parts.blend', ['Head', 'Face', 'Top_longsleeve'])
grab(MD + '/Marlowe player thrift pants.blend', ['Bottom_jeans'])
grab(MD + '/Marlowe player brass set.blend', ['Brass_plated_helmet', 'Brass_plate_carrier', 'Brass_leg_guards'])
grab(MD + '/Marlowe player armor tiers.blend', ['Steel_plated_helmet', 'Steel_plate_carrier', 'Steel_leg_guards'])
with bpy.data.libraries.load(TI, link=False) as (s, d): names = [n for n in s.objects if n.startswith('Ti')]
grab(TI, names)
for o in list(bpy.data.objects):
    if o.type == 'ARMATURE' and o is not RIG: bpy.data.objects.remove(o)
RIG.animation_data_create(); RIG.animation_data.action = None
for tr in list(RIG.animation_data.nla_tracks): RIG.animation_data.nla_tracks.remove(tr)
with bpy.data.libraries.load(MD + '/Marlowe player animations.blend', link=False) as (s, d2):
    d2.actions = [a for a in ('Jog', 'Walk', 'Relaxed') if a not in bpy.data.actions]
for n in ('Relaxed', 'Walk', 'Jog'):
    tr = RIG.animation_data.nla_tracks.new(); tr.name = n; tr.strips.new(n, 1, bpy.data.actions[n])
for o in bpy.data.objects: o.hide_set(False); o.select_set(o.type in ('MESH', 'ARMATURE'))
bpy.context.view_layer.objects.active = RIG; bpy.context.scene.render.fps = 24
bpy.ops.export_scene.gltf(filepath=OUT, use_selection=True, export_format='GLB', export_animations=True, export_animation_mode='NLA_TRACKS', export_morph=True)
print('ok', sorted(o.name for o in bpy.data.objects if o.type == 'MESH'))
