# Marlowe player, built piece by piece. Each item is its own mesh with one colour, sized so the finished
# character (head, hands, shoes added later) lands near 1,500 triangles. Budget: hoodie ~480, jeans ~330.
import bpy, bmesh, math, os
from mathutils import Vector as V
OUT='/home/claude/work/blender/kit/'
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in (0,2,4)];return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
def mat(n,h):
    m=bpy.data.materials.get(n) or bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=lin(h);b.inputs['Roughness'].default_value=.88;return m
# ---- one shared pose: relaxed, weight on the right leg, soft elbows ----
J={'pelvis':V((0,0,.98)),'waist':V((0,.005,1.1)),'chest':V((0,0,1.3)),'neck':V((0,.015,1.5)),
   'hipR':V((-.095,0,.93)),'kneeR':V((-.105,-.01,.52)),'ankR':V((-.11,.02,.1)),
   'hipL':V((.095,0,.95)),'kneeL':V((.13,-.05,.53)),'ankL':V((.155,.03,.1)),
   'shR':V((-.2,.01,1.42)),'elR':V((-.27,.03,1.13)),'wrR':V((-.29,-.04,.87)),
   'shL':V((.2,.01,1.42)),'elL':V((.27,.04,1.13)),'wrL':V((.285,-.02,.88))}
import os
if os.environ.get('POSE')=='T':  # T-pose: arms straight out at shoulder height
    for sd,x in(('R',-1),('L',1)):J['sh'+sd]=V((x*.2,.01,1.41));J['el'+sd]=V((x*.47,.01,1.41));J['wr'+sd]=V((x*.72,.01,1.41))
    for sd,x in(('R',-1),('L',1)):J['hip'+sd]=V((x*.095,0,.94));J['knee'+sd]=V((x*.1,-.012,.52));J['ank'+sd]=V((x*.105,.01,.1))
def blob(name,segs,voxel,target,m,smooth=3):
    mb=bpy.data.metaballs.new(name);mb.resolution=.008;mb.threshold=.6;mo=bpy.data.objects.new(name+'_mb',mb);sc.collection.objects.link(mo)
    for a,b,r0,r1 in segs:
        L=(b-a).length;n=max(1,int(L/(min(r0,r1)*.6)))
        for i in range(n+1):
            f=i/n;e=mb.elements.new();e.co=a.lerp(b,f);e.radius=(r0+(r1-r0)*f)*1.55;e.stiffness=4
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    me=bpy.data.meshes.new_from_object(mo.evaluated_get(dg));bpy.data.objects.remove(mo)
    o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);bpy.context.view_layer.objects.active=o
    for x in sc.objects:x.select_set(x==o)
    o.data.remesh_voxel_size=voxel;bpy.ops.object.voxel_remesh()
    md=o.modifiers.new('s','SMOOTH');md.factor=.5;md.iterations=smooth;bpy.ops.object.modifier_apply(modifier='s')
    t=sum(len(p.vertices)-2 for p in o.data.polygons);md=o.modifiers.new('d','DECIMATE');md.ratio=target/t;md.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
    o.data.materials.append(m)
    for p in o.data.polygons:p.use_smooth=True
    return o
def ring(name,c,ax,rx,ry,h,n,m,up=None):
    """a short tube (cuff, waistband) centred at c along direction ax"""
    ax=ax.normalized();u=(up or V((1,0,0)));u=(u-ax*u.dot(ax)).normalized();w=ax.cross(u)
    bm=bmesh.new();R=[]
    for s in(-.5,.5):R.append([bm.verts.new(c+ax*h*s+u*rx*math.cos(2*math.pi*i/n)+w*ry*math.sin(2*math.pi*i/n)) for i in range(n)])
    for i in range(n):bm.faces.new((R[0][i],R[0][(i+1)%n],R[1][(i+1)%n],R[1][i]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name);bm.to_mesh(me);o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);o.data.materials.append(m)
    for p in me.polygons:p.use_smooth=True
    return o
def join(name,objs):
    for x in sc.objects:x.select_set(x in objs)
    bpy.context.view_layer.objects.active=objs[0];bpy.ops.object.join();o=bpy.context.view_layer.objects.active;o.name=name;return o
def tris(o):return sum(len(p.vertices)-2 for p in o.data.polygons)
# ================= TOP: olive hoodie =================
HO=mat('hoodie','#556040');HO2=mat('hoodie_rib','#47512f');CORD=mat('cord','#c8c2b4')
S=[]
for x in(-.075,.075):
    S+=[(J['pelvis']+V((x*.85,0,-.02)),J['waist']+V((x*.97,0,0)),.105,.112),(J['waist']+V((x*1.05,0,0)),J['chest']+V((x*1.2,0,0)),.118,.126),(J['chest']+V((x*1.2,0,0)),J['neck']+V((x*.7,.01,-.07)),.126,.09)]
# crew neck: a low rolled collar round the base of the neck
N_=J['neck']
for i in range(12):
    a0=2*math.pi*i/12;a1=2*math.pi*(i+1)/12
    rp=lambda a:N_+V((math.cos(a)*.075,math.sin(a)*.068+.012,.005-.012*max(0,-math.sin(a))))
    S.append((rp(a0),rp(a1),.017,.017))
for s in 'RL':S+=[(J['sh'+s],J['el'+s],.08,.064),(J['el'+s],J['wr'+s]+(J['el'+s]-J['wr'+s]).normalized()*.03,.06,.054)]
top=blob('hoodie_body',S,.012,350,HO)
parts=[top]
# pocket and hem band: points cast onto the hoodie surface and lifted a few mm, dense enough not to sink in
import bmesh as B
def surf_mesh(name,rows,m,off):
    """rows: list of rows of (origin, direction); each ray hits the hoodie, the point is lifted along the hit normal"""
    bm=B.new();G=[]
    for r in rows:
        G.append([])
        for o,d in r:
            ok,loc,nor,_=top.ray_cast(o,d);G[-1].append(bm.verts.new(loc+nor*off if ok else o))
    return bm,G
def finish(name,bm,m):
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);o.data.materials.append(m)
    for p in me.polygons:p.use_smooth=True
    return o
W,H=6,4;rows=[]
for j in range(H):
    z=.995+.14*j/(H-1);half=.135-.035*j/(H-1)
    rows.append([(V((-half+2*half*i/(W-1),-1,z)),V((0,1,0))) for i in range(W)])
bm,G=surf_mesh('pocket',rows,HO2,.007)
for j in range(H-1):
    for i in range(W-1):bm.faces.new((G[j][i],G[j][i+1],G[j+1][i+1],G[j+1][i]))
parts.append(finish('pocket',bm,HO2))
# hem band: cut the hoodie along a level line and colour everything below it, so the band is part of the surface
bm=B.new();bm.from_mesh(top.data)
B.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,.965),plane_no=(0,0,1))
# remove the whole rounded bottom below the cut, then hang a clean straight hem band from the cut line
B.ops.delete(bm,geom=[f for f in bm.faces if f.calc_center_median().z<.965 and abs(f.calc_center_median().x)<.26],context='FACES')
B.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
hem_e=[e for e in bm.edges if e.is_boundary and all(abs(v.co.z-.965)<.003 for v in e.verts)]
ext=B.ops.extrude_edge_only(bm,edges=hem_e)
nv=[g for g in ext['geom'] if isinstance(g,B.types.BMVert)]
for v in nv:
    r=V((v.co.x,v.co.y,0));v.co=V((r.x*1.015,r.y*1.015,.915))
HEMF=[g for g in ext['geom'] if isinstance(g,B.types.BMFace)]
B.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
if len(top.data.materials)<2:top.data.materials.append(HO2)
for f in bm.faces:
    c=f.calc_center_median()
    if c.z<.9655 and abs(c.x)<.27:f.material_index=1
# collar band: cut level round the neck opening and colour the band above it
top_z=max(v.co.z for v in bm.verts if abs(v.co.x)<.12 and abs(v.co.y)<.12)
cz=top_z-.022
near=[f for f in bm.faces if (f.calc_center_median().xy).length<.14 and f.calc_center_median().z>cz-.06]
vs={v for f in near for v in f.verts};es={e for f in near for e in f.edges}
B.ops.bisect_plane(bm,geom=list(vs)+list(es)+near,plane_co=(0,0,cz),plane_no=(0,0,1))
for f in bm.faces:
    c=f.calc_center_median()
    if c.z>cz and c.xy.length<.14:f.material_index=1
# cuffs: cut each sleeve 6 cm from its end and colour the end
for sd in 'RL':
    d=(J['wr'+sd]-J['el'+sd]).normalized();cut=J['wr'+sd]-d*.075
    near=[f for f in bm.faces if any((v.co-J['wr'+sd]).length<.25 for v in f.verts)]   # every face the cut could cross
    vs={v for f in near for v in f.verts};es={e for f in near for e in f.edges}
    B.ops.bisect_plane(bm,geom=list(vs)+list(es)+near,plane_co=cut,plane_no=d)
    # remove the rounded sleeve end past the cut, then run a clean straight cuff band out to the wrist and close it
    B.ops.delete(bm,geom=[f for f in bm.faces if (f.calc_center_median()-cut).dot(d)>0 and (f.calc_center_median()-J['wr'+sd]).length<.16],context='FACES')
    B.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bv=[v for v in bm.verts if v.is_boundary and abs((v.co-cut).dot(d))<.004 and (v.co-cut).length<.15]
    ax=sum((v.co for v in bv),V())/len(bv);u=(bv[0].co-ax);u=(u-d*u.dot(d)).normalized();w=d.cross(u)
    bv.sort(key=lambda v:math.atan2((v.co-ax).dot(w),(v.co-ax).dot(u)))
    nv=[bm.verts.new(ax+(v.co-ax)*.93+d*.068) for v in bv]
    n=len(bv);tip=bm.verts.new(ax+d*.068)
    for i in range(n):
        j=(i+1)%n
        try:bm.faces.new((bv[i],bv[j],nv[j],nv[i])).material_index=1
        except ValueError:pass
        bm.faces.new((nv[i],nv[j],tip)).material_index=1
B.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
B.ops.recalc_face_normals(bm,faces=bm.faces[:])
bm.to_mesh(top.data);bm.free()
for p in top.data.polygons:p.use_smooth=True
TOP=join('Top_hoodie',parts)
# ================= BOTTOM: jeans =================
JE=mat('jeans','#34425e');JE2=mat('jeans_seam','#2a3550')
S=[(J['pelvis']+V((0,0,-.07)),J['pelvis']+V((0,0,-.02)),.1,.1)]
for x in(-.06,.06):S.append((J['pelvis']+V((x,0,-.06)),J['pelvis']+V((x,0,-.02)),.095,.095))
for s in 'RL':S+=[(J['hip'+s],J['knee'+s],.088,.068),(J['knee'+s],J['ank'+s]+V((0,0,.02)),.067,.056)]
bot=blob('jeans_body',S,.012,300,JE)
parts=[bot]
for s in 'RL':
    d=(J['knee'+s]-J['ank'+s]).normalized();parts.append(ring('turnup',J['ank'+s]+d*.03,d,.064,.066,.045,8,JE2))
BOT=join('Bottom_jeans',parts)
# keep the jeans inside the hoodie: any jeans point above the hem that reaches the hoodie surface is pulled in
for v in BOT.data.vertices:
    if v.co.z<.86:continue
    c=V((0,0,v.co.z));d=V((v.co.x,v.co.y,0));L=d.length
    if L<1e-4:continue
    d/=L;ok,loc,nor,_=TOP.ray_cast(c,d,distance=1)
    if ok:
        lim=(loc-c).length-.012
        if L>lim:v.co.x,v.co.y=d.x*lim,d.y*lim
BOT.data.update()
print('TOP',tris(TOP),'BOT',tris(BOT))
# ---- render: each item alone, then together ----
bpy.ops.object.light_add(type='SUN');s=bpy.context.object;s.data.energy=3.0;s.rotation_euler=(math.radians(50),0,math.radians(30))
bpy.ops.object.light_add(type='SUN');s=bpy.context.object;s.data.energy=1.1;s.rotation_euler=(math.radians(60),0,math.radians(200))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.05,.05,.07,1);w.node_tree.nodes['Background'].inputs[1].default_value=.7
bpy.ops.mesh.primitive_plane_add(size=60);fl=bpy.context.object;fl.data.materials.append(mat('floor','#1c1c24'))
cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=2.0;co=bpy.data.objects.new('cam',cam);sc.collection.objects.link(co);sc.camera=co
sc.render.engine='CYCLES';sc.cycles.samples=40;sc.render.resolution_x=420;sc.render.resolution_y=700;sc.view_settings.view_transform='Standard'
for tag,show in(('top',[TOP]),('bottom',[BOT]),('both',[TOP,BOT])):
    for o in(TOP,BOT):o.hide_render=o not in show
    for k,ang in enumerate([0,35,180]):
        r=math.radians(ang-90);d=6;co.location=(d*math.cos(r),d*math.sin(r),.82+d*math.cos(math.radians(84)));co.rotation_euler=(math.radians(84),0,r+math.pi/2)
        sc.render.filepath=OUT+'%s_%d.png'%(tag,k);bpy.ops.render.render(write_still=True)
bpy.data.objects.remove(fl)
bpy.ops.wm.save_as_mainfile(filepath=OUT+'Marlowe player kit.blend')
for o in(TOP,BOT):
    for x in sc.objects:x.select_set(x==o)
    bpy.ops.export_scene.gltf(filepath=OUT+'%s.glb'%o.name,use_selection=True)
