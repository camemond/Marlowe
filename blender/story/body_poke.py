# Splits the skin body's faces that cut through a top between their corners (14 Dec 2026, Cam: "Clipping in back of
# players arm pit"). Each face listed by body_seen.py (env FACES=<json>) and its mirror on the other side gets a point
# in its middle (bmesh poke: weights, shape keys and attributes are blended from the corners), so body_clip.py FIX can
# then pull that middle point in under the shirt. About +2 triangles a face.
# python3 -I body_poke.py <faces.json> <in blend> <out blend>
import bpy,bmesh,json,sys
from mathutils import Vector as V
FJ,IN,OUT=sys.argv[-3:]
bpy.ops.wm.open_mainfile(filepath=IN)
head=bpy.data.objects['Head'];me=head.data
want={tuple(f) for f in json.load(open(FJ))}
co=[v.co.copy() for v in me.vertices]
TA=[a.value for a in me.attributes['torso'].data]
from mathutils.kdtree import KDTree
kd=KDTree(len(co))
for i,c in enumerate(co):
    if TA[i]:kd.insert(c,i)
kd.balance()
def mirror(i):
    c=co[i];p,j,d=kd.find(V((-c.x,c.y,c.z)));return j if d<.002 else None
faces=set()
for f in want:
    faces.add(f);m=[mirror(i) for i in f]
    if None not in m:faces.add(tuple(sorted(m)))
bm=bmesh.new();bm.from_mesh(me);bm.faces.ensure_lookup_table()
sel=[fc for fc in bm.faces if tuple(sorted(v.index for v in fc.verts)) in faces]
print('poke',len(sel),'faces (with mirrors)')
r=bmesh.ops.poke(bm,faces=sel,center_mode='MEAN')
nv=r['verts']
tl=bm.verts.layers.int.get('torso')
if tl is None and hasattr(bm.verts.layers,'bool'):tl=bm.verts.layers.bool.get('torso')
if tl is not None:
    for v in nv:v[tl]=1
bm.to_mesh(me);bm.free();me.update()
n=sum(1 for a in me.attributes['torso'].data if a.value)
# weights: keep the 4 biggest like glTF
gi={g.index:g for g in head.vertex_groups}
for v in me.vertices:
    gs=sorted(v.groups,key=lambda g:-g.weight)
    for g in gs[4:]:gi[g.group].remove([v.index])
    t=sum(g.weight for g in gs[:4])
    if t>0:
        for g in gs[:4]:gi[g.group].add([v.index],g.weight/t,'REPLACE')
tris=sum(len(p.vertices)-2 for p in me.polygons if all(me.attributes['torso'].data[x].value for x in p.vertices))
print('body points',n,'body tris',tris)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
