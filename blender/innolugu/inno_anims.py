# Innolugu's own animations (18 Dec 2026, Cam: "come up with a unique melee animation for him", "when he hits 80% and phases
# he should walk to his server racks and his animation should be him tapping random buttons while turning his head to look
# at you"; a PREVIEW until Cam picks). Designed by Claude, no reference. Same solver and relaxed stance as blender/anims/sit.py.
#   Inno_MeleeA (24 f): backhand. The right hand crosses to the left shoulder, then sweeps out across your face.
#   Inno_MeleeB (24 f): elbow. Turns away, then whips the right elbow round at head height.
#   Inno_MeleeC (28 f): two-handed smash. Hands clasped over his head, brought straight down.
#   Inno_RackLoop (121 f, loop): facing the rack, tapping keys at scattered spots with either hand (looks random; 10 taps).
#                                The head turn to look at you is done by the page (it knows where you are), not keyed here.
#   Inno_RackPress (30 f): the cybernetics / ranged wind-up: lifts the right hand and slams one key, holds it, back to typing.
# The rack clips are keyed in place with the rack face 0.46 m in front of him (wrists at -.42); the page moves him the rest
# of the way to the rack.
# Usage: python3 -I blender/innolugu/inno_anims.py <suit.blend> <out dir> glb|anims|test
#   glb   <out dir>/inno_anims_preview.glb : Innolugu dressed (tie A lo, square A lo) + Relaxed, Walk and the new clips
#   anims <out dir>/inno_anims.glb         : the rig and the new clips only (clips play by bone name)
#   copies <out dir>/inno_copy_{full,mid,low}.glb : his copies at three sizes (Relaxed, Walk, backhand, Die)
#   game  <out dir>/inno_anims.glb         : the rig, Inno_MeleeA, Inno_RackLoop and Scalp_innoC (p78; out dir 3d-test/innolugu)
import sys,math,os,random
_src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','anims','sit.py'),encoding='utf-8').read()
exec(_src[:_src.index('SEATY,SEATZ')])
WIDE=dict(ankL=(.15,-.06,.1),turnL=-6,ankR=(-.16,.08,.1),turnR=-12)
def W(**k):return P(START,**WIDE,**k)
# ---------- melee A: backhand, the arm kept straight all the way (Cam: "dont bend the elbow while winding up, keep the arm straight")
# every target is at least an arm's length from the right shoulder, so the solver leaves the elbow straight
A_RISE=W(hip=(3,0),spine=(4,1),chest=(6,1),head=(-3,-2),tgtR=(.02,-.48,1.10),poleR=(-.4,.3,-.8),rollR=-40,bendR=(0,0,0),tgtL=(.27,-.08,.94),poleL=(.6,.5,-.2))
A_WIND=W(hip=(8,0),spine=(10,2),chest=(14,2),neck=(-4,0),head=(-8,-2),tgtR=(.42,-.30,1.36),poleR=(-.2,.3,-1),rollR=-60,bendR=(0,0,0),
         tgtL=(.26,-.05,.95),poleL=(.6,.5,-.2))
A_MID=W(hip=(0,1),spine=(-2,3),chest=(-4,3),head=(0,-2),tgtR=(-.06,-.62,1.40),poleR=(-.4,.6,-.6),rollR=-80,bendR=(0,0,0),tgtL=(.28,-.02,.93),poleL=(.6,.6,0))
A_HIT=W(hip=(-8,2),spine=(-12,4),chest=(-16,4),neck=(2,0),head=(6,-2),tgtR=(-.48,-.50,1.38),poleR=(-.4,.6,-.6),rollR=-80,bendR=(-.3,-.1,.1),
        tgtL=(.30,.02,.92),poleL=(.6,.6,0))
A_FOL=W(hip=(-10,2),spine=(-15,3),chest=(-20,3),head=(8,-1),tgtR=(-.70,-.14,1.30),poleR=(-.3,.8,-.4),rollR=-70,bendR=(-.3,.1,0))
A_OUT=W(tgtR=(-.24,-.38,.98),poleR=(-.5,.4,-.6),rollR=-20,bendR=(0,0,0))   # straightens out of the relaxed bend first
A_DOWN=W(hip=(-4,1),spine=(-6,2),chest=(-8,2),head=(3,-2),tgtR=(-.42,-.40,1.0),poleR=(-.5,.5,-.5),rollR=-30,bendR=(0,0,0))
MELEEA=[(1,P(START)),(2,A_OUT),(4,A_RISE),(8,A_WIND),(10,A_MID),(12,A_HIT),(15,A_FOL),(19,A_DOWN),(24,P(START))]
MELEEA_E={2:'out',19:'io',4:'io',8:'out',10:'in',12:'lin',15:'out',24:'io'}
# ---------- melee B: elbow
B_WIND=W(hip=(-10,0),spine=(-12,2),chest=(-18,2),head=(14,0),tgtR=(-.30,.04,1.33),poleR=(-.6,.6,.3),rollR=-20,bendR=(0,0,0),
         tgtL=(.18,-.30,1.25),poleL=(.6,.3,-.5),rollL=-30)
B_HIT=W(dz=-.03,hip=(10,3),spine=(14,5),chest=(22,5),head=(-16,0),tgtR=(.02,-.14,1.36),poleR=(-.3,-1,.1),rollR=-10,
        tgtL=(.26,-.10,1.05),poleL=(.7,.4,-.3))
B_FOL=W(dz=-.03,hip=(12,3),spine=(17,5),chest=(26,5),head=(-18,0),tgtR=(.10,-.10,1.34),poleR=(.1,-1,.1),rollR=-10)
MELEEB=[(1,P(START)),(8,B_WIND),(12,B_HIT),(15,B_FOL),(24,P(START))]
MELEEB_E={8:'io',12:'in',15:'out',24:'io'}
# ---------- melee C: two-handed smash
C_UP=W(dz=.01,hip=(0,-4),spine=(0,-6),chest=(0,-6),neck=(0,-4),head=(0,-6),tgtL=(.04,-.06,1.98),tgtR=(-.04,-.06,1.98),
       poleL=(.8,-.3,.4),poleR=(-.8,-.3,.4),rollL=0,rollR=0,bendL=(-.4,0,0),bendR=(.4,0,0))
C_HIT=W(dz=-.10,hip=(0,10),spine=(0,16),chest=(0,10),neck=(0,4),head=(0,8),kpL=(.25,-1,.1),kpR=(-.25,-1,.1),
        tgtL=(.03,-.56,1.02),tgtR=(-.03,-.56,1.02),poleL=(.8,.3,-.2),poleR=(-.8,.3,-.2),bendL=(-.4,0,0),bendR=(.4,0,0))
C_FOL=W(dz=-.12,hip=(0,12),spine=(0,18),chest=(0,11),neck=(0,4),head=(0,10),kpL=(.25,-1,.1),kpR=(-.25,-1,.1),
        tgtL=(.03,-.54,.94),tgtR=(-.03,-.54,.94),poleL=(.8,.3,-.2),poleR=(-.8,.3,-.2),bendL=(-.4,0,0),bendR=(.4,0,0))
MELEEC=[(1,P(START)),(10,C_UP),(15,C_HIT),(19,C_FOL),(28,P(START))]
MELEEC_E={10:'io',15:'in',19:'out',28:'io'}
# ---------- at the rack: typing
RY_HOV,RY_POKE=-.37,-.43
HOMEL,HOMER=(.17,-.34,1.12),(-.17,-.34,1.12)
TB=dict(dz=-.02,hip=(-2,3),spine=(0,6),chest=(0,4),neck=(0,6),head=(0,12),sh=(2,-2),**WIDE,
        tgtL=HOMEL,poleL=(.7,.3,-.5),rollL=-40,bendL=(0,-.5,-.2),tgtR=HOMER,poleR=(-.7,.3,-.5),rollR=-40,bendR=(0,-.5,-.2))
def T(**k):d=dict(TB);d.update(k);return P(START,**d)
def look(x,z):   # head and neck toward the key being pressed (eyes ~1.62 m, rack .46 m out)
    yaw=math.degrees(math.atan2(x,.46));pit=math.degrees(math.atan2(1.62-z,.46))
    return dict(neck=(yaw*.35,pit*.35),head=(yaw*.55,pit*.55-6),chest=(yaw*.12,4))
random.seed(23)
TAPS=[];side=1
for i in range(10):
    side=-side if random.random()<.7 else side
    x=side*random.uniform(.03,.28);z=random.uniform(.98,1.48);TAPS.append((x,z))
RACK=[];RACK_E={}
for i,(x,z) in enumerate(TAPS):
    f=1+12*i;L=x>0;h='L' if L else 'R';o='R' if L else 'L';home={'L':HOMEL,'R':HOMER}
    hov=(x,RY_HOV,z);poke=(x,RY_POKE,z);lk=look(x,z)
    pose=lambda tgt:T(**lk,**{'tgt'+h:tgt,'tgt'+o:home[o]})
    RACK+= [(f,pose(hov)),(f+5,pose(poke)),(f+8,pose(hov))];RACK_E.update({f:'io',f+5:'in',f+8:'out'})
RACK.append((121,RACK[0][1]));RACK_E[121]='io'
RACK[0]=(1,RACK[0][1])
# ---------- the wind-up: one hard key press
K=(-.06,RY_POKE-.02,1.20)
PR_UP=T(**{**look(-.06,1.3),'chest':(-4,0)},tgtR=(-.13,-.22,1.46),poleR=(-.7,.2,-.4),rollR=-60,bendR=(0,-.2,.4),spine=(0,3))
PR_HIT=T(**{**look(-.06,1.2),'chest':(-3,7)},tgtR=K,bendR=(0,-.6,-.3),spine=(0,9),tgtL=(.20,RY_POKE,1.22))
PR_REB=T(**{**look(-.06,1.2),'chest':(-3,7)},tgtR=(K[0],K[1]+.03,K[2]+.02),spine=(0,8),tgtL=(.20,RY_POKE,1.22))
PR_HOLD=T(**{**look(-.06,1.2),'chest':(-3,7)},tgtR=K,spine=(0,8),tgtL=(.20,RY_POKE,1.22))
PRESS=[(1,RACK[0][1]),(8,PR_UP),(12,PR_HIT),(15,PR_REB),(22,PR_HOLD),(30,RACK[0][1])]
PRESS_E={8:'io',12:'in',15:'out',22:'io',30:'io'}
CLIPS=[('Inno_MeleeA',MELEEA,MELEEA_E),('Inno_MeleeB',MELEEB,MELEEB_E),('Inno_MeleeC',MELEEC,MELEEC_E),
       ('Inno_RackLoop',RACK,RACK_E),('Inno_RackPress',PRESS,PRESS_E)]
_rest=_src[_src.index('def ease('):_src.index("def mat(n,c,r=.6)")]
exec(_rest)
def ex(path,names,meshes):
    for t in list(rig.animation_data.nla_tracks):rig.animation_data.nla_tracks.remove(t)
    for name in names:
        tr=rig.animation_data.nla_tracks.new();tr.name=name;tr.strips.new(name,1,bpy.data.actions[name])
    for pb in rig.pose.bones:pb.rotation_quaternion=(1,0,0,0);pb.location=(0,0,0)
    bpy.ops.object.select_all(action='DESELECT')
    for x in sc.objects:x.select_set(x.type=='ARMATURE' or bool(meshes and x.type=="MESH" and x.name in meshes))
    sc.render.fps=24
    bpy.ops.export_scene.gltf(filepath=path,use_selection=True,export_animations=True,export_animation_mode='NLA_TRACKS',export_morph=False,export_apply=False)
NEW=[c[0] for c in CLIPS]
if MODE=='glb':
    KEEP={'Head','Face','Hands','Hair_innoC','Scalp_innoC','Top_blazer','Skin_collared','Bottom_jeans','Shoes','Shades','TieA_lo','SqA_lo'}
    ex(OUT+'/inno_anims_preview.glb',['Relaxed','Walk']+NEW,KEEP)
if MODE=='anims':
    ex(OUT+'/inno_anims.glb',NEW,None)
if MODE=='game':   # p78: what the game uses: the rig, Cam's picks (backhand, typing at the rack) and his scalp patch (skinned)
    ex(OUT+'/inno_anims.glb',['Inno_MeleeA','Inno_RackLoop'],{'Scalp_innoC'})
if MODE=='copies':   # his copies (Cam picked C in the plan: six flickering copies made by his eyes): his model at three sizes
    # with Relaxed, Walk, his backhand and Die (appended from the animations blend). PREVIEW until Cam picks.
    AN=os.path.join(os.path.dirname(os.path.abspath(SRC)),'..','..','Marlowe player animations.blend')   # models/
    with bpy.data.libraries.load(AN) as (fr,to):to.actions=['Die']
    bpy.data.actions['Die'].use_fake_user=True
    if 'Die' not in [a.name for a in bpy.data.actions]:raise SystemExit('no Die')
    KEEP=['Head','Face','Hands','Hair_innoC','Scalp_innoC','Top_blazer','Skin_collared','Bottom_jeans','Shoes','Shades','TieA_lo','SqA_lo']
    base={n:sc.objects[n] for n in KEEP}
    tris=lambda o:sum(len(p.vertices)-2 for p in o.data.polygons)
    # ratio per piece for each size; small pieces kept whole
    SIZES={'full':{},'mid':{'Face':.35,'Head':.6,'Top_blazer':.55,'Bottom_jeans':.6,'Hair_innoC':.7,'Scalp_innoC':.5,'Hands':.6,'Shades':.6},
           'low':{'Face':.14,'Head':.35,'Top_blazer':.3,'Bottom_jeans':.35,'Hair_innoC':.45,'Scalp_innoC':.3,'Hands':.35,'Shades':.4,'Shoes':.6,'Skin_collared':.6}}
    for size,R in SIZES.items():
        made=set()
        for n,o in base.items():
            c=o.copy();c.data=o.data.copy();c.name=n+'_'+size;sc.collection.objects.link(c)
            if c.data.shape_keys:c.shape_key_clear()
            r=R.get(n,1)
            if r<1:
                bpy.context.view_layer.objects.active=c
                m=c.modifiers.new('dec','DECIMATE');m.ratio=r;m.use_collapse_triangulate=True
                bpy.ops.object.select_all(action='DESELECT');c.select_set(True)
                with bpy.context.temp_override(object=c,active_object=c):
                    bpy.ops.object.modifier_move_to_index(modifier='dec',index=0);bpy.ops.object.modifier_apply(modifier='dec')
            made.add(c.name)
        print(size,sum(tris(sc.objects[x]) for x in made),{x:tris(sc.objects[x]) for x in made})
        ex(OUT+'/inno_copy_%s.glb'%size,['Relaxed','Walk','Inno_MeleeA','Die'],made)
        for x in made:bpy.data.objects.remove(sc.objects[x])
