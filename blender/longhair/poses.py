"""Every frame of every action the game exports, as bone matrices (with the page's arm set): python3 -I poses.py  -> $HAIRWORK/poses.npz"""
import bpy,sys,os,math,numpy as np
from mathutils import Matrix
M='/home/claude/marlowe/models/'
bpy.ops.wm.open_mainfile(filepath=M+'Marlowe player rigged.blend')
RIG=bpy.data.objects['Marlowe_rig'];sc=bpy.context.scene
ACTIONS=["Punch","Throw","FishCastRod","FishWaitRod","FishCastLine","FishWaitLine","WeldStart","WeldLoop","PickStart","PickLoop","PickEnd","Die","Kick","Slingshot","Swing"]+["Hold_"+k for k in ("bat","pipe","rebar","wraps","slingshot","rocket","washers","nuts","bearings","bottle","brick","rspike","tknife","rod","handline","float","torch","hood","bpins")]
with bpy.data.libraries.load(M+'Marlowe player animations.blend',link=False) as (s,d):d.actions=[a for a in ACTIONS if a in s.actions]
names=[b.name for b in RIG.data.bones];rest={b.name:b.matrix_local.copy() for b in RIG.data.bones}
ARMW,ARMANG=.01,1.
def armset():
    for sd,sg in (('L',1),('R',-1)):
        ps=RIG.pose.bones['shoulder.'+sd];Mx=ps.matrix.copy();Mx.translation.x+=sg*ARMW;ps.matrix=Mx;bpy.context.view_layer.update()
        pu=RIG.pose.bones['upper_arm.'+sd];Mx=pu.matrix.copy();h=Mx.translation.copy()
        pu.matrix=Matrix.Translation(h)@Matrix.Rotation(math.radians(-sg*ARMANG),4,'Y')@Matrix.Translation(-h)@Mx;bpy.context.view_layer.update()
out=[];lab=[]
for an in ['Relaxed','Walk','Jog']+ACTIONS:
    a=bpy.data.actions[an];RIG.animation_data.action=a
    try:RIG.animation_data.action_slot=a.slots[0]
    except Exception:pass
    f0,f1=int(a.frame_range[0]),int(round(a.frame_range[1]))
    for f in range(f0,f1+1):
        sc.frame_set(f);armset()
        out.append(np.array([np.array(RIG.pose.bones[n].matrix@rest[n].inverted()) for n in names]));lab.append('%s:%d'%(an,f))
    print(an,f0,f1)
np.savez(os.path.join(os.environ.get('HAIRWORK','/home/claude/work/hair'),'poses.npz'),M=np.array(out),lab=np.array(lab),bones=np.array(names),rest=np.array([np.array(rest[n]) for n in names]))
print('poses',len(out),names)
# head relative to chest: biggest turns
hi=names.index('head');ci=names.index('chest');mx={}
for Mx,l in zip(out,lab):
    R=np.linalg.inv(Mx[ci][:3,:3])@Mx[hi][:3,:3];ang=math.degrees(math.acos(max(-1,min(1,(np.trace(R)-1)/2))));a=l.split(':')[0]
    if ang>mx.get(a,(0,))[0]:mx[a]=(ang,l,[round(math.degrees(x),0) for x in Matrix(R).to_euler()])
for a,v in mx.items():print('HEADTURN',a,round(v[0],1),v[1],v[2])
