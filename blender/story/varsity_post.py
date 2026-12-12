# Varsity jacket from the approved bomber: sleeves get their own material (Trim colour in the store), chest patch pocket on the wearer's left.
# python3 -I varsity_post.py <in.blend> <out.blend>
import bpy,bmesh,sys,os,json,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
E=lambda k,d:float(os.environ.get(k,d))
COL=dict(body='#2448b0',trim='#2448b0',sleeve='#efe6cf')
if os.environ.get('COLS'):COL.update(json.loads(os.environ['COLS']))
bpy.ops.wm.open_mainfile(filepath=sys.argv[-2]);sc=bpy.context.scene;rig=bpy.data.objects['Marlowe_rig']
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in (1,3,5)];return [(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c]+[1]
def setc(m,h):m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=lin(h)
tee=bpy.data.objects['Tee'];me=tee.data
setc(me.materials[0],COL['body']);setc(me.materials[1],COL['trim'])
for o in bpy.data.objects:
    if o.type=='MESH' and o.name not in('Tee',):
        for m in o.data.materials:
            if m and m.name.startswith('bomber_') and m.name not in(me.materials[0].name,):
                n=m.name
                if 'track' in n or 'zip' in n or 'pull' in n:setc(m,COL['trim'])
ms=bpy.data.materials.new('varsity_sleeve');ms.use_nodes=True;setc(ms,COL['sleeve']);ms.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.85;ms.use_backface_culling=False
me.materials.append(ms);SI=len(me.materials)-1
SEAM=E('SEAM',.225);ns=0
for p in me.polygons:
    if p.material_index==0 and abs(p.center.x)>SEAM:p.material_index=SI;ns+=1
print('VARSITY sleeve faces',ns)
# collar in the sleeve colour (store Trim): QZip faces that use the collar/trim material
qz=bpy.data.objects.get('QZip')
if qz and E('CSLV',1):
    qz.data.materials.append(ms);k=len(qz.data.materials)-1;nc=0
    for p in qz.data.polygons:
        if p.material_index==0:p.material_index=k;nc+=1
    print('VARSITY collar faces',nc)
# ---- chest patch pocket (wearer's left = +x) ----
TP=[v.co.copy() for v in me.vertices];bvh=BVHTree.FromPolygons(TP,[tuple(p.vertices) for p in me.polygons])
kd=KDTree(len(TP))
for i,q in enumerate(TP):kd.insert(q,i)
kd.balance();tgi={g.index:g.name for g in tee.vertex_groups}
X0,X1,Z0,Z1=E('PX0',.045),E('PX1',.125),E('PZ0',1.25),E('PZ1',1.345);NX,NZ=7,8;OFF,TH=E('POFF',.0045),E('PTH',.0022)
pm=bpy.data.meshes.new('Pocket');po=bpy.data.objects.new('Pocket',pm);sc.collection.objects.link(po);po.parent=rig
for g in tee.vertex_groups:po.vertex_groups.new(name=g.name)
po.modifiers.new('Armature','ARMATURE').object=rig
bm=bmesh.new();dl=bm.verts.layers.deform.verify()
def surf(x,z):
    h=bvh.ray_cast(V((x,-.5,z)),V((0,1,0)),1.0);return h[0],h[1] if h[1].y<0 else -h[1]
grid=[];base=[]
for j in range(NZ):
    row=[];brow=[]
    for i in range(NX):
        x=X0+(X1-X0)*i/(NX-1);z=Z0+(Z1-Z0)*j/(NZ-1);l,n=surf(x,z)
        v=bm.verts.new(l+n*(OFF+TH));b=bm.verts.new(l+n*(OFF*E('PB',.7)))
        acc={};tw=0
        for co,k,dd in kd.find_n(l,3):
            w_=1/(dd+1e-3);tw+=w_
            for g in me.vertices[k].groups:acc[g.group]=acc.get(g.group,0)+w_*g.weight
        for k_,w_ in acc.items():v[dl][k_]=w_/tw;b[dl][k_]=w_/tw
        row.append(v);brow.append(b)
    grid.append(row);base.append(brow)
for j in range(NZ-1):
    for i in range(NX-1):bm.faces.new([grid[j][i],grid[j][i+1],grid[j+1][i+1],grid[j+1][i]])
ring=[(0,i) for i in range(NX)]+[(j,NX-1) for j in range(1,NZ)]+[(NZ-1,i) for i in range(NX-2,-1,-1)]+[(j,0) for j in range(NZ-2,0,-1)]
for a in range(len(ring)):
    (j0,i0),(j1,i1)=ring[a],ring[(a+1)%len(ring)]
    bm.faces.new([grid[j0][i0],base[j0][i0],base[j1][i1],grid[j1][i1]])
# top opening line: a thin darker welt across the top
bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(pm);bm.free()
pm.materials.append(me.materials[0])
for p in pm.polygons:p.use_smooth=False
tr=lambda o:sum(len(p.vertices)-2 for p in o.data.polygons)
J=json.load(open(os.path.splitext(sys.argv[-2])[0]+'.json'))
J['tee']+=tr(po);J['name']=os.environ.get('LABEL','Varsity jacket');J['col']=COL['body']
out=sys.argv[-1];bpy.ops.wm.save_as_mainfile(filepath=out)
bpy.ops.object.select_all(action='DESELECT')
for o in sc.objects:o.hide_set(False);o.select_set(True)
rig.animation_data.action=None
bpy.ops.export_scene.gltf(filepath=out[:-6]+'.glb',use_selection=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_frame_range=False)
json.dump(J,open(out[:-6]+'.json','w'));print('VARSITY pocket tris',tr(po))
