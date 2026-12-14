# Can the skin body be SEEN through a top? (14 Dec 2026, after Cam found skin at the back of the armpit that body_clip.py
# missed: a face cutting through the shirt between its corners.) Like the browser pick test: points inside every body face
# (torso and arm root, rest |x| < FX, below the neck opening) are looked at from cameras all round the body; a point counts
# when the first thing a ray from the camera meets is the body itself, right at that point. Relaxed + Walk + Jog with
# Cam's arm set, every top with its own Fit_ key (the two jackets on the basis).
# python3 -I body_seen.py <models dir> <story parts blend with the body>
#   env FACES=<json> writes the seen faces (sorted point indices); FIX=<out blend> pushes their corners in (STEP a pass) and saves
import os,math
SRC=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'body_clip.py')).read()
exec(SRC[:SRC.index('for act,frames in')])  # body_clip.py's setup: rig, tops, keys, arm set, bone lines (segs, ASG, rest)
FX=float(os.environ.get('FX',.30));ZTOP=float(os.environ.get('ZTOP',1.43));STEP=float(os.environ.get('STEP',.04));YMIN=float(os.environ.get('YMIN',-.02));SMARG=float(os.environ.get('SMARG',3))/1000
SAMP=[(u,w) for u in (.1,.3,.5,.7) for w in (.1,.3,.5,.7) if u+w<.92]
TS=set(TI);J={i:j for j,i in enumerate(TI)}
RV=[head.matrix_world@v.co for v in head.data.vertices]
FACES=[tuple(p.vertices) for p in head.data.polygons if all(x in TS for x in p.vertices)
       and max(abs(RV[x].x) for x in p.vertices)<FX and max(RV[x].z for x in p.vertices)<ZTOP]
# cameras: rings round the chest at four heights, 1.3 m out (the viewer orbits; the game looks down from above)
CAMS=[V((1.3*math.sin(a),1.3*math.cos(a),h)) for h in (.8,1.25,1.9) for a in [k*math.pi/8+(h>1)*math.pi/16 for k in range(16)]]
SEEN={};res={}
for act,frames in [('Relaxed',[1]),('Walk',range(1,28,6)),('Jog',range(1,20,5))]:
    a=bpy.data.actions[act];RIG.animation_data.action=a
    try:RIG.animation_data.action_slot=a.slots[0]
    except Exception:pass
    for f in frames:
        sc.frame_set(f);armset()
        for T in tops:
            kn=keyfor(T);setkey(kn);hv,hf=ev(head);v,fs=ev(T);nv=len(v)
            # blockers: the top and the whole head mesh (face, neck, body)
            b=BVHTree.FromPolygons(v+hv,fs+[tuple(x+nv for x in q) for q in hf]);n=0
            for ff in FACES:
                P=[hv[x] for x in ff];hit=0
                for q in range(1,len(P)-1):
                    A,B,C=P[0],P[q],P[q+1];nrm=(B-A).cross(C-A)
                    if nrm.length<1e-9:continue
                    nrm.normalize()
                    for u,w in SAMP:
                        # the sample lifted MARG off the skin: if a camera can see that spot, the shirt is closer than MARG
                        # (or the skin is through it); the browser shows skin through a 1 mm gap, so a bare visibility test isn't enough
                        p=A*(1-u-w)+B*u+C*w+nrm*SMARG
                        for c in CAMS:
                            d=p-c;L=d.length;h=b.ray_cast(c,d/L,L)
                            if h[0] is None:hit+=1;break
                if hit and sum(RV[x].y for x in ff)/len(ff)<YMIN:hit=0  # the front: skin seen through the open neck (Hawaiian shirt) or up a short sleeve is really there
                if hit:
                    n+=1;k=tuple(sorted(ff));SEEN[k]=max(SEEN.get(k,0),hit)
                    if os.environ.get('WHO')==T.name:print('S',act,f,[tuple(round(c,3) for c in RV[x]) for x in ff],hit)
                    SEEN.setdefault(('key',kn,k),0)
            if n and (T.name not in res or n>res[T.name][0]):res[T.name]=(n,act,f)
setkey(None)
print('BODY SEEN',res or 'none');fl=[k for k in SEEN if k[0]!='key'];print('faces',len(fl))
if os.environ.get('FACES'):
    import json;json.dump(sorted(fl),open(os.environ['FACES'],'w'))
if os.environ.get('FIX') and fl:
    RIG.animation_data.action=None
    for pb in RIG.pose.bones:pb.matrix_basis.identity()
    sc.frame_set(1);R=segs();mi=head.matrix_world.inverted();done=set()
    # where each point started before the first pass (kept as attributes, so CAP holds over many passes)
    MOVE=[float(x) for x in os.environ.get('MOVE','.08,.25,-.005,1.22,1.41').split(',')];CAP=float(os.environ.get('CAP',10))/1000
    RV0=[head.matrix_world@v.co for v in KB[0].data];ORIG={}
    for kb in KB:
        an='o_'+kb.name[:58]
        if an not in head.data.attributes:
            at=head.data.attributes.new(an,'FLOAT_VECTOR','POINT')
            for i,d in enumerate(kb.data):at.data[i].vector=d.co
        at=head.data.attributes[an]
        for i in TI:ORIG[(None if kb.name=='Basis' else kb.name,i)]=head.matrix_world@at.data[i].vector
    for k in SEEN:
        if k[0]!='key':continue
        _,kn,ff=k;data=KB[kn].data if kn else KB[0].data
        for i in ff:
            if (kn,i) in done:continue
            done.add((kn,i))
            r=RV0[i]
            if not(MOVE[0]<abs(r.x)<MOVE[1] and r.y>MOVE[2] and MOVE[3]<r.z<MOVE[4]):continue  # only the back of the armpit moves
            kk,t=ASG[J[i]];a_,b_=R[kk];c=a_.lerp(b_,t);p=head.matrix_world@data[i].co
            if kk==0:c=V((c.x,c.y,p.z))
            q=c+(p-c)*(1-STEP);o=ORIG[(kn,i)]
            if (q-o).length>CAP:q=o+(q-o).normalized()*CAP  # never more than CAP in from where it started
            data[i].co=mi@q
            if not kn:head.data.vertices[i].co=data[i].co
    if 'Heavy' in KB:  # rebuild Manny's belly from the basis (as body_clip.py does)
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
