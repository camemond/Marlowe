# Hawaiian shirt, step 3 (13 Dec 2026): one chest pocket on the wearer's left, print UVs, materials, then
# Top_hawaii (shirt + collar + placket + buttons + pocket) and Skin_hawaii (forearms) into a game-style blend.
# The print is a baked colour texture (tex_hawaii.py), so the 3D page leaves its colour alone.
# python3 -I hawaii_finish.py <collar.blend or open.blend> <print.png> <out.blend>   env PS (print scale, tiles per metre) 3.2
import bpy,bmesh,sys,os,math,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
IN,TEX,OUT=sys.argv[-3:]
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
    return np.array(h[0][:])+np.array(h[1][:])*off
cx=float(np.mean([TP[:,0].min(),TP[:,0].max()]))
# one plain patch pocket, wearer's left (x+), 3x3 panel, straight top
pts=[];faces=[]
xs=[cx+x for x in np.linspace(.036,.100,3)];zs=np.linspace(1.215,1.300,3)
G=[[len(pts)+r*3+k for k in range(3)] for r in range(3)]
for z in zs:
    for x in xs:pts.append(onfront(x,z,.0034))
for r in range(2):
    for k in range(2):faces.append((G[r][k],G[r][k+1],G[r+1][k+1],G[r+1][k]))
P=np.array(pts);W=[tee_w(q) for q in P];R=unapply(P,W)
me=bpy.data.meshes.new('Pocket');bm=bmesh.new();VV=[bm.verts.new(tuple(r)) for r in R]
for f in faces:bm.faces.new([VV[i] for i in f])
bm.to_mesh(me);bm.free()
po=bpy.data.objects.new('Pocket',me);sc.collection.objects.link(po)
bm=bmesh.new();bm.from_mesh(me);bm.faces.ensure_lookup_table()
bmesh.ops.reverse_faces(bm,faces=[f for f in bm.faces if f.normal.y>0]);bm.to_mesh(me);bm.free()
for vi,w in enumerate(W):
    for k,v in w.items():
        if v>1e-4:(po.vertex_groups.get(k) or po.vertex_groups.new(name=k)).add([vi],v,'REPLACE')
po.parent=rig;po.modifiers.new('Armature','ARMATURE').object=rig
ad.action=None;sc.frame_set(1)
# print UVs in the rest pose: body by x/z (back mirrored so the print runs on round), sleeves around the arm
S=E('PS',3.2)
def uv_obj(o,shift=0):
    me=o.data;uvl=me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        cxp=p.center.x
        for li in p.loop_indices:
            co=me.vertices[me.loops[li].vertex_index].co
            if abs(cxp)>.22:
                a0=math.atan2(p.center.z-1.40,p.center.y);a=math.atan2(co.z-1.40,co.y)
                a+=2*math.pi*round((a0-a)/(2*math.pi))  # unwrap round the sleeve, no seam streaks
                uvl.data[li].uv=(a*.06*S+.37,co.x*S)
            else:uvl.data[li].uv=(co.x*S+shift+(.5 if co.y>0.02 and p.normal.y>0 else 0),co.z*S)
uv_obj(tee);
# lapels show the print too
uv_obj(bpy.data.objects['Collar'],.23);uv_obj(po,.04)  # pocket print a little off, like a real one
img=bpy.data.images.load(os.path.abspath(TEX));img.pack()
def pmat(name,rough=.7):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;pb=nt.nodes['Principled BSDF']
    pb.inputs['Roughness'].default_value=rough
    t=nt.nodes.new('ShaderNodeTexImage');t.image=img;t.interpolation='Linear';nt.links.new(t.outputs['Color'],pb.inputs['Base Color'])
    return m
mh=pmat('hawaii');mh.use_backface_culling=False
mb=bpy.data.materials.new('hawaii_button');mb.use_nodes=True;mb.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.8,.74,.6,1)
mb.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.35
tee.data.materials.clear();tee.data.materials.append(mh)  # slot 1 (lapels from hawaii_open.py) gets the collar shade below
co=bpy.data.objects['Collar'];co.data.materials[0]=mh;co.data.materials[1]=mb
# the collar itself (first 3 rows of faces from collar_add.py) a shade darker, so it reads against the same print
mc=pmat('hawaii_collar');mc.use_backface_culling=False;nt=mc.node_tree;pb=nt.nodes['Principled BSDF']
mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs['Factor'].default_value=1
A_=[i for i in mx.inputs if i.name=='A' and i.type=='RGBA'][0];B_=[i for i in mx.inputs if i.name=='B' and i.type=='RGBA'][0];R_=[o for o in mx.outputs if o.type=='RGBA'][0]
B_.default_value=(E('CDK',.62),)*3+(1,);tx=[n for n in nt.nodes if n.type=='TEX_IMAGE'][0]
nt.links.new(tx.outputs['Color'],A_);nt.links.new(R_,pb.inputs['Base Color'])
co.data.materials.append(mc);tee.data.materials.append(mc);NCF=3*(2*int(E('NC',9))-2)
for p in co.data.polygons:
    if p.index<NCF:p.material_index=2
po.data.materials.append(mh)
# join to the game names
for o in sc.objects:o.select_set(False)
for o in (tee,co,po):o.select_set(True)
bpy.context.view_layer.objects.active=tee;bpy.ops.object.join()
tee.name='Top_hawaii';tee.data.name='Top_hawaii'
ar=bpy.data.objects['Arms']
if bpy.data.objects.get('Chest'):  # open neck (hawaii_open.py): chest skin joins the forearms
    for o in sc.objects:o.select_set(False)
    ch=bpy.data.objects['Chest'];ch.data.materials[0]=ar.data.materials[0];ch.select_set(True);ar.select_set(True)
    bpy.context.view_layer.objects.active=ar;bpy.ops.object.join()
ar.name='Skin_hawaii';ar.data.name='Skin_hawaii'
print('HAWAII tris',sum(len(p.vertices)-2 for p in tee.data.polygons),'forearms',sum(len(p.vertices)-2 for p in ar.data.polygons))
for o in list(sc.objects):
    if o.type=='MESH' and o.name not in ('Top_hawaii','Skin_hawaii'):bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
