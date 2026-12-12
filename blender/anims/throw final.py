# FINAL (Cam approved 12 Dec 2026: "good"). Do not change this throw unless Cam asks. Output action: "Throw", 26 frames at 24 fps, in place.
# Throw, 26 frames at 24 fps, in place. Exports Relaxed, Walk, Jog, Punch (from the punch glb blend) and Throw.
# Marlowe: overhand throw, keyed on the 23-bone player rig. In place; the game moves the character.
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
BOT=Matrix.Rotation(math.radians(-25),3,'Z')@V((-1,0,0))  # bottle bottom direction in the hand's frame (see add_props)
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
            put(n,aim(n,d,roll*(.4 if base=='upper_arm' else 1)))
            # upright bottle: turn the right wrist so the held bottle's bottom points straight up (Cam, round 6) (weight 'bup')
            w=p.get('bup',0)
            if n=='hand.R' and w>0:
                G0=G[n];cur=(G0@b.matrix_local.to_3x3()@BOT).normalized()
                put(n,Q((1,0,0,0)).slerp(cur.rotation_difference(V((0,0,1))),w).to_matrix()@G0)
            continue
        put(n,Gp@rel.get(n,I3))
    return q,pos
# Overhand throw (bottle, brick, spike, knife). Starts and ends in the relaxed stance; feet stay planted.
LANK=(.12,-.11,.1);RANK=(-.13,.13,.1)
START=dict(bup=1,dy=0,dz=-.02,hip=(-4,0),spine=(0,2),chest=(0,0),neck=(2,0),head=(2,-3),sh=(0,0),
    ankL=LANK,turnL=-2,pitchL=0,ankR=RANK,turnR=-14,pitchR=0,
    upL=(.34,-.06,-.94),foL=(.26,-.3,-.92),rollL=0,
    upR=(-.34,-.06,-.94),foR=(-.26,-.3,-.92),rollR=0)
def P(base,**k):d=dict(base);d.update(k);return d
# start like the approved punch: shoulders turn away, the right elbow draws back by his side with the fist level with it
PRE=P(START,dy=.03,dz=-.05,hip=(-12,0),spine=(-6,-1),chest=(-8,-2),neck=(8,0),head=(10,-2),sh=(3,-10),
    upR=(-.6,.25,-.6),foR=(.15,-.99,0),rollR=0,
    upL=(.28,-.5,-.82),foL=(.15,-.9,-.4))
# load: weight sinks back, shoulders turn away a little, the hand comes up beside the ear (elbow out to the side,
# not behind the shoulder line); the left hand comes up in front to aim
LOAD=P(START,bup=0,dy=.06,dz=-.085,hip=(-14,-2),spine=(-8,-4),chest=(-10,-3),neck=(10,2),head=(12,0),sh=(3,-10),
    upR=(-.72,.18,-.2),foR=(.35,0.865,0.361),rollR=0,
    upL=(.25,-.7,-.66),foL=(.1,-.99,.05))
# drive: hips open first, the elbow leads forward at head height, the hand still up
DRIVE=P(LOAD,dy=.0,dz=-.08,hip=(4,2),spine=(2,4),chest=(-2,4),neck=(-2,-1),head=(-2,-3),sh=(2,6),
    upR=(-.62,-.55,-.05),foR=(.12,.22,.97),
    upL=(.4,-.3,-.86),foL=(.35,-.6,-.7))
# release: arm whips through to point forward and a little up, chest turned through, back heel up
REL=P(DRIVE,dy=-.07,dz=-.06,hip=(14,6),spine=(8,10),chest=(10,8),neck=(-10,-10),head=(-10,-10),sh=(0,14),
    ankR=(-.13,.12,.16),turnR=2,pitchR=34,
    upR=(-.25,-.95,.12),foR=(-.06,-.97,-.05),rollR=40,
    upL=(.42,.05,-.9),foL=(.3,-.25,-.92))
# follow through: the arm keeps going down and across the body, body folds forward slightly
FOLLOW=P(REL,dy=-.09,dz=-.075,hip=(16,9),spine=(10,13),chest=(12,10),neck=(-12,-12),head=(-12,-14),sh=(0,10),
    ankR=(-.13,.12,.17),pitchR=38,
    upR=(.05,-.75,-.66),foR=(.35,-.45,-.82),rollR=20)
KEYS=[(1,START),(5,PRE),(9,LOAD),(12,DRIVE),(14,REL),(16,FOLLOW),(22,P(START,dy=-.01,dz=-.03)),(26,START)]
EASE={5:'io',9:'io',12:'in',14:'out',16:'out',22:'io',26:'io'}
def ease(t,k):return 1-(1-t)**3 if k=='out' else (t*t if k=='in' else t*t*(3-2*t))
def at(fr):
    for (f0,a),(f1,b) in zip(KEYS,KEYS[1:]):
        if f0<=fr<=f1:
            t=ease((fr-f0)/(f1-f0),EASE[f1])
            # aim vectors are blended as directions, everything else linearly
            return {k:(V(a[k]).normalized().lerp(V(b[k]).normalized(),t) if k[:2] in('up','fo') else lerp(a[k],b[k],t)) for k in a}
GRIP=(1.06,.8,1.06)  # the hand bone squashed along its length: the mitten reads as a closed fist
def apply(fr):
    p=at(fr);q,pos=solve(p)
    for n in ORDER:
        pb=rig.pose.bones[n];pb.rotation_mode='QUATERNION';pb.rotation_quaternion=q[n];pb.location=(0,0,0)
        if n=='hand.R':pb.scale=GRIP
    M=BD['hips'].matrix_local.to_3x3();rig.pose.bones['hips'].location=M.inverted()@V((0,p.get('dy',0),p['dz']))
    return pos
for f,k in KEYS:
    q,pos=solve(k);print('KEY',f,'fistL',tuple(round(c,3) for c in pos['hand.L']),'fistR',tuple(round(c,3) for c in pos['hand.R']),'ankR',tuple(round(c,3) for c in pos['foot.R']),'shR',tuple(round(c,3) for c in pos['upper_arm.R']),'elR',tuple(round(c,3) for c in pos['forearm.R']))
N=26
rig.animation_data_create();rig.animation_data.action=None
act=bpy.data.actions.new('Throw');rig.animation_data.action=act
for fr in range(1,N+1):
    apply(fr)
    for pb in rig.pose.bones:
        pb.keyframe_insert('rotation_quaternion',frame=fr)
        if pb.name=='hips':pb.keyframe_insert('location',frame=fr)
        if pb.name=='hand.R':pb.keyframe_insert('scale',frame=fr)
rig.animation_data.action=None

def add_props():
    # preview-only props held in the right fist (glass bottle, half brick), parented to hand.R so they follow the throw
    import bmesh
    rig.animation_data.action=act;sc.frame_set(1);bpy.context.view_layer.update()
    pb=rig.pose.bones['hand.R'];HM=rig.matrix_world@pb.matrix;L=pb.bone.length
    out=[]
    def mat(n,c,a=1):
        m=bpy.data.materials.new(n);m.use_nodes=True;bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=.35 if a<1 else .9
        if a<1:bs.inputs['Alpha'].default_value=a;m.blend_method='BLEND'
        return m
    # bottle: axis along the hand's local X (through the fist), neck in the grip, body out the little-finger side
    me=bpy.data.meshes.new('Prop_bottle');bm=bmesh.new()
    prof=[(0,.0),(.032,.0),(.034,.01),(.034,.13),(.028,.16),(.012,.18),(.011,.25),(.014,.255),(.0,.255)]
    seg=12;rings=[]
    for r,h in prof:rings.append([bm.verts.new((h-.215,r*math.cos(2*math.pi*i/seg),r*math.sin(2*math.pi*i/seg))) for i in range(seg)])
    for a_,b_ in zip(rings,rings[1:]):
        for i in range(seg):bm.faces.new((a_[i],a_[(i+1)%seg],b_[(i+1)%seg],b_[i]))
    bm.to_mesh(me);bm.free();me.materials.append(mat('glass_green',(.12,.32,.14),.8))
    for p in me.polygons:p.use_smooth=True
    ob=bpy.data.objects.new('Prop_bottle',me);sc.collection.objects.link(ob);out.append(ob)
    me2=bpy.data.meshes.new('Prop_brick');bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=(.11,.065,.1),verts=bm.verts);bm.to_mesh(me2);bm.free()
    me2.materials.append(mat('brick',(.42,.16,.1)))
    ob2=bpy.data.objects.new('Prop_brick',me2);sc.collection.objects.link(ob2);out.append(ob2)
    for o in out:
        o.parent=rig;o.parent_type='BONE';o.parent_bone='hand.R'
        # place in the hand's frame: 60% along the bone, slightly to the palm side
        o.matrix_world=HM@Matrix.Translation((PX,L*PY,PZ))@(Matrix.Rotation(math.radians(-25),4,'Z') if o.name=='Prop_bottle' else Matrix.Identity(4))
    rig.animation_data.action=None
    return out
PX,PY,PZ=0,.55,.0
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
if MODE in('test','props'):props=add_props()
if MODE=='props':
    shoot=setup_render();props[1].hide_render=True;rig.animation_data.action=act
    for fr in(1,3,5,7,9):
        sc.frame_set(fr)
        for ang in(0,90):shoot(OUT+'/p%02d_%d.png'%(fr,ang),ang,el=84,scale=1.1,ctr=V((-.2,-.1,1.25)),res=(320,400))
    rig.animation_data.action=None
    tr=rig.animation_data.nla_tracks.new();tr.name='Throw';tr.strips.new('Throw',1,act)
    for x in sc.objects:x.select_set(x.type in('MESH','ARMATURE'))
    bpy.ops.export_scene.gltf(filepath=OUT+'/Marlowe throw preview props.glb',use_selection=True,export_animations=True,export_animation_mode='NLA_TRACKS')
    sys.exit()
if MODE=='test':
    shoot=setup_render();rig.animation_data.action=act
    for fr in(5,7,9,12,14,16):
        sc.frame_set(fr)
        for ang in(0,90,-45):shoot(OUT+'/t%02d_%d.png'%(fr,ang),ang,el=84,scale=1.4,ctr=V((0,-.2,1.2)),res=(360,420))
    sys.exit()
if MODE=='render':
    shoot=setup_render();rig.animation_data.action=act
    for fr in(1,7,10,12,14,20):
        sc.frame_set(fr)
        for ang in(0,90,45,-60):shoot(OUT+'/f%02d_%d.png'%(fr,ang),ang)
    rig.animation_data.action=None
tr=rig.animation_data.nla_tracks.new();tr.name='Throw';tr.strips.new('Throw',1,act)
print('TRACKS',[t.name for t in rig.animation_data.nla_tracks])
for x in sc.objects:x.select_set(x.type in('MESH','ARMATURE'))
sc.render.fps=24
bpy.ops.export_scene.gltf(filepath=OUT+'/Marlowe player throw.glb',use_selection=True,export_animations=True,export_animation_mode='NLA_TRACKS')
for pb in rig.pose.bones:pb.rotation_quaternion=(1,0,0,0);pb.location=(0,0,0);pb.scale=(1,1,1)
bpy.ops.wm.save_as_mainfile(filepath=OUT+'/Marlowe player throw.blend')
