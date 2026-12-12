# Flannel on the approved base button-up: two chest pockets, plaid texture, character colours and body shape.
# python3 -I flannel_build.py <base collared blend> <outdir> <char key: manny|sal|marsh>
import bpy,bmesh,sys,os,math,json,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from PIL import Image
IN,OUT,KEY=sys.argv[1:4];os.makedirs(OUT,exist_ok=True)
HERE=os.path.dirname(os.path.abspath(sys.argv[0]))
PLAID='/home/claude/camemond/marlowe/models/flannel_plaid.png'
CH={'manny':dict(name='Manny',body='heavy',col='#2f7a8a',trim='#286a78',btn='#e8e0c8'),
    'sal':dict(name='Sal',body=None,col='#4a5a6e',trim='#2e3a48',btn='#c8c4bc'),
    'marsh':dict(name='Gus Marsh',body=None,col='#7a7a76',trim='#7a7a76',btn='#3a3a3a')}[KEY]
E=lambda k,d:float(os.environ.get(k,d))
bpy.ops.wm.open_mainfile(filepath=IN);sc=bpy.context.scene
rig=bpy.data.objects['Marlowe_rig'];ad=rig.animation_data
for t in ad.nla_tracks:t.mute=True
ad.action=bpy.data.actions['Relaxed']
try:ad.action_slot=ad.action_suitable_slots[0]
except Exception:pass
sc.frame_set(1);dg=bpy.context.evaluated_depsgraph_get()
tee=bpy.data.objects['Tee'];TE=tee.evaluated_get(dg).data
TP=np.array([v.co[:] for v in TE.vertices])
bvh=BVHTree.FromPolygons([V(q) for q in TP],[tuple(p.vertices) for p in TE.polygons])
MB={pb.name:np.array(pb.matrix@pb.bone.matrix_local.inverted()) for pb in rig.pose.bones}
tgi={g.index:g.name for g in tee.vertex_groups}
kd=KDTree(len(TP))
for i,q in enumerate(TP):kd.insert(V(q),i)
kd.balance()
def tee_w(q,n=3):
    acc={};tw=0
    for co,i,dd in kd.find_n(V(q),n):
        ww=1/(dd+1e-3);tw+=ww
        for g in tee.data.vertices[i].groups:acc[tgi[g.group]]=acc.get(tgi[g.group],0)+ww*g.weight
    return {k:v/tw for k,v in acc.items()}
def unapply(P,W):
    out=[]
    for p,w in zip(P,W):
        M=np.zeros((4,4));t=0
        for k,v in w.items():
            if k in MB:M+=v*MB[k];t+=v
        M/=t;out.append((np.linalg.inv(M)@np.append(p,1))[:3])
    return np.array(out)
def onfront(x,z,off):
    h=bvh.ray_cast(V((x,-.5,z)),V((0,1,0)),1)
    return np.array(h[0][:])+np.array(h[1][:])*off,np.array(h[1][:])
# ---- two chest pockets (panel + flap + button), placed in the standing pose ----
cx=float(np.mean([TP[:,0].min(),TP[:,0].max()]))
PX0,PX1=E('PX0',.034),E('PX1',.094);PZ0,PZ1,PF=E('PZ0',1.225),E('PZ1',1.300),E('PF',.018)
pts=[];W=[];faces=[];btnf=[]
def add(p):pts.append(p);return len(pts)-1
for sg in (1,-1):
    xs=[cx+sg*x for x in np.linspace(PX0,PX1,3)]
    # panel: 3x3, bottom row slightly pointed in the middle
    G=[[add(onfront(x,z-(E('PP',.006) if (k==1 and r==0) else 0),.0032)[0]) for k,x in enumerate(xs)] for r,z in enumerate(np.linspace(PZ0,PZ1,3))]
    for r in range(2):
        for k in range(2):faces.append((G[r][k],G[r][k+1],G[r+1][k+1],G[r+1][k]))
    # flap: a little wider, further out, lower edge pointed
    xf=[cx+sg*x for x in np.linspace(PX0-.003,PX1+.003,3)]
    F0=[add(onfront(x,PZ1-PF-(.006 if k==1 else 0),.0052)[0]) for k,x in enumerate(xf)]
    F1=[add(onfront(x,PZ1+.004,.0046)[0]) for x in xf]
    for k in range(2):faces.append((F0[k],F0[k+1],F1[k+1],F1[k]))
    # pocket button on the flap
    c,n=onfront(cx+sg*(PX0+PX1)/2,PZ1-PF-.001,.0066);u=np.cross(n,[0,0,1]);u/=np.linalg.norm(u);w=np.cross(n,u)
    ci=add(c);ring=[add(c+.0045*(math.cos(2*math.pi*k/6)*u+math.sin(2*math.pi*k/6)*w)) for k in range(6)]
    for k in range(6):btnf.append((ci,ring[k],ring[(k+1)%6]))
P=np.array(pts);W=[tee_w(q) for q in P];R=unapply(P,W)
me=bpy.data.meshes.new('Pockets');bm=bmesh.new();VV=[bm.verts.new(tuple(r)) for r in R]
for f in faces:bm.faces.new([VV[i] for i in f])
for f in btnf:bm.faces.new([VV[i] for i in f])
bm.to_mesh(me);bm.free()
po=bpy.data.objects.new('Pockets',me);sc.collection.objects.link(po)
for p in me.polygons:p.use_smooth=False
# face the normals forward (-y)
bm=bmesh.new();bm.from_mesh(me);bm.faces.ensure_lookup_table()
bmesh.ops.reverse_faces(bm,faces=[f for f in bm.faces if f.normal.y>0]);bm.to_mesh(me);bm.free()
for vi,w in enumerate(W):
    for k,v in w.items():
        if v>1e-4:(po.vertex_groups.get(k) or po.vertex_groups.new(name=k)).add([vi],v,'REPLACE')
po.parent=rig;po.modifiers.new('Armature','ARMATURE').object=rig
NPF=len(faces)
ad.action=None;sc.frame_set(1)
# ---- body shape (same field as the story characters) ----
def g(d2,s):return math.exp(-d2/(2*s*s))
def cl(x,a=0,b=1):return max(a,min(b,x))
def sm(x):x=cl(x);return x*x*(3-2*x)
def body(co):
    x,y,z=co
    if CH['body']=='heavy':
        k=g(x*x*.5+(z-1.08)**2,.14)*(1-sm((abs(x)-.26)/.06))
        if y<.03:y-=.1*k*cl((.03-y)/.12)
        x*=1+.16*k;y*=1+.06*k
    return V((x,y,z))
if CH['body']:
    for o in sc.objects:
        if o.type=='MESH' and o.name not in('Head','Shoes','Hair_buzz'):
            for v in o.data.vertices:v.co=body(v.co)
# ---- plaid UVs (rest pose): body by x/z, sleeves around the arm ----
S=E('PS',7)
def uv_obj(o):
    me=o.data;uvl=me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        cxp=p.center.x
        for li in p.loop_indices:
            co=me.vertices[me.loops[li].vertex_index].co
            if abs(cxp)>.2:uvl.data[li].uv=(math.atan2(co.z-1.41,co.y)*.045*S,co.x*S)
            else:uvl.data[li].uv=(co.x*S,co.z*S)
for n in ('Tee','Collar','Pockets'):uv_obj(bpy.data.objects[n])
# ---- materials ----
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in (1,3,5)];return [(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c]+[1]
def plaid_img(hexc,tag):
    a=np.asarray(Image.open(PLAID).convert('RGB')).astype(float)/255;lum=a@[.3,.59,.11];lum=lum/max(1e-3,lum.mean());lum=E('PL0',.45)+E('PL1',.5)*lum
    c=np.array([int(hexc[i:i+2],16) for i in(1,3,5)])/255.
    p=os.path.join(OUT,'plaid_%s_%s.png'%(KEY,tag));Image.fromarray((np.clip(lum[...,None]*c,0,1)*255).astype('uint8')).save(p)
    im=bpy.data.images.load(p);im.pack();return im
def mat(name,hexc=None,img=None):
    m=bpy.data.materials.new(KEY+'_'+name);m.use_nodes=True;nt=m.node_tree;pb=nt.nodes['Principled BSDF']
    pb.inputs['Roughness'].default_value=.88
    if img:
        t=nt.nodes.new('ShaderNodeTexImage');t.image=img;t.interpolation='Closest';nt.links.new(t.outputs['Color'],pb.inputs['Base Color'])
    else:pb.inputs['Base Color'].default_value=lin(hexc)
    return m
mb=mat('flannel',img=plaid_img(CH['col'],'body'));mt=mat('flannel_trim',img=plaid_img(CH['trim'],'trim'));mbt=mat('flannel_button',CH['btn'])
mt.use_backface_culling=False
tee.data.materials.clear();tee.data.materials.append(mb)
co=bpy.data.objects['Collar'];co.data.materials.clear();co.data.materials.append(mt);co.data.materials.append(mbt)
# placket faces use the body plaid like a real shirt front; collar keeps the trim colour
po.data.materials.append(mt);po.data.materials.append(mbt)
for p in po.data.polygons:p.material_index=0 if p.index<NPF else 1
TT=sum(len(p.vertices)-2 for o in (tee,co,po) for p in o.data.polygons)
AT=sum(len(p.vertices)-2 for p in bpy.data.objects['Arms'].data.polygons)
print('FLANNEL',KEY,'shirt tris',TT,'pockets',sum(len(p.vertices)-2 for p in po.data.polygons),'forearms',AT)
nm='flannel_%s'%KEY
bpy.ops.wm.save_as_mainfile(filepath=OUT+'/'+nm+'.blend')
bpy.ops.object.select_all(action='DESELECT')
for o in sc.objects:o.hide_set(False);o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT+'/'+nm+'.glb',use_selection=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_frame_range=False)
json.dump({'tee':TT,'arms':AT,'name':'Flannel, '+CH['name'],'col':CH['col']},open(OUT+'/'+nm+'.json','w'))
