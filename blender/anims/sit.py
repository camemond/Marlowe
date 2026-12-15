# Marlowe: sitting in a church pew (15 Dec 2026, for the St Agnes / St Columba's sit visits in 3D; a PREVIEW until Cam
# approves it). Adds three actions to the player rig, keyed with bpy, in place; every other action is FINAL and untouched.
#   SitStart (40 f, once): from the relaxed stance in front of the pew he shuffles the right foot in, leans forward and
#                          lowers himself back onto the seat, hands coming to rest on his thighs, then settles back.
#   SitLoop  (96 f, loop): sits still with his head bowed a little; slow breathing; part way through he lifts his head
#                          to the windows and lowers it again.
#   SitEnd   (36 f, once): leans forward, pushes up off his thighs and stands, right foot back to the relaxed stance.
# The model's origin is where he stands in front of the pew; the seat centre is 0.30 m behind it (+Y), top at 0.44 m.
# Solver: the same one as "pick final.py" (copied; that script runs its own build when imported).
# Usage: blender -b --python blender/run_bpy.py -- blender/anims/sit.py <animations.blend> <out dir> test|blend|glb
#   test  renders frames to <out dir>; blend saves <out dir>/Marlowe player animations sit.blend (the input + the 3 actions);
#   glb   exports <out dir>/Marlowe player sit.glb (body + the sit actions + Relaxed) for the viewer.
import bpy,sys,math
from mathutils import Vector as V, Matrix, Quaternion as Q
SRC,OUT,MODE=sys.argv[-3],sys.argv[-2],sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=SRC)
sc=bpy.context.scene;rig=bpy.data.objects['Marlowe_rig'];BD=rig.data.bones
ORDER=['hips','spine','chest','neck','head']+[b+s for s in('.L','.R') for b in('shoulder','upper_arm','forearm','hand','thigh','shin','foot')]
def RX(d):return Matrix.Rotation(math.radians(d),3,'X')
def RZ(d):return Matrix.Rotation(math.radians(d),3,'Z')
def RY(d):return Matrix.Rotation(math.radians(d),3,'Y')
I3=Matrix.Identity(3)
def rest_dir(n):b=BD[n];return (b.tail_local-b.head_local).normalized()
def blen(n):b=BD[n];return (b.tail_local-b.head_local).length
def aim(n,d,roll=0):
    d=V(d).normalized();G=rest_dir(n).rotation_difference(d).to_matrix()
    return Q(d,math.radians(roll)).to_matrix()@G
def lerp(a,b,t):
    if isinstance(a,(int,float)):return a+(b-a)*t
    return type(a)(lerp(x,y,t) for x,y in zip(a,b))
def ik(S,T,l1,l2,pole):
    S=V(S);T=V(T);d=min((T-S).length,l1+l2-1e-3);u=(T-S).normalized();a=(l1*l1-l2*l2+d*d)/(2*d);h=math.sqrt(max(0,l1*l1-a*a))
    pole=V(pole);w=(pole-u*pole.dot(u)).normalized();return S+u*a+w*h,S+u*d
def solve(p):
    G,q,pos={},{},{}
    def put(n,Gn):
        b=BD[n];par=b.parent.name if b.parent else None;Gp=G[par] if par else I3
        Mr=b.matrix_local.to_3x3();q[n]=(Mr.inverted()@Gp.inverted()@Gn@Mr).to_quaternion();G[n]=Gn
    rel={'hips':RZ(p['hip'][0])@RX(p['hip'][1]),'spine':RZ(p['spine'][0])@RX(p['spine'][1]),'chest':RZ(p['chest'][0])@RX(p['chest'][1]),
         'neck':RZ(p['neck'][0])@RX(p['neck'][1]),'head':RZ(p['head'][0])@RX(p['head'][1])@RY(p.get('tilt',0)),'shoulder.L':RZ(p['sh'][0]),'shoulder.R':RZ(p['sh'][1])}
    for n in ORDER:
        b=BD[n];par=b.parent.name if b.parent else None;Gp=G[par] if par else I3
        pos[n]=b.head_local+V((0,p.get('dy',0),p['dz'])) if not par else pos[par]+Gp@(b.head_local-BD[par].head_local)
        s=n[-2:];S=s[-1];base=n[:-2]
        if base in('shin','foot','forearm','hand'):continue
        if base=='thigh':
            T=V(p['ank'+S]);Hh=pos[n];K,F=ik(Hh,T,blen(n),blen('shin'+s),p.get('kp'+S,(.2 if s=='.L' else -.2,-1,0)))
            put(n,aim(n,K-Hh));pos['shin'+s]=K;put('shin'+s,aim('shin'+s,F-K));pos['foot'+s]=F
            put('foot'+s,RZ(p['turn'+S])@RX(p['pitch'+S]));continue
        if base=='upper_arm':
            m=1 if s=='.L' else -1;roll=p['roll'+S]*m;Sh=pos[n]
            K,F=ik(Sh,p['tgt'+S],blen(n),blen('forearm'+s),p['pole'+S])
            put(n,aim(n,K-Sh,roll*.4));pos['forearm'+s]=K;put('forearm'+s,aim('forearm'+s,F-K,roll));pos['hand'+s]=F
            hn='hand'+s;hd=(F-K).normalized()
            if 'bend'+S in p:hd=(hd+V(p['bend'+S])).normalized()
            put(hn,aim(hn,hd,roll));continue
        put(n,Gp@rel.get(n,I3))
    return q,pos,G
def P(base,**k):d=dict(base);d.update(k);return d
# relaxed stance, the same numbers the approved clips start from
BODY=dict(dy=0,dz=-.02,hip=(-4,0),spine=(0,2),chest=(0,0),neck=(2,0),head=(2,-3),sh=(0,0),
    ankL=(.12,-.11,.1),turnL=-2,pitchL=0,ankR=(-.13,.13,.1),turnR=-14,pitchR=0,rollL=0,rollR=0)
START=P(BODY,bendL=(0,0,0),bendR=(0,0,0),tgtL=(.29,-.12,.92),poleL=(.3,.6,0),tgtR=(-.29,-.12,.92),poleR=(-.3,.6,0))
SEATY,SEATZ=.30,.44
# seated: hips joint 6 cm behind the seat centre and 11 cm over it; thighs level, shins straight down, feet flat a hand
# apart; pelvis tipped back a little against the pew back, chest over it, head bowed; hands resting on the thighs near the knees
FEET=dict(ankL=(.13,-.07,.1),turnL=-6,ankR=(-.14,-.05,.1),turnR=-8,kpL=(.15,-1,.2),kpR=(-.15,-1,.2))
SIT=P(BODY,**FEET,dy=SEATY+.06,dz=SEATZ+.11-.95,hip=(-2,-8),spine=(0,5),chest=(0,5),neck=(1,7),head=(-2,11),sh=(2,-2),
    tgtL=(.15,.04,.66),poleL=(.7,.5,-.2),rollL=-20,bendL=(0,-.6,-.9),tgtR=(-.15,.06,.66),poleR=(-.7,.5,-.2),rollR=-20,bendR=(0,-.6,-.9))
def S_(**k):return P(SIT,**k)
# ---- SitStart
A1=P(START)
A2=P(START,**FEET,dy=.02,dz=-.04,hip=(-3,3),spine=(0,4),head=(1,4))                                         # right foot in, knees soften
A3=P(START,**FEET,dy=.17,dz=-.24,hip=(-2,10),spine=(0,14),chest=(0,8),neck=(1,4),head=(-1,0),
     tgtL=(.2,-.08,.78),poleL=(.6,.6,-.2),tgtR=(-.2,-.06,.78),poleR=(-.6,.6,-.2))                             # going down, leaning over the knees
A4=S_(hip=(-2,4),spine=(0,12),chest=(0,8),neck=(1,4),head=(-1,2),dz=SEATZ+.12-.95)                           # seat touches, still forward
A5=S_(hip=(-2,-10),spine=(0,3),chest=(0,4),head=(-2,8))                                                       # settles back against the pew
SITSTART=[(1,A1),(8,A2),(18,A3),(27,A4),(34,A5),(40,S_())]
SITSTART_E={8:'io',18:'io',27:'out',34:'io',40:'io'}
# ---- SitLoop: breathing (chest and shoulders rise a touch) and, half way, a slow look up to the windows and back down
def breathe(f):
    u=(f-1)/96;ph=2*math.pi*u
    br=math.sin(ph*4)                                     # four breaths over the loop
    look=math.sin(math.pi*min(1,max(0,(u-.3)/.45)))**2     # 0 -> 1 -> 0 between 30% and 75% of the loop
    return S_(chest=(0,5-1.2*br),spine=(0,5-.5*br),dz=SITSZ+.003*br,sh=(2+1.2*br,-2-1.2*br),neck=(1,7-6*look),head=(-2+5*look,11-21*look),tilt=-2*look)
SITSZ=SIT['dz']
SITLOOP=[(f,breathe(f)) for f in range(1,97,3)]+[(96,breathe(96))]
SITLOOP[-1]=(96,SITLOOP[0][1]);SITLOOP_E={f:'lin' for f,_ in SITLOOP}
# ---- SitEnd
E2=S_(hip=(-2,6),spine=(0,14),chest=(0,8),neck=(1,4),head=(-1,0))                                            # leans forward over his feet
E3=P(START,**FEET,dy=.17,dz=-.24,hip=(-2,12),spine=(0,14),chest=(0,8),neck=(1,4),head=(-1,0),
     tgtL=(.17,-.02,.70),poleL=(.6,.6,-.2),tgtR=(-.17,0,.70),poleR=(-.6,.6,-.2))                              # pushes up off the thighs
E4=P(START,**FEET,dy=.02,dz=-.04,hip=(-3,3),spine=(0,4),head=(1,2))
SITEND=[(1,S_()),(10,E2),(20,E3),(29,E4),(36,P(START))]
SITEND_E={10:'io',20:'io',29:'io',36:'io'}
CLIPS=[('SitStart',SITSTART,SITSTART_E),('SitLoop',SITLOOP,SITLOOP_E),('SitEnd',SITEND,SITEND_E)]
def ease(t,k):return t if k=='lin' else (1-(1-t)**3 if k=='out' else (t*t if k=='in' else t*t*(3-2*t)))
VK=('poleL','poleR','kpL','kpR')
def at(keys,E,fr):
    for (f0,a),(f1,b) in zip(keys,keys[1:]):
        if f0<=fr<=f1:
            t=ease((fr-f0)/(f1-f0),E[f1]);o={}
            for k in set(a)|set(b):
                x=a.get(k,b.get(k));y=b.get(k,a.get(k))
                o[k]=V(x).normalized().lerp(V(y).normalized(),t) if k in VK else lerp(x,y,t)
            return o
def apply(p):
    q,pos,G=solve(p)
    for n in ORDER:
        pb=rig.pose.bones[n];pb.rotation_mode='QUATERNION';pb.rotation_quaternion=q[n];pb.location=(0,0,0);pb.scale=(1,1,1)
    M=BD['hips'].matrix_local.to_3x3();rig.pose.bones['hips'].location=M.inverted()@V((0,p.get('dy',0),p['dz']))
    return pos
rig.animation_data_create();ACTS={}
for name,keys,E in CLIPS:
    if name in bpy.data.actions:bpy.data.actions.remove(bpy.data.actions[name])
    rig.animation_data.action=None;act=bpy.data.actions.new(name);rig.animation_data.action=act;ACTS[name]=act;act.use_fake_user=True
    for fr in range(1,keys[-1][0]+1):
        pos=apply(at(keys,E,fr))
        if fr in(1,keys[-1][0]) or fr%10==0:print(name,fr,'knee',tuple(round(c,2) for c in pos['shin.L']),'hand',tuple(round(c,2) for c in pos['hand.L']),'head',tuple(round(c,2) for c in pos['head']))
        for pb in rig.pose.bones:
            pb.keyframe_insert('rotation_quaternion',frame=fr)
            if pb.name=='hips':pb.keyframe_insert('location',frame=fr)
rig.animation_data.action=None
def mat(n,c,r=.6):
    m=bpy.data.materials.new(n);m.use_nodes=True;bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=r
    return m
if MODE=='test':
    import bmesh
    for o in sc.objects:
        if o.type=='MESH' and (o.name.startswith('Hair_') or o.name.startswith('Beard_')):o.hide_render=o.name!='Hair_buzz'
        elif o.type=='MESH' and o.parent==rig and not o.name.startswith(('Head','Face','Hands','Top_longsleeve','Bottom_jeans','Shoes')) and o.name not in('Hands',):pass
    def cube(nm,c,s,col):
        me=bpy.data.meshes.new(nm);bm=bmesh.new();bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation(c)@Matrix.Diagonal((*s,1)));bm.to_mesh(me);bm.free()
        o=bpy.data.objects.new(nm,me);sc.collection.objects.link(o);o.data.materials.append(mat(nm+'m',col,.8))
    W=(.42,.27,.19)   # the pew: seat, back, kneeler
    cube('seat',(0,SEATY,SEATZ-.03),(1.2,.42,.06),W);cube('back',(0,SEATY+.22,.72),(1.2,.05,.56),W);cube('ends',(-.62,SEATY,.45),(.07,.5,.9),W)
    cam=sc.camera
    if not cam:cd=bpy.data.cameras.new('cam');cam=bpy.data.objects.new('cam',cd);sc.collection.objects.link(cam);sc.camera=cam
    cam.data.type='ORTHO';sc.render.engine='CYCLES';sc.cycles.samples=8;sc.cycles.device='CPU';sc.view_settings.view_transform='Standard'
    w=sc.world or bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.57,.62,1)
    sun=bpy.data.lights.new('sun','SUN');sun.energy=3;so=bpy.data.objects.new('sun',sun);sc.collection.objects.link(so);so.rotation_euler=(math.radians(40),0,math.radians(30))
    def shoot(fn,ang,el=80,scale=2.0,ctr=V((0,.15,.8)),res=(260,300)):
        cam.data.ortho_scale=scale;sc.render.resolution_x,sc.render.resolution_y=res
        r=math.radians(ang-90);d=6;cam.location=(ctr.x+d*math.cos(r)*math.sin(math.radians(el)),ctr.y+d*math.sin(r)*math.sin(math.radians(el)),ctr.z+d*math.cos(math.radians(el)));cam.rotation_euler=(math.radians(el),0,r+math.pi/2)
        sc.render.filepath=fn;bpy.ops.render.render(write_still=True)
    FR=eval(sys.argv[-4]) if len(sys.argv)>4 and sys.argv[-4].startswith('{') else {'SitStart':(1,18,27,40),'SitLoop':(48,),'SitEnd':(20,)}
    for nm,frs in FR.items():
        rig.animation_data.action=ACTS[nm]
        for fr in frs:
            sc.frame_set(fr)
            for ang in(0,90,140):shoot(OUT+'/%s_%02d_%d.png'%(nm,fr,ang),ang)
    sys.exit()
if MODE=='blend':
    for pb in rig.pose.bones:pb.rotation_quaternion=(1,0,0,0);pb.location=(0,0,0);pb.scale=(1,1,1)
    bpy.ops.wm.save_as_mainfile(filepath=OUT+'/Marlowe player animations sit.blend');sys.exit()
if MODE=='glb':
    for t in list(rig.animation_data.nla_tracks):rig.animation_data.nla_tracks.remove(t)
    for name in('Relaxed','SitStart','SitLoop','SitEnd'):
        tr=rig.animation_data.nla_tracks.new();tr.name=name;tr.strips.new(name,1,bpy.data.actions[name])
    for x in sc.objects:x.select_set(x.type in('MESH','ARMATURE'))
    sc.render.fps=24
    bpy.ops.export_scene.gltf(filepath=OUT+'/Marlowe player sit.glb',use_selection=True,export_animations=True,export_animation_mode='NLA_TRACKS')
