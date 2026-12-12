# Export a story character blend (or the player) to a glb holding one clip, Relaxed (the standing pose).
# python3 -I export_glb.py <blend> <out glb> [player]
import bpy,sys
a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
NB,OUT=a[0],a[1];PL=len(a)>2
bpy.ops.wm.open_mainfile(filepath=NB);sc=bpy.context.scene
rig=bpy.data.objects['Marlowe_rig'];rig.animation_data_create()
if PL:
    for o in list(sc.objects):
        if o.type=='MESH' and (o.name.startswith('Hair_') or o.name.startswith('Beard_')) and o.name!='Hair_buzz':bpy.data.objects.remove(o)
REL=bpy.data.actions['Relaxed'];ad=rig.animation_data;ad.action=None
for t in list(ad.nla_tracks):ad.nla_tracks.remove(t)
t=ad.nla_tracks.new();t.name='Relaxed';t.strips.new('Relaxed',int(REL.frame_range[0]),REL);t.mute=True
for o in list(sc.objects):
    if o.type in('CAMERA','LIGHT'):bpy.data.objects.remove(o)
for o in sc.objects:
    vis=not o.hide_render
    o.hide_set(not vis);o.select_set(vis)
bpy.ops.export_scene.gltf(filepath=OUT,use_selection=True,use_visible=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_frame_range=False)
print('EXPORTED',OUT)
