# Marlowe: hammering at a bench for the 3D view (17 Dec 2026, Cam: "The hammer isn't hammering it's just the same animation
# as the gutting animation").
#   HammerLoop (32 f, loop): leaning over the bench (top ~.92 m), left hand steadying the piece, right hand lifts the hammer
#                            to shoulder height and strikes down on it twice a loop (blows land at frames 8 and 24).
# The hammer (Held_hammer, blender/tools/tools_game.py) lies along the fist's axis with its head on the thumb side and its
# face toward the knuckles, so the hand is bent down at the wrist on the blow: the handle comes level and the face lands flat.
# Same solver and stance as work.py / sit.py (the top of sit.py is run). Writes only HammerLoop; every other action untouched.
# Usage: python3 -I blender/anims/hammer.py <animations.blend> <out dir> num|test|blend
#   num prints where the hammer's face is on each frame; blend saves <out dir>/Marlowe player animations hammer.blend
import sys,math,os
_src=open(__file__.replace('hammer.py','sit.py'),encoding='utf-8').read()
exec(_src[:_src.index('SEATY,SEATZ')])
MODE=sys.argv[-1]
E_=lambda k,d:eval(os.environ.get(k,d))
WIDE=dict(ankL=(.15,-.06,.1),turnL=-6,ankR=(-.16,.08,.1),turnR=-12)
def W(**k):return P(START,**WIDE,**k)
ROLL=E_('ROLL','-30')
HB=dict(dz=-.03,hip=(-2,4),spine=(0,8),chest=(0,7),neck=(1,8),head=(0,14),sh=(3,-3),
        tgtL=(.13,-.40,.95),poleL=(.7,.3,-.4),rollL=-30,bendL=(0,-.3,-.6),poleR=(-.7,.3,-.5),rollR=ROLL)
def H(**k):d=dict(HB);d.update(k);return W(**d)
UP=H(tgtR=E_('UPT','(-.15,-.26,1.20)'),bendR=E_('UPB','(0,-.4,-.3)'),rollR=E_('UPR','-90'),chest=(-4,4),spine=(-2,6),head=(-2,10),sh=(3,-7))      # hammer up by the shoulder
HIT=H(tgtR=E_('HITT','(-.10,-.25,1.02)'),bendR=E_('HITB','(0,0,-1.2)'),chest=(2,10),spine=(1,9),head=(0,17))              # the blow lands
REB=H(tgtR=E_('REBT','(-.11,-.25,1.06)'),bendR=E_('REBB','(0,0,-.8)'),chest=(1,9),spine=(0,9),head=(0,16))                # the hammer bounces
HAMMER=[(1,UP),(8,HIT),(11,REB),(17,UP),(24,HIT),(27,REB),(32,UP)]
HAMMER_E={8:'in',11:'out',17:'io',24:'in',27:'out',32:'io'}
CLIPS=[('HammerLoop',HAMMER,HAMMER_E)]
if MODE=='num':
    FC=V((-.79,.013,1.38));D=V((-.33,-.944,0)).normalized();K=V((-.944,.33,0)).normalized();hr=BD['hand.R'].head_local
    def ease(t,k):return t if k=='lin' else (1-(1-t)**3 if k=='out' else (t*t if k=='in' else t*t*(3-2*t)))
    exec(_src[_src.index('VK=('):_src.index('def apply(')])
    for fr in range(1,33):
        q,pos,G=solve(at(HAMMER,HAMMER_E,fr));g=G['hand.R'];f=pos['hand.R']+g@(FC-hr);d=g@D;k=g@K;face=f+d*.19+k*.045
        if fr in(1,4,6,8,11,14,17):print(fr,'fist',tuple(round(c,2) for c in f),'handle',tuple(round(c,2) for c in d),'face dir',tuple(round(c,2) for c in k),'face at',tuple(round(c,2) for c in face))
    sys.exit()
_rest=_src[_src.index('def ease('):]
_rest=_rest.replace("for name in('Relaxed','SitStart','SitLoop','SitEnd'):","for name in('Relaxed','HammerLoop'):").replace('Marlowe player sit.glb','Marlowe player hammer.glb').replace('animations sit.blend','animations hammer.blend')
_rest=_rest.replace("cube('seat',(0,SEATY,SEATZ-.03),(1.2,.42,.06),W);cube('back',(0,SEATY+.22,.72),(1.2,.05,.56),W);cube('ends',(-.62,SEATY,.45),(.07,.5,.9),W)",
                    "cube('bench',(0,-.62,.45),(1.0,.4,.9),W)")
_rest=_rest.replace("{'SitStart':(1,18,27,40),'SitLoop':(48,),'SitEnd':(20,)}","{'HammerLoop':(1,8)}")
exec(_rest)
