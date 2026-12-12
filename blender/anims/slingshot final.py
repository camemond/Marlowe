# FINAL (Cam approved 12 Dec 2026: "Perfect"). Do not change this slingshot shot unless Cam asks. Output action: "Slingshot", 46 frames at 24 fps, in place.
# Marlowe: slingshot shot, keyed on the player rig. Output action "Slingshot", 46 frames at 24 fps, in place.
# Source blend: repo models/Marlowe player animations.blend (all FINAL tracks, untouched); adds a Slingshot track.
# Usage: python3 -I "slingshot final.py" <animations.blend> <outdir> export|props|test
#   export -> "Marlowe player slingshot.glb" (game, no props); props -> "Marlowe slingshot preview props.glb" (adds the slingshot
#   in the left fist plus empties SS_tipL, SS_tipR, SS_rest, SS_pinch the preview page uses to draw the band); test -> still renders.
# Same solver as the FINAL punch/kick, plus two-bone IK for the arms (wrist targets + elbow pole), so hands land where the pose says.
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
    return tuple(x+(y-x)*t for x,y in zip(a,b))
def ik(S0,T,l1,l2,pole):
    d=min((T-S0).length,l1+l2-1e-4);u=(T-S0).normalized();a=(l1*l1-l2*l2+d*d)/(2*d);h=math.sqrt(max(0,l1*l1-a*a))
    w=(pole-u*pole.dot(u)).normalized();return S0+u*a+w*h,S0+u*d
def solve(p):
    G,q,pos={},{},{}
    def put(n,Gn):
        b=BD[n];par=b.parent.name if b.parent else None;Gp=G[par] if par else I3
        Mr=b.matrix_local.to_3x3();q[n]=(Mr.inverted()@Gp.inverted()@Gn@Mr).to_quaternion();G[n]=Gn
    rel={'hips':RZ(p['hip'][0])@RX(p['hip'][1]),'spine':RZ(p['spine'][0])@RX(p['spine'][1]),'chest':RZ(p['chest'][0])@RX(p['chest'][1]),
         'neck':RZ(p['neck'][0])@RX(p['neck'][1]),'head':RZ(p['head'][0])@RX(p['head'][1]),'shoulder.L':RZ(p['sh'][0]),'shoulder.R':RZ(p['sh'][1])}
    for n in ORDER:
        b=BD[n];par=b.parent.name if b.parent else None;Gp=G[par] if par else I3
        pos[n]=b.head_local+V((p.get('dx',0),p.get('dy',0),p['dz'])) if not par else pos[par]+Gp@(b.head_local-BD[par].head_local)
        s=n[-2:];S=s[-1];base=n[:-2]
        if base in('shin','foot','forearm','hand'):continue
        if base=='thigh':
            T=V(p['ank'+S]);Hh=pos[n];l1=b.length;l2=BD['shin'+s].length
            K,A=ik(Hh,T,l1,l2,V((.2 if s=='.L' else -.2,-1,0)))
            put(n,aim(n,K-Hh));pos['shin'+s]=K;put('shin'+s,aim('shin'+s,T-K));pos['foot'+s]=A
            put('foot'+s,RZ(p['turn'+S])@RX(p['pitch'+S]));continue
        if base=='upper_arm':
            # arm IK: wrist target 'wr', elbow pole 'pole', hand direction 'hd' (blended with the forearm by 'hw'), roll
            m=1 if s=='.L' else -1;roll=p['roll'+S]*m
            Sh=pos[n];K,W=ik(Sh,V(p['wr'+S]),b.length,BD['forearm'+s].length,V(p['pole'+S]))
            put(n,aim(n,K-Sh,roll*.4));pos['forearm'+s]=K;put('forearm'+s,aim('forearm'+s,W-K,roll));pos['hand'+s]=W
            fd=(W-K).normalized();hd=fd.lerp(V(p['hd'+S]).normalized(),p['hw'+S]).normalized()
            put('hand'+s,aim('hand'+s,hd,roll+p.get('hroll'+S,0)*m));continue
        put(n,Gp@rel.get(n,I3))
    return q,pos
LANK=(.12,-.11,.1);RANK=(-.13,.13,.1)
# relaxed start: same body as the other FINAL clips' start; arm directions are turned into wrist targets + poles below
START=dict(dx=0,dy=0,dz=-.02,hip=(-4,0),spine=(0,2),chest=(0,0),neck=(2,0),head=(2,-3),sh=(0,0),
    ankL=LANK,turnL=-2,pitchL=0,ankR=RANK,turnR=-14,pitchR=0,rollL=0,rollR=0,hwL=0,hwR=0,hdL=(0,-1,0),hdR=(0,-1,0))
def armfix(p,upL=(.34,-.06,-.94),foL=(.26,-.3,-.92),upR=(-.34,-.06,-.94),foR=(-.26,-.3,-.92)):
    # find the shoulder positions for this body pose, then the wrist and elbow the relaxed arm directions give
    p=dict(p,wrL=(1,0,0),poleL=(0,1,0),wrR=(-1,0,0),poleR=(0,1,0));_,pos=solve(p)
    for S,up,fo in(('L',upL,foL),('R',upR,foR)):
        Sh=pos['upper_arm.'+S];K=Sh+V(up).normalized()*BD['upper_arm.'+S].length;W=K+V(fo).normalized()*BD['forearm.'+S].length
        u=(W-Sh).normalized();pl=(K-Sh)-u*(K-Sh).dot(u);p['wr'+S]=tuple(W);p['pole'+S]=tuple(pl.normalized())
    return p
START=armfix(START)
def P(base,**k):d=dict(base);d.update(k);return d
# 1 RAISE: both hands come up in front of the chest; the right hand takes the pouch just behind the fork
RAISE=P(START,dy=-.01,dz=-.035,hip=(-4,0),spine=(-2,2),chest=(-4,2),neck=(3,3),head=(4,4),
    wrL=(.03,-.36,1.26),poleL=(.6,.3,-.6),hdL=(-.2,-1,.15),hwL=.4,
    wrR=(-.07,-.24,1.28),poleR=(-.8,.3,-.4),hdR=(.25,-1,.1),hwR=.5)
# 2 DRAW: the left arm pushes the slingshot out to eye height, the right hand pulls the pouch back to the jaw;
# shoulders blade a little (left shoulder toward the target), head stays square and drops slightly to sight down the bands
DRAW=P(RAISE,dy=-.02,dz=-.04,hip=(-6,0),spine=(-4,1),chest=(-8,1),neck=(8,2),head=(10,5),sh=(2,-4),
    wrL=(-.01,-.49,1.55),poleL=(.6,.2,-.8),hdL=(-.1,-1,.35),hwL=.5,
    wrR=(-.16,-.1,1.52),poleR=(-.8,.5,-.6),hdR=(.5,-.85,.1),hwR=.7)
AIM=P(DRAW,wrL=(-.012,-.495,1.555),wrR=(-.165,-.09,1.52))
# Round 2 (Cam): "Aim the slingshot 30 degrees lower. Pull the slingshot back 50% further".
# The left arm swings 30 deg down about the shoulder; the pouch is drawn back along a shot line also tipped 30 deg down,
# 1.5x as far from the fork as round 1; shoulders blade more to make room and the head tips down to sight along it.
AIM_DOWN,DRAW_X=30,1.5
FORK=.1  # fork gap above the wrist (fist centre + fork junction)
def lower_aim(p,ref):
    _,pos=solve(p);shL=pos['upper_arm.L']
    v=V(ref['wrL'])-shL;ax=v.cross(V((0,0,1))).normalized();R=Matrix.Rotation(math.radians(-AIM_DOWN),3,ax)
    if (R@v).z>v.z:R=Matrix.Rotation(math.radians(AIM_DOWN),3,ax)
    W=shL+R@v;p['wrL']=tuple(W)
    F0=V(ref['wrL'])+V((0,0,FORK));P0=V(ref['wrR'])+V(ref['hdR']).normalized()*.084
    u=(F0-P0);L=u.length*DRAW_X;u=R@u.normalized();F1=W+V((0,0,FORK));P1=F1-u*L
    p['wrR']=tuple(P1-V(p['hdR']).normalized()*.084)
    return p
AIM=lower_aim(P(AIM,dy=0,hip=(-10,0),spine=(-6,1),chest=(-12,1),neck=(10,6),head=(14,10),sh=(2,-6),poleR=(-.6,.6,-.5),hdR=(.45,-.85,-.1),poleL=(.6,.1,-.9)),AIM)
DRAW=dict(AIM)
REL=P(AIM,wrR=tuple(V(AIM['wrR'])+V((-.05,.07,.03))),hdR=(.3,-.9,.3),hwR=.6,wrL=tuple(V(AIM['wrL'])+V((0,-.015,.03))),hdL=(-.1,-1,.35),hwL=.6,head=(14,8))
SETTLE=P(REL,wrR=tuple(V(AIM['wrR'])+V((-.06,.02,-.08))),wrL=tuple(V(AIM['wrL'])+V((0,.02,-.04))),hdL=(-.1,-1,.1),head=(12,6))
# 3 RELEASE: the fingers open (page lets the washer go), the right hand flicks back past the ear, the frame hand kicks up a touch
LOWER=P(RAISE,wrL=(.08,-.3,1.12),poleL=(.6,.3,-.6),wrR=(-.16,-.06,1.05),poleR=(-.8,.4,-.3),hwR=.2,hdR=(.3,-1,-.3),head=(3,0),hip=(-4,0))
KEYS=[(1,START),(8,RAISE),(11,RAISE),(20,DRAW),(26,AIM),(28,REL),(31,P(REL,wrR=tuple(V(REL['wrR'])+V((-.01,.02,.02))))),(36,SETTLE),(41,LOWER),(46,START)]
EASE={8:'io',11:'io',20:'io',26:'io',28:'out',31:'out',36:'io',41:'io',46:'io'}
FIST=(1.08,.72,1.08);PINCH=(1.05,.82,1.05);OPEN=(1,1,1)
HS={1:(FIST,OPEN),8:(FIST,OPEN),11:(FIST,PINCH),20:(FIST,PINCH),26:(FIST,PINCH),28:(FIST,OPEN),31:(FIST,OPEN),36:(FIST,OPEN),41:(FIST,OPEN),46:(FIST,OPEN)}
VEC=('wr','pole','hd')
def ease(t,k):return 1-(1-t)**3 if k=='out' else (t*t if k=='in' else t*t*(3-2*t))
def at(fr):
    for (f0,a),(f1,b) in zip(KEYS,KEYS[1:]):
        if f0<=fr<=f1:
            t=ease((fr-f0)/(f1-f0),EASE[f1])
            p={k:lerp(a[k],b[k],t) for k in a}
            hs=tuple(lerp(x,y,t) for x,y in zip(HS[f0],HS[f1]))
            return p,hs
def apply(fr):
    p,hs=at(fr);q,pos=solve(p)
    for n in ORDER:
        pb=rig.pose.bones[n];pb.rotation_mode='QUATERNION';pb.rotation_quaternion=q[n];pb.location=(0,0,0)
    rig.pose.bones['hand.L'].scale=hs[0];rig.pose.bones['hand.R'].scale=hs[1]
    M=BD['hips'].matrix_local.to_3x3();rig.pose.bones['hips'].location=M.inverted()@V((p.get('dx',0),p.get('dy',0),p['dz']))
    return pos
for f,k in KEYS:
    q,pos=solve(k);r=lambda v:tuple(round(c,3) for c in v)
    print('KEY',f,'wristL',r(pos['hand.L']),'elL',r(pos['forearm.L']),'wristR',r(pos['hand.R']),'elR',r(pos['forearm.R']),'shR',r(pos['upper_arm.R']),'head',r(pos['head']))
N=46
rig.animation_data_create();rig.animation_data.action=None
act=bpy.data.actions.new('Slingshot');rig.animation_data.action=act
for fr in range(1,N+1):
    apply(fr)
    for pb in rig.pose.bones:
        pb.keyframe_insert('rotation_quaternion',frame=fr)
        if pb.name=='hips':pb.keyframe_insert('location',frame=fr)
        if pb.name[:5]=='hand.':pb.keyframe_insert('scale',frame=fr)
rig.animation_data.action=None
AIMF=26
def add_props():
    # preview only: a homemade slingshot (like the 2D one: brown wooden Y, dark band) in the left fist, upright with the fork
    # across the line of sight at the aim frame; empties mark the fork tips, the pouch's rest spot and the right hand's pinch
    import bmesh
    rig.animation_data.action=act;sc.frame_set(AIMF);bpy.context.view_layer.update()
    pbL=rig.pose.bones['hand.L'];HL=rig.matrix_world@pbL.matrix;pbR=rig.pose.bones['hand.R'];HR=rig.matrix_world@pbR.matrix
    m=bpy.data.materials.new('sling_wood');m.use_nodes=True;bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.2,.11,.05,1);bs.inputs['Roughness'].default_value=.85
    bm=bmesh.new()
    def stick(a,b,r):
        a,b=V(a),V(b);d=b-a;M=Matrix.Translation((a+b)/2)@V((0,0,1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
        bmesh.ops.create_cone(bm,cap_ends=True,segments=8,radius1=r,radius2=r*.92,depth=d.length,matrix=M)
    J=V((0,0,.055))
    stick((0,0,-.075),J,.012);stick(J,(.055,0,.15),.0095);stick(J,(-.055,0,.15),.0095)
    me=bpy.data.meshes.new('Prop_slingshot');bm.to_mesh(me);bm.free();me.materials.append(m)
    ob=bpy.data.objects.new('Prop_slingshot',me);sc.collection.objects.link(ob)
    # fist centre ~55% along the hand bone; slingshot frame: handle straight up (world Z), forks spread across (world X)
    C=HL@V((0,pbL.bone.length*.55,0))
    Wm=Matrix.Translation(C)
    ob.parent=rig;ob.parent_type='BONE';ob.parent_bone='hand.L';ob.matrix_world=Wm
    out=[ob]
    for nm,loc in(('SS_tipL',(.055,0,.148)),('SS_tipR',(-.055,0,.148)),('SS_rest',(0,.04,.13))):
        e=bpy.data.objects.new(nm,None);sc.collection.objects.link(e);e.parent=ob;e.matrix_world=Wm@Matrix.Translation(loc);out.append(e)
    e=bpy.data.objects.new('SS_pinch',None);sc.collection.objects.link(e);e.parent=rig;e.parent_type='BONE';e.parent_bone='hand.R'
    e.matrix_world=HR@Matrix.Translation((0,pbR.bone.length*.7,0));out.append(e)
    print('PROP fist',tuple(round(c,3) for c in C),'pinch',tuple(round(c,3) for c in e.matrix_world.translation))
    rig.animation_data.action=None
    return out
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
    add_props()
    shoot=setup_render();rig.animation_data.action=act
    TESTF=tuple(int(x) for x in os.environ.get('KF','1,8,14,20,26,29,36,41').split(','))
    for fr in TESTF:
        sc.frame_set(fr)
        for ang in(0,90,-45):shoot(OUT+'/t%02d_%d.png'%(fr,ang),ang,el=86,scale=float(os.environ.get('SC','2.1')),ctr=V((0,-.2,float(os.environ.get('CZ','.95')))),res=(300,400))
    sys.exit()
tr=rig.animation_data.nla_tracks.new();tr.name='Slingshot';tr.strips.new('Slingshot',1,act)
print('TRACKS',[t.name for t in rig.animation_data.nla_tracks])
sc.render.fps=24
if MODE=='props':
    props=add_props()
    for x in sc.objects:x.select_set(x.type in('MESH','ARMATURE') or x in props)
    bpy.ops.export_scene.gltf(filepath=OUT+'/Marlowe slingshot preview props.glb',use_selection=True,export_animations=True,export_animation_mode='NLA_TRACKS')
    sys.exit()
for x in sc.objects:x.select_set(x.type in('MESH','ARMATURE'))
bpy.ops.export_scene.gltf(filepath=OUT+'/Marlowe player slingshot.glb',use_selection=True,export_animations=True,export_animation_mode='NLA_TRACKS')
