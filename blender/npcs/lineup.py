import bpy,sys,math
from mathutils import Vector as V
MD,NB,OUT=sys.argv[-3],sys.argv[-2],sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=MD+'/Marlowe player rigged.blend');sc=bpy.context.scene
rig=bpy.data.objects['Marlowe_rig'];rig.animation_data_create();rig.animation_data.action=bpy.data.actions['Relaxed']
for o in list(sc.objects):
    if o.type=='MESH' and (o.name.startswith('Hair_') or o.name.startswith('Beard_')) and o.name!='Hair_buzz':bpy.data.objects.remove(o)
    elif o.type=='MESH':o.hide_render=False
rig.location.x=-2.5
def bring(key,x,y=0):
    with bpy.data.libraries.load(NB+'/npc_%s.blend'%key) as (a,b):b.objects=list(a.objects)
    for o in b.objects:
        if o is None or o.type in('CAMERA','LIGHT'):continue
        sc.collection.objects.link(o)
    top=[o for o in b.objects if o and o.parent is None and o.type in('ARMATURE','MESH')]
    for o in top:o.location.x+=x;o.location.y+=y
    for o in top:
        if o.type=='ARMATURE':
            o.animation_data_create();o.animation_data.action=bpy.data.actions.get('Relaxed') 
bring('punk',-1.65);bring('scrap',-.8);bring('vet',.1);bring('coon',1.05,-.1);bring('srat',1.65,-.1);bring('rat',2.1,-.1)
sc.frame_set(1)
for o in list(sc.objects):
    if o.type=='LIGHT':bpy.data.objects.remove(o)
bpy.ops.object.light_add(type='SUN');s=bpy.context.object;s.data.energy=3.0;s.rotation_euler=(math.radians(50),0,math.radians(30))
bpy.ops.object.light_add(type='SUN');s=bpy.context.object;s.data.energy=1.1;s.rotation_euler=(math.radians(60),0,math.radians(200))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.25,.27,.32,1);w.node_tree.nodes['Background'].inputs[1].default_value=.8
bpy.ops.mesh.primitive_plane_add(size=60);fl=bpy.context.object;m=bpy.data.materials.new('fl');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.06,.06,.07,1);fl.data.materials.append(m)
cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=5.6;co=bpy.data.objects.new('cam2',cam);sc.collection.objects.link(co);sc.camera=co
sc.render.engine='CYCLES';sc.cycles.samples=64;sc.cycles.device='CPU';sc.view_settings.view_transform='Standard'
sc.render.resolution_x,sc.render.resolution_y=1600,720
r=math.radians(-15-90);d=8;el=80;ctr=V((-.15,0,1.0))
co.location=(ctr.x+d*math.cos(r)*math.sin(math.radians(el)),ctr.y+d*math.sin(r)*math.sin(math.radians(el)),ctr.z+d*math.cos(math.radians(el)));co.rotation_euler=(math.radians(el),0,r+math.pi/2)
sc.render.filepath=OUT;bpy.ops.render.render(write_still=True)
