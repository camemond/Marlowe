# Back of the armpit, step 2 (14 Dec 2026, Cam: "Clipping in back of players arm pit"): with the arm down every top folds
# into a crease there, and the body's long edges from the arm root cut through it by a millimetre or two, so skin
# flickers through in the browser even where body_clip.py / body_seen.py see nothing. body_pitsplit.py put a point in
# the middle of each of those edges (attribute 'pit'); this sinks those points straight in (along the skin's inward
# normal) in the basis and in every Fit_ key, then rebuilds Heavy. Under every shirt the armpit is hidden, so the
# hollow never shows. python3 -I body_pit.py <in blend> <out blend>   env DEPTH (mm, default 10)
import bpy,bmesh,math,os,sys
from mathutils import Vector as V
IN,OUT=sys.argv[-2:]
DEPTH=float(os.environ.get('DEPTH',10))/1000
bpy.ops.wm.open_mainfile(filepath=IN)
head=bpy.data.objects['Head'];me=head.data;KB=me.shape_keys.key_blocks
TA=[a.value for a in me.attributes['torso'].data]
def normals(co):
    bm=bmesh.new();bm.from_mesh(me)
    for v in bm.verts:v.co=co[v.index]
    bm.normal_update();n=[v.normal.copy() for v in bm.verts];bm.free();return n
PITV=int(os.environ.get('PIT',1))  # 1: the back of the armpit (first pass), 2: the front (body_pitsplit.py SIDE=front)
PIT=me.attributes.get('pit');W=[(1 if a.value==PITV else 0) for a in (PIT.data if PIT else [])] or [0]*len(me.vertices)
print('points moved',sum(1 for w in W if w>.01),'max weight',round(max(W),2))
for kb in KB:
    if kb.name=='Heavy':continue
    co=[d.co.copy() for d in kb.data];N=normals(co)
    for i,w in enumerate(W):
        if w>0:kb.data[i].co=co[i]-N[i]*DEPTH*w
for v in me.vertices:v.co=KB[0].data[v.index].co
if 'Heavy' in KB:  # Manny's belly on the basis, as body_clip.py builds it
    def _g(d2,s_):return math.exp(-d2/(2*s_*s_))
    def _cl(x_,a=0,b=1):return max(a,min(b,x_))
    def _sm(x_):x_=_cl(x_);return x_*x_*(3-2*x_)
    def heavy(c):
        x_,y_,z_=c;k=_g(x_*x_*.5+(z_-1.08)**2,.14)*(1-_sm((abs(x_)-.26)/.06))
        if y_<.03:y_-=.1*k*_cl((.03-y_)/.12)
        x_*=1+.16*k;y_*=1+.06*k;return V((x_,y_,z_))
    mw=head.matrix_world
    for i,t in enumerate(TA):
        if t:KB['Heavy'].data[i].co=mw.inverted()@heavy(mw@KB[0].data[i].co)
bpy.ops.wm.save_as_mainfile(filepath=OUT);print('saved')
