# Throw, remake 2 (14 Dec 2026, Cam sent a reference clip: "Build a new throw animation based on this gif").
# Round 1 was a backhand lob like the clip; round 2 (current) is a casual overhand throw, see the keys below.
# Same solver, stance, length (26 frames at 24 fps) and start/end pose as the approved "throw final.py" (its code is run
# from that file up to its key poses); the item leaves the hand at frame 12, as the page already assumes (t >= 11/24).
# The hand stays straight on the forearm the whole way (bup 0), like the new holds.
# Usage: python3 -I throw2.py <animations.blend> <out blend> only
#   only -> the Throw in the blend is kept as Throw_old (not exported), the new one is saved as Throw
import os,sys
_src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'throw final.py')).read()
_cut=_src.index('# start like the approved punch');assert _cut>0
exec(_src[:_cut])
START=P(START,bup=0)
# Round 2 (Cam: "Make it an overhand baseball throw. Just a casual throw like someone's playing catch"): the backhand lob of
# round 1 (from the reference clip) is gone. An easy overhand toss: small turn of the shoulders, hand up beside the right
# ear with the elbow out at shoulder height, elbow leads, the arm reaches forward at head height, then swings down loosely
# across toward the left hip. Little sink, little lean, a small lift of the back heel; the left arm stays loose.
# 1 take back: the hand swings a little back and starts up, shoulders begin to turn right
PRE=P(START,dy=.015,dz=-.03,hip=(-4,0),spine=(-3,0),chest=(-6,-1),neck=(4,0),head=(5,-2),sh=(0,-4),
    upR=(-.62,.32,-.72),foR=(-.35,-.45,.82),upL=(.30,-.22,-.93),foL=(.22,-.62,-.75))
# 2 cock: elbow out to the right at shoulder height, hand up beside the ear, the left hand points loosely ahead
LOAD=P(START,dy=.03,dz=-.045,hip=(-7,0),spine=(-5,-1),chest=(-11,-2),neck=(7,1),head=(9,-1),sh=(0,-8),
    upR=(-.90,.22,-.06),foR=(.12,.42,.90),upL=(.28,-.40,-.87),foL=(.15,-.80,-.58))
# 3 elbow leads forward, hand still up
DRIVE=P(LOAD,dy=.0,dz=-.04,hip=(1,1),spine=(1,2),chest=(0,2),neck=(-1,-1),head=(-1,-3),sh=(0,2),
    upR=(-.62,-.72,.12),foR=(.06,.30,.95),upL=(.34,-.15,-.93),foL=(.28,-.55,-.79))
# 4 release: arm reaching forward at head height
REL=P(DRIVE,dy=-.035,dz=-.04,hip=(7,2),spine=(5,4),chest=(9,5),neck=(-7,-5),head=(-8,-5),sh=(0,10),
    ankR=(-.13,.125,.125),turnR=-8,pitchR=14,
    upR=(-.30,-.90,.30),foR=(-.10,-.97,.20),upL=(.36,.04,-.93),foL=(.30,-.38,-.87))
# 5 follow through: the arm swings down loosely across the front toward the left hip
FOLLOW=P(REL,dy=-.045,dz=-.045,hip=(9,3),spine=(6,5),chest=(12,6),neck=(-9,-6),head=(-10,-7),sh=(0,8),
    ankR=(-.13,.125,.13),pitchR=16,
    upR=(-.02,-.78,-.62),foR=(.38,-.50,-.78))
KEYS=[(1,START),(5,PRE),(9,LOAD),(11,DRIVE),(13,REL),(16,FOLLOW),(22,P(START,dy=-.01,dz=-.03)),(26,START)]
EASE={5:'io',9:'io',11:'in',13:'lin',16:'out',22:'io',26:'io'}
def ease(t,k):return 1-(1-t)**3 if k=='out' else (t*t if k=='in' else (t if k=='lin' else t*t*(3-2*t)))
def at(fr):
    for (f0,a),(f1,b) in zip(KEYS,KEYS[1:]):
        if f0<=fr<=f1:
            t=ease((fr-f0)/(f1-f0),EASE[f1])
            return {k:(V(a[k]).normalized().slerp(V(b[k]).normalized(),t) if k[:2] in('up','fo') else lerp(a[k],b[k],t)) for k in a}
GRIP=(1.06,.8,1.06)
def apply(fr):
    p=at(fr);q,pos=solve(p)
    for n in ORDER:
        pb=rig.pose.bones[n];pb.rotation_mode='QUATERNION';pb.rotation_quaternion=q[n];pb.location=(0,0,0)
        if n=='hand.R':pb.scale=GRIP
    M=BD['hips'].matrix_local.to_3x3();rig.pose.bones['hips'].location=M.inverted()@V((0,p.get('dy',0),p['dz']))
    return pos
for f,k in KEYS:
    q,pos=solve(k);print('KEY',f,'handR',tuple(round(c,3) for c in pos['hand.R']),'elR',tuple(round(c,3) for c in pos['forearm.R']),'shR',tuple(round(c,3) for c in pos['upper_arm.R']))
A=bpy.data.actions
if 'Throw' in A:
    if 'Throw_old' in A:A.remove(A['Throw'])
    else:A['Throw'].name='Throw_old';A['Throw_old'].use_fake_user=True
rig.animation_data_create();rig.animation_data.action=None
act=A.new('Throw');rig.animation_data.action=act;act.use_fake_user=True
for fr in range(1,27):
    apply(fr)
    for pb in rig.pose.bones:
        pb.keyframe_insert('rotation_quaternion',frame=fr)
        if pb.name=='hips':pb.keyframe_insert('location',frame=fr)
        if pb.name=='hand.R':pb.keyframe_insert('scale',frame=fr)
rig.animation_data.action=None
bpy.ops.wm.save_as_mainfile(filepath=OUT);print('saved Throw',OUT)
