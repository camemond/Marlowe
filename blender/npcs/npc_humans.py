# Build a human NPC look on the player rig and render design stills.
# python3 -I npc_humans.py <repo models dir> <npc key> <outdir> [render|blend]
import bpy,sys,math,bmesh
from mathutils import Vector as V
MD,KEY,OUT=sys.argv[-4],sys.argv[-3],sys.argv[-2];MODE=sys.argv[-1]
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
def shade(h,f):  # f<1 darker
    c=lin(h);return (c[0]*f,c[1]*f,c[2]*f,1)
LOOKS={
 'punk':dict(name='Street punk',top='Top_hoodie',hoodup=True,hair='Hair_buzz',beard=None,
   cols={'hoodie':'#7a2626','jeans':'#2a2a30','skin':'#c99a76','buzz':'#1a1a1a','hair':'#1a1a1a','shoe':'#b8b2a6','sole':'#3a3632','laces':'#8a847a'},scale=1.0),
 'scrap':dict(name='Scrapper',top='Top_hoodie',extra=[('gaiter and gloves','Gloves_marksman')],hair='Hair_crop',beard='Beard_stubble',stripe='#e8d24a',
   cols={'hoodie':'#c06a1e','jeans':'#3a4250','skin':'#b8865e','buzz':'#5a4a3a','hair':'#5a4a3a','beard_stubble':'#7a5e44','shoe':'#5a4430','sole':'#2a221a','laces':'#3a2e22','glove_leather':'#a8875a','glove_strap':'#6a5236'},scale=1.0),
 'vet':dict(name='Yard boss',top='Top_canvas_jacket',src_top='canvas jacket',hair='Hair_buzz',beard='Beard_full',scars=True,
   cols={'canvas':'#2e3a2e','canvas_band':'#252f25','chest_pocket':'#252f25','placket':'#202820','pocket_flap':'#202820','corduroy':'#1c1a16',
         'jeans':'#22242a','skin':'#a87a56','buzz':'#2a2420','hair':'#2a2420','beard':'#2c2622','beard_mouth':'#14110f','shoe':'#1e1a16','sole':'#121010','laces':'#2a2420'},scale=1.12),
}
L=LOOKS[KEY]
bpy.ops.wm.open_mainfile(filepath=MD+'/Marlowe player rigged.blend');sc=bpy.context.scene
rig=bpy.data.objects['Marlowe_rig']
def bring(blend,name):
    with bpy.data.libraries.load(MD+'/Marlowe player %s.blend'%blend) as (a,b):b.objects=[name]
    o=b.objects[0];sc.collection.objects.link(o);o.parent=rig
    for m in o.modifiers:
        if m.type=='ARMATURE':m.object=rig
    return o
keep={'Hands','Shoes','Bottom_jeans'}
if L['top']=='Top_hoodie':keep.add('Top_hoodie')
for o in list(sc.objects):
    if o.type=='MESH' and o.name not in keep:bpy.data.objects.remove(o)
# 12 Dec 2026 (Cam: "Yes move them onto new face and haircut"): the approved 18:42 face and the approved cuts and facial hair
# from "Marlowe player story parts.blend" (blender/story/game_parts.py), in place of the old head, haircuts and beards.
with bpy.data.libraries.load(MD+'/Marlowe player story parts.blend') as (a,b):b.objects=[n for n in ('Head','Face',L['hair'],L.get('beard')) if n]
for o in b.objects:
    sc.collection.objects.link(o);o.parent=rig;o.matrix_parent_inverse.identity()
    for m in o.modifiers:
        if m.type=='ARMATURE':m.object=rig
for o in list(bpy.data.objects):
    if o.type=='ARMATURE' and o is not rig:bpy.data.objects.remove(o)
if L['top']!='Top_hoodie':bring(L['src_top'],L['top'])
for blend,name in L.get('extra',[]):bring(blend,name)
# own copies of every material, recoloured
done={}
for o in sc.objects:
    if o.type!='MESH':continue
    for i,m in enumerate(o.data.materials):
        if m is None:continue
        if m.name not in done:
            n=m.copy();n.name=KEY+'_'+m.name;done[m.name]=n
            p=n.node_tree.nodes.get('Principled BSDF')
            base=m.name.split('.')[0]
            col=L['cols'].get(base)
            if base in('hoodie_rib','canvas_band') and base not in L['cols']:col=None;cc=L['cols'].get(base.split('_')[0]);
            if base=='hoodie_rib':p.inputs['Base Color'].default_value=shade(L['cols'].get('hoodie','#556b2f'),.7)
            elif base in('hood_in',):p.inputs['Base Color'].default_value=shade(L['cols']['hoodie'],.45)
            elif base in('hood_string','hood_tip'):p.inputs['Base Color'].default_value=shade(L['cols']['hoodie'],.8)
            elif base=='jeans_seam':p.inputs['Base Color'].default_value=shade(L['cols']['jeans'],.75)
            elif base=='lip':p.inputs['Base Color'].default_value=shade(L['cols']['skin'],.55)
            elif base=='brow':p.inputs['Base Color'].default_value=shade(L['cols'].get('buzz','#3a2a1a'),.7)
            elif col:
                p.inputs['Base Color'].default_value=lin(col)
                for nd in list(n.node_tree.nodes):
                    if nd.type=='TEX_IMAGE':n.node_tree.nodes.remove(nd)
        o.data.materials[i]=done[m.name]
def obj(n):return bpy.data.objects[n]
# the new face's neck is shorter than the old head's, so the top's collar opening showed a gap at the front:
# a skin-coloured fan from the front of the collar edge in to the middle of the opening (the part inside the neck is hidden)
def neck_fill(top_name):
    top=obj(top_name);me=top.data
    bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table()
    edge=[e for e in bm.edges if e.is_boundary and all(v.co.z>1.36 and abs(v.co.x)<.12 for v in e.verts)]
    vs={v.index:v.co.copy() for e in edge for v in e.verts}
    bm.free()
    if len(vs)<4:return
    cen=sum(vs.values(),V())/len(vs)
    import math as _m
    front=sorted((i for i,c in vs.items() if c.y<cen.y+.01),key=lambda i:_m.atan2(vs[i].x-cen.x,-(vs[i].y-cen.y)))
    nb=bmesh.new();cv=nb.verts.new(cen+V((0,.01,-.01)))
    ring=[nb.verts.new(vs[i]+(cen-vs[i])*.02) for i in front]
    for a,b in zip(ring,ring[1:]):
        if (a.co-b.co).length<.05:nb.faces.new((cv,a,b))
    m2=bpy.data.meshes.new('neck_fill');nb.to_mesh(m2);nb.free()
    o=bpy.data.objects.new('Neck_fill',m2);sc.collection.objects.link(o);o.parent=rig
    src=[(vs[i],i) for i in front]
    for vg in top.vertex_groups:o.vertex_groups.new(name=vg.name)
    for v in m2.vertices:
        k=min(src,key=lambda t:(t[0]-v.co).length)[1]
        for g in me.vertices[k].groups:o.vertex_groups[g.group].add([v.index],g.weight,'REPLACE')
    o.modifiers.new('a','ARMATURE').object=rig
    sk=[m for m in bpy.data.materials if m.name==KEY+'_skin'] or [m for m in bpy.data.materials if m.name.startswith('skin')]
    m2.materials.append(sk[0])
    for p in m2.polygons:p.use_smooth=True
# hi-vis stripe: a band of the hoodie's own faces, pushed out 5 mm
if L.get('stripe'):
    hd=obj('Top_hoodie');dg=bpy.context.evaluated_depsgraph_get()
    bm=bmesh.new();bm.from_mesh(hd.data)
    Z0,Z1=1.215,1.262
    g=bm.verts[:]+bm.edges[:]+bm.faces[:]
    bmesh.ops.bisect_plane(bm,geom=g,plane_co=(0,0,Z0),plane_no=(0,0,1))
    g=bm.verts[:]+bm.edges[:]+bm.faces[:]
    bmesh.ops.bisect_plane(bm,geom=g,plane_co=(0,0,Z1),plane_no=(0,0,1))
    bm.normal_update()
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if not(Z0-1e-4<f.calc_center_median().z<Z1+1e-4) or abs(f.normal.z)>.7],context='FACES')
    for v in bm.verts:v.co+=v.normal*.005
    me=bpy.data.meshes.new('stripe');bm.to_mesh(me);bm.free()
    so=bpy.data.objects.new('Stripe',me);sc.collection.objects.link(so);so.parent=rig
    for vg in hd.vertex_groups:so.vertex_groups.new(name=vg.name)
    # copy weights by nearest original vert
    from mathutils.kdtree import KDTree
    kd=KDTree(len(hd.data.vertices))
    for v in hd.data.vertices:kd.insert(v.co,v.index)
    kd.balance()
    for v in me.vertices:
        co,i,d=kd.find(v.co)
        for g in hd.data.vertices[i].groups:so.vertex_groups[g.group].add([v.index],g.weight,'REPLACE')
    md=so.modifiers.new('a','ARMATURE');md.object=rig
    m=bpy.data.materials.new('hivis');m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=lin(L['stripe']);p.inputs['Roughness'].default_value=.55
    me.materials.append(m)
    for p in me.polygons:p.use_smooth=True
# hood up: a shell fitted round the skull, open at the face, solidified, on the head bone
if L.get('hoodup'):
    from mathutils.bvhtree import BVHTree
    rig.data.pose_position='REST';bpy.context.view_layer.update()
    hd=obj('Head');top=obj('Top_hoodie')
    hb=[v.co for v in hd.data.vertices];C=V((0,(min(v.y for v in hb)+max(v.y for v in hb))/2+.005,1.62))
    T=BVHTree.FromPolygons([v.co.copy() for v in hd.data.vertices],[tuple(p.vertices) for p in hd.data.polygons])
    TT=BVHTree.FromPolygons([v.co.copy() for v in top.data.vertices],[tuple(p.vertices) for p in top.data.polygons])
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=18,v_segments=11,radius=1)
    for v in bm.verts:
        d=v.co.normalized();h=T.ray_cast(C+d*.4,-d)
        r=(h[0]-C).length if h[0] else .1
        off=.026+.012*max(0,d.z)+.01*max(0,d.y)   # roomier on top and at the back
        v.co=C+d*(r+off)
        # peak: pull the top-back a little up and back
        if d.z>.3 and d.y>0:v.co+=V((0,.012,.008))*d.z*d.y*2
    # neck/shoulders: below the skull keep it off the sweatshirt
    for v in bm.verts:
        if v.co.z<1.5:
            h=TT.find_nearest(v.co)
            if h[0] and (v.co-h[0]).length<.012:v.co=h[0]+h[1]*.012
    bm.faces.ensure_lookup_table()
    dead=[]
    for f in bm.faces:
        c=f.calc_center_median()
        if c.z<1.43:dead.append(f);continue
        if c.y<C.y-.02 and (c.x/.074)**2+((c.z-1.622)/.108)**2<1:dead.append(f)
    bmesh.ops.delete(bm,geom=dead,context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    # round the face opening: boundary verts at the front go onto the oval
    for v in bm.verts:
        if v.is_boundary and v.co.y<C.y-.02 and v.co.z>1.47:
            dx,dz=v.co.x/.074,(v.co.z-1.622)/.108;k=1/max(1e-6,math.hypot(dx,dz))
            v.co.x*=k;v.co.z=1.622+(v.co.z-1.622)*k
            h=T.ray_cast(V((v.co.x,C.y-.4,v.co.z)),V((0,1,0)))
            if h[0]:v.co.y=min(v.co.y,h[0].y+.004)
    me=bpy.data.meshes.new('hoodup');bm.to_mesh(me);bm.free()
    ho=bpy.data.objects.new('Hood_up',me);sc.collection.objects.link(ho);ho.parent=rig
    for p in me.polygons:p.use_smooth=True
    mo=ho.modifiers.new('s','SOLIDIFY');mo.thickness=.008;mo.offset=-1;mo.material_offset=1
    bpy.context.view_layer.objects.active=ho;ho.select_set(True)
    mh=done['hoodie'];mi=bpy.data.materials.new(KEY+'_hood_in');mi.use_nodes=True;mi.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=shade(L['cols']['hoodie'],.35)
    me.materials.append(mh);me.materials.append(mi)
    bpy.ops.object.modifier_apply(modifier='s')
    # weights: head, easing into neck/chest at the bottom
    for n in('head','neck','chest'):ho.vertex_groups.new(name=n)
    for v in me.vertices:
        z=v.co.z;t=max(0,min(1,(z-1.46)/.07))
        ho.vertex_groups['head'].add([v.index],t,'REPLACE')
        if t<1:
            u=max(0,min(1,(z-1.43)/.04))
            ho.vertex_groups['neck'].add([v.index],(1-t)*u,'REPLACE')
            if u<1:ho.vertex_groups['chest'].add([v.index],(1-t)*(1-u),'REPLACE')
    md=ho.modifiers.new('a','ARMATURE');md.object=rig
    rig.data.pose_position='POSE'
# scars: thin pale quads cast onto the face
if L.get('scars'):
    hd=obj('Head');fc=obj('Face');rig.data.pose_position='REST';bpy.context.view_layer.update()
    bm=bmesh.new()
    def scar(pts,w=.0028):
        vs=[]
        for k in range(len(pts)):
            p=V(pts[k]);a=V(pts[max(k-1,0)]);b=V(pts[min(k+1,len(pts)-1)]);t=(b-a).normalized()
            # cast from in front
            hits=[h for h in (fc.ray_cast(p+V((0,-.3,0)),V((0,1,0))),hd.ray_cast(p+V((0,-.3,0)),V((0,1,0)))) if h[0]]
            assert hits,p
            ok,loc,nor,_=min(hits,key=lambda h:h[1].y)   # the front-most surface: the face where it covers, else the head
            loc=loc+nor*.0012;side=t.cross(nor).normalized()*w
            vs.append((bm.verts.new(loc+side),bm.verts.new(loc-side)))
        for k in range(len(vs)-1):bm.faces.new((vs[k][0],vs[k+1][0],vs[k+1][1],vs[k][1]))
    hz=bpy.data.objects['Marlowe_rig'].data.bones['head'].head_local.z
    import mathutils
    # left eyebrow down over the cheek (his left = +x), and a nick on the right cheek
    scar([(.041,0,1.697),(.045,0,1.672),(.049,0,1.645),(.053,0,1.618)],.0022)
    rig.data.pose_position='POSE'
    me=bpy.data.meshes.new('scars');bm.to_mesh(me);bm.free()
    so=bpy.data.objects.new('Scars',me);sc.collection.objects.link(so);so.parent=rig
    so.vertex_groups.new(name='head').add(list(range(len(me.vertices))),1,'REPLACE')
    md=so.modifiers.new('a','ARMATURE');md.object=rig
    m=bpy.data.materials.new('scar');m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=lin('#c89a86');p.inputs['Roughness'].default_value=.6
    me.materials.append(m)
neck_fill(L['top'])
rig.scale=(L['scale'],)*3
rig.animation_data_create();rig.animation_data.action=bpy.data.actions['Relaxed'];sc.frame_set(1)
tris=sum(len(p.vertices)-2 for o in sc.objects if o.type=='MESH' for p in o.data.polygons)
print('TRIS',KEY,tris)
for o in sc.objects:
    if o.type=='MESH':o.hide_render=False;o.hide_set(False)
if MODE=='blend':
    bpy.ops.wm.save_as_mainfile(filepath=OUT+'/npc_%s.blend'%KEY);sys.exit()
# render
for o in list(sc.objects):
    if o.type=='LIGHT':bpy.data.objects.remove(o)
bpy.ops.object.light_add(type='SUN');s=bpy.context.object;s.data.energy=3.0;s.rotation_euler=(math.radians(50),0,math.radians(30))
bpy.ops.object.light_add(type='SUN');s=bpy.context.object;s.data.energy=1.1;s.rotation_euler=(math.radians(60),0,math.radians(200))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.25,.27,.32,1);w.node_tree.nodes['Background'].inputs[1].default_value=.8
bpy.ops.mesh.primitive_plane_add(size=60);fl=bpy.context.object;m=bpy.data.materials.new('fl');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.06,.06,.07,1);fl.data.materials.append(m)
cam=bpy.data.cameras.new('c');cam.type='ORTHO';co=bpy.data.objects.new('cam2',cam);sc.collection.objects.link(co);sc.camera=co
sc.render.engine='CYCLES';sc.cycles.samples=48;sc.cycles.device='CPU';sc.view_settings.view_transform='Standard'
H=1.75*L['scale'];cam.ortho_scale=2.15*L['scale']
sc.render.resolution_x,sc.render.resolution_y=440,620
for lab,ang in (('front',0),('side',90),('three-quarter',40)):
    r=math.radians(ang-90);d=6;el=84;cz=H*.53
    co.location=(d*math.cos(r)*math.sin(math.radians(el)),d*math.sin(r)*math.sin(math.radians(el)),cz+d*math.cos(math.radians(el)));co.rotation_euler=(math.radians(el),0,r+math.pi/2)
    sc.render.filepath=OUT+'/%s %s.png'%(L['name'],lab);bpy.ops.render.render(write_still=True)
# face close-up
cam.ortho_scale=.42*L['scale'];sc.render.resolution_x,sc.render.resolution_y=360,360
r=math.radians(25-90);hz=1.6*L['scale']
co.location=(d*math.cos(r),d*math.sin(r),hz+.03);co.rotation_euler=(math.radians(89.5),0,r+math.pi/2)
sc.render.filepath=OUT+'/%s face.png'%L['name'];bpy.ops.render.render(write_still=True)
