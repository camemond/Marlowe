# Marlowe: one-handed melee swing (bat, steel pipe, rebar club in the right hand) and an idle hold for each of the 19
# approved held items, keyed on the player rig. Cam approved the swing (after 10 rounds) and all 19 holds on 12 Dec 2026: FINAL.
# Output actions: "Swing" (32 frames at 24 fps, play once, starts and ends on the melee hold) and "Hold_<item>" for every item
# (1 frame each, like Relaxed): bat pipe rebar wraps slingshot rocket washers nuts bearings bottle brick rspike tknife rod
# handline float torch hood bpins.
# Source blends: repo models/Marlowe player animations.blend (FINAL tracks, untouched) and models/Marlowe held items.blend
# (approved Held_* items with their grips, untouched).
# Game build (12 Dec 2026), from the blends as they were before this script ever ran (git show HEAD~:models/...):
#   HELDOUT=<repo>/models/"Marlowe held items.blend" python3 -I swing.py <old animations.blend> <old held items.blend> \
#       <repo>/models/"Marlowe player animations.blend" blend
#   then blender/export3d.py and 3d-test/build.py. Other modes: other / oclip (Cam's approved actions with the new grips).
# Usage: python3 -I swing.py <animations.blend> <held items.blend> <outdir> export|props|test
#   export -> "Marlowe player swing.glb" (game, no items); props -> "Marlowe swing preview.glb" (adds every Held_* object on its
#   bone at its approved grip, for the preview page); test -> still renders (env KF=frames of Swing, HOLDS=item ids, ANG, EL).
# Same solver as the FINAL slingshot (two-bone arm IK: wrist targets + elbow poles). A hand can also be turned so a vector of
# the item it holds ('iv', item frame) points along 'dir' (world); of the turns that do that, the one with the least bent
# wrist is kept, plus 'bias' degrees; 'bw' blends from the plain hand (0) to that (1).
import bpy,sys,math,os
from mathutils import Quaternion, Vector as V, Matrix, Quaternion as Q
SRC,HELD,OUT,MODE=sys.argv[-4],sys.argv[-3],sys.argv[-2],sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=SRC)
sc=bpy.context.scene;rig=bpy.data.objects['Marlowe_rig'];BD=rig.data.bones
# ---- the approved items and their grips (each in its bone's unscaled frame)
with bpy.data.libraries.load(HELD,link=False) as (src,dst):
    dst.objects=[n for n in src.objects if n.startswith('Held_')]
HELDO={o.name[5:]:o for o in dst.objects}
for o in dst.objects:o.hide_render=True
def gripM(o):g=list(o['grip']);return Matrix([g[0:4],g[4:8],g[8:12],g[12:16]])
GRIP={k:gripM(o) for k,o in HELDO.items() if 'grip' in o}
# round 3 grips (Cam: items went through the hand): the handle sits across the closed palm (hand local: thumb -X, palm -Z,
# fingers +Y) instead of along the bone. Items, with what moves with them (tips/rest of the slingshots), get new grips here.
OLDGRIP={k:v.copy() for k,v in GRIP.items()}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'grips.py')).read())
if os.environ.get('OLD'):GRIP={k:v.copy() for k,v in OLDGRIP.items()}
ORDER=['hips','spine','chest','neck','head']+[b+s for s in('.L','.R') for b in('shoulder','upper_arm','forearm','hand','thigh','shin','foot')]
def RX(d):return Matrix.Rotation(math.radians(d),3,'X')
def RZ(d):return Matrix.Rotation(math.radians(d),3,'Z')
I3=Matrix.Identity(3)
def rest_dir(n):b=BD[n];return (b.tail_local-b.head_local).normalized()
def aim(n,d,roll=0):
    d=V(d).normalized();G=rest_dir(n).rotation_difference(d).to_matrix()
    return Q(d,math.radians(roll)).to_matrix()@G
def lerp(a,b,t):
    if isinstance(a,str):return a if t<.5 else b
    if isinstance(a,(int,float)):return a+(b-a)*t
    return tuple(x+(y-x)*t for x,y in zip(a,b))
def ik(S0,T,l1,l2,pole):
    d=min((T-S0).length,l1+l2-1e-4);u=(T-S0).normalized();a=(l1*l1-l2*l2+d*d)/(2*d);h=math.sqrt(max(0,l1*l1-a*a))
    w=(pole-u*pole.dot(u)).normalized();return S0+u*a+w*h,S0+u*d
def item_hand(s,it,iv,D,fd,bias):
    MR=BD['hand'+s].matrix_local.to_3x3();Arest=(MR@(GRIP[it].to_3x3()@V(iv))).normalized();Yrest=(MR@V((0,1,0))).normalized()
    D=V(D).normalized();G0=Arest.rotation_difference(D).to_matrix();best=None
    for k in range(72):
        G=Q(D,math.radians(k*5)).to_matrix()@G0;sc_=(G@Yrest).dot(fd)
        if best is None or sc_>best[0]:best=(sc_,k*5)
    LASTK[s]=best[1]
    return Q(D,math.radians(best[1]+bias)).to_matrix()@G0
LASTK={}
LASTG={}
def wrist_hand(s,hd,roll,tw,ck,fx):
    # the hand straight on the forearm, turned tw degrees about it, then bent at the wrist: ck about the palm normal
    # (cocking the weapon toward the thumb or the little finger) and fx about the knuckle line (bending forward or back)
    Mr=BD['hand'+s].matrix_local.to_3x3();Gd=aim('hand'+s,hd,roll+tw)
    return Gd@Mr@Q(V((0,0,1)),math.radians(ck)).to_matrix()@Q(V((1,0,0)),math.radians(fx)).to_matrix()@Mr.inverted()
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
            m=1 if s=='.L' else -1;roll=p['roll'+S]*m
            Sh=pos[n];K,W=ik(Sh,V(p['wr'+S]),b.length,BD['forearm'+s].length,V(p['pole'+S]))
            put(n,aim(n,K-Sh,roll*.4));pos['forearm'+s]=K;put('forearm'+s,aim('forearm'+s,W-K,roll));pos['hand'+s]=W
            fd=(W-K).normalized();hd=fd.lerp(V(p['hd'+S]).normalized(),p['hw'+S]).normalized()
            Gd=aim('hand'+s,hd,roll)
            if 'wq'+S in p:
                Gd=G['forearm'+s]@Quaternion(p['wq'+S]).to_matrix()
            elif p.get('cw'+S,0)>0:
                Gd=wrist_hand(s,hd,roll,p['tw'+S],p['ck'+S],p['fx'+S])
            elif p.get('bw'+S,0)>0:
                Gb=item_hand(s,p['it'+S],p['iv'+S],p['dir'+S],fd,p.get('bias'+S,0))
                Gd=Gd.to_quaternion().slerp(Gb.to_quaternion(),p['bw'+S]).to_matrix()
            put('hand'+s,Gd);continue
        put(n,Gp@rel.get(n,I3))
    LASTG.clear();LASTG.update(G)
    return q,pos
FIST=(1.08,.72,1.08);PINCH=(1.05,.82,1.05);OPEN=(1,1,1)
LANK=(.12,-.11,.1);RANK=(-.13,.13,.1)
START=dict(dx=0,dy=0,dz=-.02,hip=(-4,0),spine=(0,2),chest=(0,0),neck=(2,0),head=(2,-3),sh=(0,0),
    ankL=LANK,turnL=-2,pitchL=0,ankR=RANK,turnR=-14,pitchR=0,rollL=0,rollR=0,twL=0,twR=0,ckL=0,ckR=0,fxL=0,fxR=0,cwL=0,cwR=0,hwL=0,hwR=0,hdL=(0,-1,0),hdR=(0,-1,0),
    bwL=0,bwR=0,itL='bat',itR='bat',ivL=(1,0,0),ivR=(1,0,0),dirL=(0,-1,0),dirR=(0,-1,0),biasL=0,biasR=0,hsL=OPEN,hsR=OPEN)
def armfix(p,upL=(.34,-.06,-.94),foL=(.26,-.3,-.92),upR=(-.34,-.06,-.94),foR=(-.26,-.3,-.92)):
    p=dict(p,wrL=(1,0,0),poleL=(0,1,0),wrR=(-1,0,0),poleR=(0,1,0));_,pos=solve(p)
    for S,up,fo in(('L',upL,foL),('R',upR,foR)):
        Sh=pos['upper_arm.'+S];K=Sh+V(up).normalized()*BD['upper_arm.'+S].length;W=K+V(fo).normalized()*BD['forearm.'+S].length
        u=(W-Sh).normalized();pl=(K-Sh)-u*(K-Sh).dot(u);p['wr'+S]=tuple(W);p['pole'+S]=tuple(pl.normalized())
    return p
START=armfix(START)
def P(base,**k):d=dict(base);d.update(k);return d
exec(open(os.environ.get('KEYS',os.path.join(os.path.dirname(os.path.abspath(__file__)),'swing_keys.py'))).read())
def ease(t,k):return 1-(1-t)**3 if k=='out' else (t*t if k=='in' else (t if k=='lin' else t*t*(3-2*t)))
def at(fr):
    for (f0,a),(f1,b) in zip(KEYS,KEYS[1:]):
        if f0<=fr<=f1:
            t=ease((fr-f0)/(f1-f0),EASE[f1]);p={}
            for k in a:
                if k[:3]=='dir':
                    va,vb=V(a[k]).normalized(),V(b[k]).normalized();p[k]=tuple(va.slerp(vb,t)) if va.dot(vb)>-.99 else lerp(a[k],b[k],t)
                else:p[k]=lerp(a[k],b[k],t)
            return p
def apply(p):
    q,pos=solve(p)
    for n in ORDER:
        pb=rig.pose.bones[n];pb.rotation_mode='QUATERNION';pb.rotation_quaternion=q[n];pb.location=(0,0,0)
    rig.pose.bones['hand.L'].scale=p['hsL'];rig.pose.bones['hand.R'].scale=p['hsR']
    M=BD['hips'].matrix_local.to_3x3();rig.pose.bones['hips'].location=M.inverted()@V((p.get('dx',0),p.get('dy',0),p['dz']))
    return pos
def key(fr):
    for pb in rig.pose.bones:
        pb.keyframe_insert('rotation_quaternion',frame=fr)
        if pb.name=='hips':pb.keyframe_insert('location',frame=fr)
        if pb.name[:5]=='hand.':pb.keyframe_insert('scale',frame=fr)
r3=lambda v:tuple(round(c,3) for c in v)
for f,k in KEYS:
    q,pos=solve(k);print('KEY',f,'wristR',r3(pos['hand.R']),'elR',r3(pos['forearm.R']),'wristL',r3(pos['hand.L']))
if os.environ.get('FIT'):
    # for each swing key, find the forearm turn and wrist bend that point the weapon along that key's dirR
    for f,k in KEYS:
        if f not in (15,18):continue
        _,pos=solve(k);fd=(pos['hand.R']-pos['forearm.R']).normalized()
        MR=BD['hand.R'].matrix_local.to_3x3();iv=MR@(GRIP['bat'].to_3x3()@V((1,0,0)))
        print('FD',f,r3(fd))
        for tw in (-200,-180,-160,-140):
            for ck in (-40,-20,0,20):
                print(' ',f,tw,ck,[(fx,r3((wrist_hand('.R',fd,-k['rollR'],tw,ck,fx)@iv).normalized())) for fx in (-50,0,50)])
    raise SystemExit
def wrist_rel(k,prev):
    # the hand rotation, relative to the forearm, that points the weapon along k's dirR and turns the wrist least from prev
    solve(P(k,bwR=0));F=LASTG['forearm.R']
    MR=BD['hand.R'].matrix_local.to_3x3();A=(MR@(GRIP[k['itR']].to_3x3()@V(k['ivR']))).normalized()
    D=V(k['dirR']).normalized();G0=A.rotation_difference(D).to_matrix();best=None
    for a in range(0,360,2):
        R=(F.inverted()@Q(D,math.radians(a)).to_matrix()@G0).to_quaternion()
        c=R.rotation_difference(prev).angle
        if best is None or c<best[0]:best=(c,R)
    return best[1]
solve(KEYS[0][1]);R0=(LASTG['forearm.R'].inverted()@LASTG['hand.R']).to_quaternion();WQ={KEYS[0][0]:R0}
# Round 8 (Cam: "the wrist is cocked weird, remove that"): one neutral wrist for the whole swing and the melee holds,
# the hand straight on the forearm, turned only about the forearm (tw); the arm alone aims the weapon
def neutral_wq(k,tw):
    _,pos=solve(P(k,bwR=0));F=LASTG['forearm.R'];fd=(pos['hand.R']-pos['forearm.R']).normalized()
    return (F.inverted()@wrist_hand('.R',fd,-k['rollR'],tw,0,0)).to_quaternion()
def wdir(k,R):
    solve(P(k,bwR=0));MR=BD['hand.R'].matrix_local.to_3x3();A=MR@(GRIP[k['itR']].to_3x3()@V(k['ivR']))
    return (LASTG['forearm.R']@R.to_matrix()@A).normalized()
# the ready hold: same idea, wrist straight; pick the elbow's place and the forearm turn so the weapon points forward
k=KEYS[0][1];D=V(k['dirR']).normalized();_,pos=solve(P(k,bwR=0));S0=pos['upper_arm.R'];ax=(V(k['wrR'])-S0).normalized()
u=(V(k['poleR'])-ax*V(k['poleR']).dot(ax)).normalized();w=ax.cross(u);best=None
for pa in range(-60,61,10):
    pole=tuple(u*math.cos(math.radians(pa))+w*math.sin(math.radians(pa)));kk=P(k,poleR=pole,bwR=0)
    for t in range(-180,180,5):
        sc_=wdir(kk,neutral_wq(kk,t)).dot(D)-.002*abs(pa)
        if best is None or sc_>best[0]:best=(sc_,pole,t)
HOLD=P(k,poleR=best[1]);TWN=best[2];KEYS[0]=(KEYS[0][0],HOLD);KEYS[-1]=(KEYS[-1][0],HOLD)
for it in('bat','pipe','rebar'):HOLDS[it]=P(HOLDS[it],poleR=best[1])
WQN=neutral_wq(HOLD,TWN);print('NEUTRAL tw',TWN,'hold dot',round(best[0],2))
# per key: keep the wrist straight (ck=fx=0); pick the forearm turn tw and the elbow's place around the shoulder-wrist
# line (pole) that best point the weapon along dirR. On the downswing (ELBOW_IN keys) the elbow's sideways distance
# from the shoulder is held to half of what the round-7 swing had (Cam: "bring it in by 50%").
ELBOW_IN={}
# Round 9 (Cam: "keep the elbow straight on the downswing"): on these keys the wrist goes out to the arm's full
# reach along the shoulder-to-wrist line, so the arm is straight (STRAIGHT[f] = share of full reach)
STRAIGHT={int(a):float(b) for a,b in (x.split(':') for x in os.environ.get('STRAIGHT','14:.985,16:.985').split(','))}
LARM=BD['upper_arm.R'].length+BD['forearm.R'].length
for i,(f,k) in enumerate(KEYS):
    if f in STRAIGHT:
        _,pos=solve(P(k,bwR=0));S0=pos['upper_arm.R'];d=(V(k['wrR'])-S0).normalized()
        KEYS[i]=(f,P(k,wrR=tuple(S0+d*LARM*STRAIGHT[f])));ELBOW_IN.pop(f,None)
TWK={};prevtw=None
for i,(f,k) in enumerate(KEYS):
    if i==0 or i==len(KEYS)-1:continue
    D=V(k['dirR']).normalized();_,pos=solve(P(k,bwR=0));S0=pos['upper_arm.R'];W=V(k['wrR']);ax=(W-S0).normalized()
    el0=pos['forearm.R'];lat0=el0.x-S0.x
    u=(V(k['poleR'])-ax*V(k['poleR']).dot(ax)).normalized();w=ax.cross(u);best=None
    for pa in range(-90,91,10):
        pole=tuple(u*math.cos(math.radians(pa))+w*math.sin(math.radians(pa)))
        kk=P(k,poleR=pole,bwR=0);_,pp=solve(kk);lat=pp['forearm.R'].x-S0.x
        pen=0
        if f in ELBOW_IN:pen+=8*abs(lat-lat0*ELBOW_IN[f])
        else:pen+=.5*abs(math.radians(pa))*.3
        for t in range(-180,180,10):
            if prevtw is not None and abs(t-prevtw)>90:continue
            sc_=wdir(kk,neutral_wq(kk,t)).dot(D)-pen-(.002*abs(t-prevtw) if prevtw is not None else 0)
            if best is None or sc_>best[0]:best=(sc_,pole,t,lat,wdir(kk,neutral_wq(kk,t)).dot(D))
    _,pole,t,lat,dt=best;KEYS[i]=(f,P(k,poleR=pole));TWK[f]=t;prevtw=t
    print('PICK',f,'tw',t,'dot',round(dt,2),'elbow side',round(lat0,3),'->',round(lat,3))
for it in('bat','pipe','rebar'):HOLDS[it]=P(HOLDS[it],wqR=tuple(WQN))
R0=WQN;WQ={KEYS[0][0]:R0}
prev=R0
# Round 10 (Cam: "after hitting the target the wrist rotates and the bat twists"): from the hit to the end the
# forearm keeps the hold's turn, so the weapon settles back without rolling
for f in TWK:
    if f>=16:TWK[f]=TWN
for kv in os.environ.get('TWSET','').split(','):
    if kv:a_,b_=kv.split(':');TWK[int(a_)]=float(b_)
for f,k in KEYS:print('TWK',f,TWK.get(f,TWN),'weapon',r3(wdir(k,neutral_wq(k,TWK.get(f,TWN)))))
for f,k in KEYS[1:-1]:WQ[f]=neutral_wq(k,TWK[f])
WQ[KEYS[-1][0]]=R0
if os.environ.get('DIAG'):
    for (f0,_),(f1,_) in zip(KEYS,KEYS[1:]):
        d=WQ[f0].rotation_difference(WQ[f1]);ax=d.axis;ya=(BD['forearm.R'].matrix_local.to_3x3()@V((0,1,0)))
        print('WQ',f0,'->',f1,'wrist turns',round(math.degrees(d.angle)),'deg')
_at=at
def at(fr):
    p=_at(fr)
    for (f0,a),(f1,b) in zip(KEYS,KEYS[1:]):
        if f0<=fr<=f1:
            t=ease((fr-f0)/(f1-f0),EASE[f1]);qa,qb=WQ[f0],WQ[f1].copy()
            if qa.dot(qb)<0:qb.negate()
            p['wqR']=tuple(qa.slerp(qb,t))
            if f0 in STRAIGHT and f1 in STRAIGHT:
                # keep the arm straight between two straight keys: wrist on the arc around the shoulder, not the chord
                _,pp=solve(P(p,bwR=0));S0=pp['upper_arm.R'];sh=STRAIGHT[f0]+(STRAIGHT[f1]-STRAIGHT[f0])*t
                p['wrR']=tuple(S0+(V(p['wrR'])-S0).normalized()*LARM*sh)
            return p
rig.animation_data_create();rig.animation_data.action=None
ACTS={}
if MODE=='only' and 'Swing' in bpy.data.actions:
    # remake: the Swing already in the blend is kept as Swing_old (not exported); only the first one ever is kept
    o_=bpy.data.actions['Swing']
    if 'Swing_old' in bpy.data.actions:bpy.data.actions.remove(o_)
    else:o_.name='Swing_old';o_.use_fake_user=True
act=bpy.data.actions.new('Swing');rig.animation_data.action=act
PREVQ=None
for fr in range(1,KEYS[-1][0]+1):
    apply(at(fr));key(fr)
    if os.environ.get('DIAG'):
        q,_=solve(at(fr));bpy.context.view_layer.update()
        hq=(rig.matrix_world@rig.pose.bones['hand.R'].matrix).to_quaternion();fq=(rig.matrix_world@rig.pose.bones['forearm.R'].matrix).to_quaternion()
        tw=(fq.inverted()@hq).to_euler()
        print('DIAG',fr,'k',LASTK.get('.R'),'dHand',round(math.degrees(hq.rotation_difference(PREVQ).angle),1) if PREVQ else 0,'wristrel',tuple(round(math.degrees(a)) for a in tw))
        PREVQ=hq
ACTS['Swing']=act
for it,hp in HOLDS.items():
    a=bpy.data.actions.new('Hold_'+it);rig.animation_data.action=a;apply(hp);key(1);ACTS['Hold_'+it]=a
rig.animation_data.action=None
if MODE=='only':
    # mode only (env KEYS=<keys file>): write just the Swing into the animations blend OUT; holds, grips and items untouched
    for n_,a_ in list(ACTS.items()):
        if n_!='Swing':bpy.data.actions.remove(a_)
    act.use_fake_user=True;bpy.ops.wm.save_as_mainfile(filepath=OUT);print('saved Swing only',OUT);sys.exit()
def unscaled(M):l,r,_=M.decompose();return Matrix.Translation(l)@r.to_matrix().to_4x4()
# what each hold shows (the page uses the same table)
SHOW={'bat':['bat'],'pipe':['pipe'],'rebar':['rebar'],'wraps':['wraps'],'slingshot':['slingshot'],'rocket':['rocket'],
  'washers':['slingshot','washers'],'nuts':['slingshot','nuts'],'bearings':['rocket','bearings'],'bottle':['bottle'],'brick':['brick'],
  'rspike':['rspike'],'tknife':['tknife'],'rod':['rod'],'handline':['spool'],'float':['float'],'torch':['torch'],'hood':['hood'],'bpins':['pick','tension']}
if MODE=='blend':
    # game: save Swing and every Hold_<item> into the animations blend (OUT is the file to write) and the new grips into the
    # held items blend (env HELDOUT, default: overwrite HELD)
    for a_ in ACTS.values():a_.use_fake_user=True
    bpy.ops.wm.save_as_mainfile(filepath=OUT);print('saved',OUT,sorted(ACTS))
    # the rod and the torch only show while fishing and welding, whose approved moves were made with the old grips (the new
    # ones point the rod at the ground and the nozzle up), so those keep the old grips. bat/pipe/rebar also keep their old
    # grip as 'grip_punch': the page eases to it during the Punch (block with a weapon), where the new grip runs the
    # weapon through his left arm and chest for frames 4-6
    KEEP=os.environ.get('KEEPOLD','rod,rod_tip,torch').split(',')
    G2={k:[v[i][j] for i in range(4) for j in range(4)] for k,v in GRIP.items() if k not in KEEP}
    GP_={k:[OLDGRIP[k][i][j] for i in range(4) for j in range(4)] for k in('bat','pipe','rebar')}
    bpy.ops.wm.open_mainfile(filepath=HELD);n=0
    for o in bpy.data.objects:
        k=o.name[5:]
        if o.name.startswith('Held_') and k in G2 and 'grip' in o and max(abs(a-b) for a,b in zip(o['grip'],G2[k]))>1e-6:o['grip']=G2[k];n+=1;print('grip',k)
        if o.name.startswith('Held_') and k in GP_ and 'grip_punch' not in o:o['grip_punch']=GP_[k];print('grip_punch',k)
    bpy.ops.wm.save_as_mainfile(filepath=os.environ.get('HELDOUT',HELD));print('grips changed',n);sys.exit()
if MODE in('other','oclip'):
    # Cam's approved actions with the new grips: renders (other) or a weapon-vs-body clip check (oclip)
    # env OACT action, KF frames, ITEM item (shown with SHOW), OLD=1 uses the grips from before
    an=os.environ.get('OACT','Punch');act_=bpy.data.actions[an];rig.animation_data.action=act_
    if MODE=='oclip':
        exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'clip.py')).read())
        for o in HELDO.values():sc.collection.objects.link(o)
        NEWG={k:v.copy() for k,v in GRIP.items()}
        bad=0;f0,f1=int(act_.frame_range[0]),int(act_.frame_range[1])
        for it in os.environ.get('ITEMS','bat').split(','):
            hb=HELDO[it]['bone']
            for f4 in range(f0*4,f1*4+1):
                fr=f4/4;sc.frame_set(int(fr),subframe=fr-int(fr));bpy.context.view_layer.update()
                if os.environ.get('PBLEND'):
                    pw=0 if fr<1 else (fr-1)/2.5 if fr<3.5 else 1 if fr<12 else 1-(fr-12)/6 if fr<18 else 0;pw=pw*pw*(3-2*pw)
                    l0,r0,s0=NEWG[it].decompose();l1,r1,_=OLDGRIP[it].decompose()
                    GRIP[it]=Matrix.Translation(l0.lerp(l1,pw))@r0.slerp(r1,pw).to_matrix().to_4x4()
                V_,F_,TAG,KEY=body_faces();wv,wf=weapon_faces(it);B=BVHTree.FromPolygons(wv,wf)
                keep=[i for i,t in enumerate(TAG) if t!=hb];TB=BVHTree.FromPolygons(V_,[F_[i] for i in keep])
                h=sorted({TAG[keep[b]] for a,b in B.overlap(TB)})
                if h:bad+=1;print('OCLIP',an,it,fr,h)
        print('OCLIPTOTAL',an,bad);sys.exit()
    MODE='test';os.environ.setdefault('KF','');OTHER=an
else:OTHER=None
if MODE=='clip':
    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'clip.py')).read())
    for o in HELDO.values():sc.collection.objects.link(o)
    run_clip(os.environ.get('ITEMS','bat,pipe,rebar').split(','));sys.exit()
if MODE=='test':
    for o in sc.objects:
        if o.type=='MESH' and (o.name.startswith('Hair_') or o.name.startswith('Beard_')):o.hide_render=o.name!='Hair_buzz'
    for o in HELDO.values():sc.collection.objects.link(o);o.hide_render=True
    w=HELDO['wraps'];w.parent=rig
    for md in w.modifiers:
        if md.type=='ARMATURE':md.object=rig
    cam=sc.camera or bpy.data.objects['cam'];cam.data.type='ORTHO';sc.render.engine='CYCLES';sc.cycles.samples=10;sc.cycles.device='CPU'
    sc.view_settings.view_transform='Standard'
    wd=sc.world or bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True;wd.node_tree.nodes['Background'].inputs[0].default_value=(.25,.27,.32,1)
    def shoot(fn,ang,el=84,scale=2.5,ctr=V((0,-.2,1.0)),res=(300,380)):
        cam.data.ortho_scale=scale;sc.render.resolution_x,sc.render.resolution_y=res
        r=math.radians(ang-90);d=6;cam.location=(ctr.x+d*math.cos(r)*math.sin(math.radians(el)),ctr.y+d*math.sin(r)*math.sin(math.radians(el)),ctr.z+d*math.cos(math.radians(el)));cam.rotation_euler=(math.radians(el),0,r+math.pi/2)
        sc.render.filepath=fn;bpy.ops.render.render(write_still=True)
    ANG=tuple(int(x) for x in os.environ.get('ANG','0,90,-45').split(','));EL=int(os.environ.get('EL','84'))
    def place(show):
        bpy.context.view_layer.update()
        for k,o in HELDO.items():
            o.hide_render=k not in show
            if k in show and 'bone' in o:
                pb=rig.pose.bones[o['bone']];o.parent=None;o.matrix_world=unscaled(rig.matrix_world@pb.matrix)@GRIP[k]
        if 'float' in show:
            fo=HELDO['float']
            if 'rod' in show:t=(unscaled(rig.matrix_world@rig.pose.bones['hand.R'].matrix)@GRIP['rod_tip']).translation;fo.matrix_world=Matrix.Translation(t+V((0,0,-.5)))
            else:t=(unscaled(rig.matrix_world@rig.pose.bones['hand.R'].matrix)@GRIP['pinch']).translation;fo.matrix_world=Matrix.Translation(t+V((0,0,-.02)))
    item=os.environ.get('ITEM','bat')
    for fr in [int(x) for x in os.environ.get('KF','').split(',') if x]:
        rig.animation_data.action=bpy.data.actions[OTHER] if OTHER else act;sc.frame_set(fr);place(SHOW[item])
        for ang in ANG:shoot(OUT+'/t%02d_%d.png'%(fr,ang),ang,el=EL)
    for i,it in enumerate([x for x in os.environ.get('HOLDS','').split(',') if x]):
        rig.animation_data.action=ACTS['Hold_'+it];sc.frame_set(1);place(SHOW[it]+(['float'] if it=='rod' else []))
        if os.environ.get('CLOSE'):
            hs=[HELDO[k] for k in SHOW[it] if k in HELDO and 'bone' in HELDO[k]]
            bn=[o['bone'] for o in hs] or ['hand.R'];c=sum(((rig.matrix_world@rig.pose.bones[b].matrix).translation for b in bn),V())/len(bn)
            for ang in ANG:shoot(OUT+'/h%02d%s_%d.png'%(i,it,ang),ang,el=EL,scale=float(os.environ.get('SC','.45')),ctr=c,res=(300,300))
        else:
            for ang in ANG:shoot(OUT+'/h%02d%s_%d.png'%(i,it,ang),ang,el=EL,scale=float(os.environ.get('SC','2.2')),ctr=V((0,-.15,float(os.environ.get('CZ','1.0')))))
    sys.exit()
for n,a in ACTS.items():
    tr=rig.animation_data.nla_tracks.new();tr.name=n;tr.strips.new(n,1,a)
print('TRACKS',[t.name for t in rig.animation_data.nla_tracks])
if MODE=='props':
    # like export3d.py: rigid items on their bone at the stored grip (bone's unscaled rest frame), the wraps skinned, the rest free
    rig.data.pose_position='REST';bpy.context.view_layer.update()
    for k,o in HELDO.items():
        sc.collection.objects.link(o);o.hide_render=False
        if 'bone' in o:
            l,r,_=(rig.matrix_world@BD[o['bone']].matrix_local).decompose()
            o.parent=rig;o.parent_type='BONE';o.parent_bone=o['bone'];bpy.context.view_layer.update()
            o.matrix_world=Matrix.Translation(l)@r.to_matrix().to_4x4()@GRIP[k]
        else:
            mw=o.matrix_world.copy();o.parent=rig;o.matrix_parent_inverse.identity();o.matrix_world=mw
            for md in o.modifiers:
                if md.type=='ARMATURE':md.object=rig
    bpy.context.view_layer.update();rig.data.pose_position='POSE'
for x in sc.objects:x.select_set(x.type in('MESH','ARMATURE','EMPTY'))
sc.render.fps=24
bpy.ops.export_scene.gltf(filepath=OUT+('/Marlowe swing preview.glb' if MODE=='props' else '/Marlowe player swing.glb'),use_selection=True,export_animations=True,export_animation_mode='NLA_TRACKS')
