# FINAL (Cam approved 12 Dec 2026: "perfect!"). Do not change this punch unless Cam asks. Output action: "Punch", 20 frames at 24 fps, in place.
# Marlowe: punch (right cross from a guard), keyed on the 23-bone player rig. In place; the game moves the character.
# Usage: python3 -I punch.py <rigged.blend> <outdir> [render|test]
# Key poses are solved per frame: arms are aimed in world space, legs use two-bone IK so the feet stay planted.
import bpy,sys,math,os
from mathutils import Vector as V, Matrix, Quaternion as Q
SRC,OUT,MODE=sys.argv[-3],sys.argv[-2],sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=SRC)
sc=bpy.context.scene;rig=bpy.data.objects['Marlowe_rig'];BD=rig.data.bones
ORDER=['hips','spine','chest','neck','head']+[b+s for s in('.L','.R') for b in('shoulder','upper_arm','forearm','hand','thigh','shin','foot')]
def RX(d):return Matrix.Rotation(math.radians(d),3,'X')
def RZ(d):return Matrix.Rotation(math.radians(d),3,'Z')
I3=Matrix.Identity(3)
def rest_dir(n):b=BD[n];return (b.tail_local-b.head_local).normalized()
def aim(n,d,roll=0):
    d=V(d).normalized();G=rest_dir(n).rotation_difference(d).to_matrix()
    return Q(d,math.radians(roll)).to_matrix()@G
def lerp(a,b,t):
    if isinstance(a,(int,float)):return a+(b-a)*t
    if isinstance(a,V):return a.lerp(b,t)
    return type(a)(lerp(x,y,t) for x,y in zip(a,b))
# ---- a pose is a dict of numbers/tuples; every frame blends two poses and then solves the skeleton ----
def solve(p):
    G,q,pos={},{},{}
    def put(n,Gn):
        b=BD[n];par=b.parent.name if b.parent else None;Gp=G[par] if par else I3
        Mr=b.matrix_local.to_3x3();q[n]=(Mr.inverted()@Gp.inverted()@Gn@Mr).to_quaternion();G[n]=Gn
    rel={'hips':RZ(p['hip'][0])@RX(p['hip'][1]),'spine':RZ(p['spine'][0])@RX(p['spine'][1]),'chest':RZ(p['chest'][0])@RX(p['chest'][1]),
         'neck':RZ(p['neck'][0])@RX(p['neck'][1]),'head':RZ(p['head'][0])@RX(p['head'][1]),'shoulder.L':RZ(p['sh'][0]),'shoulder.R':RZ(p['sh'][1])}
    for n in ORDER:
        b=BD[n];par=b.parent.name if b.parent else None;Gp=G[par] if par else I3
        pos[n]=b.head_local+V((0,0,p['dz'])) if not par else pos[par]+Gp@(b.head_local-BD[par].head_local)
        s=n[-2:];S=s[-1];base=n[:-2]
        if base in('shin','foot'):continue
        if base=='thigh':
            T=V(p['ank'+S]);Hh=pos[n];l1=(b.tail_local-b.head_local).length;sb=BD['shin'+s];l2=(sb.tail_local-sb.head_local).length
            d=min((T-Hh).length,l1+l2-1e-4);u=(T-Hh).normalized();a=(l1*l1-l2*l2+d*d)/(2*d);h=math.sqrt(max(0,l1*l1-a*a))
            pole=V((.2 if s=='.L' else -.2,-1,0));w=(pole-u*pole.dot(u)).normalized();K=Hh+u*a+w*h
            put(n,aim(n,K-Hh));pos['shin'+s]=K;put('shin'+s,aim('shin'+s,T-K));pos['foot'+s]=Hh+u*d
            put('foot'+s,RZ(p['turn'+S])@RX(p['pitch'+S]));continue
        if base in('upper_arm','forearm','hand'):
            m=1 if s=='.L' else -1;roll=p['roll'+S]*m
            d=p['up'+S] if base=='upper_arm' else p['fo'+S]
            put(n,aim(n,d,roll*(.4 if base=='upper_arm' else 1)));continue
        put(n,Gp@rel.get(n,I3))
    return q,pos
# Haymaker (Cam, 12 Dec: no guard, a looping street punch, less cartoony). Starts and ends near the relaxed stance.
LANK=(.12,-.11,.1);RANK=(-.13,.13,.1)
START=dict(dz=-.02,hip=(-4,0),spine=(0,2),chest=(0,0),neck=(2,0),head=(2,-3),sh=(0,0),
    ankL=LANK,turnL=-2,pitchL=0,ankR=RANK,turnR=-14,pitchR=0,
    upL=(.34,-.06,-.94),foL=(.26,-.3,-.92),rollL=0,
    upR=(-.34,-.06,-.94),foR=(-.26,-.3,-.92),rollR=0)
def P(base,**k):d=dict(base);d.update(k);return d
# load up: shoulders turn away, the right elbow draws back and out, fist cocked by the ear; weight sinks onto the back leg
WIND=P(START,dz=-.045,hip=(-16,0),spine=(-8,-1),chest=(-10,-2),neck=(10,0),head=(12,-2),sh=(4,-12),
    upR=(-.6,.25,-.6),foR=(.15,-.99,0),rollR=0,
    upL=(.3,-.4,-.87),foL=(.15,-.8,-.58))
# coming round: arm out to the side and moving forward, elbow bent, hips already turning
SWING=P(WIND,dz=-.055,hip=(2,2),spine=(2,4),chest=(4,2),neck=(-2,-1),head=(-2,-2),sh=(2,8),
    upR=(-.62,-.78,.06),foR=(.12,-.99,.06),
    upL=(.32,-.3,-.9),foL=(.2,-.75,-.62))
# contact: fist crosses in front of the body at chin height, hips and chest turned through, back heel up
HIT=P(SWING,dz=-.065,hip=(14,3),spine=(8,8),chest=(12,5),neck=(-12,-3),head=(-12,-4),sh=(0,18),
    ankR=(-.13,.12,.14),turnR=4,pitchR=24,
    upR=(-.2,-.98,.07),foR=(.26,-.96,.07),
    upL=(.35,-.15,-.92),foL=(.3,-.45,-.84))
# follow through: the weight of the swing carries the arm across and the body a little further round
FOLLOW=P(HIT,dz=-.068,hip=(17,4),spine=(11,10),chest=(15,6),neck=(-16,-3),head=(-15,-5),sh=(0,20),
    ankR=(-.13,.12,.15),turnR=6,pitchR=28,
    upR=(-.14,-.99,.05),foR=(.34,-.94,.05))
KEYS=[(1,START),(5,WIND),(7,SWING),(9,HIT),(10,FOLLOW),(16,P(START,dz=-.025)),(20,START)]
EASE={5:'io',7:'in',9:'out',10:'out',16:'io',20:'io'}
def ease(t,k):return 1-(1-t)**3 if k=='out' else (t*t if k=='in' else t*t*(3-2*t))
def at(fr):
    for (f0,a),(f1,b) in zip(KEYS,KEYS[1:]):
        if f0<=fr<=f1:
            t=ease((fr-f0)/(f1-f0),EASE[f1])
            # aim vectors are blended as directions, everything else linearly
            return {k:(V(a[k]).normalized().lerp(V(b[k]).normalized(),t) if k[:2] in('up','fo') else lerp(a[k],b[k],t)) for k in a}
FIST=(1.08,.72,1.08)  # the hand bone squashed along its length: the mitten reads as a closed fist
def apply(fr):
    p=at(fr);q,pos=solve(p)
    for n in ORDER:
        pb=rig.pose.bones[n];pb.rotation_mode='QUATERNION';pb.rotation_quaternion=q[n];pb.location=(0,0,0)
        if n[:5]=='hand.':pb.scale=FIST
    M=BD['hips'].matrix_local.to_3x3();rig.pose.bones['hips'].location=M.inverted()@V((0,0,p['dz']))
    return pos
for f,k in KEYS:
    q,pos=solve(k);print('KEY',f,'fistL',tuple(round(c,3) for c in pos['hand.L']),'fistR',tuple(round(c,3) for c in pos['hand.R']),'ankR',tuple(round(c,3) for c in pos['foot.R']),'shR',tuple(round(c,3) for c in pos['upper_arm.R']),'elR',tuple(round(c,3) for c in pos['forearm.R']))
N=20
rig.animation_data_create();rig.animation_data.action=None
act=bpy.data.actions.new('Punch');rig.animation_data.action=act
for fr in range(1,N+1):
    apply(fr)
    for pb in rig.pose.bones:
        pb.keyframe_insert('rotation_quaternion',frame=fr)
        if pb.name=='hips':pb.keyframe_insert('location',frame=fr)
        if pb.name[:5]=='hand.':pb.keyframe_insert('scale',frame=fr)
rig.animation_data.action=None
def setup_render():
    for o in sc.objects:
        if o.type=='MESH' and (o.name.startswith('Hair_') or o.name.startswith('Beard_')):o.hide_render=o.name!='Hair_buzz'
    cam=sc.camera or bpy.data.objects['cam'];cam.data.type='ORTHO';sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.device='CPU'
    sc.view_settings.view_transform='Standard'
    w=sc.world or bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.25,.27,.32,1)
    def shoot(fn,ang,el=80,scale=2.1,ctr=V((0,-.15,.95)),res=(380,520)):
        cam.data.ortho_scale=scale;sc.render.resolution_x,sc.render.resolution_y=res
        r=math.radians(ang-90);d=6;cam.location=(ctr.x+d*math.cos(r)*math.sin(math.radians(el)),ctr.y+d*math.sin(r)*math.sin(math.radians(el)),ctr.z+d*math.cos(math.radians(el)));cam.rotation_euler=(math.radians(el),0,r+math.pi/2)
        sc.render.filepath=fn;bpy.ops.render.render(write_still=True)
    return shoot
if MODE=='test':
    shoot=setup_render();rig.animation_data.action=act
    for fr in(6,11):
        sc.frame_set(fr)
        for ang in(0,90,-45):shoot(OUT+'/t%02d_%d.png'%(fr,ang),ang,el=84,scale=.8,ctr=V((0,-.2,1.38)),res=(360,360))
    sys.exit()
if MODE=='render':
    shoot=setup_render();rig.animation_data.action=act
    for fr in(1,5,7,9,10,16):
        sc.frame_set(fr)
        for ang in(0,90,45,-60):shoot(OUT+'/f%02d_%d.png'%(fr,ang),ang)
    rig.animation_data.action=None
tr=rig.animation_data.nla_tracks.new();tr.name='Punch';tr.strips.new('Punch',1,act)
print('TRACKS',[t.name for t in rig.animation_data.nla_tracks])
for x in sc.objects:x.select_set(x.type in('MESH','ARMATURE'))
sc.render.fps=24
bpy.ops.export_scene.gltf(filepath=OUT+'/Marlowe player punch.glb',use_selection=True,export_animations=True,export_animation_mode='NLA_TRACKS')
for pb in rig.pose.bones:pb.rotation_quaternion=(1,0,0,0);pb.location=(0,0,0);pb.scale=(1,1,1)
bpy.ops.wm.save_as_mainfile(filepath=OUT+'/Marlowe player punch.blend')
