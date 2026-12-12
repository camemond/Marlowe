# Five head shapes made from the current head by a smooth deform above the jaw line (neck join, skeleton, features kept).
# Hair and beard are then rebuilt on the new head (facial_hair.py, hair.py with ZS = this shape's stretch).
# python3 -I head_shapes.py <in.blend> <shape: base|oval|rectangle|square|round|heart> <out.blend>
import bpy,sys,os,json,math,numpy as np
from mathutils import Vector as V
E=lambda k,d:float(os.environ.get(k,d))
IN,SH,OUT=sys.argv[-3:]
bpy.ops.wm.open_mainfile(filepath=IN);sc=bpy.context.scene;rig=bpy.data.objects['Marlowe_rig']
C=V((0,-.01,1.64));AX,AY=.11,.13;Z0,ZR=1.50,.08
sm=lambda x:(lambda y:y*y*(3-2*y))(min(1.,max(0.,x)))
ZK=[1.52,1.54,1.56,1.58,1.60,1.62,1.64,1.66,1.68,1.70,1.72,1.74,1.76,1.78]
SKULL=[.05,.065,.08,.088,.095,.10,.102,.102,.10,.097,.09,.075,.057,.039]   # current head's half-width at each height (ears left out)
tgt=lambda T:[min(1.6,t/k) for t,k in zip(T,SKULL)]
# w: width scale by height (chin .. crown); d: depth; zs: stretch above the eyes; box: square off the horizontal outline; top: flat crown height (0 = none)
S=dict(base=dict(w=[1]*14,d=1,zs=1,box=0,top=0),
 oval=dict(w=[.85,.86,.88,.9,.93,.95,.96,.96,.96,.95,.94,.92,.9,.9],d=.98,zs=1.08,box=0,top=0),
 rectangle=dict(w=tgt([.058,.074,.088,.092,.094,.095,.095,.095,.095,.095,.094,.09,.08,.06]),d=.97,zs=1.10,box=.5,top=1.80),
 square=dict(w=tgt([.065,.085,.10,.103,.104,.105,.105,.105,.105,.104,.102,.095,.085,.065]),d=1.02,zs=.97,box=.5,top=1.758),
 round=dict(w=tgt([.06,.08,.095,.104,.11,.112,.112,.11,.106,.1,.092,.08,.062,.042]),d=1.05,zs=.94,box=0,top=0),
 heart=dict(w=[.7,.75,.82,.9,.98,1.04,1.08,1.1,1.1,1.08,1.06,1.03,1.0,1.0],d=1.0,zs=1.02,box=0,top=0))[SH]
Z0,ZR=1.49,.05
def f(p):
    w=sm((p.z-Z0)/ZR)
    if w<=0:return p
    q=p.copy();dx,dy=p.x-C.x,p.y-C.y
    ws=float(np.interp(p.z,ZK,S['w']))*E('NARROW',.91);nx,ny=dx*ws,dy*S['d']  # all heads narrower side to side (Cam 12 Dec 18:16)
    if S['box']>0:
        th=math.atan2(ny/AY,nx/AX);c,s=abs(math.cos(th)),abs(math.sin(th))
        fb=(c**4+s**4)**(-.25);fb=1+S['box']*(fb-1)*sm((p.z-1.55)/.05);nx*=fb;ny*=fb
    nz=p.z-C.z
    if nz>0:
        nz*=S['zs']
        if S['top']:  # soft lid: the crown flattens out just under this height
            zt=S['top']-C.z;k=.012;nz=zt-k*math.log1p(math.exp((zt-nz)/k)) if nz>zt-.06 else nz
    q.x=C.x+nx;q.y=C.y+ny;q.z=C.z+nz
    return p.lerp(q,w)
n=0
for o in bpy.data.objects:
    if o.type=='MESH' and o.name=='Head':
        for v in o.data.vertices:v.co=f(v.co.copy())
        o.data.update();n+=1
J=json.load(open(os.path.splitext(IN)[0]+'.json'));J['head_shape']=SH;print('ZS',S['zs'])
bpy.ops.wm.save_as_mainfile(filepath=OUT)
bpy.ops.object.select_all(action='DESELECT')
for o in sc.objects:o.hide_set(False);o.select_set(True)
rig.animation_data.action=None
bpy.ops.export_scene.gltf(filepath=OUT[:-6]+'.glb',use_selection=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_frame_range=False)
json.dump(J,open(OUT[:-6]+'.json','w'));print('HEAD',SH,n)
