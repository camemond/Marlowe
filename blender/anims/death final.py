# FINAL (Cam approved 12 Dec 2026: "death looks good"). Do not change this death fall unless Cam asks.
# Marlowe: death fall for the 3D player. Adds one action, keyed with bpy, in place, played once (no loop):
#   Die (60 f at 24 fps, 2.5 s): his knees give out and he drops onto both knees, the impact jolts his chest and head
#   forward, he stays kneeling a beat with his head hanging and arms limp, then tips forward from the knees and falls
#   flat on his front. Arms are dead weight: they trail and land along his sides. Ends lying still, face down.
# Source blend = the lockpicking blend ("pick final.py" export). Every earlier action is FINAL and kept untouched.
# Usage: python3 -I death.py <lockpicking blend> <outdir> export|test|check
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
    # same solver as the approved clips; arms take 'hang' = wrist target relative to the shoulder joint (world axes),
    # so limp arms follow the body down. The 'tgt' form is kept for the relaxed start.
    G,q,pos={},{},{}
    def put(n,Gn):
        b=BD[n];par=b.parent.name if b.parent else None;Gp=G[par] if par else I3
        Mr=b.matrix_local.to_3x3();q[n]=(Mr.inverted()@Gp.inverted()@Gn@Mr).to_quaternion();G[n]=Gn
    rel={'hips':RZ(p['hip'][0])@RX(p['hip'][1])@RY(p.get('hroll',0)),'spine':RZ(p['spine'][0])@RX(p['spine'][1]),'chest':RZ(p['chest'][0])@RX(p['chest'][1]),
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
            T=V(p['tgt'+S]) if 'tgt'+S in p else Sh+V(p['hang'+S])
            K,F=ik(Sh,T,blen(n),blen('forearm'+s),p['pole'+S])
            put(n,aim(n,K-Sh,roll*.4));pos['forearm'+s]=K;put('forearm'+s,aim('forearm'+s,F-K,roll));pos['hand'+s]=F
            hn='hand'+s;hd=(F-K).normalized()
            if 'bend'+S in p:hd=(hd+V(p['bend'+S])).normalized()
            put(hn,aim(hn,hd,roll))
            continue
        put(n,Gp@rel.get(n,I3))
    return q,pos,G
def P(base,**k):d=dict(base);d.update(k);return d
# relaxed stance, the same numbers as the approved clips start from
BODY=dict(dy=0,dz=-.02,hip=(-4,0),spine=(0,2),chest=(0,0),neck=(2,0),head=(2,-3),sh=(0,0),
    ankL=(.12,-.11,.1),turnL=-2,pitchL=0,ankR=(-.13,.13,.1),turnR=-14,pitchR=0,rollL=0,rollR=0)
START=P(BODY,bendL=(0,0,0),tgtL=(.29,-.12,.92),poleL=(.3,.6,0),tgtR=(-.29,-.12,.92),poleR=(-.3,.6,0))
# the relaxed hands as 'hang' vectors, so every key can use the hang form and f1 is exactly the relaxed stance
_q,_pos,_=solve(START)
HANG0={S:tuple(V(START['tgt'+S])-_pos['upper_arm.'+S]) for S in 'LR'}
START=P(BODY,bendL=(0,0,0),hangL=HANG0['L'],poleL=(.3,.6,0),hangR=HANG0['R'],poleR=(-.3,.6,0))
TH=.42   # thigh length
def onknees(a,ky=-.05,kz=.075,ay=None,az=.075):
    # body pivoting on its knees: a = thigh angle from vertical in degrees, + leaning forward.
    # Knees on the ground at (y ky, z kz); shins lie flat behind them, tops of the feet on the ground.
    r=math.radians(a);hy=ky-TH*math.sin(r);hz=kz+TH*math.cos(r)+.01
    ay=ky+.415 if ay is None else ay
    return dict(dy=hy,dz=hz-.95,ankL=(.12,ay,az),ankR=(-.12,ay,az),kpL=(.05,-1,-.4),kpR=(-.05,-1,-.4),turnL=-4,turnR=4,pitchL=148,pitchR=148)
LIMP=dict(rollL=0,rollR=0,poleL=(.4,.6,0),poleR=(-.4,.6,0),bendL=(0,0,-.15),bendR=(0,0,-.15))
def K(a,**k):d=P(BODY,**LIMP);d.update(onknees(a,**{x:k.pop(x) for x in('ky','kz','ay','az') if x in k}));d.update(k);return d
F1=P(START)
# f5 knees buckle: hips drop, knees pitch forward, chin comes up a touch, hands start to go limp
F5=P(START,dy=-.03,dz=-.17,hip=(-3,5),spine=(0,3),chest=(0,2),head=(2,-8),ankL=(.12,-.07,.1),ankR=(-.13,.12,.105),pitchL=0,pitchR=6,
     kpL=(.1,-1,-.1),kpR=(-.1,-1,-.1),hangL=(.07,-.08,-.49),hangR=(-.07,-.07,-.49),**{k:LIMP[k] for k in('poleL','poleR')})
# f9 knees hit the ground (heavy, accelerating drop); body still upright, head lags back from the impact
F9=K(-3,ky=-.07,kz=.07,hip=(-2,3),spine=(0,2),chest=(0,0),neck=(0,-2),head=(0,-12),hangL=(.07,-.04,-.5),hangR=(-.07,-.04,-.5))
F9['dz']-=.008
# f12 the jolt: chest and head pitch forward, small rebound
F12=K(2,ky=-.07,hip=(-2,6),spine=(0,9),chest=(0,8),neck=(0,10),head=(0,20),hangL=(.06,.03,-.5),hangR=(-.06,.03,-.5))
# f17 settles back onto the heels a little, back rounded, head hanging, arms dead at his sides
F17=K(-12,ky=-.06,hip=(-3,2),spine=(0,9),chest=(1,12),neck=(0,10),head=(2,24),tilt=3,hangL=(.07,.01,-.5),hangR=(-.07,.01,-.5))
# f29 the beat: sags a touch further, head lower and tipping to one side
F29=K(-14,ky=-.06,hip=(-4,4),spine=(0,11),chest=(2,14),neck=(0,12),head=(4,30),tilt=6,hangL=(.07,.02,-.5),hangR=(-.07,.0,-.5))
# f34 weight starts to go forward over the knees
F34=K(6,ky=-.06,hip=(-3,14),spine=(0,13),chest=(2,14),neck=(0,12),head=(4,30),tilt=5,hangL=(.07,.06,-.5),hangR=(-.07,.05,-.5))
# f41 falling: thighs ~45 deg, the arms trail behind the body
F41=K(44,ky=-.04,ay=.40,hip=(-3,52),spine=(0,9),chest=(2,8),neck=(0,4),head=(4,12),tilt=4,hangL=(.09,.36,-.34),hangR=(-.09,.34,-.35))
# f46 impact: chest hits the ground first, face turned to his left, arms land beside him
F46=K(86,ky=.0,kz=.07,ay=.43,az=.07,hip=(-4,87),spine=(0,1),chest=(1,-3),neck=(0,6),head=(-34,12),tilt=0,
      hangL=(.13,.47,-.08),hangR=(-.05,.5,-.08),poleL=(1,0,.1),poleR=(-1,0,.1),rollL=-60,rollR=-60)
F46['dz']=.145-.95
# f49 small bounce from the hit, then settles flat
F49=P(F46,dz=F46['dz']+.02,hip=(-4,85),chest=(1,-2),head=(-34,8))
F53=P(F46,dz=F46['dz']+.005)
F60=P(F46,dz=F46['dz']+.003)
DIE=[(1,F1),(5,F5),(9,F9),(12,F12),(17,F17),(29,F29),(34,F34),(41,F41),(46,F46),(49,F49),(53,F53),(60,F60)]
DIE_E={5:'io',9:'in',12:'out',17:'io',29:'io',34:'io',41:'in',46:'in',49:'out',53:'io',60:'io'}
CLIPS=[('Die',DIE,DIE_E)]
def ease(t,k):return t if k=='lin' else (1-(1-t)**3 if k=='out' else (t*t if k=='in' else t*t*(3-2*t)))
VK=('poleL','poleR','kpL','kpR')
def at(keys,E,fr):
    for (f0,a),(f1,b) in zip(keys,keys[1:]):
        if f0<=fr<=f1:
            t=ease((fr-f0)/(f1-f0),E[f1]);o={}
            for k in set(a)|set(b):
                x=a.get(k,b.get(k));y=b.get(k,a.get(k))
                if k in('bendL','bendR'):x=a.get(k,(0,0,0));y=b.get(k,(0,0,0))
                o[k]=V(x).normalized().lerp(V(y).normalized(),t) if k in VK else lerp(x,y,t)
            return o
LIMPH=(1,.96,1)   # hands relaxed (open), like the Relaxed clip
def apply(p):
    q,pos,G=solve(p)
    for n in ORDER:
        pb=rig.pose.bones[n];pb.rotation_mode='QUATERNION';pb.rotation_quaternion=q[n];pb.location=(0,0,0)
        if n in('hand.R','hand.L'):pb.scale=(1,1,1)
    M=BD['hips'].matrix_local.to_3x3();rig.pose.bones['hips'].location=M.inverted()@V((0,p.get('dy',0),p['dz']))
rig.animation_data_create();ACTS={}
for name,keys,E in CLIPS:
    for f,k in keys:
        q,pos,_=solve(k)
        print(name,f,'hip',tuple(round(c,3) for c in pos['hips']),'kneeL',tuple(round(c,3) for c in pos['shin.L']),'kneeR',tuple(round(c,3) for c in pos['shin.R']),
              'ankL',tuple(round(c,3) for c in pos['foot.L']),'wristL',tuple(round(c,2) for c in pos['hand.L']),'wristR',tuple(round(c,2) for c in pos['hand.R']),'head',tuple(round(c,2) for c in pos['head']))
    rig.animation_data.action=None;act=bpy.data.actions.new(name);rig.animation_data.action=act;ACTS[name]=act
    for fr in range(1,keys[-1][0]+1):
        apply(at(keys,E,fr))
        for pb in rig.pose.bones:
            pb.keyframe_insert('rotation_quaternion',frame=fr)
            if pb.name=='hips':pb.keyframe_insert('location',frame=fr)
            if pb.name in('hand.R','hand.L'):pb.keyframe_insert('scale',frame=fr)
rig.animation_data.action=None
VIS=['Top_hoodie','Bottom_jeans','Hands','Head','Shoes','Hair_buzz']
def lowest(fr):
    # lowest point of each visible piece at this frame (ground is z 0)
    rig.animation_data.action=ACTS['Die'];sc.frame_set(fr);dg=bpy.context.evaluated_depsgraph_get();out={}
    for n in VIS:
        o=bpy.data.objects[n].evaluated_get(dg);me=o.to_mesh();M=o.matrix_world
        zs=[(M@v.co).z for v in me.vertices];out[n]=round(min(zs),3);o.to_mesh_clear()
    return out
if MODE=='check':
    for fr in(1,5,9,12,17,29,34,38,41,44,46,49,53,60):print('LOW',fr,lowest(fr))
    sys.exit()
def mat(n,c,r=.6):
    m=bpy.data.materials.new(n);m.use_nodes=True;bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=r
    return m
if MODE=='test':
    for o in sc.objects:
        if o.type=='MESH' and (o.name.startswith('Hair_') or o.name.startswith('Beard_')):o.hide_render=o.name!='Hair_buzz'
    import bmesh
    me=bpy.data.meshes.new('gnd');bm=bmesh.new();bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=3);bm.to_mesh(me);bm.free()
    g=bpy.data.objects.new('gnd',me);sc.collection.objects.link(g);g.data.materials.append(mat('gm',(.25,.25,.24),.9))
    cam=sc.camera;cam.data.type='ORTHO';sc.render.engine='CYCLES';sc.cycles.samples=8;sc.cycles.device='CPU';sc.view_settings.view_transform='Standard'
    w=sc.world or bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.37,.42,1)
    def shoot(fn,ang,el=88,scale=2.4,ctr=V((0,-.3,.6)),res=(360,300)):
        cam.data.ortho_scale=scale;sc.render.resolution_x,sc.render.resolution_y=res
        r=math.radians(ang-90);d=6;cam.location=(ctr.x+d*math.cos(r)*math.sin(math.radians(el)),ctr.y+d*math.sin(r)*math.sin(math.radians(el)),ctr.z+d*math.cos(math.radians(el)));cam.rotation_euler=(math.radians(el),0,r+math.pi/2)
        sc.render.filepath=fn;bpy.ops.render.render(write_still=True)
    FR=eval(sys.argv[-4]) if len(sys.argv)>4 and sys.argv[-4].startswith('(') else (1,9,17,29,41,46,60)
    rig.animation_data.action=ACTS['Die']
    for fr in FR:
        sc.frame_set(fr)
        for ang in(0,90,135):shoot(OUT+'/Die_%02d_%d.png'%(fr,ang),ang,el=(70 if ang==135 else 86))
        if fr>=46:shoot(OUT+'/Top_%02d.png'%fr,90,el=3,scale=2.2,ctr=V((0,-.45,.1)))
    sys.exit()
rig.animation_data.action=None
for name,_,_ in CLIPS:
    tr=rig.animation_data.nla_tracks.new();tr.name=name;tr.strips.new(name,1,ACTS[name])
print('TRACKS',[t.name for t in rig.animation_data.nla_tracks])
for x in sc.objects:x.select_set(x.type in('MESH','ARMATURE'))
sc.render.fps=24
bpy.ops.export_scene.gltf(filepath=OUT+'/Marlowe player death.glb',use_selection=True,export_animations=True,export_animation_mode='NLA_TRACKS')
for pb in rig.pose.bones:pb.rotation_quaternion=(1,0,0,0);pb.location=(0,0,0);pb.scale=(1,1,1)
bpy.ops.wm.save_as_mainfile(filepath=OUT+'/Marlowe player death.blend')
