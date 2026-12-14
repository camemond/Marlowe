# Does the skin body (Head points with the 'torso' attribute, body_build.py) poke through any top? Relaxed + Walk + Jog.
# Each point is checked along a ray from its own bone line (torso: spine->neck; arms: upper arm and forearm), posed.
# python3 -I body_clip.py <models dir> <story parts blend with the body>   env FIX=<out blend>: push clipping points in and save
import bpy,sys,math,os
MARG=float(os.environ.get('MARG',1.5))/1000  # how close to the cloth counts as touching
ARMX=float(os.environ.get('ARMX',.27))  # past this the arm is pushed ring by ring; inside it (armpit, shoulder root, deep in every sleeve) point by point
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
MD,SP=sys.argv[-2:]
bpy.ops.wm.open_mainfile(filepath=SP);sc=bpy.context.scene;RIG=bpy.data.objects['Marlowe_rig']
def grab(f,names):
    with bpy.data.libraries.load(f,link=False) as (s,d):d.objects=names
    for o in d.objects:
        sc.collection.objects.link(o);o.parent=RIG;o.matrix_parent_inverse.identity()
        for m in o.modifiers:
            if m.type=='ARMATURE':m.object=RIG
    return d.objects
# (14 Dec 2026, Cam: "only test with our new base clothing and items, all old items need to be redesigned": the old canvas and padded jackets are left out)
ex=grab(MD+'/Marlowe player hawaiian.blend',['Top_hawaii'])
with bpy.data.libraries.load(MD+'/Marlowe player animations.blend',link=False) as (s,d2):
    d2.actions=[a for a in ('Walk','Jog','Relaxed') if a not in bpy.data.actions]
def limit4(o):
    # glTF (the game) keeps the 4 biggest bone weights a point and normalizes them; do the same so this check sees what the game shows
    gi={g.index:g for g in o.vertex_groups}
    for v in o.data.vertices:
        gs=sorted(v.groups,key=lambda g:-g.weight)
        for g in gs[4:]:gi[g.group].remove([v.index])
        t=sum(g.weight for g in gs[:4])
        if t>0:
            for g in gs[:4]:gi[g.group].add([v.index],g.weight/t,'REPLACE')
for o in [o for o in sc.objects if o.type=='MESH' and (o.name.startswith('Top_') or o.name=='Head')]:limit4(o)
head=bpy.data.objects['Head'];TI=[i for i,a in enumerate(head.data.attributes['torso'].data) if a.value]
tops=[o for o in sc.objects if o.type=='MESH' and o.name.startswith('Top_')]
SEG=[('spine','head','neck','head')]+[(b,'head',b,'tail') for s in 'LR' for b in ('upper_arm.'+s,'forearm.'+s)]
def segs():
    out=[]
    for b0,e0,b1,e1 in SEG:
        a=RIG.matrix_world@getattr(RIG.pose.bones[b0],e0);b=RIG.matrix_world@getattr(RIG.pose.bones[b1],e1);out.append((a,b))
    return out
def near(p,a,b):
    d=b-a;t=max(0,min(1,(p-a).dot(d)/d.length_squared));return t,a+d*t
# rest: which line and where along it, for each point
RIG.animation_data_create();RIG.animation_data.action=None
for pb in RIG.pose.bones:pb.matrix_basis.identity()
sc.frame_set(1);bpy.context.view_layer.update()
R=segs();rest=[(head.matrix_world@head.data.vertices[i].co) for i in TI];ASG=[]
for p in rest:
    best=None
    for k,(a,b) in enumerate(R):
        t,c=near(p,a,b)
        if k==0:c=V((c.x,c.y,p.z)) if R[0][0].z<=p.z<=R[0][1].z else c
        L=(p-c).length
        if best is None or L<best[0]:best=(L,k,t)
    ASG.append(best[1:])
# the points body_pitsplit.py put in the armpit's long edges sit on the torso side of the fold: test them from the spine
# (from the arm's line the ray crosses the sleeve first and reads as a poke)
if 'pit' in head.data.attributes:
    PA=head.data.attributes['pit'].data
    for j,i in enumerate(TI):
        if PA[i].value:t,c=near(rest[j],*R[0]);ASG[j]=(0,t)
def ev(o):
    dg=bpy.context.evaluated_depsgraph_get();oe=o.evaluated_get(dg);me=oe.to_mesh()
    vs=[o.matrix_world@v.co for v in me.vertices];fs=[tuple(p.vertices) for p in me.polygons];oe.to_mesh_clear();return vs,fs
# Cam's arm set (14 Dec, as ARMSET in 3d-test/template.html): upper arms ARMANG degrees out, shoulders ARMW m wider a side
from mathutils import Matrix
ARMANG=float(os.environ.get('ARMANG',1));ARMW=float(os.environ.get('ARMW',.01))
def armset():
    for sd,sg in (('L',1),('R',-1)):
        ps=RIG.pose.bones['shoulder.'+sd];M=ps.matrix.copy();M.translation.x+=sg*ARMW;ps.matrix=M;bpy.context.view_layer.update()
        pu=RIG.pose.bones['upper_arm.'+sd];M=pu.matrix.copy();h=M.translation.copy()
        pu.matrix=Matrix.Translation(h)@Matrix.Rotation(math.radians(-sg*ARMANG),4,'Y')@Matrix.Translation(-h)@M;bpy.context.view_layer.update()
res={};DEF={}  # DEF[(key name, point)] = how far in (fraction of its distance from the bone line)
KB=head.data.shape_keys.key_blocks if head.data.shape_keys else None
def keyfor(T):
    k=T.name.replace('Top_','Fit_')
    return k if KB and k in KB else None
def setkey(k):
    if not KB:return
    for kb in KB[1:]:kb.value=1. if kb.name==k else 0.
for act,frames in [('Relaxed',[1]),('Walk',range(1,28,3)),('Jog',range(1,20,3))]:
    a=bpy.data.actions[act];RIG.animation_data.action=a
    try:RIG.animation_data.action_slot=a.slots[0]
    except Exception:pass
    for f in frames:
        sc.frame_set(f);armset();S=segs()
        for T in tops:
            kn=keyfor(T);setkey(kn);hv,_=ev(head)
            v,fs=ev(T);b=BVHTree.FromPolygons(v,fs);n=0;mx=0
            for j,i in enumerate(TI):
                p=hv[i];k,t=ASG[j];a_,b_=S[k];c=a_.lerp(b_,t)
                if k==0:c=V((c.x,c.y,p.z))
                dv=p-c;L=dv.length
                if L<1e-6:continue
                h=b.ray_cast(c,dv.normalized(),L+.05)
                # a hit closer than half the way out is the sleeve folding over the bone line at a bent elbow, not the skin poking out
                over=0;arm=k and abs(rest[j].x)>ARMX
                if arm and .40<abs(rest[j].x)<.54:continue  # the elbow: a bent sleeve folds into the crook there, it isn't skin showing
                # arms: only a hit well out along the ray counts; the sleeve's own folds (armpit gusset with the arm down, inside
                # of a bent elbow) cross the arm and used to dig grooves (Cam: the dent)
                if h[0] is not None and (.6 if arm else .5)*L<h[3]<L+MARG:over=L+MARG-h[3]
                # nearest cloth: outside it (or within MARG) is a poke even where the ray from the bone runs along the cloth
                q,nn,_,dd=b.find_nearest(p,.02) if not arm else (None,None,None,None)
                # (q-c) under half the way out is again a sleeve folding over the bone line at a bent elbow
                if q is not None and nn.dot(dv.normalized())>.2 and (q-c).length>.5*L and (p-q).dot(nn)>-MARG:
                    cs=max(.3,abs(dv.normalized().dot(nn)));over=max(over,((p-q).dot(nn)+MARG)/cs)
                if over>0:
                    n+=1;mx=max(mx,over);DEF[(kn,i)]=max(DEF.get((kn,i),0),over/L)
            if n and (T.name not in res or mx>res[T.name][1]):res[T.name]=(n,mx,act,f)
setkey(None)
print('BODY CLIP',{k:(v[0],round(v[1]*1000,1),v[2],v[3]) for k,v in res.items()} or 'none')
print('points',len(DEF))
if os.environ.get('FIX') and DEF:
    RIG.animation_data.action=None
    for pb in RIG.pose.bones:pb.matrix_basis.identity()
    sc.frame_set(1);mi=head.matrix_world.inverted()
    # arms (past |x| .2): push the whole ring round the arm's line, at most ARMCAP a pass, so the arm stays round (Cam: the dent)
    ARMCAP=float(os.environ.get('ARMCAP',.06));RING={};ARMMIN=float(os.environ.get('ARMMIN',.92))
    NATR=[a.value for a in head.data.attributes['arm_nat'].data] if 'arm_nat' in head.data.attributes else None
    for (kn,i),fr in list(DEF.items()):
        j=TI.index(i);k,t=ASG[j]
        if k and abs((head.matrix_world@head.data.vertices[i].co).x)>ARMX:
            p=head.matrix_world@head.data.vertices[i].co;key=(kn,p.x>0,int(abs(p.x)/.02))
            RING[key]=max(RING.get(key,0),min(fr,ARMCAP));del DEF[(kn,i)]
    for (kn,sd,b),fr in list(RING.items()):
        for d in (-1,1):RING[(kn,sd,b+d)]=max(RING.get((kn,sd,b+d),0),fr*.5)
    for (kn,sd,b),fr in RING.items():
        data=KB[kn].data if kn else KB[0].data
        for i in TI:
            p=head.matrix_world@data[i].co
            if abs(p.x)<=ARMX or (p.x>0)!=sd or int(abs(p.x)/.02)!=b:continue
            ax=V((p.x,.01,1.41));r=(p-ax).length;nat=NATR[i] if NATR else 0
            rn=max(r*(1-fr),nat*ARMMIN) if nat else r*(1-fr);data[i].co=mi@(ax+(p-ax)*(rn/max(r,1e-6)))
            if not kn:head.data.vertices[i].co=data[i].co
    for (kn,i),fr in DEF.items():
        j=TI.index(i);k,t=ASG[j];a_,b_=R[k];c=a_.lerp(b_,t)
        data=KB[kn].data if kn else (KB[0].data if KB else head.data.vertices)
        p=head.matrix_world@data[i].co
        if k==0:c=V((c.x,c.y,p.z))
        L=(p-c).length;data[i].co=mi@(c+(p-c)*max(.3,(L*(1-fr)-.0025)/L))
        if not kn and KB:head.data.vertices[i].co=KB[0].data[i].co
    # Heavy is Manny's belly field on the basis: rebuild it from the basis as it is now
    if KB and 'Heavy' in KB:
        def _g(d2,s_):return math.exp(-d2/(2*s_*s_))
        def _cl(x_,a=0,b=1):return max(a,min(b,x_))
        def _sm(x_):x_=_cl(x_);return x_*x_*(3-2*x_)
        def heavy(co):
            x_,y_,z_=co;k=_g(x_*x_*.5+(z_-1.08)**2,.14)*(1-_sm((abs(x_)-.26)/.06))
            if y_<.03:y_-=.1*k*_cl((.03-y_)/.12)
            x_*=1+.16*k;y_*=1+.06*k;return V((x_,y_,z_))
        mw=head.matrix_world
        for i in TI:KB['Heavy'].data[i].co=mw.inverted()@heavy(mw@KB[0].data[i].co)
    for o in ex:bpy.data.objects.remove(o)
    bpy.ops.wm.save_as_mainfile(filepath=os.environ['FIX']);print('pushed in and saved')
