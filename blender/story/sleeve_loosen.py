# Make a top's sleeves roomier: push sleeve verts out from the sleeve axis (rest pose), tapering to 0 at the shoulder and the cuff.
# python3 -I sleeve_loosen.py <in.blend> <out.blend>   env: ADD (m, default .012), X0 .24, X1 .34, X2 .55, X3 .63
import bpy,sys,os,numpy as np
from mathutils import Vector as V
E=lambda k,d:float(os.environ.get(k,d))
bpy.ops.wm.open_mainfile(filepath=sys.argv[-2])
me=bpy.data.objects['Tee'].data
P=np.array([v.co[:] for v in me.vertices]);P0=P.copy();ax=np.abs(P[:,0])
def ss(x):x=np.clip(x,0,1);return x*x*(3-2*x)
X0,X1,X2,X3,ADD=E('X0',.24),E('X1',.34),E('X2',.55),E('X3',.63),E('ADD',.012)
f=ss((ax-X0)/(X1-X0))*(1-ss((ax-X2)/(X3-X2)))
n=0
for sx in (-1,1):
    m=(np.sign(P[:,0])==sx)&(f>0)
    for i in np.where(m)[0]:
        sl=(np.sign(P[:,0])==sx)&(np.abs(P[:,0]-P[i,0])<.015)&(ax>X0*.9)
        c=P[sl][:,1:].mean(0);d=P[i,1:]-c;r=np.linalg.norm(d)
        if r<1e-5:continue
        P[i,1:]=c+d/r*(r+ADD*f[i]);n+=1
for v,p in zip(me.vertices,P):v.co=V(p)
print('LOOSEN moved',n)
if E('CUFFIN',1):
    # close the wider cuff opening: a turned-in band from the cuff edge back to where the old tight cuff sat
    import bmesh
    bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table()
    be=[e for e in bm.edges if e.is_boundary and all(abs(v.co.x)>E('CX',.6) for v in e.verts)]
    old={v.index:P0[v.index] for e in be for v in e.verts}
    r=bmesh.ops.extrude_edge_only(bm,edges=be)
    nv=[g for g in r['geom'] if isinstance(g,bmesh.types.BMVert)]
    for v in nv:
        src=[e.other_vert(v) for e in v.link_edges if e.other_vert(v).index in old]
        if not src:continue
        q=old[src[0].index].copy();sx=np.sign(q[0])
        sl=(np.sign(P0[:,0])==sx)&(np.abs(P0[:,0]-q[0])<.015);c=P0[sl][:,1:].mean(0);d=q[1:]-c;rr=np.linalg.norm(d)
        q[1:]=c+d/rr*max(rr-E('CIN',.003),.005);q[0]-=sx*E('CDEP',.006)
        v.co=V(q)
    nf=[g for g in r['geom'] if isinstance(g,bmesh.types.BMFace)]
    for f in nf:f.material_index=1 if len(me.materials)>1 else 0
    bm.to_mesh(me);bm.free();print('CUFFIN faces',len(nf))

bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1])
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.context.scene.objects:o.hide_set(False);o.select_set(True)
rig=bpy.data.objects['Marlowe_rig'];rig.animation_data.action=None
bpy.ops.export_scene.gltf(filepath=sys.argv[-1][:-6]+'.glb',use_selection=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_frame_range=False)
