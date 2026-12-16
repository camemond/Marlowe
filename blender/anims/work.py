# Marlowe: work and skill motions for the 3D view (15 Dec 2026, Cam: "Yes, animations"; a PREVIEW until Cam approves).
# In 2D every job and gathering skill only plays a small arm swing, so the 3D view gets a few shared motions:
#   WorkLoop (48 f, loop): at a counter or bench (gutting, boxing, sorting scrap, repair, mending, crafting): leaning over
#                          it, left hand steadying the piece, right hand working it, now and then reaching to the side.
#   PickUp   (32 f, once): bends at the knees and hips, both hands down to the floor in front, lifts it to the waist and
#                          stands (every "take" step of the jobs, loot on the ground).
#   DigLoop  (40 f, loop): hands on a shovel (right low, left on the grip): drive it in, lever back, swing the load to
#                          his right and tip it, back again (graves: dig and fill).
#   RummageLoop (40 f, loop): bent over a bin, car or drawer, reaching in with one hand then the other, lifting something
#                          up to look at it (salvage, rummaging, Larceny searches).
# Same solver and relaxed stance as sit.py / "pick final.py" (the top of sit.py is run, up to its pew numbers).
# Usage: blender -b --python blender/run_bpy.py -- blender/anims/work.py <animations.blend> <out dir> test|blend|glb
import sys,math
_src=open(__file__.replace('work.py','sit.py'),encoding='utf-8').read()
exec(_src[:_src.index('SEATY,SEATZ')])
MODE=sys.argv[-1]
WIDE=dict(ankL=(.15,-.06,.1),turnL=-6,ankR=(-.16,.08,.1),turnR=-12)
def W(**k):return P(START,**WIDE,**k)
# ---- WorkLoop: counter top ~.92 m, 35-40 cm in front
WB=dict(dz=-.03,hip=(-2,4),spine=(0,8),chest=(0,7),neck=(1,8),head=(0,14),sh=(3,-3),
        tgtL=(.11,-.36,.95),poleL=(.7,.3,-.4),rollL=-30,bendL=(0,-.3,-.6),
        tgtR=(-.08,-.40,.96),poleR=(-.7,.3,-.4),rollR=-30,bendR=(0,-.3,-.6))
def WK(**k):d=dict(WB);d.update(k);return W(**d)
WORK=[(1,WK()),(9,WK(tgtR=(-.04,-.44,.91),chest=(0,9),head=(0,17))),(17,WK(tgtR=(-.09,-.36,.97))),
      (25,WK(tgtR=(-.03,-.45,.90),chest=(0,9),head=(0,17),tgtL=(.12,-.37,.94))),(33,WK(tgtR=(-.30,-.30,.95),chest=(-10,6),head=(-14,12),sh=(3,-5))),
      (41,WK(tgtR=(-.12,-.38,.96))),(48,WK())]
WORK_E={f:'io' for f,_ in WORK}
# ---- PickUp
CR=dict(dz=-.42,hip=(-2,34),spine=(0,22),chest=(0,14),neck=(1,0),head=(0,4),kpL=(.25,-1,.1),kpR=(-.25,-1,.1),
        tgtL=(.15,-.42,.22),poleL=(.5,.5,-.3),tgtR=(-.15,-.40,.22),poleR=(-.5,.5,-.3),rollL=-10,rollR=-10)
PICK=[(1,P(START)),(10,W(**CR)),(15,W(**dict(CR,tgtL=(.14,-.40,.19),tgtR=(-.14,-.38,.19),head=(0,8)))),
      (24,W(dz=-.12,hip=(-3,8),spine=(0,6),chest=(0,3),head=(1,0),tgtL=(.15,-.26,.88),poleL=(.6,.5,-.3),tgtR=(-.15,-.25,.88),poleR=(-.6,.5,-.3),rollL=-25,rollR=-25)),
      (32,P(START))]
PICK_E={10:'io',15:'io',24:'io',32:'io'}
# ---- DigLoop: shovel shaft from the left hand (top) down through the right hand to the blade
DG=dict(dz=-.08,hip=(4,6),spine=(3,8),chest=(4,6),neck=(0,4),head=(-2,10),sh=(2,-2),kpL=(.25,-1,.1),kpR=(-.25,-1,.1),
        tgtL=(.06,-.20,1.02),poleL=(.6,.3,-.5),rollL=-40,tgtR=(-.02,-.40,.78),poleR=(-.6,.3,-.5),rollR=-30)
def D(**k):d=dict(DG);d.update(k);return W(**d)
DIG=[(1,D()),
     (8,D(dz=-.16,hip=(4,12),spine=(3,14),chest=(4,10),tgtL=(.06,-.30,.86),tgtR=(-.02,-.52,.58))),          # drive it in
     (16,D(dz=-.14,hip=(4,10),tgtL=(.08,-.08,.80),tgtR=(-.04,-.40,.62))),                                   # lever back
     (24,D(dz=-.06,hip=(-8,4),spine=(-8,4),chest=(-14,2),head=(-10,6),tgtL=(.02,-.14,1.00),tgtR=(-.18,-.36,.92))),  # lift, turn right
     (31,D(dz=-.06,hip=(-14,4),spine=(-12,4),chest=(-22,2),head=(-16,6),tgtL=(-.04,-.18,1.06),tgtR=(-.30,-.30,.88))), # tip the load
     (40,D())]
DIG_E={f:'io' for f,_ in DIG}
# ---- RummageLoop
RB=dict(dz=-.10,hip=(-2,26),spine=(0,18),chest=(0,12),neck=(1,2),head=(0,8),kpL=(.25,-1,.1),kpR=(-.25,-1,.1),
        tgtL=(.14,-.62,.66),poleL=(.6,.4,-.3),rollL=-20,tgtR=(-.14,-.62,.66),poleR=(-.6,.4,-.3),rollR=-20)
def R(**k):d=dict(RB);d.update(k);return W(**d)
RUM=[(1,R()),(10,R(tgtR=(-.10,-.70,.52),tgtL=(.15,-.56,.72),chest=(-4,14))),(20,R(tgtL=(.10,-.70,.52),tgtR=(-.15,-.56,.72),chest=(4,14))),
     (30,R(dz=-.06,hip=(-2,14),spine=(0,10),tgtR=(-.10,-.40,1.02),tgtL=(.14,-.58,.70),head=(-4,0),chest=(-3,6))),(40,R())]
RUM_E={f:'io' for f,_ in RUM}
# ---- CookLoop (48 f): at the stove (top ~.92): left hand holds the pan handle out to his left, right hand stirs, a shake at f40
CB=dict(WB,tgtL=(.22,-.36,.96),rollL=-10)
def CK(**k):d=dict(CB);d.update(k);return W(**d)
COOK=[(1,CK(tgtR=(-.06,-.44,.97))),(8,CK(tgtR=(-.02,-.50,.96))),(16,CK(tgtR=(.03,-.44,.97))),(24,CK(tgtR=(-.02,-.39,.98))),
      (32,CK(tgtR=(-.06,-.44,.97))),(38,CK(tgtR=(-.10,-.36,1.00),tgtL=(.22,-.40,.99))),(42,CK(tgtR=(-.10,-.36,1.00),tgtL=(.22,-.33,.97))),(48,CK(tgtR=(-.06,-.44,.97)))]
COOK_E={f:'io' for f,_ in COOK}
# ---- SewLoop (48 f): leaning over the machine (bed ~.80): both hands flat on the cloth feeding it slowly away, lift and come back
SB=dict(WB,dz=-.06,hip=(-2,10),spine=(0,12),chest=(0,9),head=(0,16),tgtL=(.10,-.36,.81),tgtR=(-.10,-.36,.81),rollL=-60,rollR=-60)
def SW(**k):d=dict(SB);d.update(k);return W(**d)
SEW=[(1,SW()),(36,SW(tgtL=(.10,-.48,.81),tgtR=(-.10,-.48,.81))),(42,SW(tgtL=(.10,-.42,.86),tgtR=(-.10,-.42,.86))),(48,SW())]
SEW_E={1:'lin',36:'io',42:'io',48:'io'}
# ---- LowerLoop (40 f): knees bent, leaning back a little, feeding a rope hand over hand down in front of him (lowering a body)
LB=dict(dz=-.12,hip=(-2,-2),spine=(0,4),chest=(0,6),neck=(1,6),head=(0,16),kpL=(.25,-1,.1),kpR=(-.25,-1,.1),
        poleL=(.6,.4,-.4),poleR=(-.6,.4,-.4),rollL=-20,rollR=-20)
def LW(**k):d=dict(LB);d.update(k);return W(**d)
LOWER=[(1,LW(tgtL=(.03,-.30,1.10),tgtR=(-.03,-.32,.92))),(10,LW(tgtL=(.03,-.32,.92),tgtR=(-.03,-.30,1.10))),
       (20,LW(tgtL=(.03,-.32,.92),tgtR=(-.03,-.30,1.10))),(30,LW(tgtL=(.03,-.30,1.10),tgtR=(-.03,-.32,.92))),(40,LW(tgtL=(.03,-.30,1.10),tgtR=(-.03,-.32,.92)))]
LOWER_E={f:'io' for f,_ in LOWER}
# ---- RetortLoop (48 f): both hands on the tray at the waist, push it into the retort (lean in), hold, step back from the heat
RT=dict(WB,dz=-.04,hip=(-2,4),spine=(0,4),chest=(0,4),head=(0,6),tgtL=(.14,-.30,.98),tgtR=(-.14,-.30,.98),rollL=-80,rollR=-80)
def RTW(**k):d=dict(RT);d.update(k);return W(**d)
RET=[(1,RTW()),(16,RTW(dz=-.08,hip=(-2,14),spine=(0,10),chest=(0,8),tgtL=(.14,-.62,.98),tgtR=(-.14,-.62,.98))),(26,RTW(dz=-.08,hip=(-2,14),spine=(0,10),chest=(0,8),tgtL=(.14,-.62,.98),tgtR=(-.14,-.62,.98))),
     (36,RTW(hip=(-2,0),spine=(0,0),head=(-6,-4),tgtL=(.16,-.24,1.02),tgtR=(-.16,-.24,1.02))),(48,RTW())]
RET_E={f:'io' for f,_ in RET}
CLIPS=[('WorkLoop',WORK,WORK_E),('PickUp',PICK,PICK_E),('DigLoop',DIG,DIG_E),('RummageLoop',RUM,RUM_E),('CookLoop',COOK,COOK_E),('SewLoop',SEW,SEW_E),('LowerLoop',LOWER,LOWER_E),('RetortLoop',RET,RET_E)]
_rest=_src[_src.index('def ease('):]
_rest=_rest.replace("for name in('Relaxed','SitStart','SitLoop','SitEnd'):","for name in('Relaxed','WorkLoop','PickUp','DigLoop','RummageLoop','CookLoop','SewLoop','LowerLoop','RetortLoop'):").replace('Marlowe player sit.glb','Marlowe player work.glb').replace('animations sit.blend','animations work.blend')
_rest=_rest.replace("cube('seat',(0,SEATY,SEATZ-.03),(1.2,.42,.06),W);cube('back',(0,SEATY+.22,.72),(1.2,.05,.56),W);cube('ends',(-.62,SEATY,.45),(.07,.5,.9),W)",
                    "cube('bench',(0,-.62,.45),(1.0,.4,.9),W)")
_rest=_rest.replace("{'SitStart':(1,18,27,40),'SitLoop':(48,),'SitEnd':(20,)}","{'WorkLoop':(1,33),'PickUp':(15,24),'DigLoop':(8,31),'RummageLoop':(10,30),'CookLoop':(8,40),'SewLoop':(36,),'LowerLoop':(1,10),'RetortLoop':(16,36)}")
exec(_rest)
