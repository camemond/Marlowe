# Rat and raccoon models for 3D Marlowe: skin-modifier skeleton -> subdivided mesh, region colours, ears, eyes.
# python3 -I npc_animals.py <rat|srat|coon> <outdir> [render|blend]
import bpy,bmesh,sys,math
from mathutils import Vector as V
KEY,OUT,MODE=sys.argv[1],sys.argv[2],sys.argv[3];MODE2=sys.argv[4] if len(sys.argv)>4 else ''
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
MATS={}
def mat(n,h,r=.9):
    if n in MATS:return MATS[n]
    m=bpy.data.materials.new(KEY+'_'+n);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value=lin(h);p.inputs['Roughness'].default_value=r;m.diffuse_color=lin(h);MATS[n]=m;return m
# chains: list of (x,y,z,rx,rz); legs mirror
RAT=dict(
 spine=[(0,.46,.030,.004,.004),(0,.38,.031,.0055,.0055),(0,.30,.036,.007,.007),(0,.22,.048,.010,.010),(0,.16,.068,.014,.014),
        (0,.105,.092,.050,.060),(0,.035,.100,.058,.068),(0,-.035,.090,.048,.056),(0,-.08,.088,.037,.042),(0,-.115,.090,.033,.034),
        (0,-.150,.080,.019,.019),(0,-.175,.075,.008,.008)],
 hind=[(.036,.09,.070,.024,.026),(.042,.065,.035,.013,.013),(.042,.095,.012,.008,.006),(.042,.050,.006,.007,.004)],
 front=[(.030,-.035,.060,.015,.016),(.032,-.045,.028,.008,.008),(.032,-.062,.006,.006,.004)],
 hip_i=5,chest_i=7,tailcut=.155,nosecut=-.165,
 col='#7a6d62',belly='#9a8e82',skin='#d09a9a',tail='#b89a9a',ear='#a08080',
 ears=[(.025,-.100,.124,.022,.024)],eye=(.021,-.131,.100,.0058))
COON=dict(
 spine=[(0,.50,.150,.030,.030),(0,.44,.160,.052,.052),(0,.35,.175,.056,.056),(0,.27,.200,.045,.045),
        (0,.17,.250,.110,.130),(0,.04,.250,.120,.130),(0,-.08,.230,.100,.110),(0,-.15,.230,.070,.070),(0,-.21,.240,.085,.070),
        (0,-.265,.222,.042,.038),(0,-.30,.212,.024,.022),(0,-.322,.208,.011,.011)],
 hind=[(.075,.14,.160,.052,.058),(.080,.17,.085,.032,.032),(.080,.16,.025,.022,.016),(.080,.10,.010,.020,.010)],
 front=[(.070,-.07,.150,.038,.042),(.070,-.085,.070,.024,.024),(.070,-.115,.010,.021,.010)],
 hip_i=4,chest_i=6,tailcut=.27,ring=.046,nosecut=-.31,
 col='#77736c',belly='#8f8a82',skin='#2a2826',tail='#8a8680',tail2='#2a2826',ear='#4a4844',mask='#1e1c1a',white='#d8d4cc',paw='#3a3836',
 ears=[(.055,-.195,.302,.034,.032)],eye=(.036,-.258,.250,.0085))
D=RAT if KEY in('rat','srat') else COON
if KEY=='srat':D=dict(D,col='#5a5048',belly='#6e6458')
# ---- skin skeleton
bm=bmesh.new()
def chain(pts,start=None):
    vs=[]
    prev=start
    for p in pts:
        v=bm.verts.new(V(p[:3]));vs.append((v,p))
        if prev:bm.edges.new((prev,v))
        prev=v
    return vs
sp=chain(D['spine'])
legs=[]
for s in(1,-1):
    for key,ai in(('hind','hip_i'),('front','chest_i')):
        pts=[(x*s,y,z,rx,rz) for x,y,z,rx,rz in D[key]]
        legs+=chain(pts,sp[D[ai]][0])
me=bpy.data.meshes.new('body');bm.to_mesh(me);bm.free()
ob=bpy.data.objects.new('Body',me);sc.collection.objects.link(ob)
sk=ob.modifiers.new('skin','SKIN');sk.use_smooth_shade=True
allp=sp+legs
for i,(v,p) in enumerate(allp):
    sv=me.skin_vertices[0].data[i];sv.radius=(p[3],p[4])
me.skin_vertices[0].data[D['hip_i']].use_root=True
sub=ob.modifiers.new('sub','SUBSURF');sub.levels=2
bpy.context.view_layer.objects.active=ob;ob.select_set(True)
bpy.ops.object.modifier_apply(modifier='skin');bpy.ops.object.modifier_apply(modifier='sub')
# decimate to budget
T=900 if KEY!='coon' else 1300
tri=sum(len(p.vertices)-2 for p in me.polygons)
dm=ob.modifiers.new('d','DECIMATE');dm.ratio=min(1,T/tri);bpy.ops.object.modifier_apply(modifier='d')
for p in me.polygons:p.use_smooth=True
bm=bmesh.new();bm.from_mesh(me)
cuts=[((0,D['tailcut'],0),(0,1,0)),((0,D['nosecut'],0),(0,1,0))]
if KEY=='coon':
    cuts+=[((0,D['tailcut']+k*D['ring'],0),(0,1,0)) for k in range(1,6)]
    ez=D['eye'][2];cuts+=[((0,0,ez+.022),(0,0,1)),((0,0,ez-.022),(0,0,1)),((0,-.235,0),(0,1,0))]
for co,no in cuts:
    g=bm.verts[:]+bm.edges[:]+bm.faces[:];bmesh.ops.bisect_plane(bm,geom=g,plane_co=co,plane_no=no)
bm.to_mesh(me);bm.free()
for p in me.polygons:p.use_smooth=True
# ---- region colours
names=['col','belly','skin','tail','ear','mask','white','paw','tail2']
for n in names:
    if n in D:me.materials.append(mat(n,D[n]))
mi={m.name[len(KEY)+1:]:i for i,m in enumerate(me.materials)}
hy=D['spine'][9][1]; tail_base=D['spine'][4 if KEY=='coon' else 4][1]
for p in me.polygons:
    c=p.center;n=p.normal;m='col'
    if KEY in('rat','srat'):
        if c.y>D['tailcut']:m='tail'
        elif c.z<.016:m='skin'
        elif c.y<D['nosecut']:m='skin'
        elif n.z<-.55 and c.z<.08:m='belly'
    else:
        if c.y>D['tailcut']:
            k=int((c.y-D['tailcut'])/D['ring']);m='tail2' if k%2==1 or k>=5 else 'tail'
        elif c.z<.045:m='paw'
        elif c.y<D['nosecut']:m='skin'
        elif c.y<-.235:
            ez=D['eye'][2]
            if abs(c.z-ez)<.022:m='mask'
            elif c.z>=ez+.022 and c.y<-.25:m='white'
            elif c.z<ez-.022:m='white'
        elif n.z<-.55 and c.z<.2:m='belly'
    p.material_index=mi[m]
# ---- ears: rounded flat cones, eyes: low spheres
def ear(x,y,z,w,h,s):
    b=bmesh.new();bmesh.ops.create_cone(b,cap_ends=True,segments=12,radius1=w,radius2=w*.35,depth=h)
    for v in b.verts:v.co.y*=.35
    m2=bpy.data.meshes.new('ear');b.to_mesh(m2);b.free()
    o=bpy.data.objects.new('Ear',m2);sc.collection.objects.link(o)
    o.location=(x*s,y,z);o.rotation_euler=(math.radians(-12),math.radians(-18*s),math.radians(14*s))
    m2.materials.append(mat('ear',D['ear']));
    for p in m2.polygons:p.use_smooth=True
    return o
parts=[ob]
for (x,y,z,w,h) in D['ears']:
    for s in(1,-1):parts.append(ear(x,y,z,w,h,s))
ex,ey,ez,er=D['eye']
for s in(1,-1):
    b=bmesh.new();bmesh.ops.create_uvsphere(b,u_segments=8,v_segments=6,radius=er)
    m2=bpy.data.meshes.new('eye');b.to_mesh(m2);b.free();o=bpy.data.objects.new('Eye',m2);sc.collection.objects.link(o)
    o.location=(ex*s,ey,ez);m2.materials.append(mat('eye','#0e0c0c',.25));parts.append(o)
    for p in m2.polygons:p.use_smooth=True
# join into one mesh
bpy.ops.object.select_all(action='DESELECT')
for o in parts:o.select_set(True)
bpy.context.view_layer.objects.active=ob;bpy.ops.object.join()
ob.name={'rat':'Rat','srat':'Sewer_rat','coon':'Raccoon'}[KEY]
if MODE=='anim':
    import os;exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'npc_animal_anim.py')).read());sys.exit()
if KEY=='srat':ob.scale=(1.35,)*3
bpy.ops.object.transform_apply(scale=True)
tris=sum(len(p.vertices)-2 for p in ob.data.polygons);print('TRIS',KEY,tris)
if MODE=='blend':bpy.ops.wm.save_as_mainfile(filepath=OUT+'/npc_%s.blend'%KEY);sys.exit()
NAME={'rat':'Rat','srat':'Sewer rat','coon':'Raccoon'}[KEY]
bpy.ops.object.light_add(type='SUN');s=bpy.context.object;s.data.energy=3.0;s.rotation_euler=(math.radians(50),0,math.radians(30))
bpy.ops.object.light_add(type='SUN');s=bpy.context.object;s.data.energy=1.1;s.rotation_euler=(math.radians(60),0,math.radians(200))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.25,.27,.32,1);w.node_tree.nodes['Background'].inputs[1].default_value=.8
bpy.ops.mesh.primitive_plane_add(size=60);fl=bpy.context.object;m=bpy.data.materials.new('fl');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.06,.06,.07,1);fl.data.materials.append(m)
cam=bpy.data.cameras.new('c');cam.type='ORTHO';co=bpy.data.objects.new('cam',cam);sc.collection.objects.link(co);sc.camera=co
sc.render.engine='CYCLES';sc.cycles.samples=48;sc.cycles.device='CPU';sc.view_settings.view_transform='Standard'
bb=[ob.matrix_world@V(c) for c in ob.bound_box];ctr=sum(bb,V())/8;L=max(c.y for c in bb)-min(c.y for c in bb)
cam.ortho_scale=L*1.15;sc.render.resolution_x,sc.render.resolution_y=620,440
for lab,ang,el in (('front',0,80),('side',90,84),('three-quarter',40,72)):
    r=math.radians(ang-90);d=4
    co.location=(ctr.x+d*math.cos(r)*math.sin(math.radians(el)),ctr.y+d*math.sin(r)*math.sin(math.radians(el)),ctr.z+d*math.cos(math.radians(el)));co.rotation_euler=(math.radians(el),0,r+math.pi/2)
    sc.render.filepath=OUT+'/%s %s.png'%(NAME,lab);bpy.ops.render.render(write_still=True)
