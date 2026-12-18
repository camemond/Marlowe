# Marlowe: compound bow hold and shot, PREVIEW (17 Dec 2026, Cam: "Do the animation", then "put bow in right hand and string in left").
# Keyed on the player rig with the FINAL slingshot's solver (copied, unchanged). Actions BowShot_<VAR> (46 frames at 24 fps, release at
# frame 26 like the slingshot) and Hold_bow_<VAR>. VAR A side-on and upright, B squarer hunter stance with soft knees.
# Usage: blender -b --factory-startup --python blender/run_bpy.py -- blender/anims/bow.py <animations.blend> <outdir> export|test   (env VAR=A|B)
import bpy,sys,math,os
from mathutils import Vector as V, Matrix, Quaternion as Q
SRC,OUT,MODE=sys.argv[-3],sys.argv[-2],sys.argv[-1]
BOWDIR=os.environ.get('BOWDIR',os.path.join(os.path.dirname(SRC),'preview','bow'))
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
    return q,pos,G
LANK=(.12,-.11,.1);RANK=(-.13,.13,.1)
# relaxed start: same body as the other FINAL clips' start; arm directions are turned into wrist targets + poles below
START=dict(dx=0,dy=0,dz=-.02,hip=(-4,0),spine=(0,2),chest=(0,0),neck=(2,0),head=(2,-3),sh=(0,0),
    ankL=LANK,turnL=-2,pitchL=0,ankR=RANK,turnR=-14,pitchR=0,rollL=0,rollR=0,hwL=0,hwR=0,hdL=(0,-1,0),hdR=(0,-1,0))
def armfix(p,upL=(.34,-.06,-.94),foL=(.26,-.3,-.92),upR=(-.34,-.06,-.94),foR=(-.26,-.3,-.92)):
    # find the shoulder positions for this body pose, then the wrist and elbow the relaxed arm directions give
    p=dict(p,wrL=(1,0,0),poleL=(0,1,0),wrR=(-1,0,0),poleR=(0,1,0));_,pos,_=solve(p)
    for S,up,fo in(('L',upL,foL),('R',upR,foR)):
        Sh=pos['upper_arm.'+S];K=Sh+V(up).normalized()*BD['upper_arm.'+S].length;W=K+V(fo).normalized()*BD['forearm.'+S].length
        u=(W-Sh).normalized();pl=(K-Sh)-u*(K-Sh).dot(u);p['wr'+S]=tuple(W);p['pole'+S]=tuple(pl.normalized())
    return p
START=armfix(START)
def P(base,**k):d=dict(base);d.update(k);return d
# ---- the bow shot (Cam, 17 Dec 2026: "put bow in right hand and string in left") ----
# Bow in the RIGHT fist, string drawn by the LEFT hand to the left corner of the jaw; the right shoulder turns toward the target (-Y).
# The bow hand keeps one fixed direction (hwR=1) in the hold and the shot, so the bow, fixed to hand.R, stays upright facing the target.
VAR=os.environ.get('VAR','A')
HDR=(.1,-1,.3)            # bow hand: fingers forward round the grip
DL={'A':.62,'B':.585}[os.environ.get('VAR','A')]   # draw: nock to arrow rest (B a little shorter, leaning in)
REST_Z=.068                # arrow rest above the fist centre
LH=BD['hand.L'].length;RH=BD['hand.R'].length
BODY={'A':dict(hip=(30,0),spine=(10,2),chest=(18,2),neck=(-22,4),head=(-34,4),dz=-.02),     # side-on, upright
      'B':dict(hip=(22,0),spine=(10,8),chest=(18,8),neck=(-18,0),head=(-28,0),dz=-.06)}[VAR]  # hunter: squarer, knees soft, leaning in
ANCH=V(tuple(float(x) for x in os.environ.get('ANCH','.045,-.07,.045').split(',')))       # jaw corner from the head bone, head's own frame
HOLD=armfix(P(START,dz=-.02))
_,pos0,_=solve(HOLD);shR=pos0['upper_arm.R']
HOLD=P(HOLD,wrR=tuple(shR+V((-.03,-.27,-.33))),poleR=(-.4,.2,-1),hdR=HDR,hwR=1,rollR=0)
def shot_pose(extra=0):
    p=P(HOLD,**BODY);_,pos,G=solve(p)
    A=pos['head']+G['head']@ANCH                      # anchor (left jaw corner)
    rest=A+V((0,-DL,0));fist=rest-V((0,0,REST_Z))
    hd=V(HDR).normalized();wr=fist-hd*(RH*.55)
    p.update(wrR=tuple(wr),poleR=(-.5,.1,-1),hdR=HDR,hwR=1,
             wrL=tuple(A-V((-.45,-.85,-.1)).normalized()*(LH*.7)+V((0,extra,0))),poleL=(.6,.7,0),hdL=(-.45,-.85,-.1),hwL=1,rollL=0)
    return p,A,fist,pos
AIM,ANC,FIST,_=shot_pose()
_,posA,_=solve(AIM)
print('REACH R',round((V(AIM['wrR'])-posA['upper_arm.R']).length,3),'max',round(BD['upper_arm.R'].length+BD['forearm.R'].length,3),'got',tuple(round(c,3) for c in posA['hand.R']),'want',tuple(round(c,3) for c in AIM['wrR']))
print('SH',tuple(round(c,3) for c in posA['upper_arm.R']),tuple(round(c,3) for c in posA['upper_arm.L']));print('ANCHOR',tuple(round(c,3) for c in ANC),'head',tuple(round(c,3) for c in posA['head']),'handL',tuple(round(c,3) for c in posA['hand.L']))
STR0=FIST+V((0,.141,REST_Z))                           # string at rest at the nocking height
RAISE=P(AIM,**{k:lerp(HOLD[k],AIM[k],.5) for k in('hip','spine','chest','neck','head','dz')})
RAISE.update(wrL=tuple(STR0-V((-.45,-.85,-.1)).normalized()*(LH*.7)),poleL=(.6,.3,-.6))
NOCK=dict(AIM);NOCK.update(wrL=tuple(STR0-V((-.45,-.85,-.1)).normalized()*(LH*.7)),poleL=(.6,.4,-.3))
REL=P(AIM,wrL=tuple(V(AIM['wrL'])+V((.05,.08,.0))),hdL=(-.2,-.9,.2),hwL=.6,wrR=tuple(V(AIM['wrR'])+V((0,-.012,.01))))
SETTLE=P(REL,wrL=tuple(V(AIM['wrL'])+V((.07,.06,-.08))),wrR=tuple(V(AIM['wrR'])+V((0,0,-.03))))
LOWER=P(RAISE,wrL=tuple(V(HOLD['wrL'])+V((0,-.05,.1))),poleL=HOLD['poleL'],hdL=HOLD['hdL'],hwL=0)
KEYS=[(1,HOLD),(8,RAISE),(11,NOCK),(20,AIM),(26,AIM),(28,REL),(31,P(REL,wrL=tuple(V(REL['wrL'])+V((.01,.02,.01))))),(36,SETTLE),(41,LOWER),(46,HOLD)]
EASE={8:'io',11:'io',20:'io',26:'io',28:'out',31:'out',36:'io',41:'io',46:'io'}
FIST_S=(1.08,.72,1.08);PINCH=(1.05,.82,1.05);OPEN=(1,1,1)
HS={1:(OPEN,FIST_S),8:(OPEN,FIST_S),11:(PINCH,FIST_S),20:(PINCH,FIST_S),26:(PINCH,FIST_S),28:(OPEN,FIST_S),31:(OPEN,FIST_S),36:(OPEN,FIST_S),41:(OPEN,FIST_S),46:(OPEN,FIST_S)}
def ease(t,k):return 1-(1-t)**3 if k=='out' else (t*t if k=='in' else t*t*(3-2*t))
def at(fr):
    for (f0,a),(f1,b) in zip(KEYS,KEYS[1:]):
        if f0<=fr<=f1:
            t=ease((fr-f0)/(f1-f0),EASE[f1]);p={k:lerp(a[k],b[k],t) for k in a}
            return p,tuple(lerp(x,y,t) for x,y in zip(HS[f0],HS[f1]))
def apply(p,hs):
    q,pos,_=solve(p)
    for n in ORDER:
        pb=rig.pose.bones[n];pb.rotation_mode='QUATERNION';pb.rotation_quaternion=q[n];pb.location=(0,0,0)
    rig.pose.bones['hand.L'].scale=hs[0];rig.pose.bones['hand.R'].scale=hs[1]
    M=BD['hips'].matrix_local.to_3x3();rig.pose.bones['hips'].location=M.inverted()@V((p.get('dx',0),p.get('dy',0),p['dz']))
def key_all(fr):
    for pb in rig.pose.bones:
        pb.keyframe_insert('rotation_quaternion',frame=fr);pb.keyframe_insert('location',frame=fr);pb.keyframe_insert('scale',frame=fr)
rig.animation_data_create();rig.animation_data.action=None
act=bpy.data.actions.new('BowShot_'+VAR);rig.animation_data.action=act
for fr in range(1,47):apply(*at(fr));key_all(fr)
hold=bpy.data.actions.new('Hold_bow_'+VAR);rig.animation_data.action=hold
for fr in(1,2):apply(HOLD,HS[1]);key_all(fr)
rig.animation_data.action=None
def add_props():
    # bow C (fewer triangles, painted) with its string taken off (the page draws the string), fixed to hand.R: upright and facing the
    # target at the aim; empties for the string ends, the arrow rest and the left hand's pinch. The arrow comes separately.
    import bmesh
    for f in('tool_bow_c_lo.glb','tool_arrow_lo.glb'):
        before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=os.path.join(BOWDIR,f))
        for o in set(bpy.data.objects)-before:
            if o.type=='MESH':o.name='Bow_c' if 'bow' in f else 'Arrow_goose'
    bow=bpy.data.objects['Bow_c'];arw=bpy.data.objects['Arrow_goose']
    for o in(bow,arw):
        if o.parent:mw=o.matrix_world.copy();o.parent=None;o.matrix_world=mw
    bm=bmesh.new();bm.from_mesh(bow.data);mi=[i for i,m in enumerate(bow.data.materials) if 'string' in m.name]
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index in mi and all(v.co.x>.13 or True for v in f.verts) and min(v.co.x for v in f.verts)>.13],context='FACES')
    bm.to_mesh(bow.data);bm.free()
    rig.animation_data.action=act;sc.frame_set(20);bpy.context.view_layer.update()
    pbR=rig.pose.bones['hand.R'];HR=rig.matrix_world@pbR.matrix;C=HR@V((0,pbR.bone.length*.55,0))
    Wm=Matrix.Translation(C)@Matrix.Rotation(math.pi/2,4,'Z')                     # bow +X (string side) -> world +Y (the archer)
    bow.matrix_world=Wm;bow.parent=rig;bow.parent_type='BONE';bow.parent_bone='hand.R';bow.matrix_world=Wm
    out=[bow,arw]
    for nm,loc in(('BW_top',(.141,0,.392)),('BW_bot',(.141,0,-.392)),('BW_rest',(-.004,0,REST_Z))):
        e=bpy.data.objects.new(nm,None);sc.collection.objects.link(e);e.parent=bow;e.matrix_world=Wm@Matrix.Translation(loc);out.append(e)
    pbL=rig.pose.bones['hand.L'];HL=rig.matrix_world@pbL.matrix
    e=bpy.data.objects.new('BW_pinch',None);sc.collection.objects.link(e);e.parent=rig;e.parent_type='BONE';e.parent_bone='hand.L'
    e.matrix_world=HL@Matrix.Translation((0,pbL.bone.length*.7,0));out.append(e)
    print('PROP fist',tuple(round(c,3) for c in C),'pinch',tuple(round(c,3) for c in e.matrix_world.translation),'anchor',tuple(round(c,3) for c in ANC))
    arw.location=(0,0,-5)
    rig.animation_data.action=None
    return out
if MODE=='test':
    props=add_props();rig.animation_data.action=act
    for o in sc.objects:
        if o.type=='MESH' and (o.name.startswith('Hair_') or o.name.startswith('Beard_')):o.hide_render=o.name!='Hair_buzz'
    cam=sc.camera or bpy.data.objects['cam'];cam.data.type='ORTHO';sc.render.engine='BLENDER_EEVEE';sc.view_settings.view_transform='Standard'
    w=sc.world or bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.25,.27,.32,1)
    def shoot(fn,ang,el=86,scale=2.2,ctr=V((0,-.2,1.0)),res=(300,400)):
        cam.data.ortho_scale=scale;sc.render.resolution_x,sc.render.resolution_y=res
        r=math.radians(ang-90);d=6;cam.location=(ctr.x+d*math.cos(r)*math.sin(math.radians(el)),ctr.y+d*math.sin(r)*math.sin(math.radians(el)),ctr.z+d*math.cos(math.radians(el)));cam.rotation_euler=(math.radians(el),0,r+math.pi/2)
        sc.render.filepath=fn;bpy.ops.render.render(write_still=True)
    for fr in tuple(int(x) for x in os.environ.get('KF','1,11,20,28').split(',')):
        sc.frame_set(fr)
        for ang in(0,90,180):shoot(OUT+'/b%s%02d_%d.png'%(VAR,fr,ang),ang)
    sys.exit()
if MODE=='game':
    # Cam picked B (17 Dec 2026). Save BowShot + Hold_bow into the animations blend, then put Held_cbow (bow C, fewer triangles,
    # painted, its string taken off), the string ends, the arrow rest, the left hand's pinch and the arrow into the held items blend.
    import bmesh
    for a,n in((act,'BowShot'),(hold,'Hold_bow')):
        old=bpy.data.actions.get(n)
        if old and old is not a:bpy.data.actions.remove(old)
        a.name=n;a.use_fake_user=True
    bpy.ops.wm.save_mainfile();print('saved',SRC)
    def unscaled(M):l,r,_=M.decompose();return Matrix.Translation(l)@r.to_matrix().to_4x4()
    rig.animation_data.action=act;sc.frame_set(20);bpy.context.view_layer.update()
    pbR=rig.pose.bones['hand.R'];HR=unscaled(rig.matrix_world@pbR.matrix);C=HR@V((0,pbR.bone.length*.55,0))
    W=Matrix.Translation(C)@Matrix.Rotation(math.pi/2,4,'Z');GR=HR.inverted()
    pbL=rig.pose.bones['hand.L'];HL=unscaled(rig.matrix_world@pbL.matrix);PL=HL@Matrix.Translation((0,pbL.bone.length*.7,0))
    G={'Held_cbow':('hand.R',GR@W),'Held_cbow_top':('hand.R',GR@W@Matrix.Translation((.141,0,.392))),'Held_cbow_bot':('hand.R',GR@W@Matrix.Translation((.141,0,-.392))),
       'Held_cbow_rest':('hand.R',GR@W@Matrix.Translation((-.004,0,REST_Z))),'Held_lpinch':('hand.L',HL.inverted()@PL)}
    HB=os.path.join(os.path.dirname(SRC),'Marlowe held items.blend')
    bpy.ops.wm.open_mainfile(filepath=HB)
    for n in list(G)+['Held_garrows']:
        o=bpy.data.objects.get(n)
        if o:bpy.data.objects.remove(o)
    for f,n in(('tool_bow_c_lo.glb','Held_cbow'),('tool_arrow_lo.glb','Held_garrows')):
        before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=os.path.join(BOWDIR,f))
        new=set(bpy.data.objects)-before;m=[o for o in new if o.type=='MESH'][0]
        mw=m.matrix_world.copy();m.parent=None;m.matrix_world=mw
        for o in new:
            if o is not m:bpy.data.objects.remove(o)
        m.data.transform(m.matrix_world);m.matrix_world=Matrix.Identity(4);m.name=m.data.name=n
    bow=bpy.data.objects['Held_cbow'];bm=bmesh.new();bm.from_mesh(bow.data);mi=[i for i,m in enumerate(bow.data.materials) if 'string' in m.name]
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index in mi and min(v.co.x for v in f.verts)>.13],context='FACES');bm.to_mesh(bow.data);bm.free()
    for n,(bone,M) in G.items():
        o=bpy.data.objects.get(n) or bpy.data.objects.new(n,None)
        if o.name not in bpy.context.scene.collection.objects:bpy.context.scene.collection.objects.link(o)
        if o.type=='EMPTY':o.empty_display_size=.02
        o['bone']=bone;o['grip']=[M[i][j] for i in range(4) for j in range(4)]
    print('Held_cbow',len(bow.data.polygons),'tris; arrow',len(bpy.data.objects['Held_garrows'].data.polygons))
    bpy.ops.wm.save_mainfile();print('saved',HB);sys.exit()
for a in(act,hold):
    tr=rig.animation_data.nla_tracks.new();tr.name=a.name;tr.strips.new(a.name,1,a)
sc.render.fps=24
props=add_props()
for x in sc.objects:x.select_set(x.type in('MESH','ARMATURE') or x in props)
bpy.ops.export_scene.gltf(filepath=OUT+'/Marlowe bow preview %s.glb'%VAR,use_selection=True,export_animations=True,export_animation_mode='NLA_TRACKS')
