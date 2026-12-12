# Facial hair built from scratch on the face surface: stubble, full beard, long beard, mustache.
# Each piece is sampled straight off the Head mesh by rays from a point inside the head, so it follows the face.
# python3 -I facial_hair.py <in.blend> <style: stubble|full|long|mustache> <out.blend>
import bpy,bmesh,sys,os,json,math,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
E=lambda k,d:float(os.environ.get(k,d))
IN,STY,OUT=sys.argv[-3:]
COL=dict(beard='#3b2c22',stubble='#6a5648')
if os.environ.get('COLS'):COL.update(json.loads(os.environ['COLS']))
bpy.ops.wm.open_mainfile(filepath=IN);sc=bpy.context.scene;rig=bpy.data.objects['Marlowe_rig']
for o in [o for o in bpy.data.objects if o.name.startswith('Beard')]:bpy.data.objects.remove(o)
hd=bpy.data.objects['Head'];hm=hd.data
HP=[V(d.vector) for d in hm.attributes['pre_neck'].data] if ('pre_neck' in hm.attributes and E('PRENECK',1)) else [v.co.copy() for v in hm.vertices];bvh=BVHTree.FromPolygons(HP,[tuple(p.vertices) for p in hm.polygons])
kd=KDTree(len(HP))
for i,q in enumerate(HP):kd.insert(q,i)
kd.balance();HG={g.index:g.name for g in hd.vertex_groups}
C=V((0,-.01,1.585))
def dirv(a,p):
    t,f=math.radians(a),math.radians(p);return V((math.sin(t)*math.cos(f),-math.cos(t)*math.cos(f),math.sin(f)))
def hit(a,p):
    d=dirv(a,p);h=bvh.ray_cast(C+d*.4,-d,.6)
    return (h[0],h[1],d) if h[0] else (None,None,d)
ZSC=E('ZS',1.)  # head shapes: heights above the eyes are stretched by this much
zm=lambda h:1.64+(h-1.64)*ZSC if h>1.64 else h
def phi_for_z(a,zt,lo,hi):
    zt=zm(zt)
    if E('SCAN',0):  # walk down from the top and take the first crossing, so a tucked-in throat can't make rows jump (Cam 18:44 neck fix)
        p=hi
        while p>lo:
            l,_n,_d=hit(a,p-.5)
            if l is not None and l.z<=zt:lo=p-.5;hi=p;break
            p-=.5
    for _ in range(30):
        m=(lo+hi)/2;l,_n,_d=hit(a,m)
        if l is None or l.z>zt:hi=m
        else:lo=m
    return (lo+hi)/2
sm=lambda x:(lambda y:y*y*(3-2*y))(min(1.,max(0.,x)))
def patch(A,ztop,zbot,NU,NV,thick,taper_u=.22,taper_top=.3,taper_bot=.3,bias_bot=1.):
    """rows of (surface point, offset dir, thickness) over a = -A..A, from the zbot line up to the ztop line"""
    G=[]
    for i in range(NU):
        u=-1+2*i/(NU-1);a=u*A;aa=abs(a)
        pt=phi_for_z(a,ztop(aa),-20,45);pb=phi_for_z(a,zbot(aa),-62,pt)
        row=[]
        for j in range(NV):
            v=j/(NV-1);v2=v**bias_bot;p=pb+(pt-pb)*v2;l,n,d=hit(a,p)
            if l is None:l,n,d=hit(a,pt)
            off=d/max(d.dot(n),E('OFFMIN',.45))
            w=sm((1-abs(u))/taper_u)*sm((1-v)/taper_top)*sm(v/taper_bot)
            row.append((l,off,thick(aa,u,v),w,a,v))
        G.append(row)
    return G
bm=bmesh.new();dl=bm.verts.layers.deform.verify();CM=[0]
def wts(v,l,head_only=False):
    if head_only:
        gi=[k for k,n in HG.items() if n=='head'][0];v[dl][gi]=1.;return
    acc={};tw=0
    for _,k,dd in kd.find_n(l,3):
        w_=1/(dd+1e-3);tw+=w_
        for g in hm.vertices[k].groups:acc[g.group]=acc.get(g.group,0)+w_*g.weight
    for k_,w_ in acc.items():v[dl][k_]=w_/tw
def shell(G,base=E('BASE',.0009),minT=.0007,deform=None):
    NU,NV=len(G),len(G[0]);top=[];bot=[]
    for i in range(NU):
        tr=[];br=[]
        for j in range(NV):
            l,off,T,w,a,v=G[i][j];T=max(minT,T*w)
            q=l+off*(base+T)
            if deform:q=deform(q,a,v,w)
            t=bm.verts.new(q);b=bm.verts.new(l+off*base);wts(t,l);wts(b,l);tr.append(t);br.append(b)
        top.append(tr);bot.append(br)
    for i in range(NU-1):
        for j in range(NV-1):
            bm.faces.new([top[i][j],top[i+1][j],top[i+1][j+1],top[i][j+1]]).material_index=CM[0]
            bm.faces.new([bot[i][j],bot[i][j+1],bot[i+1][j+1],bot[i+1][j]]).material_index=CM[0]
    ring=[(i,0) for i in range(NU)]+[(NU-1,j) for j in range(1,NV)]+[(i,NV-1) for i in range(NU-2,-1,-1)]+[(0,j) for j in range(NV-2,0,-1)]
    for k in range(len(ring)):
        (i0,j0),(i1,j1)=ring[k],ring[(k+1)%len(ring)]
        bm.faces.new([top[i0][j0],bot[i0][j0],bot[i1][j1],top[i1][j1]]).material_index=CM[0]
ip=lambda xs,ys:(lambda a:float(np.interp(a,xs,ys)))
# ---- shapes ----
JAW_TOP=ip([0,10,22,35,55,70,84],[E('ZC',1.561),1.562,1.574,1.596,1.606,1.625,1.66])
JAW_BOT=ip([0,30,55,84],[E('ZB0',1.524),E('ZB1',1.529),1.537,1.548])
MA0=26;MU_TOP0=ip([0,12,20,26],[1.597,1.596,1.589,1.577]);MU_BOT0=ip([0,12,20,26],[1.580,1.579,1.573,1.564])  # stubble keeps the first lip line
MA=E('MA',21)
MU_TOP=ip([0,10,16,MA],[E('MT',1.604),1.603,1.597,1.585])
MU_BOT=ip([0,10,16,MA],[1.579,1.578,1.574,1.569])
def jaw(thick,NU=27,NV=10,tb=.3,deform=None,minT=.0007,bias=1.,zbot=None):
    shell(patch(84,JAW_TOP,zbot or JAW_BOT,NU,NV,thick,taper_u=.12,taper_top=.35,taper_bot=tb,bias_bot=bias),minT=minT,deform=deform)
def mustache(thick,NU=11,NV=5,tu=.35,minT=.0007):
    shell(patch(MA,MU_TOP,MU_BOT,NU,NV,thick,taper_u=tu,taper_top=.4,taper_bot=.3),minT=minT)
if STY in('stubble','mustache_stubble'):
    T=E('ST',.0011);f=lambda aa,u,v:T
    G1=patch(84,JAW_TOP,JAW_BOT,23,8,f,taper_u=.06,taper_top=.12,taper_bot=.12);G2=patch(MA0,MU_TOP0,MU_BOT0,9,4,f,taper_u=.15,taper_top=.2,taper_bot=.2)
    shell(G1,base=.0016,minT=T*.6);shell(G2,base=.0026,minT=T*.6)
    col=COL['stubble'];rough=1.
    if STY=='mustache_stubble':
        CM[0]=1;mustache(lambda aa,u,v:E('TM',.0075)*(1-.35*abs(u)),NU=13,NV=6,tu=.25)
elif STY=='full':
    jaw(lambda aa,u,v:float(np.interp(aa,[0,30,60,84],[E('TC',.012),.011,.008,.005])))
    mustache(lambda aa,u,v:E('TM',.0075)*(1-.35*abs(u)),NU=13,NV=6,tu=.25)
    col=COL['beard'];rough=.95
elif STY=='goatee':
    # chin only: from under the lower lip down round the chin, narrowing a little toward the bottom
    GA=E('GA',24);GT=ip([0,10,18,GA],[1.561,1.562,1.567,1.571]);GB=ip([0,12,GA],[1.524,1.527,1.533])
    shell(patch(GA,GT,GB,13,10,lambda aa,u,v:E('TJ',.009),taper_u=.25,taper_top=.3,taper_bot=.3))
    col=COL['beard'];rough=.95
    mustache(lambda aa,u,v:E('TM',.0075)*(1-.35*abs(u)),NU=13,NV=6,tu=.25)
elif STY=='mustache':
    mustache(lambda aa,u,v:E('TM',.0075)*(1-.35*abs(u)),NU=13,NV=6,tu=.25)
    col=COL['beard'];rough=.95
bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
nm='Beard_'+STY;me=bpy.data.meshes.new(nm);bm.to_mesh(me);bm.free()
ob=bpy.data.objects.new(nm,me);sc.collection.objects.link(ob);ob.parent=rig
for g in hd.vertex_groups:ob.vertex_groups.new(name=g.name)
ob.modifiers.new('Armature','ARMATURE').object=rig
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in (1,3,5)];return [(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c]+[1]
mt=bpy.data.materials.new('beard_'+STY);mt.use_nodes=True;pb=mt.node_tree.nodes['Principled BSDF']
pb.inputs['Base Color'].default_value=lin(col);pb.inputs['Roughness'].default_value=rough;pb.inputs['Specular IOR Level'].default_value=.2
me.materials.append(mt)
if STY=='mustache_stubble':
    m2=bpy.data.materials.new('beard_mustache');m2.use_nodes=True;p2=m2.node_tree.nodes['Principled BSDF'];p2.inputs['Base Color'].default_value=lin(COL['beard']);p2.inputs['Roughness'].default_value=.95;p2.inputs['Specular IOR Level'].default_value=.2;me.materials.append(m2)
for p in me.polygons:p.use_smooth=True
tr=sum(len(p.vertices)-2 for p in me.polygons)
J=json.load(open(os.path.splitext(IN)[0]+'.json'));J['name']={'stubble':'Stubble','full':'Full beard','goatee':'Goatee and mustache','mustache':'Mustache','mustache_stubble':'Mustache and stubble'}[STY];J['beard']=tr
bpy.ops.wm.save_as_mainfile(filepath=OUT)
bpy.ops.object.select_all(action='DESELECT')
for o in sc.objects:o.hide_set(False);o.select_set(True)
rig.animation_data.action=None
bpy.ops.export_scene.gltf(filepath=OUT[:-6]+'.glb',use_selection=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_frame_range=False)
json.dump(J,open(OUT[:-6]+'.json','w'));print('BEARD',STY,'tris',tr)
