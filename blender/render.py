import bpy, math, sys, json
a=sys.argv[sys.argv.index('--')+1:];src,tag=a[0],a[1];targets=[int(x) for x in a[2].split(',')]
OUT='/home/claude/work/blender/org/'
res=[]
for T in targets:
    bpy.ops.wm.open_mainfile(filepath=src);sc=bpy.context.scene;hero=bpy.data.objects['Marlowe_player']
    tris=sum(len(p.vertices)-2 for p in hero.data.polygons)
    if T and T<tris:
        m=hero.modifiers.new('d','DECIMATE');m.ratio=T/tris;m.use_collapse_triangulate=True
        bpy.context.view_layer.objects.active=hero;bpy.ops.object.modifier_apply(modifier='d')
    for p in hero.data.polygons:p.use_smooth=True
    bpy.context.view_layer.objects.active=hero;hero.select_set(True)
    try:bpy.ops.object.shade_smooth_by_angle(angle=math.radians(60))
    except Exception:pass
    tris=sum(len(p.vertices)-2 for p in hero.data.polygons)
    bpy.ops.object.light_add(type='SUN');s=bpy.context.object;s.data.energy=3.0;s.rotation_euler=(math.radians(50),0,math.radians(30))
    bpy.ops.object.light_add(type='SUN');s=bpy.context.object;s.data.energy=1.1;s.rotation_euler=(math.radians(60),0,math.radians(200))
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.05,.05,.07,1);w.node_tree.nodes['Background'].inputs[1].default_value=.7
    bpy.ops.mesh.primitive_plane_add(size=60);fl=bpy.context.object;m=bpy.data.materials.new('fl');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.025,.025,.035,1);fl.data.materials.append(m)
    cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=2.1;co=bpy.data.objects.new('cam',cam);sc.collection.objects.link(co);sc.camera=co
    sc.render.engine='CYCLES';sc.cycles.samples=40;sc.cycles.device='CPU';sc.render.resolution_x=420;sc.render.resolution_y=700;sc.view_settings.view_transform='Standard'
    for k,ang in enumerate([0,35,180]):
        r=math.radians(ang-90);d=6;co.location=(d*math.cos(r),d*math.sin(r),.92+d*math.cos(math.radians(84)));co.rotation_euler=(math.radians(84),0,r+math.pi/2)
        sc.render.filepath=OUT+'%s_%d_%d.png'%(tag,T,k);bpy.ops.render.render(write_still=True)
    if T:
        bpy.data.objects.remove(fl);bpy.ops.object.select_all(action='DESELECT');hero.select_set(True)
        bpy.ops.export_scene.gltf(filepath=OUT+'Marlowe player %s %d.glb'%(tag,tris),use_selection=True)
    res.append((T,tris))
json.dump(res,open(OUT+tag+'_res.json','w'));print('RES',res)
