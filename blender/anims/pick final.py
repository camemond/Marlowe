# FINAL (Cam approved 12 Dec 2026: "looks good, next?"). Do not change this lockpicking animation unless Cam asks.
# Marlowe: Larceny lock picking, kneeling at a door. Adds three actions to the player rig, keyed with bpy, in place:
#   PickStart (36 f, once): from the relaxed stance he steps back with the right foot, drops onto the right knee and brings
#                           both hands up to the lock (tension pin in the left hand, pick pin in the right).
#   PickLoop  (48 f, loop): left hand holds steady light tension, right wrist makes small lifts and rakes in the keyway.
#   PickEnd   (32 f, once): hands come down, he pushes up off the left leg and steps the right foot back in to relaxed.
# Source blend = the welding blend ("weld final.py" export). Every earlier action is FINAL and kept untouched.
# Usage: python3 -I pick.py <welding blend> <outdir> export|test|props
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
# pin axis in each hand bone frame: out of the fist on the thumb side, the same grip as the approved fishing rod and torch;
# the left one is the mirror image of the right
ROD={'.R':V((1,.8,0)).normalized()}
_wr=BD['hand.R'].matrix_local.to_3x3()@ROD['.R'];ROD['.L']=(BD['hand.L'].matrix_local.to_3x3().inverted()@V((-_wr.x,_wr.y,_wr.z))).normalized()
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
            put(hn,aim(hn,hd,roll))
            w=p.get('rw'+S,0)
            if w>0:  # turn the forearm (twist) and then the wrist so the pin points where the pose says
                D=V(p['rod'+S]).normalized();ax=(F-K).normalized()
                cur=(G[hn]@BD[hn].matrix_local.to_3x3()@ROD[s]).normalized()
                a=(cur-ax*cur.dot(ax));bb=(D-ax*D.dot(ax))
                if a.length>1e-4 and bb.length>1e-4:
                    ang=a.angle(bb)*(1 if a.cross(bb).dot(ax)>0 else -1)*w*p.get('tw'+S,1);TW=Q(ax,ang).to_matrix()
                    put('forearm'+s,TW@G['forearm'+s]);put(hn,TW@G[hn])
                G0=G[hn];cur=(G0@BD[hn].matrix_local.to_3x3()@ROD[s]).normalized()
                put(hn,Q((1,0,0,0)).slerp(cur.rotation_difference(D),w).to_matrix()@G0)
            continue
        put(n,Gp@rel.get(n,I3))
    return q,pos,G
GF=.55   # grip point: 55% along the hand bone
PL={'.R':.06,'.L':.075}   # grip to the end of the pin that goes into the lock
def pininfo(p,s):
    q,pos,G=solve(p);hn='hand'+s;Mr=BD[hn].matrix_local.to_3x3()
    rd=(G[hn]@Mr@ROD[s]).normalized();hb=(G[hn]@Mr@V((0,1,0))).normalized();fb=(pos[hn]-pos['forearm'+s]).normalized()
    grip=pos[hn]+hb*blen(hn)*GF
    return grip+rd*PL[s],rd,math.degrees(hb.angle(fb))
def fix(p):
    # move each wrist target until the pin end sits where the pose says (the wrist solve changes with the target)
    p=dict(p)
    for s,S in(('.R','R'),('.L','L')):
        if 'tip'+S not in p:continue
        for _ in range(10):
            t,_r,_w=pininfo(p,s);e=V(p['tip'+S])-t
            p['tgt'+S]=tuple(V(p['tgt'+S])+e)
            if e.length<1e-4:break
    return p
def P(base,**k):d=dict(base);d.update(k);return d
# relaxed stance, the same numbers as the approved clips start from
BODY=dict(dy=0,dz=-.02,hip=(-4,0),spine=(0,2),chest=(0,0),neck=(2,0),head=(2,-3),sh=(0,0),
    ankL=(.12,-.11,.1),turnL=-2,pitchL=0,ankR=(-.13,.13,.1),turnR=-14,pitchR=0,rollL=0,rollR=0)
START=P(BODY,bendL=(0,0,0),tgtL=(.29,-.12,.92),poleL=(.3,.6,0),tgtR=(-.29,-.12,.92),poleR=(-.3,.6,0))
# The door's outside face is 0.42 m in front of him; the keyhole is at 1.0 m, a hair to his right of centre.
KX,KY,KZ=-.03,-.42,1.0
PIN_R=(.28,-1,.06)          # pick pin goes straight into the keyway, tip a touch up
PIN_L=(-.9,-.3,.3)       # tension pin: its long leg runs in from the left; the short bent end sits in the bottom of the keyway
# kneeling on the right knee: knee on the ground about 10 cm behind where the hips were, toes of the right foot tucked under;
# left foot flat, a little ahead, left knee up. Back fairly upright with a small lean in to the door, head down and tipped toward the lock.
KNEEL=P(BODY,dy=.04,dz=-.47,hip=(-6,4),spine=(2,4),chest=(3,5),neck=(1,6),head=(5,14),tilt=-7,sh=(0,0),
    ankL=(.15,-.26,.1),turnL=-4,pitchL=0,kpL=(.25,-1,.4),
    ankR=(-.13,.49,.18),turnR=-6,pitchR=42,kpR=(0,-.6,-1),
    rwR=1,rodR=PIN_R,tgtR=(-.12,-.34,.97),poleR=(-.5,.4,-1),rollR=-10,
    rwL=1,rodL=PIN_L,tgtL=(.1,-.36,.94),poleL=(.5,.4,-1),rollL=10,tipR=(KX,KY-.004,KZ+.004),tipL=(KX+.012,KY-.004,KZ-.006))
def K(**k):return P(KNEEL,**k)
# ---- PickStart
S1=P(START)
S2=P(START,dy=.02,dz=-.07,hip=(-5,3),spine=(0,4),ankR=(-.13,.30,.17),pitchR=18,turnR=-10,ankL=(.13,-.16,.1),head=(2,4))  # right foot steps back, knees bend
S3=P(START,dy=.04,dz=-.36,hip=(-6,5),spine=(1,6),chest=(2,3),ankL=(.15,-.26,.1),kpL=(.25,-1,.4),ankR=(-.13,.47,.2),pitchR=36,turnR=-6,kpR=(0,-.6,-1),
     head=(3,10),tgtL=(.26,-.16,.62),tgtR=(-.26,-.16,.62),poleL=(.3,.5,-.3),poleR=(-.3,.5,-.3))                             # going down, knee nearly there
S4=K(dz=-.48,tipR=(KX,KY-.06,KZ-.03),tipL=(KX+.03,KY-.07,KZ-.05),head=(5,12),tilt=-3)                                           # knee touches down, hands coming up to the lock
S5=K(dz=-.465)                                                                                                                   # pins in, settle
PICKSTART=[(1,S1),(9,S2),(18,S3),(25,S4),(31,S5),(36,K())]
PICKSTART_E={9:'io',18:'io',25:'out',31:'io',36:'io'}
# ---- PickLoop: the pick tip rakes in and out of the keyway and lifts pin by pin with small wrist movements;
# the tension hand holds steady and gives a tiny turn now and then. Body breathes; head leans in a little.
def rake(f):
    u=(f-1)/47;ph=2*math.pi*u
    ins=.006*math.sin(ph*3)                 # 3 short rakes in and out over the loop
    lift=.0035*max(0,math.sin(ph*6+1))      # lifts against the pins
    pitch=.10*math.sin(ph*3+.6)             # wrist rocks the pin a few degrees up and down
    tq=.0012*math.sin(ph*2)                 # tension hand: a millimetre of turn
    return K(tipR=(KX-.002*math.sin(ph*2),KY-.004+ins,KZ+.004+lift),rodR=(.28,-1,.06+pitch),
             tipL=(KX+.012,KY-.004,KZ-.006-tq),dz=-.47-.004*math.sin(ph),head=(5+1.2*math.sin(ph),14+1.5*math.sin(ph*2)),tilt=-7-1.5*math.sin(ph))
PICKLOOP=[(f,rake(f)) for f in range(1,49,2)]+[(48,rake(48))]
seen={};[seen.__setitem__(f,k) for f,k in PICKLOOP];PICKLOOP=sorted(seen.items());PICKLOOP[-1]=(48,PICKLOOP[0][1])
PICKLOOP_E={f:'lin' for f,_ in PICKLOOP}
# ---- PickEnd: pins out, hands down, push up off the left leg, right foot steps back in
E2=K(tipR=(KX,KY-.07,KZ-.04),tipL=(KX+.03,KY-.07,KZ-.06),head=(3,8),tilt=-2)
E3=P(START,dy=.04,dz=-.34,hip=(-6,6),spine=(1,10),chest=(2,4),ankL=(.15,-.26,.1),kpL=(.25,-1,.4),ankR=(-.13,.47,.2),pitchR=36,turnR=-6,kpR=(0,-.6,-1),
     head=(3,8),tgtL=(.24,-.18,.62),tgtR=(-.24,-.18,.62),poleL=(.3,.5,-.3),poleR=(-.3,.5,-.3))
E4=P(START,dy=.02,dz=-.07,hip=(-5,3),spine=(0,4),ankR=(-.13,.30,.17),pitchR=18,turnR=-10,ankL=(.13,-.16,.1),head=(2,2))
PICKEND=[(1,K()),(6,E2),(15,E3),(24,E4),(32,P(START))]
PICKEND_E={6:'io',15:'io',24:'io',32:'io'}
CLIPS=[('PickStart',PICKSTART,PICKSTART_E),('PickLoop',PICKLOOP,PICKLOOP_E),('PickEnd',PICKEND,PICKEND_E)]
def ease(t,k):return t if k=='lin' else (1-(1-t)**3 if k=='out' else (t*t if k=='in' else t*t*(3-2*t)))
VK=('rodR','rodL','poleL','poleR','kpL','kpR')
def at(keys,E,fr):
    for (f0,a),(f1,b) in zip(keys,keys[1:]):
        if f0<=fr<=f1:
            t=ease((fr-f0)/(f1-f0),E[f1]);ks=set(a)|set(b);o={}
            for k in ks:
                x=a.get(k,b.get(k));y=b.get(k,a.get(k))
                if k in('rwR','rwL') :x=a.get(k,0);y=b.get(k,0)
                if k in('tipR','tipL'):continue
                o[k]=V(x).normalized().lerp(V(y).normalized(),t) if k in VK else lerp(x,y,t)
            return o
GRIP=(1.04,.86,1.04)   # loose pinch, not a full fist
def apply(p):
    q,pos,G=solve(p)
    for n in ORDER:
        pb=rig.pose.bones[n];pb.rotation_mode='QUATERNION';pb.rotation_quaternion=q[n];pb.location=(0,0,0)
        if n in('hand.R','hand.L'):pb.scale=GRIP
    M=BD['hips'].matrix_local.to_3x3();rig.pose.bones['hips'].location=M.inverted()@V((0,p.get('dy',0),p['dz']))
for name,keys,E in CLIPS:
    keys[:]=[(f,fix(k)) for f,k in keys]
rig.animation_data_create();ACTS={}
for name,keys,E in CLIPS:
    for f,k in keys:
        q,pos,_=solve(k);tr,_,wr=pininfo(k,'.R');tl,_,wl=pininfo(k,'.L')
        print(name,f,'kneeR',tuple(round(c,3) for c in pos['shin.R']),'kneeL',tuple(round(c,2) for c in pos['shin.L']),'tipR',tuple(round(c,3) for c in tr),'tipL',tuple(round(c,3) for c in tl),
              'wrist',round(wr),round(wl),'elbR',tuple(round(c,2) for c in pos['forearm.R']),'elbL',tuple(round(c,2) for c in pos['forearm.L']),'head',tuple(round(c,2) for c in pos['head']))
    rig.animation_data.action=None;act=bpy.data.actions.new(name);rig.animation_data.action=act;ACTS[name]=act
    for fr in range(1,keys[-1][0]+1):
        apply(at(keys,E,fr))
        for pb in rig.pose.bones:
            pb.keyframe_insert('rotation_quaternion',frame=fr)
            if pb.name=='hips':pb.keyframe_insert('location',frame=fr)
            if pb.name in('hand.R','hand.L'):pb.keyframe_insert('scale',frame=fr)
rig.animation_data.action=None
def mat(n,c,r=.6,met=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=r;bs.inputs['Metallic'].default_value=met
    return m
def add_props():
    # preview-only: two opened-out bobby pins. Pick: straight with a small hook at the tip. Tension pin: bent into an L.
    import bmesh
    rig.animation_data.action=None
    for pb in rig.pose.bones:pb.rotation_quaternion=(1,0,0,0);pb.location=(0,0,0);pb.scale=(1,1,1)
    bpy.context.view_layer.update()
    pm=mat('bobby_pin',(.05,.05,.06),.35,.8)
    def wire(pts,r=.0014):
        me=bpy.data.meshes.new('Prop_pin');bm=bmesh.new()
        for a,b in zip(pts,pts[1:]):
            a=V(a);b=V(b);d=b-a;L=d.length
            M=Matrix.Translation((a+b)/2)@V((0,0,1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
            bmesh.ops.create_cone(bm,cap_ends=True,segments=6,radius1=r,radius2=r,depth=L+r,matrix=M)
        bm.to_mesh(me);bm.free();me.materials.append(pm);return me
    # pin geometry along +X from the grip; PL is where the end that goes into the lock sits
    PR=[(-.02,0,0),(PL['.R']-.004,0,0),(PL['.R'],0,.003)]                   # pick: hook turned up
    PLL=[(-.015,0,-.004),(-.02,0,.0),(PL['.L']-.003,0,0),(PL['.L'],.0,0),(PL['.L']+.0005,-.012,0)]   # tension: the end bends 90 deg
    for s,pts,nm in(('.R',PR,'Prop_pick'),('.L',PLL,'Prop_tension')):
        pbh=rig.pose.bones['hand'+s];HM=rig.matrix_world@pbh.matrix;L=pbh.bone.length
        RM=V((1,0,0)).rotation_difference(ROD[s]).to_matrix().to_4x4()
        o=bpy.data.objects.new(nm,wire(pts));sc.collection.objects.link(o)
        o.parent=rig;o.parent_type='BONE';o.parent_bone='hand'+s;o.matrix_world=HM@Matrix.Translation((0,L*GF,0))@RM;o['pick']=1
    # the tension pin's bent end must point into the door: turn it about the shaft so the bend points along the lock axis in the loop pose
def setup_render():
    for o in sc.objects:
        if o.type=='MESH' and (o.name.startswith('Hair_') or o.name.startswith('Beard_')):o.hide_render=o.name!='Hair_buzz'
    import bmesh
    me=bpy.data.meshes.new('door');bm=bmesh.new()
    bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation((0,KY-.022,1.0))@Matrix.Diagonal((.9,.04,2.0,1)))
    bm.to_mesh(me);bm.free();b=bpy.data.objects.new('door',me);sc.collection.objects.link(b);b.data.materials.append(mat('doorm',(.35,.25,.18),.7))
    cam=sc.camera or bpy.data.objects['cam'];cam.data.type='ORTHO';sc.render.engine='CYCLES';sc.cycles.samples=8;sc.cycles.device='CPU'
    sc.view_settings.view_transform='Standard'
    w=sc.world or bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.37,.42,1)
    def shoot(fn,ang,el=88,scale=1.9,ctr=V((0,-.1,.75)),res=(300,340)):
        cam.data.ortho_scale=scale;sc.render.resolution_x,sc.render.resolution_y=res
        r=math.radians(ang-90);d=6;cam.location=(ctr.x+d*math.cos(r)*math.sin(math.radians(el)),ctr.y+d*math.sin(r)*math.sin(math.radians(el)),ctr.z+d*math.cos(math.radians(el)));cam.rotation_euler=(math.radians(el),0,r+math.pi/2)
        sc.render.filepath=fn;bpy.ops.render.render(write_still=True)
    return shoot
if MODE in('test','props','zoom'):add_props()
if MODE=='test':
    shoot=setup_render();FR=eval(sys.argv[-4]) if len(sys.argv)>4 and sys.argv[-4].startswith('{') else {'PickStart':(9,18,25),'PickLoop':(1,),'PickEnd':(15,)}
    for nm,frs in FR.items():
        rig.animation_data.action=ACTS[nm]
        for fr in frs:
            sc.frame_set(fr)
            for ang in(0,90,135):shoot(OUT+'/%s_%02d_%d.png'%(nm,fr,ang),ang)
    sys.exit()
if MODE=='zoom':
    shoot=setup_render();rig.animation_data.action=ACTS['PickLoop']
    for o in sc.objects:
        if o.name=='door':o.hide_render=True
    for fr in(1,13):
        sc.frame_set(fr)
        for ang,el in((135,80),(200,75),(90,88),(30,70)):shoot(OUT+'/zoom_%02d_%d.png'%(fr,ang),ang,el=el,scale=.42,ctr=V((KX,KY+.05,KZ)),res=(320,320))
    sys.exit()
rig.animation_data.action=None
for name,_,_ in CLIPS:
    tr=rig.animation_data.nla_tracks.new();tr.name=name;tr.strips.new(name,1,ACTS[name])
print('TRACKS',[t.name for t in rig.animation_data.nla_tracks])
for x in sc.objects:x.select_set(x.type in('MESH','ARMATURE'))
sc.render.fps=24
fn='/Marlowe player lockpicking.glb' if MODE=='export' else '/Marlowe lockpicking preview props.glb'
bpy.ops.export_scene.gltf(filepath=OUT+fn,use_selection=True,export_animations=True,export_animation_mode='NLA_TRACKS')
if MODE=='export':
    for pb in rig.pose.bones:pb.rotation_quaternion=(1,0,0,0);pb.location=(0,0,0);pb.scale=(1,1,1)
    bpy.ops.wm.save_as_mainfile(filepath=OUT+'/Marlowe player lockpicking.blend')
