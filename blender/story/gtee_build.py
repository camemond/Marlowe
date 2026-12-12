# Graphic tee for Calloway Thrift on the approved fitted crew tee: main color body, chest print in the trim color.
# python3 -I gtee_build.py <tee blend (fin/bw_d1_600.blend)> <outdir>   env MAIN TRIM (hex), PW PH (print half size), PZ (centre height), ROUND
import bpy,bmesh,sys,os,math,json,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
IN,OUT=sys.argv[1:3];os.makedirs(OUT,exist_ok=True)
E=lambda k,d:float(os.environ.get(k,d))
MAIN,TRIM=os.environ.get('MAIN','#556040'),os.environ.get('TRIM','#e8e4dc')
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
def unapply(p,w):
    M=np.zeros((4,4));t=0
    for k,v in w.items():
        if k in MB:M+=v*MB[k];t+=v
    return (np.linalg.inv(M/t)@np.append(p,1))[:3]
# chest centre from the neck rim
cx=float(np.median(TP[(TP[:,2]>1.3)&(np.abs(TP[:,0])<.06),0]))
PW,PH,PZ,RD,OFF=E('PW',.062),E('PH',.048),E('PZ',1.255),E('ROUND',.45),E('OFF',.0022)
NX,NY=int(E('NX',9)),int(E('NY',7))
def front(x,z):
    h=bvh.ray_cast(V((x,-.5,z)),V((0,1,0)),1)
    return np.array(h[0][:])+np.array(h[1][:])*OFF
G=[]
for j in range(NY):
    for i in range(NX):
        u,v=-1+2*i/(NX-1),-1+2*j/(NY-1)
        cu,cv=u*math.sqrt(max(0,1-v*v/2)),v*math.sqrt(max(0,1-u*u/2))   # square -> disc
        u2,v2=u*(1-RD)+cu*RD,v*(1-RD)+cv*RD
        G.append(front(cx+u2*PW,PZ+v2*PH))
W=[tee_w(q) for q in G];R=[unapply(p,w) for p,w in zip(G,W)]
me=bpy.data.meshes.new('Tee_print');bm=bmesh.new();VV=[bm.verts.new(tuple(p)) for p in R]
for j in range(NY-1):
    for i in range(NX-1):
        a=j*NX+i;bm.faces.new((VV[a],VV[a+1],VV[a+NX+1],VV[a+NX]))
bm.verts.index_update();uvl=bm.loops.layers.uv.new('UVMap')
for f in bm.faces:
    for l in f.loops:
        k=l.vert.index;l[uvl].uv=((k%NX)/(NX-1),(k//NX)/(NY-1))
bm.to_mesh(me);bm.free()
pr=bpy.data.objects.new('Tee_print',me);sc.collection.objects.link(pr)
for vi,w in enumerate(W):
    for k,v in w.items():
        if v>1e-4:(pr.vertex_groups.get(k) or pr.vertex_groups.new(name=k)).add([vi],v,'REPLACE')
pr.parent=rig;pr.modifiers.new('Armature','ARMATURE').object=rig
for p in me.polygons:
    if p.normal.y>0:p.flip()
me.update()
ad.action=None;sc.frame_set(1)
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in (1,3,5)];return [(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c]+[1]
def mat(n,h,r=.85):
    m=bpy.data.materials.new(n);m.use_nodes=True;pb=m.node_tree.nodes['Principled BSDF'];pb.inputs['Base Color'].default_value=lin(h);pb.inputs['Roughness'].default_value=r;return m
mm,mt=mat('gtee',MAIN),mat('gtee_trim',TRIM,.7)
tee.data.materials.clear();tee.data.materials.append(mm)
for p in tee.data.polygons:p.material_index=0
TEX=os.environ.get('TEX')
if TEX:
    nt=mt.node_tree;tx=nt.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(TEX);tx.image.pack();tx.interpolation='Linear'
    nt.links.new(tx.outputs['Color'],nt.nodes['Principled BSDF'].inputs['Base Color'])
me.materials.append(mt)
for p in me.polygons:p.use_smooth=True
tr=lambda o:sum(len(p.vertices)-2 for p in o.data.polygons)
print('GTEE tee',tr(tee),'print',tr(pr))
nm=os.environ.get('NM','gtee')
bpy.ops.wm.save_as_mainfile(filepath=OUT+'/'+nm+'.blend')
bpy.ops.object.select_all(action='DESELECT')
for o in sc.objects:o.hide_set(False);o.select_set(o.type in('MESH','ARMATURE'))
bpy.ops.export_scene.gltf(filepath=OUT+'/'+nm+'.glb',use_selection=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_frame_range=False)
json.dump({'tee':tr(tee)+tr(pr),'arms':tr(bpy.data.objects['Arms']),'name':'Graphic tee','col':MAIN},open(OUT+'/'+nm+'.json','w'))
