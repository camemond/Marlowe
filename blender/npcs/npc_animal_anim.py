# Run from npc_animals.py in 'anim' mode (mesh 'ob' and the skeleton points D already exist).
# Builds the rig from the same skeleton points, automatic weights, keys Idle/Walk/Attack/Hit/Die, exports glb + test frames.
from mathutils import Quaternion as Q
sc.render.fps=24
SP=[V(p[:3]) for p in D['spine']];h,c=D['hip_i'],D['chest_i'];n=len(SP)
arm=bpy.data.armatures.new('rig');rig=bpy.data.objects.new(ob.name+'_rig',arm);sc.collection.objects.link(rig)
bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=rig;rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT');E=arm.edit_bones
def eb(name,a,b,par=None,conn=False):
    e=E.new(name);e.head=a;e.tail=b;e.roll=0
    if par:e.parent=E[par];e.use_connect=conn
    return e
eb('hips',SP[h],SP[h+1]);eb('spine',SP[h+1],SP[c],'hips',True);eb('neck',SP[c],SP[c+1],'spine',True);eb('head',SP[c+1],SP[n-1],'neck',True)
prev='hips';k=1;a=SP[h]
for i in range(h-1,-1,-1):
    nm='tail.%d'%k;eb(nm,a,SP[i],prev,prev!='hips');prev=nm;a=SP[i];k+=1
NT=k-1
for s,sd in((1,'L'),(-1,'R')):
    hp=[V((x*s,y,z)) for x,y,z,_,_ in D['hind']];fp=[V((x*s,y,z)) for x,y,z,_,_ in D['front']]
    eb('thigh.'+sd,hp[0],hp[1],'hips');eb('shin.'+sd,hp[1],hp[2],'thigh.'+sd,True);eb('foot.'+sd,hp[2],hp[3],'shin.'+sd,True)
    eb('upper.'+sd,fp[0],fp[1],'spine');eb('lower.'+sd,fp[1],fp[2],'upper.'+sd,True)
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);rig.select_set(True);bpy.context.view_layer.objects.active=rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
print('GROUPS',len(ob.vertex_groups),'unweighted',sum(1 for v in ob.data.vertices if not v.groups))
for b in rig.pose.bones:b.rotation_mode='QUATERNION'
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
RQ={b.name:b.bone.matrix_local.to_quaternion() for b in rig.pose.bones}
HM=rig.data.bones['hips'].matrix_local.to_3x3().inverted()
def key(act,fr,R,loc=V()):
    rig.animation_data.action=act
    for b in rig.pose.bones:
        q=Q()
        for ax,d in R.get(b.name,[]):q=(RQ[b.name].inverted()@Q(ax,math.radians(d))@RQ[b.name])@q
        b.rotation_quaternion=q;b.location=V()
        if b.name=='hips':b.location=HM@loc
        b.keyframe_insert('rotation_quaternion',frame=fr)
        if b.name=='hips':b.keyframe_insert('location',frame=fr)
rig.animation_data_create()
CO=KEY=='coon';SZ=.28 if CO else .1   # body height scale for offsets
TAILS=['tail.%d'%i for i in range(1,NT+1)]
def tailwave(t,amp,up=0,ph=0):
    return {nm:[(Z,amp*math.sin(t-i*.9+ph)),(X,up)] for i,nm in enumerate(TAILS)}
def legs(sw,lf):
    # sw: dict leg->swing deg (+ back), lf: dict leg->lift 0..1
    R={}
    for sd in'LR':
        R['thigh.'+sd]=[(X,sw['H'+sd])];R['shin.'+sd]=[(X,-28*lf['H'+sd])];R['foot.'+sd]=[(X,45*lf['H'+sd])]
        R['upper.'+sd]=[(X,sw['F'+sd])];R['lower.'+sd]=[(X,40*lf['F'+sd])]
    return R
def M(*ds):
    o={}
    for d in ds:
        for k2,v in d.items():o.setdefault(k2,[]).extend(v)
    return o
ZERO={'HL':0,'HR':0,'FL':0,'FR':0}
# Idle 48 f loop: breathing, sniffing (rat) / looking about (raccoon), slow tail sway
IDLE=bpy.data.actions.new('Idle')
for f in range(1,49):
    t=(f-1)/48*2*math.pi;b=math.sin(t)
    sn=(math.sin(t*6)*.5+.5)*max(0,math.sin(t*.5))**3 if not CO else 0
    look=math.sin(t)*14 if CO else math.sin(t+1)*8
    R=M({'spine':[(X,-1.5*b)],'neck':[(X,-4*sn-2*b),(Z,look*.4)],'head':[(X,-6*sn+1.5*b),(Z,look*.6)]},tailwave(t,6,0),legs(ZERO,ZERO))
    key(IDLE,f,R,V((0,0,.004*SZ/.1*b*.5)))
# Walk: trot in place, diagonal pairs (front left with hind right)
WALK=bpy.data.actions.new('Walk');NW=24 if CO else 16;A=26 if CO else 30
for f in range(1,NW+2):
    t=(f-1)/NW*2*math.pi
    def leg(ph):
        s=math.sin(t+ph);lift=max(0,math.cos(t+ph))   # swing forward while cos>0 -> lift
        return -A*s,lift
    sw={};lf={}
    for nm,ph in(('FL',0),('HR',0),('FR',math.pi),('HL',math.pi)):
        a_,l_=leg(ph);sw[nm]=a_*(1.15 if nm[0]=='F' else 1);lf[nm]=l_
    bob=abs(math.sin(t))
    R=M({'spine':[(Z,3*math.sin(t))],'hips':[(Z,-3*math.sin(t)),(Y,2*math.sin(t))],'neck':[(X,2*math.sin(2*t))],'head':[(X,-2*math.sin(2*t))]},tailwave(t,10,-1),legs(sw,lf))
    key(WALK,f,R,V((0,0,.012*SZ/.1*(bob-.5)*.6)))
# Attack: gather back, lunge forward; rat bites, raccoon swipes with its right paw
ATK=bpy.data.actions.new('Attack')
if not CO:
    seq=[(1,0,0,0),(4,1,0,0),(7,0,1,0),(8,0,1,1),(10,0,.8,.3),(14,0,0,0)]
    for f,g,l,bite in seq:
        R=M({'hips':[(X,6*g-4*l)],'spine':[(X,-6*g+4*l)],'neck':[(X,10*g-14*l)],'head':[(X,-14*g-10*l+22*bite)]},tailwave(0,0,5*g-2*l),
            legs({'HL':-14*g+18*l,'HR':-14*g+18*l,'FL':10*g-38*l,'FR':10*g-34*l},{'HL':0,'HR':0,'FL':.5*l,'FR':.5*l}))
        key(ATK,f,R,V((0,.03*g-.05*l,-.01*g+.005*l)))
else:
    seq=[(1,0,0,0),(5,1,0,0),(9,0,1,0),(11,0,1,1),(14,0,.6,.4),(18,0,0,0)]
    for f,g,l,sw_ in seq:
        R=M({'hips':[(X,5*g-3*l)],'spine':[(X,-7*g+5*l),(Z,-6*l)],'neck':[(X,8*g-10*l)],'head':[(X,-10*g-6*l),(Z,8*l)]},tailwave(0,0,4*g),
            legs({'HL':-10*g+14*l,'HR':-10*g+14*l,'FL':8*g-10*l,'FR':10*g-95*l+70*sw_},{'HL':0,'HR':0,'FL':.2*l,'FR':.9*l-.5*sw_}))
        R['upper.R']=R['upper.R']+[(Y,-25*l)]
        key(ATK,f,R,V((0,.05*g-.09*l,-.02*g+.02*l)))
# Hit: flinch back and away, tail flicks up
HIT=bpy.data.actions.new('Hit')
for f,k in((1,0),(3,1),(5,.8),(8,.4),(12,0)):
    R=M({'hips':[(X,-5*k)],'spine':[(X,4*k),(Z,8*k)],'neck':[(X,-14*k),(Z,10*k)],'head':[(X,-12*k),(Y,10*k)]},tailwave(0,0,7*k),
        legs({'HL':6*k,'HR':6*k,'FL':-12*k,'FR':-16*k},{'HL':0,'HR':0,'FL':.3*k,'FR':.3*k}))
    key(HIT,f,R,V((0,.035*k*(2.4 if CO else 1),.004*k)))
# Die: legs give, it slumps and rolls onto its right side, stays down (play once, clamp)
DIE=bpy.data.actions.new('Die')
H0=SP[h].z
LIE=(D['spine'][h+1][3])   # half width of the body: its height once on its side
for f,k1,k2,k3 in((1,0,0,0),(4,1,0,0),(9,1,1,0),(15,1,1,1),(18,1,1,1.06),(22,1,1,1),(30,1,1,1)):
    roll=-88*k3
    R=M({'hips':[(Y,roll*(1.06 if k3>1 else 1)/ (1.06 if k3>1 else 1)),(X,4*k2)],'spine':[(X,-3*k2)],'neck':[(X,8*k1-30*k3)],'head':[(X,10*k1-18*k3),(Z,-10*k3)]},
        tailwave(0,0,1*k3),
        legs({'HL':-15*k3,'HR':-10*k3,'FL':-25*k3,'FR':-15*k3},{'HL':.4*k2,'HR':.4*k2,'FL':.6*k2,'FR':.6*k2}))
    dz=-(H0-LIE*1.0)*k3-(H0*.15)*k2*(1-k3)-.012*k1*(1-k2)
    key(DIE,f,R,V((0,0,dz+(.006*SZ/.1 if f==18 else 0))))
rig.animation_data.action=None
for b in rig.pose.bones:b.rotation_quaternion=Q();b.location=V()
if KEY=='srat':rig.scale=(1.35,)*3
# test frames + lowest point check
TD=OUT+'/test_'+KEY;import os;os.makedirs(TD,exist_ok=True)
dg=bpy.context.evaluated_depsgraph_get()
def low():
    e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());me2=e.to_mesh();z=min((e.matrix_world@v.co).z for v in me2.vertices);e.to_mesh_clear();return z
bpy.ops.object.light_add(type='SUN');s=bpy.context.object;s.data.energy=3.0;s.rotation_euler=(math.radians(50),0,math.radians(30))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.25,.27,.32,1)
bpy.ops.mesh.primitive_plane_add(size=20);fl=bpy.context.object
cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=(1.1 if CO else .75)*(1.35 if KEY=='srat' else 1);co=bpy.data.objects.new('cam',cam);sc.collection.objects.link(co);sc.camera=co
sc.render.engine='CYCLES';sc.cycles.samples=6;sc.cycles.device='CPU';sc.view_settings.view_transform='Standard';sc.render.resolution_x,sc.render.resolution_y=300,240
TF={'Idle':(1,25),'Walk':(1,NW//4+1,NW//2+1,3*NW//4+1),'Attack':(1,5 if CO else 4,11 if CO else 8),'Hit':(1,3,8),'Die':(1,9,15,30)}
for act in(IDLE,WALK,ATK,HIT,DIE):
    rig.animation_data.action=act
    for fr in TF[act.name]:
        sc.frame_set(fr);print('LOW',act.name,fr,round(low(),3))
        if MODE2=='test':
            for ang in(90,30):
                r=math.radians(ang-90);d=4;el=78;cz=.12*(2.2 if CO else 1)
                co.location=(d*math.cos(r)*math.sin(math.radians(el)),d*math.sin(r)*math.sin(math.radians(el)),cz+d*math.cos(math.radians(el)));co.rotation_euler=(math.radians(el),0,r+math.pi/2)
                sc.render.filepath=TD+'/%s_%02d_%d.png'%(act.name,fr,ang);bpy.ops.render.render(write_still=True)
rig.animation_data.action=None
bpy.data.objects.remove(fl)
ad=rig.animation_data
for act in(IDLE,WALK,ATK,HIT,DIE):
    t=ad.nla_tracks.new();t.name=act.name;t.strips.new(act.name,1,act);t.mute=True
bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);rig.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT+'/npc_%s.glb'%KEY,use_selection=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True)
print('EXPORTED',KEY,sum(len(p.vertices)-2 for p in ob.data.polygons))
