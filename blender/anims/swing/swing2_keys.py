# Swing, remake 2 (14 Dec 2026, Cam's reference clip of a one-handed axe chop: "remake the swing animation using this",
# "30% less follow through", "keep the old leg movement entirely").
# Upper body from the reference: the hand goes up and back over the right shoulder while the chest winds to the right and
# the left arm swings out for balance; a diagonal chop from up-right to down-left with the chest turning hard to the left;
# the weapon carries on past the left hip (70% of the reference's follow-through); then back across the front to the hold.
# Legs, feet and the hips (place and turn) are the approved swing's, key for key: this file only overrides the upper body.
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'swing_keys.py')).read())
_O={f:k for f,k in KEYS}          # the approved swing's keys (legs and hips are taken from these)
FT=float(os.environ.get('FT','.7'))   # share of the reference's follow-through
def mix(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))
LOUT=dict(wrL=(.50,-.10,1.00),poleL=(.5,.7,-.5),hdL=(.5,-.5,-.7),hwL=.3,hsL=OPEN)     # left arm out to the side, low
LIFT2=P(_O[5],spine=(-6,-2),chest=(-14,-2),neck=(7,1),head=(9,0),
    wrR=(-.47,-.02,1.42),poleR=(-.9,.2,-.4),dirR=(-.35,.0,.94),
    wrL=(.40,-.20,1.04),poleL=(.5,.6,-.6),hdL=(.3,-.8,-.5),hwL=.3,hsL=OPEN)
LOAD2=P(_O[10],spine=(-12,-4),chest=(-30,-6),neck=(18,3),head=(20,1),
    wrR=(-.37,.12,1.68),poleR=(-1,.3,.1),dirR=(-.2,.8,.55),**LOUT)
COCK2=P(LOAD2,dz=_O[12]['dz'],chest=(-33,-7),wrR=(-.36,.16,1.68),dirR=(-.15,.88,.42))
DRIVE2=P(_O[14],spine=(2,2),chest=(0,4),neck=(2,-1),head=(0,-2),
    wrR=(-.30,-.22,1.82),poleR=(-1,.2,-.1),dirR=(-.15,.45,.88),
    wrL=(.46,-.02,1.02),poleL=(.5,.8,-.3),hdL=(.4,-.4,-.8),hwL=.3,hsL=OPEN)
_CS,_CC,_CN,_CH=(16,6),(26,10),(-12,-4),(-14,-4)
_CW,_CD=(-.02,-.56,1.10),(.42,-.88,.12)
CONTACT2=P(_O[16],spine=_CS,chest=_CC,neck=_CN,head=_CH,
    wrR=_CW,poleR=(-.6,.3,.7),dirR=_CD,
    wrL=(.36,.06,1.00),poleL=(.4,.8,-.4),hdL=(.2,.2,-1),hwL=.3,hsL=OPEN)
# the reference's full follow-through (FT 1): hand past the left hip, weapon pointing back behind him, chest turned 110 degrees
_FS,_FC,_FN,_FH=(34,10),(56,20),(-22,-2),(-26,-4)
_FW=(.38,-.32,.82)
_d0,_d1=V(_CD).normalized(),V((.55,.55,-.62)).normalized()
FOLLOW3=P(_O[19],spine=mix(_CS,_FS,FT),chest=mix(_CC,_FC,FT),neck=mix(_CN,_FN,FT),head=mix(_CH,_FH,FT),
    wrR=mix(_CW,_FW,FT),poleR=(-.2,-.9,.4),dirR=tuple(_d0.slerp(_d1,FT)),
    wrL=(.31,.14,.97),poleL=(.3,.8,-.5),hdL=(.1,.4,-.9),hwL=.3,hsL=OPEN)
FOLLOW4=P(FOLLOW3,dx=_O[22]['dx'],dy=_O[22]['dy'],dz=_O[22]['dz'],hip=_O[22]['hip'],wrR=mix(_CW,_FW,FT*1.04))
# back across the front of him to the hold
BACK2=P(_O[27],dx=.02,dy=-.035,hip=(10,-2),spine=(8,3),chest=(14,4),neck=(-6,-1),head=(-8,-2),
    wrR=(.02,-.44,1.00),poleR=(-.6,.5,.4),dirR=(.2,-.95,-.2),
    wrL=(.26,-.02,.98),poleL=(.6,.7,-.2),hdL=(0,-.3,-1),hwL=.2,hsL=OPEN)
RECOVER2=P(_O[27],wrR=(-.2,-.4,1.04),chest=(5,0),spine=(2,2))
KEYS=[(1,HOLD),(5,LIFT2),(10,LOAD2),(12,COCK2),(14,DRIVE2),(16,CONTACT2),(19,FOLLOW3),(22,FOLLOW4),(25,BACK2),(28,RECOVER2),(32,HOLD)]
# forearm turn per key (swing.py env TWSET): 16:70,19:-90,22:-90,25:0,28:45 (the weapon points out past the left hip on the
# follow-through; with the hold's turn it pointed back through his legs)
EASE={5:'io',10:'out',12:'io',14:'in',16:'lin',19:'out',22:'out',25:'in',28:'lin',32:'out'}
