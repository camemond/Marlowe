# FINAL (Cam approved 12 Dec 2026: "looks good"). Do not change this fishing animation unless Cam asks.
# Marlowe: fishing on the canal. Adds four actions to the player rig, keyed with bpy, in place:
#   FishCastRod (36 f), FishWaitRod (49 f loop), FishCastLine (46 f), FishWaitLine (49 f loop), all at 24 fps.
# Source blend = the throw blend ("throw final.py" export). Relaxed, Walk, Jog, Punch, Throw are kept untouched.
# Usage: python3 -I fish.py <throw blend> <outdir> export|test|props
import bpy,sys,math
from mathutils import Vector as V, Matrix, Quaternion as Q
SRC,OUT,MODE=sys.argv[-3],sys.argv[-2],sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=SRC)
sc=bpy.context.scene;rig=bpy.data.objects['Marlowe_rig'];BD=rig.data.bones
ORDER=['hips','spine','chest','neck','head']+[b+s for s in('.L','.R') for b in('shoulder','upper_arm','forearm','hand','thigh','shin','foot')]
def RX(d):return Matrix.Rotation(math.radians(d),3,'X')
def RZ(d):return Matrix.Rotation(math.radians(d),3,'Z')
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
ROD=V((1,.8,0)).normalized()  # rod axis in the right hand bone frame: out of the fist on the thumb side, angled toward the fingers like a real grip
def solve(p):
    G,q,pos={},{},{}
    def put(n,Gn):
        b=BD[n];par=b.parent.name if b.parent else None;Gp=G[par] if par else I3
        Mr=b.matrix_local.to_3x3();q[n]=(Mr.inverted()@Gp.inverted()@Gn@Mr).to_quaternion();G[n]=Gn
    rel={'hips':RZ(p['hip'][0])@RX(p['hip'][1]),'spine':RZ(p['spine'][0])@RX(p['spine'][1]),'chest':RZ(p['chest'][0])@RX(p['chest'][1]),
         'neck':RZ(p['neck'][0])@RX(p['neck'][1]),'head':RZ(p['head'][0])@RX(p['head'][1]),'shoulder.L':RZ(p['sh'][0]),'shoulder.R':RZ(p['sh'][1])}
    for n in ORDER:
        b=BD[n];par=b.parent.name if b.parent else None;Gp=G[par] if par else I3
        pos[n]=b.head_local+V((0,p.get('dy',0),p['dz'])) if not par else pos[par]+Gp@(b.head_local-BD[par].head_local)
        s=n[-2:];S=s[-1];base=n[:-2]
        if base in('shin','foot','forearm','hand'):continue
        if base=='thigh':
            T=V(p['ank'+S]);Hh=pos[n];K,F=ik(Hh,T,blen(n),blen('shin'+s),(.2 if s=='.L' else -.2,-1,0))
            put(n,aim(n,K-Hh));pos['shin'+s]=K;put('shin'+s,aim('shin'+s,F-K));pos['foot'+s]=F
            put('foot'+s,RZ(p['turn'+S])@RX(p['pitch'+S]));continue
        if base=='upper_arm':
            m=1 if s=='.L' else -1;roll=p['roll'+S]*m;Sh=pos[n]
            K,F=ik(Sh,p['tgt'+S],blen(n),blen('forearm'+s),p['pole'+S])
            put(n,aim(n,K-Sh,roll*.4));pos['forearm'+s]=K;put('forearm'+s,aim('forearm'+s,F-K,roll));pos['hand'+s]=F
            hn='hand'+s;hd=(F-K).normalized()
            if 'bend'+S in p:hd=(hd+V(p['bend'+S])).normalized()
            put(hn,aim(hn,hd,roll))
            if s=='.R' and p.get('rw',0)>0:  # turn the forearm (twist) and then the wrist so the rod points where the pose says
                D=V(p['rod']).normalized();ax=(F-K).normalized()
                cur=(G[hn]@BD[hn].matrix_local.to_3x3()@ROD).normalized()
                a=(cur-ax*cur.dot(ax));b=(D-ax*D.dot(ax))
                if a.length>1e-4 and b.length>1e-4:
                    ang=a.angle(b)*(1 if a.cross(b).dot(ax)>0 else -1)*p['rw'];TW=Q(ax,ang).to_matrix()
                    put('forearm'+s,TW@G['forearm'+s]);put(hn,TW@G[hn])
                G0=G[hn];cur=(G0@BD[hn].matrix_local.to_3x3()@ROD).normalized()
                put(hn,Q((1,0,0,0)).slerp(cur.rotation_difference(V(p['rod']).normalized()),p['rw']).to_matrix()@G0)
            continue
        put(n,Gp@rel.get(n,I3))
    G['_']=None
    return q,pos,G
def rodinfo(p):
    q,pos,G=solve(p);hn='hand.R';Mr=BD[hn].matrix_local.to_3x3()
    rd=(G[hn]@Mr@ROD).normalized();hb=(G[hn]@Mr@V((0,1,0))).normalized();fb=(pos['hand.R']-pos['forearm.R']).normalized()
    grip=pos['hand.R']+hb*blen(hn)*.55
    return grip,rd,math.degrees(hb.angle(fb))
LANK=(.12,-.11,.1);RANK=(-.13,.13,.1)
def P(base,**k):d=dict(base);d.update(k);return d
BODY=dict(dy=0,dz=-.02,hip=(-4,0),spine=(0,2),chest=(0,0),neck=(2,0),head=(2,-3),sh=(0,0),
    ankL=LANK,turnL=-2,pitchL=0,ankR=RANK,turnR=-14,pitchR=0,rollL=0,rollR=0,rw=0,rod=(0,-.6,.8))
# relaxed arms, as in the approved Relaxed stance: hands hang just in front of the thighs
START=P(BODY,tgtL=(.29,-.12,.92),poleL=(.3,.6,0),tgtR=(-.29,-.12,.92),poleR=(-.3,.6,0))
# ---------------- rod ----------------
# waiting: rod held in front of the right hip, pointing out over the water about 35 degrees up; elbows close to the body;
# left hand on the reel handle just below the right hand
WAIT=P(BODY,dz=-.03,hip=(-8,0),spine=(-2,4),chest=(-8,2),neck=(4,0),head=(6,6),rw=1,rod=(.04,-.82,.57),
    tgtR=(-.14,-.30,1.07),poleR=(-.35,.6,-.7),rollR=-60,
    tgtL=(-.05,-.29,.99),poleL=(.5,.4,-.8),rollL=40)
# back cast: weight back, rod swept up to just past vertical, fist beside the head with the elbow in front, under it
BACK=P(WAIT,dy=.035,dz=-.035,hip=(-7,-1),spine=(-5,-2),chest=(-6,-3),neck=(5,-4),head=(6,-6),sh=(0,-6),
    rod=(.03,.32,.95),tgtR=(-.24,-.10,1.60),poleR=(-.5,-.7,-.5),rollR=-50,
    tgtL=(.16,-.30,1.08),poleL=(.6,.4,-.8),rollL=20)
LOADK=P(BACK,rod=(.03,.5,.87),dy=.03)
# forward: weight comes forward, forearm drives the rod over the top and the wrist stops it at about 1 o'clock
FWD=P(WAIT,dy=-.03,dz=-.035,hip=(4,1),spine=(3,6),chest=(3,5),neck=(-3,-2),head=(-3,2),sh=(0,6),
    rod=(.02,-.5,.87),tgtR=(-.19,-.38,1.48),poleR=(-.5,.1,-.85),rollR=-55,
    tgtL=(.14,-.32,1.05),poleL=(.6,.4,-.8),rollL=20,
    ankR=(-.13,.13,.11),pitchR=6)
# follow-through: rod lowers to point at the float, arm stays out a moment, then he settles into the wait
FOLLOW=P(FWD,dy=-.04,spine=(2,8),chest=(2,6),head=(-2,8),rod=(.03,-.86,.5),tgtR=(-.17,-.44,1.26),poleR=(-.45,.4,-.8),pitchR=0,ankR=RANK)
CASTROD=[(1,P(START,rw=1,rod=(-.1,-.9,-.3))),(7,WAIT),(13,BACK),(16,LOADK),(19,FWD),(23,FOLLOW),(31,P(WAIT,tgtL=(-.04,-.29,1.0))),(36,WAIT)]
CASTROD_E={7:'io',13:'io',16:'io',19:'in',23:'out',31:'io',36:'io'}
# waiting loop: slow breathing, weight drifts a little, rod tip rises and settles, a small check of the line at f30
W1=P(WAIT,dz=-.025,chest=(0,1),spine=(1,3),hip=(-3,0),head=(1,5),rod=(.04,-.8,.6))
W2=P(WAIT,dz=-.033,hip=(-5,0),spine=(-1,4),head=(-1,7))
W3=P(WAIT,rod=(.04,-.74,.67),tgtR=(-.14,-.30,1.11),tgtL=(-.05,-.29,1.03))  # small lift of the rod tip: feeling for a bite
WAITROD=[(1,WAIT),(13,W1),(25,W2),(30,W3),(34,W2),(49,WAIT)]
WAITROD_E={13:'io',25:'io',30:'out',34:'io',49:'io'}
# ---------------- hand line ----------------
# left hand holds the spool at the belly the whole time; right hand swings the weighted end like a pendulum, then lobs it
LS=dict(tgtL=(.03,-.24,1.02),poleL=(.6,.3,-.8),rollL=30)
HW=P(BODY,dz=-.03,spine=(0,5),chest=(0,2),head=(0,7),tgtR=(-.13,-.34,1.04),poleR=(-.4,.6,-.7),rollR=-70,**LS)
F1=P(BODY,spine=(0,3),head=(0,5),tgtR=(-.21,-.30,.93),poleR=(-.4,.2,-.8),**LS)
B1=P(BODY,hip=(-7,0),spine=(-3,3),chest=(-4,2),head=(4,5),tgtR=(-.27,.22,.98),poleR=(-.6,-.2,-.7),**LS)
F2=P(F1,tgtR=(-.20,-.34,.98))
B2=P(B1,dy=.03,dz=-.04,hip=(-9,0),chest=(-6,1),tgtR=(-.27,.30,1.03))
REL=P(BODY,dy=-.035,dz=-.035,hip=(5,1),spine=(3,6),chest=(4,4),head=(-3,4),tgtR=(-.15,-.47,1.38),poleR=(-.5,.1,-.85),rollR=-40,**LS)
LFOL=P(REL,tgtR=(-.14,-.48,1.45))
CASTLINE=[(1,P(START,**LS)),(6,F1),(12,B1),(18,F2),(24,B2),(30,REL),(34,LFOL),(42,HW),(46,HW)]
CASTLINE_E={6:'io',12:'io',18:'io',24:'io',30:'out',34:'out',42:'io',46:'io'}
H1=P(HW,dz=-.025,chest=(0,1),spine=(1,4),hip=(-3,0))
H2=P(HW,dz=-.033,hip=(-5,0),head=(-1,8))
H3=P(HW,tgtR=(-.13,-.32,1.09))   # small tug of the line
WAITLINE=[(1,HW),(13,H1),(25,H2),(30,H3),(34,H2),(49,HW)]
CLIPS=[('FishCastRod',CASTROD,CASTROD_E),('FishWaitRod',WAITROD,WAITROD_E),('FishCastLine',CASTLINE,CASTLINE_E),('FishWaitLine',WAITLINE,WAITROD_E)]
def ease(t,k):return 1-(1-t)**3 if k=='out' else (t*t if k=='in' else t*t*(3-2*t))
def at(keys,E,fr):
    for (f0,a),(f1,b) in zip(keys,keys[1:]):
        if f0<=fr<=f1:
            t=ease((fr-f0)/(f1-f0),E[f1])
            return {k:(V(a[k]).normalized().lerp(V(b[k]).normalized(),t) if k in('rod','poleL','poleR') else lerp(a[k],b[k],t)) for k in a}
GRIP=(1.06,.8,1.06)
def apply(p):
    q,pos,G=solve(p)
    for n in ORDER:
        pb=rig.pose.bones[n];pb.rotation_mode='QUATERNION';pb.rotation_quaternion=q[n];pb.location=(0,0,0)
        if n in('hand.R','hand.L'):pb.scale=GRIP
    M=BD['hips'].matrix_local.to_3x3();rig.pose.bones['hips'].location=M.inverted()@V((0,p.get('dy',0),p['dz']))
rig.animation_data_create();ACTS={}
for name,keys,E in CLIPS:
    for f,k in keys:
        g,rd,wb=rodinfo(k);q,pos,_=solve(k)
        print(name,f,'grip',tuple(round(c,2) for c in g),'rod',tuple(round(c,2) for c in rd),'wristbend',round(wb),'elbowR',tuple(round(c,2) for c in pos['forearm.R']),'handL',tuple(round(c,2) for c in pos['hand.L']))
    rig.animation_data.action=None;act=bpy.data.actions.new(name);rig.animation_data.action=act;ACTS[name]=act
    for fr in range(1,keys[-1][0]+1):
        apply(at(keys,E,fr))
        for pb in rig.pose.bones:
            pb.keyframe_insert('rotation_quaternion',frame=fr)
            if pb.name=='hips':pb.keyframe_insert('location',frame=fr)
            if pb.name in('hand.R','hand.L'):pb.keyframe_insert('scale',frame=fr)
rig.animation_data.action=None
def add_props():
    # preview-only: a cheap rod with a reel in the right hand, a hand-line spool in the left; empties mark the line ends
    import bmesh
    rig.animation_data.action=ACTS['FishWaitRod'];sc.frame_set(1);bpy.context.view_layer.update()
    def mat(n,c,r=.6,met=0):
        m=bpy.data.materials.new(n);m.use_nodes=True;bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=r;bs.inputs['Metallic'].default_value=met;return m
    def tube(name,prof,mats,seg=8):
        me=bpy.data.meshes.new(name);bm=bmesh.new();rings=[]
        for x,r,mi in prof:rings.append(([bm.verts.new((x,r*math.cos(2*math.pi*i/seg),r*math.sin(2*math.pi*i/seg))) for i in range(seg)],mi))
        for (a_,_),(b_,mi) in zip(rings,rings[1:]):
            for i in range(seg):f=bm.faces.new((a_[i],a_[(i+1)%seg],b_[(i+1)%seg],b_[i]));f.material_index=mi;f.smooth=True
        bm.to_mesh(me);bm.free()
        for m in mats:me.materials.append(m)
        return me
    cork=mat('rod_cork',(.55,.42,.28),.9);blank=mat('rod_blank',(.08,.09,.1),.4);reelm=mat('reel',(.3,.31,.33),.35,.6);spoolm=mat('spool',(.45,.3,.16),.8);linem=mat('line_tan',(.7,.65,.5),.8)
    # rod: butt 0.30 behind the grip, 1.5 m in front of it, cork handle around the fist
    rod=tube('Prop_rod',[(-.30,.0,0),(-.30,.016,0),(.10,.014,0),(.12,.008,1),(.6,.006,1),(1.2,.004,1),(1.5,.0015,1)],[cork,blank])
    # reel: a small drum below the rod, just in front of the fist
    me=bpy.data.meshes.new('Prop_reel');bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=10,radius1=.032,radius2=.032,depth=.035,matrix=Matrix.Translation((.07,0,-.055))@Matrix.Rotation(math.pi/2,4,'Y'))
    bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation((.07,0,-.028))@Matrix.Diagonal((.012,.008,.04,1)));bm.to_mesh(me);bm.free();me.materials.append(reelm)
    spool=tube('Prop_spool',[(-.03,.0,0),(-.03,.035,0),(-.02,.035,0),(-.02,.026,1),(.02,.026,1),(.02,.035,0),(.03,.035,0),(.03,0,0)],[spoolm,linem],12)
    out=[]
    for nm,me,bone,local in(('Prop_rod',rod,'hand.R',None),('Prop_reel',me,'hand.R',None),('Prop_spool',spool,'hand.L',None)):
        o=bpy.data.objects.new(nm,me);sc.collection.objects.link(o);out.append((o,bone))
    for nm,bone,loc in(('RodTip','hand.R',(1.5,0,0)),('LineHand','hand.R',(0.02,0,0))):
        e=bpy.data.objects.new(nm,None);e.empty_display_size=.02;sc.collection.objects.link(e);out.append((e,bone,loc))
    for it in out:
        o,bone=it[0],it[1];loc=it[2] if len(it)>2 else (0,0,0)
        pb=rig.pose.bones[bone];HM=rig.matrix_world@pb.matrix;L=pb.bone.length
        o.parent=rig;o.parent_type='BONE';o.parent_bone=bone
        RM=V((1,0,0)).rotation_difference(ROD).to_matrix().to_4x4() if bone=='hand.R' else Matrix.Identity(4)
        o.matrix_world=HM@Matrix.Translation((0,L*.55,0))@RM@Matrix.Translation(loc)
        o['fish']=1
    rig.animation_data.action=None
def setup_render():
    for o in sc.objects:
        if o.type=='MESH' and (o.name.startswith('Hair_') or o.name.startswith('Beard_')):o.hide_render=o.name!='Hair_buzz'
    cam=sc.camera or bpy.data.objects['cam'];cam.data.type='ORTHO';sc.render.engine='CYCLES';sc.cycles.samples=8;sc.cycles.device='CPU'
    sc.view_settings.view_transform='Standard'
    w=sc.world or bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.25,.27,.32,1)
    def shoot(fn,ang,el=84,scale=2.4,ctr=V((0,-.4,1.2)),res=(300,340)):
        cam.data.ortho_scale=scale;sc.render.resolution_x,sc.render.resolution_y=res
        r=math.radians(ang-90);d=6;cam.location=(ctr.x+d*math.cos(r)*math.sin(math.radians(el)),ctr.y+d*math.sin(r)*math.sin(math.radians(el)),ctr.z+d*math.cos(math.radians(el)));cam.rotation_euler=(math.radians(el),0,r+math.pi/2)
        sc.render.filepath=fn;bpy.ops.render.render(write_still=True)
    return shoot
if MODE in('test','props'):add_props()
if MODE=='test':
    shoot=setup_render();FR=eval(sys.argv[-4]) if len(sys.argv)>4 and sys.argv[-4].startswith('{') else {'FishCastRod':(1,7,13,19,23,36),'FishCastLine':(12,24,30,46)}
    for nm,frs in FR.items():
        rig.animation_data.action=ACTS[nm]
        for o in sc.objects:
            if o.get('fish'):o.hide_render=(o.name=='Prop_spool')==('Rod' in nm)
        for fr in frs:
            sc.frame_set(fr)
            for ang in(0,90):shoot(OUT+'/%s_%02d_%d.png'%(nm,fr,ang),ang)
    sys.exit()
rig.animation_data.action=None
for name,_,_ in CLIPS:
    tr=rig.animation_data.nla_tracks.new();tr.name=name;tr.strips.new(name,1,ACTS[name])
print('TRACKS',[t.name for t in rig.animation_data.nla_tracks])
for x in sc.objects:x.select_set(x.type in('MESH','ARMATURE') or (MODE=='props' and x.type=='EMPTY' and x.get('fish')))
sc.render.fps=24
fn='/Marlowe player fishing.glb' if MODE=='export' else '/Marlowe fishing preview props.glb'
bpy.ops.export_scene.gltf(filepath=OUT+fn,use_selection=True,export_animations=True,export_animation_mode='NLA_TRACKS')
if MODE=='export':
    for pb in rig.pose.bones:pb.rotation_quaternion=(1,0,0,0);pb.location=(0,0,0);pb.scale=(1,1,1)
    bpy.ops.wm.save_as_mainfile(filepath=OUT+'/Marlowe player fishing.blend')
