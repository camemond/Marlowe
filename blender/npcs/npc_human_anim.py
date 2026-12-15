# Animate a human NPC built by npc_humans.py (blend mode) and export its glb.
# Idle and Hit are new; Walk, Punch (exported as Attack) and Die are the player's approved clips, unchanged.
# python3 -I npc_human_anim.py <npc blend> <Marlowe player animations.blend> <out glb> [<test dir>]
import bpy,sys,math
from mathutils import Quaternion as Q,Vector as V
A=sys.argv[1:];NB,AB,OUTG=A[0],A[1],A[2];TEST=A[3] if len(A)>3 else None
bpy.ops.wm.open_mainfile(filepath=NB);sc=bpy.context.scene;sc.render.fps=24
rig=bpy.data.objects['Marlowe_rig']
import os
# env ATK: the player's clip used as the Attack (default Punch; the brute swings his crowbar: Swing). env HOLD: a Hold_ clip whose
# right arm the NPC keeps in Idle, Walk and Hit (the brute carries the crowbar like the player carries the bat: Hold_bat).
ATK=os.environ.get('ATK','Punch');HOLD=os.environ.get('HOLD')
with bpy.data.libraries.load(AB) as (src,dst):dst.actions=[ATK,'Die']+([HOLD] if HOLD else [])
P=bpy.data.actions[ATK];P.name='Attack';DIE=bpy.data.actions['Die']
REL=bpy.data.actions['Relaxed']
rig.animation_data.action=REL;sc.frame_set(1)
Q0={b.name:b.rotation_quaternion.copy() for b in rig.pose.bones}
RARM=('shoulder.R','upper_arm.R','forearm.R','hand.R')
if HOLD:
    rig.animation_data.action=bpy.data.actions[HOLD];sc.frame_set(1)
    for n in RARM:Q0[n]=rig.pose.bones[n].rotation_quaternion.copy()
    rig.animation_data.action=REL;sc.frame_set(1)
L0={b.name:b.location.copy() for b in rig.pose.bones}
S0={b.name:b.scale.copy() for b in rig.pose.bones}
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
def conj(n,ax,deg):
    r=rig.data.bones[n].matrix_local.to_quaternion();return r.inverted()@Q(ax,math.radians(deg))@r
def key(act,fr,R={},loc=V()):
    rig.animation_data.action=act
    for b in rig.pose.bones:
        q=Q0[b.name].copy()
        for ax,d in R.get(b.name,[]):q=conj(b.name,ax,d)@q
        b.rotation_quaternion=q;b.location=L0[b.name];b.scale=S0[b.name]
        if b.name=='hips':b.location=L0['hips']+rig.data.bones['hips'].matrix_local.to_3x3().inverted()@loc
        b.keyframe_insert('rotation_quaternion',frame=fr)
        if b.name=='hips':b.keyframe_insert('location',frame=fr)
        if b.name.startswith('hand.'):b.keyframe_insert('scale',frame=fr)
def lerp(a,b,t):return a+(b-a)*t
# Idle: 48 f loop, breathing and a slow small weight shift through the chest and head
IDLE=bpy.data.actions.new('Idle')
for f in range(1,49,2):
    t=(f-1)/48*2*math.pi;b=math.sin(t);w=math.sin(t*.5+.6)
    key(IDLE,f,{'spine':[(X,-.6*b)],'chest':[(X,-1.4*b),(Y,.8*w)],'neck':[(X,.6*b)],'head':[(X,.9*b),(Z,1.5*w)],
                 'shoulder.L':[(Y,-1.2*b)],'shoulder.R':[(Y,1.2*b)],'upper_arm.L':[(Y,-1*b)],'upper_arm.R':[(Y,1*b)]},V((0,0,.003*b)))
key(IDLE,49,{})
# Hit: 16 f, snaps back from a blow to the face, steps back a little, recovers
HIT=bpy.data.actions.new('Hit')
def hitpose(k,turn=1):
    return {'spine':[(X,-4*k)],'chest':[(X,-8*k),(Z,6*k*turn)],'neck':[(X,-4*k)],'head':[(X,-9*k),(Z,16*k*turn),(Y,-5*k*turn)],
            'upper_arm.L':[(Y,-5*k),(X,-12*k)],'upper_arm.R':[(Y,5*k),(X,-12*k)],'forearm.L':[(X,-22*k)],'forearm.R':[(X,-22*k)],
            'thigh.L':[(X,4*k)],'thigh.R':[(X,4*k)],'shin.L':[(X,-6*k)],'shin.R':[(X,-6*k)]}
for f,k,l in((1,0,0),(3,1,.035),(5,.85,.045),(8,.45,.03),(12,.12,.01),(16,0,0)):key(HIT,f,hitpose(k),V((0,l,-.012*k)))
rig.animation_data.action=None
for b in rig.pose.bones:b.rotation_quaternion=Q0[b.name];b.location=L0[b.name];b.scale=S0[b.name]
if TEST:
    import os
    for o in list(sc.objects):
        if o.type=='LIGHT':bpy.data.objects.remove(o)
    bpy.ops.object.light_add(type='SUN');s=bpy.context.object;s.data.energy=3.0;s.rotation_euler=(math.radians(50),0,math.radians(30))
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.25,.27,.32,1)
    cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=2.3;co=bpy.data.objects.new('cam3',cam);sc.collection.objects.link(co);sc.camera=co
    sc.render.engine='CYCLES';sc.cycles.samples=6;sc.cycles.device='CPU';sc.view_settings.view_transform='Standard';sc.render.resolution_x,sc.render.resolution_y=300,360
    for act,frs in((HIT,(1,3,5,8)),(IDLE,(1,13,25)),(DIE,(1,20,60)),(P,(1,8))):
        rig.animation_data.action=act
        for fr in frs:
            sc.frame_set(fr)
            for ang in(0,90):
                r=math.radians(ang-90);d=6;co.location=(d*math.cos(r),d*math.sin(r),.95);co.rotation_euler=(math.radians(90),0,r+math.pi/2)
                sc.render.filepath=TEST+'/%s_%02d_%d.png'%(act.name,fr,ang);bpy.ops.render.render(write_still=True)
    rig.animation_data.action=None
# NLA tracks -> glb
WALK=bpy.data.actions['Walk']
if HOLD:   # the walk keeps the carrying right arm still
    W0=WALK;W0.name='Walk_src';WALK=W0.copy();WALK.name='Walk'
    bags=[cb for ly in WALK.layers for st in ly.strips for cb in st.channelbags] if not hasattr(WALK,'fcurves') else [WALK]
    for cb in bags:
        for fc in list(cb.fcurves):
            if any(fc.data_path=='pose.bones["%s"].rotation_quaternion'%n for n in RARM):cb.fcurves.remove(fc)
    rig.animation_data.action=WALK
    for n in RARM:
        b=rig.pose.bones[n];b.rotation_quaternion=Q0[n]
        for fr in (int(WALK.frame_range[0]),int(WALK.frame_range[1])):b.keyframe_insert('rotation_quaternion',frame=fr)
    rig.animation_data.action=None
ad=rig.animation_data
for t in list(ad.nla_tracks):ad.nla_tracks.remove(t)
for act in(IDLE,WALK,P,HIT,DIE):
    t=ad.nla_tracks.new();t.name=act.name;t.strips.new(act.name,int(act.frame_range[0]),act);t.mute=True
for o in sc.objects:o.select_set(o.type in('MESH','ARMATURE') and (o.type=='ARMATURE' or o.parent==rig))
for o in list(sc.objects):
    if o.type in('CAMERA','LIGHT'):pass
bpy.ops.export_scene.gltf(filepath=OUTG,use_selection=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_frame_range=False)
print('EXPORTED',OUTG,[t.name for t in ad.nla_tracks])
