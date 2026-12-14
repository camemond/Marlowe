# Back of the armpit, step 1 (14 Dec 2026, Cam: "Clipping in back of players arm pit"): the body's point at the arm root
# (rest |x| .23, z 1.37) has long edges fanning down to the back and the side (to z 1.28 and 1.145). With the arm down the
# shirt folds into the armpit and those straight edges cut through the fold in their middles, so each gets a point there
# (both sides, attribute 'pit'); body_pit.py then sinks those points under the fold.
# python3 -I body_pitsplit.py <in blend> <out blend>
import bpy,bmesh,sys
from mathutils import Vector as V
IN,OUT=sys.argv[-2:]
bpy.ops.wm.open_mainfile(filepath=IN)
head=bpy.data.objects['Head'];me=head.data
bm=bmesh.new();bm.from_mesh(me)
tl=bm.verts.layers.int.get('torso')
if tl is None and hasattr(bm.verts.layers,'bool'):tl=bm.verts.layers.bool.get('torso')
pl=bm.verts.layers.int.get('pit') or bm.verts.layers.int.new('pit')
import os
SIDE=os.environ.get('SIDE','back')  # back: edges to the back and side (first pass); front: edges to the chest (Cam, 14 Dec: "clipping on the front of the arm pit")
if SIDE=='back':ROOT=[v for v in bm.verts if v[tl] and .222<abs(v.co.x)<.238 and abs(v.co.y-.009)<.006 and 1.36<v.co.z<1.38]
else:ROOT=[v for v in bm.verts if v[tl] and .21<abs(v.co.x)<.24 and -.035<v.co.y<.015 and 1.36<v.co.z<1.39]
es=[]
for r in ROOT:
    for e in r.link_edges:
        o=e.other_vert(r)
        if SIDE=='back' and o[tl] and e.calc_length()>.08 and o.co.z<1.30 and o.co.y>-.03:es.append(e)
        if SIDE=='front' and o[tl] and e.calc_length()>.08 and abs(o.co.x)<.2 and o.co.y<-.03 and e not in es:es.append(e)
print('arm root points',len(ROOT),'split',len(es),'edges')
r=bmesh.ops.subdivide_edges(bm,edges=es,cuts=1,use_grid_fill=False)
NV=[v for v in r['geom_inner'] if isinstance(v,bmesh.types.BMVert)]
for v in NV:v[tl]=1;v[pl]=1 if SIDE=='back' else 2
# the new point lies on the old edge, so a plain triangulation could cut straight along that edge again and leave the
# point out of every triangle: join it to the far corner of each face it's in
for v in NV:
    for f in list(v.link_faces):
        vs=list(f.verts);i=vs.index(v)
        for k in range(2,len(vs)-1):bmesh.ops.connect_vert_pair(bm,verts=[v,vs[(i+k)%len(vs)]])
bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
bm.to_mesh(me);bm.free();me.update()
gi={g.index:g for g in head.vertex_groups}
for v in me.vertices:
    gs=sorted(v.groups,key=lambda g:-g.weight)
    for g in gs[4:]:gi[g.group].remove([v.index])
    t=sum(g.weight for g in gs[:4])
    if t>0:
        for g in gs[:4]:gi[g.group].add([v.index],g.weight/t,'REPLACE')
TA=me.attributes['torso'].data
print('body tris',sum(len(p.vertices)-2 for p in me.polygons if all(TA[x].value for x in p.vertices)))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
