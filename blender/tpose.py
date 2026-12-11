import math,os
os.environ['POSE']='T'
src=open('/home/claude/work/blender/kit.py').read();exec(src[:src.index("# ================= BOTTOM")])
print('TOP',tris(TOP))
bpy.ops.object.light_add(type='SUN');s=bpy.context.object;s.data.energy=3.0;s.rotation_euler=(math.radians(50),0,math.radians(30))
bpy.ops.object.light_add(type='SUN');s=bpy.context.object;s.data.energy=1.1;s.rotation_euler=(math.radians(60),0,math.radians(200))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.05,.05,.07,1);w.node_tree.nodes['Background'].inputs[1].default_value=.7
cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=1.65;co=bpy.data.objects.new('cam',cam);sc.collection.objects.link(co);sc.camera=co
sc.render.engine='CYCLES';sc.cycles.samples=40;sc.view_settings.view_transform='Standard';sc.render.resolution_x=700;sc.render.resolution_y=480
c=V((0,0,1.2))
for k,(ang,el) in enumerate([(0,88),(35,80),(90,88),(180,88),(0,150)]):
    r=math.radians(ang-90);d=6;co.location=(c.x+d*math.cos(r)*math.sin(math.radians(el)),c.y+d*math.sin(r)*math.sin(math.radians(el)),c.z+d*math.cos(math.radians(el)));co.rotation_euler=(math.radians(el),0,r+math.pi/2)
    sc.render.filepath=OUT+'tp_%d.png'%k;bpy.ops.render.render(write_still=True)
for x in sc.objects:x.select_set(x==TOP)
bpy.ops.export_scene.gltf(filepath=OUT+'Top_hoodie T-pose.glb',use_selection=True)
