# flip the right hand's wrist faces that face inward (the right wrist join was built mirrored without flipping)
import bpy, bmesh, sys
from mathutils import Vector as V
IN, OUT = sys.argv[-2:]
bpy.ops.wm.open_mainfile(filepath=IN)
h=bpy.data.objects['Hands']; me=h.data; W=h.matrix_world
bad=[p.index for p in me.polygons if (W@p.center).x<0 and abs((W@p.center).x)<.76 and (W.to_3x3()@p.normal).dot((W@p.center)-V(((W@p.center).x,.01,1.41)))<0]
bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
bmesh.ops.reverse_faces(bm, faces=[bm.faces[i] for i in bad])
# winding check: every interior edge used once in each direction
from collections import Counter
c=Counter()
for f in bm.faces:
    vs=[v.index for v in f.verts]
    for i in range(len(vs)): c[(vs[i],vs[(i+1)%len(vs)])]+=1
print('flipped',len(bad),'inconsistent edges',sum(1 for (a,b),n in c.items() if n>1 or (b,a) in c and False))
bm.to_mesh(me); me.update(); bm.free()
bpy.ops.wm.save_as_mainfile(filepath=OUT)
