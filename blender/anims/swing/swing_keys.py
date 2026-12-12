# ---- key poses (Claude's design, round 2). Marlowe faces -Y, his right side is -X, up is +Z.
# Every melee weapon pose turns the right hand so the weapon (approved grip: handle in the fist, barrel out past the thumb)
# points along dirR.
M=dict(bwR=1,itR='bat',ivR=(1,0,0),hsR=FIST)
# HOLD (melee): handle in the right fist at the hip, forearm a little forward, barrel pointing forward and a little down
_hw=tuple(float(x) for x in os.environ.get('HW','-.27,-.18,.94').split(','));_hp=tuple(float(x) for x in os.environ.get('HP','-.6,.8,0').split(','))
HOLD=P(START,wrR=_hw,poleR=_hp,dirR=(-.02,-.98,-.15),**M)
# Round 7 (Cam: "redesign the swing from the ground up, no clipping through the body or the arm"):
# a one-handed overhead diagonal strike, like a right-handed bat or club blow: load high and wide on the right,
# drive the elbow, chop diagonally from up-right to down-left in front of him, follow through clear of the left leg.
# 2 LIFT: weight shifts back onto the right foot, the hand rises out to the right, tip starts to come up
LIFT=P(HOLD,dx=-.015,dy=.02,dz=-.03,hip=(-8,0),spine=(-4,-2),chest=(-10,-2),neck=(4,1),head=(6,0),
    wrR=(-.46,-.06,1.32),poleR=(-.9,.15,-.4),dirR=(-.45,-.2,.87),
    wrL=(.18,-.3,1.12),poleL=(.6,.3,-.7),hdL=(-.2,-1,.15),hwL=.4,hsL=FIST)
# 3 LOAD: hand high and wide, out past the right shoulder, elbow out at shoulder height, tip up and back over the right
#    shoulder (out to his right, clear of his head); shoulders turned right, chest leaning back a touch
LOAD=P(LIFT,dx=-.025,dy=.03,dz=-.04,hip=(-16,-2),spine=(-7,-4),chest=(-22,-5),neck=(14,3),head=(16,1),
    wrR=(-.52,.08,1.7),poleR=(-1,.1,-.1),dirR=(-.3,.6,.75),turnR=-18,
    wrL=(.14,-.34,1.22),poleL=(.7,.2,-.6))
# 4 LOAD (held): the last bit of cock before the strike
COCK=P(LOAD,dirR=(-.25,.7,.67),wrR=(-.52,.1,1.71),chest=(-24,-5))
# 5 DRIVE: hips and chest start to turn in, the elbow pulls down and forward, the hand comes over at head height,
#    the tip still trailing up behind it
DRIVE=P(LOAD,dx=0,dy=0,dz=-.05,hip=(4,-3),spine=(2,1),chest=(2,3),neck=(2,-1),head=(2,-2),
    wrR=(-.28,-.25,1.84),poleR=(-1,.2,-.1),dirR=(-.2,.35,.9),
    wrL=(.18,-.22,1.15),poleL=(.8,.2,-.5))
# 6 CONTACT: arm reaching forward, elbow above the wrist, weapon chopping forward and down through the target in
#    front of his right chest; hips and chest turned in, leaning in, right heel up
CONTACT=P(DRIVE,dx=.02,dy=-.06,dz=-.07,hip=(16,-6),spine=(6,3),chest=(12,3),neck=(-8,-6),head=(-10,-4),
    wrR=(-.15,-.53,.92),poleR=(-.7,.4,.6),dirR=(.15,-.97,.1),turnR=6,pitchR=22,ankR=(-.13,.12,.13),
    wrL=(.22,-.1,1.1),poleL=(.8,.2,-.4))
# 7 FOLLOW-THROUGH: the weapon carries on down and across, out in front of his left thigh and clear of it
FOLLOW=P(CONTACT,dx=.03,dy=-.05,hip=(18,-4),spine=(4,2),chest=(10,2),neck=(-10,-2),head=(-12,-2),
    wrR=(-.2,-.62,.95),poleR=(-1,.2,0),dirR=tuple(float(x) for x in os.environ.get('FD','.35,-.6,-.72').split(',')),turnR=14,pitchR=28,
    wrL=(.26,.0,1.04),poleL=(.9,.3,-.2))
FOLLOW2=P(FOLLOW,wrR=(-.18,-.6,.95),hip=(19,-4))
# 8 RECOVER: weapon comes back up and round to the ready hold
RECOVER=P(HOLD,dx=.01,dy=-.02,dz=-.04,hip=(4,-1),chest=(4,0),wrR=(-.24,-.38,1.06),poleR=(-.7,.6,0),dirR=(-.15,-.9,.05))
KEYS=[(1,HOLD),(5,LIFT),(10,LOAD),(12,COCK),(14,DRIVE),(16,CONTACT),(19,FOLLOW),(22,FOLLOW2),(27,RECOVER),(32,HOLD)]
EASE={5:'io',10:'out',12:'io',14:'in',16:'lin',19:'out',22:'out',27:'io',32:'io'}
# ---- idle holds, one per approved item (1 frame each, played like Relaxed)
HANG_R=dict(wrR=(-.245,-.12,.9),poleR=(-.35,.93,0))          # right arm hangs, forearm a little forward
WAIST_R=dict(wrR=(-.16,-.3,1.0),poleR=(-.7,.6,-.3))          # right hand in front of the waist
WAIST_L=dict(wrL=(.16,-.3,1.0),poleL=(.7,.6,-.3))            # left hand in front of the waist
HOLDS={
 'bat':HOLD,'pipe':P(HOLD,itR='pipe'),'rebar':P(HOLD,itR='rebar'),
 # wraps: fists loosely closed at his sides
 'wraps':P(START,wrR=(-.25,-.1,.9),poleR=(-.35,.93,0),wrL=(.25,-.1,.9),poleL=(.35,.93,0),hsR=FIST,hsL=FIST),
 # slingshot / wrist-rocket: in the left fist in front of the hip, fork up and pointing forward, band hanging slack
 'slingshot':P(START,**WAIST_L,bwL=1,itL='slingshot',ivL=(0,0,1),dirL=(.05,-.5,.86),hsL=FIST),
 # wrist-rocket: hand straight on the forearm so the brace lies along it; forearm forward at the waist, thumb (fork) up
 'rocket':P(START,wrL=(.15,-.32,1.02),poleL=(.7,.5,-.5),rollL=float(os.environ.get('RROLL','90')),hsL=FIST),
}
# ammo: the slingshot (wrist-rocket for bearings) in the left hand as above, one piece pinched in the right hand beside it
for am,fr in(('washers','slingshot'),('nuts','slingshot'),('bearings','rocket')):
    HOLDS[am]=P(HOLDS[fr],wrR=(-.06,-.3,1.02),poleR=(-.7,.6,-.3),hdR=(.4,-1,.1),hwR=.6,hsR=PINCH)
HOLDS.update({
 # bottle: by the neck, hanging at his side, bottom down
 'bottle':P(START,**HANG_R,bwR=1,itR='bottle',ivR=(1,0,0),dirR=(0,-.12,1),hsR=FIST),
 # half brick: in the hanging hand, long side pointing forward
 'brick':P(START,**HANG_R,bwR=1,itR='brick',ivR=(1,0,0),dirR=(0,-1,0),hsR=FIST),
 # railroad spike and throwing knife: in the hanging hand, point down and a little forward
 'rspike':P(START,**HANG_R,bwR=1,itR='rspike',ivR=(1,0,0),dirR=(-.04,-.35,-.94),hsR=FIST),
 'tknife':P(START,**HANG_R,bwR=1,itR='tknife',ivR=(1,0,0),dirR=(-.04,-.4,-.92),hsR=FIST),
 # cheap rod: right hand at the waist, rod tipped up and forward, float and hook hanging from the tip
 'rod':P(START,**WAIST_R,bwR=1,itR='rod',ivR=(1,0,0),dirR=(-.05,-.62,.78),hsR=FIST),
 # hand line: the spool in the left fist in front of the waist
 'handline':P(START,**WAIST_L,hdL=(-.3,-1,0),hwL=.6,hsL=FIST),
 # float and hook: pinched in the right hand in front of the waist, hook hanging below
 'float':P(START,wrR=(-.12,-.32,1.06),poleR=(-.7,.6,-.3),hdR=(.4,-1,.15),hwR=.6,hsR=PINCH),
 # welding torch: in the hanging hand, nozzle down and forward
 'torch':P(START,**HANG_R,bwR=1,itR='torch',ivR=(1,0,0),dirR=(-.04,-.55,-.83),hsR=FIST),
 # welding hood: worn on his head (as in the approved welding look), arms relaxed
 'hood':START,
 # bobby pins: pick in the right hand, tension pin in the left, both in front of the waist pointing forward
 'bpins':P(START,wrR=(-.09,-.3,1.02),poleR=(-.7,.6,-.3),wrL=(.09,-.3,1.02),poleL=(.7,.6,-.3),
    bwR=1,itR='pick',ivR=(1,0,0),dirR=(.1,-1,-.1),bwL=1,itL='tension',ivL=(1,0,0),dirL=(-.1,-1,-.25),hsR=PINCH,hsL=PINCH),
})
