# Throw, remake 2 (14 Dec 2026, Cam sent a reference clip: "Build a new throw animation based on this gif").
# The reference is a backhand lob seen from behind: the throwing hand is cocked up beside the opposite ear with the elbow
# in front of the chest, the arm sweeps out across the front and straightens high out to the throwing side, the item leaves
# at the top, and the arm hangs out there for a moment. The other hand stays a loose fist by the hip.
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
FISTL=dict(upL=(.30,.10,-.95),foL=(.22,-.62,-.75))      # left arm: elbow back a little, loose fist in front of the hip
# 1 gather: the chest starts to turn left, the right hand comes up across the front of the body
PRE=P(START,dy=.01,dz=-.04,hip=(6,0),spine=(4,1),chest=(10,2),neck=(-5,0),head=(-7,-2),sh=(0,8),
    upR=(.10,-.62,-.78),foR=(.72,-.45,.52),**FISTL)
# 2 cock: hand up beside the left ear, elbow in front of the chest, shoulders turned left, weight sunk a little
LOAD=P(START,dy=.025,dz=-.07,hip=(12,-1),spine=(9,-1),chest=(20,-2),neck=(-12,1),head=(-14,-1),sh=(0,16),
    upR=(.42,-.86,.28),foR=(.55,.71,.44),**FISTL)
COCK=P(LOAD,chest=(22,-3),foR=(.52,.74,.42))
# 3 sweep: the elbow leads out across the front, the forearm still folded
DRIVE=P(LOAD,dy=.0,dz=-.06,hip=(4,0),spine=(3,0),chest=(6,0),neck=(-4,0),head=(-4,-2),sh=(0,8),
    upR=(-.22,-.90,.38),foR=(.25,-.55,.80),upL=(.32,.02,-.95),foL=(.25,-.55,-.80))
# 4 release: the arm snaps straight, high and out to the right-front; chest opens to the right
REL=P(DRIVE,dy=-.03,dz=-.04,hip=(-6,0),spine=(-5,-2),chest=(-12,-4),neck=(6,2),head=(8,1),sh=(0,-4),
    upR=(-.55,-.60,.58),foR=(-.60,-.52,.61),upL=(.34,-.06,-.94),foL=(.3,-.45,-.84))
# 5 hang: the arm carries on out to the side and stays up for a beat
FOLLOW=P(REL,dy=-.035,dz=-.035,hip=(-9,0),spine=(-7,-2),chest=(-18,-5),neck=(9,2),head=(11,1),sh=(0,-8),
    upR=(-.76,-.26,.60),foR=(-.78,-.20,.59))
HANG=P(FOLLOW,chest=(-19,-5),upR=(-.79,-.22,.57),foR=(-.81,-.16,.56))
KEYS=[(1,START),(5,PRE),(9,LOAD),(10,COCK),(11,DRIVE),(13,REL),(15,FOLLOW),(18,HANG),(23,P(START,dy=-.01,dz=-.03)),(26,START)]
EASE={5:'io',9:'out',10:'io',11:'in',13:'lin',15:'out',18:'io',23:'io',26:'io'}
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
