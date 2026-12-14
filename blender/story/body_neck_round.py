# Smooth tapered neck (14 Dec 2026, Cam: "smooth out the neck, keeping it a tapered smooth cylinder").
# The neck is the head's lower faces (a 30-point ring at z 1.456 up to the back-of-head ring at z 1.54 and the throat under
# the chin) plus the body's 10-point ring 5 mm below (body_neck.py). Their points sat at uneven distances from the neck's
# axis, so the long triangles between them shaded in stripes. This puts every neck point (head and body, from the body
# ring up to ZTOP) on one tapered circle for its height: radius RTOP at ZTOP widening evenly to RBOT at the body ring,
# keeping each point's angle and height, in the basis and every shape key, and shades the neck smooth.
# python3 -I body_neck_round.py <in blend> <out blend>   env RTOP RBOT (m, default .057 .064), ZTOP (default 1.525)
import bpy,math,os,sys
from mathutils import Vector as V
IN,OUT=sys.argv[-2:]
RTOP=float(os.environ.get('RTOP',.057));RBOT=float(os.environ.get('RBOT',.064));ZTOP=float(os.environ.get('ZTOP',1.525))
CY=.009;ZB=1.451  # the neck's axis (x 0, y .009) and the body ring's height
bpy.ops.wm.open_mainfile(filepath=IN)
h=bpy.data.objects['Head'];me=h.data;KB=me.shape_keys.key_blocks;TA=me.attributes['torso'].data
R=lambda c:math.hypot(c.x,c.y-CY)
NECK=[v.index for v in me.vertices if ZB-.001<=v.co.z<=ZTOP and R(v.co)<.08 and (not TA[v.index].value or v.co.z>ZB-.001)]
print('neck points',len(NECK),'(body',sum(1 for i in NECK if TA[i].value),')')
def rad(z):t=max(0,min(1,(z-ZB)/(ZTOP-ZB)));return RBOT+(RTOP-RBOT)*t
for kb in KB:
    for i in NECK:
        c=kb.data[i].co;a=math.atan2(c.y-CY,c.x);r=rad(c.z)
        kb.data[i].co=V((r*math.cos(a),CY+r*math.sin(a),c.z))
for i in NECK:me.vertices[i].co=KB[0].data[i].co
NS=set(NECK)
for p in me.polygons:
    if any(v in NS for v in p.vertices):p.use_smooth=True
# shading: the neck's own points get normals straight out from the axis (tilted a little for the taper), so the long
# triangles between the 30-point and the sparse upper ring don't shade in stripes; every other point keeps its own
me.update()
if os.environ.get('NORMALS','1')=='1':
    tilt=(RBOT-RTOP)/(ZTOP-ZB)
    vn=[v.normal.copy() for v in me.vertices]
    for i in NECK:
        c=me.vertices[i].co;d=V((c.x,c.y-CY,0));d.normalize();d.z=tilt;d.normalize();vn[i]=d
    me.normals_split_custom_set_from_vertices(vn)
bpy.ops.wm.save_as_mainfile(filepath=OUT);print('saved')
