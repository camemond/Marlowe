# Hair built from scratch on the scalp surface (barber shop names). Rays from a point inside the head sample the Head mesh,
# so every style is a shell that follows the scalp. python3 -I hair.py <in.blend> <style> <out.blend>
import bpy,bmesh,sys,os,json,math,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
E=lambda k,d:float(os.environ.get(k,d))
IN,STY,OUT=sys.argv[-3:]
COL=dict(hair='#2e231c')
bpy.ops.wm.open_mainfile(filepath=IN);sc=bpy.context.scene;rig=bpy.data.objects['Marlowe_rig']
for o in [o for o in bpy.data.objects if o.name.startswith('Hair')]:bpy.data.objects.remove(o)
hd=bpy.data.objects['Head'];hm=hd.data
HP=[v.co.copy() for v in hm.vertices];bvh=BVHTree.FromPolygons(HP,[tuple(p.vertices) for p in hm.polygons])
C=V((0,.005,1.64))
def dirv(a,p):
    t,f=math.radians(a),math.radians(p);return V((math.sin(f)*math.sin(t),-math.sin(f)*math.cos(t),math.cos(f)))
def hit(a,p):
    d=dirv(a,p);h=bvh.ray_cast(C+d*.4,-d,.6)
    return (h[0],h[1],d) if h[0] else (None,None,d)
ZSC=E('ZS',1.)  # head shapes: heights above the eyes are stretched by this much
zm=lambda h:1.64+(h-1.64)*ZSC if h>1.64 else h
def polar_for_z(a,zt,lo=5,hi=165):
    zt=zm(zt)
    for _ in range(30):
        m=(lo+hi)/2;l,_n,_d=hit(a,m)
        if l is None or l.z<zt:hi=m
        else:lo=m
    return (lo+hi)/2
ip=lambda xs,ys:(lambda a:float(np.interp(a,xs,ys)))
sm=lambda x:(lambda y:y*y*(3-2*y))(min(1.,max(0.,x)))
fold=lambda a:(lambda b:360-b if b>180 else b)(a%360)
# natural hairline, front (0) to back (180): forehead, temple, short sideburn in front of the ear, over the ear, nape
HAIRLINE_ROUND=ip([0,22,40,55,63,72,80,108,120,135,155,180],[E('HF',1.713),1.712,1.703,1.69,1.648,1.645,1.678,1.68,1.64,1.59,1.565,1.558])
# squared hairline: straight across the forehead, sharp temple corners, flat line over the ear, square corners at the nape
HAIRLINE_SQ0=ip([0,40,44,58,59.2,72.8,74,110,119,128,180],[E('HF',1.713),1.713,1.69,1.69,1.645,1.645,1.68,1.68,1.632,E('NAPE',1.572),E('NAPE',1.572)])  # nape cut straight across
# sideburn: straight front and back edges, bottom meets the full beard's top edge (measured on the test model) so they join
SB_A=[58,60,62,64,66,68,70,72,74];SB_Z=[1.6191,1.6225,1.6258,1.6293,1.6347,1.64,1.6453,1.6502,1.6556]
EAR=E('EAR',1)  # hairline brought down close to the ear and curved round it (ear spans az ~84-106, top z ~1.665)
def EARLINE(a):  # arch over the ear: sideburn back edge, up and round the ear, down behind it to the nape corner
    u=(a-E('EARC',96))/E('EARW',22.5);return E('EARB',1.615)+(E('EART',1.674)-E('EARB',1.615))*math.sqrt(max(0.,1-u*u))
FRONTSOFT=E('FRONT',1)  # natural front: gentle curve and softened temple corners, between the straight line and the first rounded pass (Cam 12 Dec 18:00)
FRONTLINE=ip([0,16,28,36,42,47,52,58],[E('HF',1.713),1.7125,1.7095,1.7055,1.7005,1.6955,1.6915,1.69])
def HAIRLINE_SQ(a):
    if FRONTSOFT and a<58:return FRONTLINE(a)
    if EAR and 74.4<a<128:
        h=max(EARLINE(a),E('SBZ',1.6394)) if a<=96 else EARLINE(a) if a<=118.5 else EARLINE(118.5)+(HAIRLINE_SQ0(128)-EARLINE(118.5))*sm((a-118.5)/9.5)
        return h
    if 58.6<=a<=74.4:return E('SBZ',1.6394) if E('SBFLAT',1) else float(np.interp(a,SB_A,SB_Z))+E('SBG',.004)  # sideburn cut straight across
    return HAIRLINE_SQ0(a)
# lines from Cam's two reference photos (12 Dec 18:05): straight front, recessed temple corners, short sideburn with a slanted
# front edge ending level with the upper middle of the ear, tight curve round the ear, then a diagonal line behind the ear
# tapering down to a rounded low point at the nape (no straight cut)
REFA=[0,26,34,38,43,48,52,55,58.6,60,72,74.4];REFZ=[1.713,1.712,1.708,1.712,1.719,1.712,1.698,1.676,1.648,1.645,1.645,1.646]
if E('PUSH',1):  # Cam's drawing 12 Dec 18:11: temple and sideburn front pushed back in a natural receding curve, narrower sideburn
    REFA=[0,26,34,38,42,47,52,56,60,63,66,68,69.5,72,74.4];REFZ=[1.713,1.712,1.709,1.711,1.713,1.711,1.704,1.695,1.683,1.672,1.66,1.651,1.646,1.645,1.646]
NAPEA=[117,125,140,155,168,180];NAPEZ=[None,1.612,1.588,1.572,1.563,1.56]
def HAIRLINE_REF(a):
    if a<=74.4:return float(np.interp(a,REFA,REFZ))
    if a<=117:return max(EARLINE(a),1.646) if a<=96 else EARLINE(a)
    z=list(NAPEZ);z[0]=EARLINE(117);return float(np.interp(a,NAPEA,z))
HAIRLINE=HAIRLINE_REF if E('REF',1) else HAIRLINE_SQ if E('SQL',1) else HAIRLINE_ROUND
AFRO=STY=='afro'  # afro (Cam 19:41 next): a big rounded mass with a fuzzy, lumpy surface over the approved short under-layer
SIDEP=STY=='sidepart'  # medium-length side part (Cam 19:46): approved short under-layer, a fuller top parted on his left and combed over to the right, ends lying over the upper sides and back
CURLY=STY=='curly'  # curly top (Cam 19:46 go): short faded sides with the approved sideburns and back hairline, a shorter mass of curls on top falling forward into a fringe
SPIKE=STY=='spiked'  # spiked (Cam 19:29 next): short under-layer with the approved sideburns and back hairline, a thin textured top, and clumps pointing up
SLICK=STY in('slick','spiked','afro','curly','sidepart')  # slicked back, redesigned from scratch (Cam 19:22): short tapered under-layer with the approved sideburns and back hairline, plus a separate long top combed straight back over it (ref_slickback.png)
FADEST=STY=='fade'  # high fade (Cam 19:14): the short crop's lines, sides and back faded down near to the skin up high
CROP=STY in('crop','fade')  # short crop: the buzz cut's lines with more length on top, blended down to buzz-short sides and nape
FLO_,FHI_=(1.,1.) if SLICK else (E('FLO',.45),E('FHI',1.35)) if not CROP else ((E('FLO',.18),E('FHI',3.4)) if FADEST else (E('FLO',.5),E('FHI',4.2)))
FZ0,FZ1=(1.635,1.705) if not CROP else ((E('FZ0',1.69),E('FZ1',1.725)) if FADEST else (E('FZ0',1.655),E('FZ1',1.715)))
FADE=lambda zs:FLO_+(FHI_-FLO_)*sm((zs-zm(FZ0))/(zm(FZ1)-zm(FZ0)))  # sides and nape shorter, top fuller
SQ=0 if SLICK else E('SQ',6)
BC=V((0,0,1.66));BX=[.1,.1,.1,.1]
def setbox(T):
    global BC,BX
    xs=[abs(hit(90,p)[0].x) for p in range(20,95,3)];ff=[-hit(0,p)[0].y for p in range(10,80,3)];bb=[hit(180,p)[0].y for p in range(10,120,3)]
    yc=(max(bb)-max(ff))/2;BC=V((0,yc,zm(E('BCZ',1.675))))
    BX=[max(xs)+T,max(ff)+yc+T,max(bb)-yc+T,hit(0,0)[0].z-BC.z+T]
    print('BOX',BC,BX)
def boxify(q,w):
    if SQ<=0:return q
    d=q-BC;L=d.length
    if L<1e-6:return q
    n=d/L;ay=BX[1] if n.y<0 else BX[2];az=BX[3] if n.z>0 else 9.
    r=((abs(n.x)/BX[0])**SQ+(abs(n.y)/ay)**SQ+(abs(n.z)/az)**SQ)**(-1/SQ)
    w*=sm(n.z/E('SQF',.2))
    return BC+n*(L+min(E('SQC',.008)*(E('HT',1.) if CROP else 1.),max(0.,r-L))*w)
SBA=[57.8,58.6,60,62,64,66,68,70,72,74.4,75.2,121,123,125,126.5,128,129.5]+([24,32,36,39,42,45,48,50,52,54,56,61,63,65,67,69] if E('FRONT',1) else [])+([132,136,144,148,152,160,164,172,176] if E('REF',1) else [])+([76.5,78,80,82,84,86,88,90,92,94,96,98,100,102,104,106,108,110,112,114,116,117.5,119.5] if E('EAR',1) else []) if E('SQL',1) else []  # extra columns so the sideburns get straight sides and square corners
_bo=bpy.data.objects.get('Beard_full')
BBV=BVHTree.FromPolygons([v.co.copy() for v in _bo.data.vertices],[tuple(p.vertices) for p in _bo.data.polygons]) if (_bo and E('OVERBEARD',1)) else None
def _lin(h):
    c=[int(h[i:i+2],16)/255 for i in (1,3,5)];return [(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c]
HC=_lin(COL['hair']);FC=_lin(os.environ.get('FCOL','#7a5c48'))
def scalp(thick,NA=48,NR=12,base=E('BASE',.0012),edge=.12,minT=.0009):
    bm=bmesh.new();dl=bm.verts.layers.deform.verify();cl=bm.verts.layers.float_color.new('Col');gi=[g.index for g in hd.vertex_groups if g.name=='head'][0]
    def nv(q):
        v=bm.verts.new(q);v[dl][gi]=1.;v[cl]=tuple(HC[:3])+(1,);return v
    l0,n0,d0=hit(0,0);T0=thick(0,0)
    ct,cb=nv(boxify(l0+d0*(base+T0),1.)),nv(l0+d0*base)
    top=[];bot=[]
    AZ=sorted(set([round(360*i/NA,3) for i in range(NA)]+[x for c in SBA for x in (c,round(360-c,3))]))
    NA=len(AZ)
    PB=[polar_for_z(AZ[i],HAIRLINE(fold(AZ[i]))) for i in range(NA)];DP=E('DP',7.)
    NR=int(math.ceil(max(PB)/DP))  # rings at the same polar angle in every column, so neighbouring columns line up (no streaks)
    for i in range(NA):
        a=AZ[i];pb=PB[i];tr=[];br=[]
        for j in range(1,NR+1):
            p=min(j*DP,pb);u=p/pb;l,n,d=hit(a,p)
            off=d/max(d.dot(n),.45);T=max(minT,thick(fold(a),u)*(.35+.65*sm((1-u)/edge)));zs=l.z
            if E('REF',1):T=max(minT,T*FADE(zs))
            elif SBA and 57<fold(a)<75.5:T=max(minT,T*(1-(1-E('SBT',.5))*sm((zm(1.70)-zs)/.035)))  # thinner sideburns, eased in so it stays one piece
            wf=(sm((E('FTA',58)-fold(a))/10)*sm((u-E('FTU',.5))/.3)) if CROP else 0.  # Cam 19:09: the front band of hair over the forehead, thinned 50%
            T=max(minT,T*(1-(1-E('FTH',.5))*wf))
            bs=base
            if BBV:  # sideburn laid over the beard: lift its underside just above the beard's surface
                bh=BBV.ray_cast(l+off*.03,-off.normalized(),.03)
                if bh[0] is not None:bs=max(base,(bh[0]-l).dot(off.normalized())+E('BOV',.003))
            wq=sm((zs-zm(E('SQZ',1.685)))/E('SQE',.03))  # by height, so neighbouring columns get the same push (no seam)
            if FADEST:  # the faded part shows skin through: lighter low on the sides and back, sideburns and front stay dark
                fs=(1-sm((zs-zm(E('FS0',1.655)))/(zm(E('FS1',1.70))-zm(E('FS0',1.655)))))*sm((fold(a)-E('FSA',50))/8)  # Cam 19:17: sideburns fade too
            else:fs=0.
            tr.append(nv(boxify(l+off*(bs+T),wq*(1-(1-E('FTH',.5))*wf))));tr[-1][cl]=tuple(HC[k]*(1-fs)+FC[k]*fs for k in range(3))+(1,);br.append(nv(l+off*bs))
        top.append(tr);bot.append(br)
    for i in range(NA):
        k=(i+1)%NA
        bm.faces.new([ct,top[i][0],top[k][0]]);bm.faces.new([cb,bot[k][0],bot[i][0]])
        for j in range(NR-1):
            bm.faces.new([top[i][j],top[i][j+1],top[k][j+1],top[k][j]])
            bm.faces.new([bot[i][j],bot[k][j],bot[k][j+1],bot[i][j+1]])
        bm.faces.new([top[i][-1],bot[i][-1],bot[k][-1],top[k][-1]])
    return bm
def slick_cap(bm):
    """The long top: one smooth piece from the front hairline back over the crown, lying on the short under-layer.
    Highest just behind the front, where it rolls up off the forehead, and lower over the crown and back. Its lower edge runs
    above the ears and drops to the upper back of the head, and there it ends in a thin edge lying on the short hair.
    Shallow comb lines run front to back (lines of equal angle round the front-back axis, so they curve down at the back)."""
    dl=bm.verts.layers.deform.verify();cl=bm.verts.layers.float_color['Col'];gi=[g.index for g in hd.vertex_groups if g.name=='head'][0]
    def nv(q):
        v=bm.verts.new(q);v[dl][gi]=1.;v[cl]=tuple(HC[:3])+(1,);return v
    HT_=ip([0,30,55,80,110,150,180],[E('H0',.022),E('H1',.019),E('H2',.011),E('H3',.009),E('H4',.009),E('H5',.008),E('H6',.008)])
    base=E('CB',.0036);NA_=int(E('CNA',192))
    AZ=[360*i/NA_ for i in range(NA_)]
    S=[.06,.14,.22,.30,.38,.46,.54,.62,.69,.75,.80,.845,.88,.91,.935,.955,.97,.982,.991,1.]
    def cz(a):
        f=fold(a)
        if f<=50:return HAIRLINE(f)
        return float(np.interp(f,[50,58,75,96,120,150,180],[HAIRLINE(50)*(1)+0*E('CZT',1.7),E('CZ1',1.700),E('CZ2',1.700),E('CZ3',1.698),E('CZ4',1.688),E('CZ5',1.658),E('CZ6',1.648)]))
    PB=[polar_for_z(a,cz(a)) for a in AZ]
    K=E('CK',34.);GD=E('CGD',.30);W=E('CRW',.13);LIP=E('CLIP',.06)
    def h(a,s,l):
        f=fold(a);F=sm((E('CFA',52)-f)/16)  # 1 across the front, 0 from the temples back
        H=HT_(f)
        s0=1-W;x=max(0.,(s-s0)/W);roll=math.sqrt(max(0.,1-x*x))  # front: rolls up off the hairline
        lip=1-(1-LIP)*sm((s-E('CLS',.55))/(1-E('CLS',.55)))  # sides and back: thins to a lip lying on the short hair
        g=F*roll+(1-F)*lip
        g*=1+E('CRISE',.12)*F*math.exp(-((s-.86)/.10)**2)  # a little extra lift just behind the front
        t=sm(s/E('CCR',.4))  # near the crown every column comes to the same height, so the top has no point or pinch
        th=math.atan2(l.y-l0.y,l.z-E('CAZ',1.60)) if SIDEP else math.atan2(l.x,l.z-E('CAZ',1.60))  # side part: comb lines run from the part down the sides
        gr=.5-.5*math.cos(th*K)
        v=max(0.,(E('HC',.012)*(1-t)+H*g*t)*(1-GD*gr*t))
        if SIDEP:  # the part: a narrow groove from the front back to the crown on his left; the hair is fuller on the side it is combed to
            px=E('PX',.030);pw=math.exp(-((l.x-px)/E('PW',.005))**2)*sm((C.y+E('PCY',.035)-l.y)/.015)
            v*=1-E('PD',.85)*pw
            v*=1+E('PV',.30)*sm((px-l.x)/.05)*sm((95-f)/35)-E('PL',.25)*sm((l.x-px)/.03)
            if E('LOCKS',0):  # thick strands (Cam 19:50): rounded locks with narrow deep gaps between them, following the comb; sideways from the part, down at the back
                wb=sm((l.y-(l0.y+E('LBY',.02)))/E('LBW',.05))
                ph=(1-wb)*math.atan2(l.y-l0.y,l.z-E('CAZ',1.60))*E('LK1',30)+wb*math.atan2(l.x,l.z-E('CAZ',1.60))*E('LK2',22)
                ph+=E('LJ',.6)*math.sin(ph*.37+1.3)  # uneven widths
                x=(ph/(2*math.pi))%1*2-1;prof=math.sqrt(max(0.,1-x*x))**E('LP',.6)
                v*=1-E('LD',.55)*(1-prof)*t
        if AFRO or CURLY:  # tight-curl texture: many small lumps from overlapping waves in different directions
            nz=sum(math.sin(l.dot(V(q))*E('ANF',260)+ph) for q,ph in ANZ)/len(ANZ)
            v*=1+E('ANA',.10)*nz
        return v
    rg=np.random.default_rng(3);ANZ=[(tuple(x/np.linalg.norm(x)),float(rg.uniform(0,6.283))) for x in rg.normal(0,1,(9,3))]
    l0,n0,d0=hit(0,0);ct=nv(l0+d0*(base+h(0,0,l0)));cb=nv(l0+d0*base)
    top=[];bot=[]
    for i,a in enumerate(AZ):
        tr=[];br=[]
        for s_ in S:
            p=PB[i]*s_;l,n,d=hit(a,p);off=d/max(d.dot(n),.45)
            H=h(a,s_,l);q=l+off*(base+H)
            if CURLY:  # front: the curls tip forward and down over the forehead in a fringe
                Ff=sm((E('CFA',52)-fold(a))/16)*sm((s_-E('CFS',.75))/(1-E('CFS',.75)))
                q=q+V((0,-1,0))*(E('CFF',.012)*Ff)+V((0,0,-1))*(E('CFD',.008)*Ff)
            tr.append(nv(q));br.append(nv(l+off*base))
        top.append(tr);bot.append(br)
    NAc=len(AZ)
    for i in range(NAc):
        k=(i+1)%NAc
        bm.faces.new([ct,top[i][0],top[k][0]]);bm.faces.new([cb,bot[k][0],bot[i][0]])
        for j in range(len(S)-1):
            bm.faces.new([top[i][j],top[i][j+1],top[k][j+1],top[k][j]])
            bm.faces.new([bot[i][j],bot[k][j],bot[k][j+1],bot[i][j+1]])
        bm.faces.new([top[i][-1],bot[i][-1],bot[k][-1],top[k][-1]])
    return bm
def strands(bm):
    """Thick separate strands for the side part (Cam 19:50): flat tapered locks laid on the cap, combed away from the part on his left,
    across the top and down the sides, and back and down behind the crown. The cap underneath stays, so no scalp shows between them."""
    dl=bm.verts.layers.deform.verify();cl=bm.verts.layers.float_color['Col'];gi=[g.index for g in hd.vertex_groups if g.name=='head'][0]
    tb=bmesh.new();tb.verts.layers.deform.verify();tb.verts.layers.float_color.new('Col');slick_cap(tb);tb.normal_update()
    if E('STCBM',0):tb.free();bm.normal_update();cbv=BVHTree.FromBMesh(bm)  # lay the strands on the whole cap as it is, not a separately built copy
    else:cbv=BVHTree.FromBMesh(tb);tb.free()
    def surf(q):  # outermost point of the cap along the ray from the head centre through q
        u=(q-C).normalized();h=cbv.ray_cast(C+u*.4,-u,.6)
        return (h[0],(h[1] if h[1].dot(u)>0 else -h[1])) if h[0] else (None,None)
    bm.normal_update();mbv=BVHTree.FromBMesh(bm)  # the real cap can sit higher than the copy (the volume on the long side), so each strand is lifted onto it
    def lift(q):
        u=(q-C).normalized();h=mbv.ray_cast(C+u*.4,-u,.6);h2=cbv.ray_cast(C+u*.4,-u,.6)
        if not(h[0] and h2[0]):return 0.
        d=(h[0]-C).length-(h2[0]-C).length;return d if 0<d<E('STLM',.03) else 0.
    dk=E('STDK',.55)
    for v in bm.verts:v[cl]=tuple(x*dk for x in v[cl][:3])+(1,)  # the cap under the strands is darker, so the gaps between strands read as depth
    rng=np.random.default_rng(int(E('STSEED',11)));px=E('PX',.030);up=V((0,0,1))
    yc=C.y+E('PCY',.035)  # the part runs from the front hairline back to the crown (Cam 19:58)
    def field(q,n,d0,sl=1.):  # each strand keeps its own combing direction from where it leaves the part, and hangs down where the head turns down
        d=d0-up*(E('STDN',.15)+E('STGR',1.2)*(1-max(0.,n.z)))*(sm((sl-E('STG0',0))/E('STGL',1e-6)) if E('STG0',0) else 1.)
        d-=n*d.dot(n);return d.normalized() if d.length>1e-6 else None
    def trace(q0,L,d0):
        pts=[];q=q0;sl=0.
        for i in range(int(L/ST)+1):
            sq,sn=surf(q)
            if sq is None:break
            pts.append((sq,sn));d=field(sq,sn,d0,sl);sl+=ST
            if d is None:break
            q=sq+d*ST
        return pts
    ST=E('STS',.004);SP=E('STSP',.020);seeds=[];y0=E('STY0',-.098)
    for sg in (-1,1):  # every strand starts inside the part, on one side or the other, and is combed away from it
        for y in np.arange(y0,yc,SP):
            ta=(y-y0)/(yc-y0);fan=sm((ta-E('STFAN',.55))/(1-E('STFAN',.55)))  # towards the crown they turn backwards, so the back is covered
            d0=V((sg*(1-fan),fan*1.1+E('STDY',-.30)*(1-fan),0)).normalized()
            d0=(d0+V(tuple(rng.normal(0,E('STJ',.06),3)))*V((1,1,0))).normalized()
            q,_=surf(V((px+sg*E('STPO',.002),y+rng.uniform(-1,1)*E('STYJ',.002),1.80)))
            if q is not None:seeds.append((q,d0,1-ta if sg<0 else -.3-E('STLRK',0)*(1-ta)))
        q,_=surf(V((px,yc,1.80)))  # the end of the part at the crown: a fan from sideways round to straight back and down
        for k in range(1,int(E('STFN',5))+1):
            an=math.radians(90*k/int(E('STFN',5)));d0=V((sg*math.cos(an),math.sin(an)*1.0,0)).normalized()
            if q is not None:seeds.append((q+V((sg*.003,0,0)),d0,-.1*k))
    W=E('STW',.0260);T=E('STT',.0075);NR=int(E('STNR',10));cnt=0
    for q0,d0,rk in seeds:  # strands nearer the front lie a little higher, so they overlap like shingles, front over back
        pts=trace(q0,E('STL',.24)*rng.uniform(E('STLV',.8),1.0),d0)
        if E('STDBG',0):print('SEED',tuple(round(x,3) for x in q0),tuple(round(x,2) for x in d0),len(pts),[tuple(round(x,3) for x in pts[k][0]) for k in range(0,len(pts),15)])
        if len(pts)<4:continue
        for _ in range(int(E('STSM',4))):  # smooth the path so each strand is one clean sweep, not the cap's facets
            pts=[pts[0]]+[((pts[i-1][0]+pts[i][0]*2+pts[i+1][0])/4,(pts[i-1][1]+pts[i][1]*2+pts[i+1][1]).normalized()) for i in range(1,len(pts)-1)]+[pts[-1]]
        sh=rng.uniform(E('STSH0',.82),E('STSH1',1.12));col=tuple(min(1.,x*sh) for x in HC[:3])+(1,)
        rings=[];rng_w=rng.uniform(.8,1.2)*(E('STLW',.7) if d0.x>.3 else 1.)  # narrower on the short side of the part
        sl=[0.]
        for i in range(1,len(pts)):sl.append(sl[-1]+(pts[i][0]-pts[i-1][0]).length)
        for i,(sq,sn) in enumerate(pts):
            t=i/(len(pts)-1);tg=(pts[min(i+1,len(pts)-1)][0]-pts[max(i-1,0)][0]).normalized();sd=tg.cross(sn).normalized()
            w=W*rng_w*min(1.,.25+t*7)*(1-t)**E('STTP',.9)*1.15+.0004;th=T*(.25+.75*(1-t)**.7)  # narrow inside the part, full soon after, then thinning to a point at the tip
            c=sq+(sq-C).normalized()*(lift(sq) if E('STLIFT',1) else 0.)+sn*(th*.55-E('STSINK',.0008)-E('STSK0',.004)*((1-sm(t*E('STSKL',6))) if not E('STSKD',0) else (1-sm(sl[i]/E('STSKD',0))))+rk*E('STLAY',.004)*(sm(t*E('STLAYR',0)) if E('STLAYR',0) else 1.))  # the root is tucked down into the part
            if E('STDBG',0) and i%5==0:
                hq,_=surf(c);print('RING',round(d0.x,2),i,round((c-C).length-(hq-C).length,4) if hq is not None else None)
            rg=[]
            for j in range(NR):  # lens-shaped section: thin outer edges, a rounded ridge down the middle
                ang=2*math.pi*j/NR;cx=math.cos(ang);sy=math.sin(ang)*(abs(math.sin(ang))**.2)
                v=bm.verts.new(c+sd*(cx*w)+sn*(sy*th*(1-.5*cx*cx)));v[dl][gi]=1.;v[cl]=col;rg.append(v)
            rings.append(rg)
        for i in range(len(rings)-1):
            for j in range(NR):
                k=(j+1)%NR;bm.faces.new([rings[i][j],rings[i][k],rings[i+1][k],rings[i+1][j]])
        for rg,rev in ((rings[0],True),(rings[-1],False)):
            f=bm.faces.new(rg[::-1] if rev else rg)
        cnt+=1
    print('STRANDS',cnt,len(seeds));return bm
def spikes(bm):
    """Spiked top (refs: short spiky hair over a taper, MHT). Clumps of hair as thin pointed cones standing on the top piece,
    longest at the front (up and a little forward), shorter over the crown (up and a little back), short at the edges."""
    dl=bm.verts.layers.deform.verify();cl=bm.verts.layers.float_color['Col'];gi=[g.index for g in hd.vertex_groups if g.name=='head'][0]
    def nv(q):
        v=bm.verts.new(q);v[dl][gi]=1.;v[cl]=tuple(HC[:3])+(1,);return v
    rng=np.random.default_rng(int(E('SEED',7)))
    def cz(a):
        f=fold(a)
        if f<=50:return HAIRLINE(f)
        return float(np.interp(f,[50,58,75,96,120,150,180],[HAIRLINE(50),1.700,1.700,1.698,1.688,1.658,1.648]))
    AZs=np.arange(0,360,2.);PBs={a:polar_for_z(a,cz(a)) for a in AZs}
    pts=[];MD=E('SPD',.0320);up=V((0,0,1));fw=V((0,-1,0))
    for k in range(int(E('SPN',6000))):
        a=float(rng.uniform(0,360));pb=PBs[float(AZs[int(round(a/2))%len(AZs)])]
        s_=math.sqrt(rng.uniform(0,1))*E('SPS',.93);l,n,d=hit(a,pb*s_)
        if l is None or (fold(a)>55 and l.z<zm(E('SPZ',1.718))) or any((l-q[0]).length<MD for q in pts):continue  # spikes on the top only, the sides and back stay short
        pts.append((l,n,a,s_))
    LEN=ip([0,40,70,110,150,180],[E('SL0',.046),E('SL1',.040),E('SL2',.030),E('SL3',.026),E('SL4',.018),E('SL5',.014)])
    NS=10;nsp=0
    pts=[q+(False,) for q in pts]
    # Cam 19:38: a row of spikes on each side too, the same size, pointing up; above the ear, behind the sideburn
    for sg in (1,-1):
        last=None
        for a0 in np.arange(E('SSA0',80),E('SSA1',140),.5):
            a=a0 if sg>0 else 360-a0;l,n,d=hit(a,polar_for_z(a,E('SSZ',1.686)))
            if l is None or (last is not None and (l-last).length<MD):continue
            last=l;pts.append((l,n,a,1.,True))
    for l,n,a,s_,SIDE in pts:
        f=fold(a);fr=sm((60-f)/40)*sm((s_-.35)/.5)  # front band
        L=LEN(f)*(.45+.55*sm(s_/.35) if f>60 else 1.)*(1-.45*sm((s_-.80)/.15)*(1-fr))*rng.uniform(.78,1.22)
        if SIDE:fr=0.;L=E('SSL',.026)*rng.uniform(.85,1.15);ax=(up*.9+n*.3).normalized()
        else:ax=(n*E('SAN',.25)+up*E('SAU',.8)+fw*(E('SAF',.8)*fr-E('SAB',.25)*sm((f-90)/60))).normalized()
        jt=V(rng.normal(0,1,3));jt-=ax*jt.dot(ax);ax=(ax+jt*E('SJ',.22)).normalized()
        b0=l+n*(E('SBS',.0015));tip=b0+ax*L;r=E('SR',.036)*rng.uniform(.85,1.15)
        e1=ax.cross(V((0,0,1)) if abs(ax.z)<.95 else V((1,0,0))).normalized();e2=ax.cross(e1)
        # Cam 19:33: fewer, wider, feathered: a soft flame shape (wide base, bulging then tapering) that bends toward its lean,
        # flattened across the flow so it reads as a lock of hair, and smooth-shaded (10 sides, under the sharp-edge angle)
        bend=(ax+up*.6+fw*E('SAF',.8)*fr*.6).normalized()
        ph=rng.uniform(0,6.283);fl=E('SFL',.45)
        side=ax.cross(n if SIDE else (fw if abs(ax.dot(fw))<.9 else V((1,0,0)))).normalized();e1=side;e2=ax.cross(e1)  # side spikes lie flat against the head
        prof=[(0.,1.),(.32,.78),(.62,.45),(.86,.17)]
        rings=[]
        for t,rr in prof:
            c=b0+ax*(L*t)+(bend-ax)*(L*t*t*E('SBEND',.15))
            rings.append([nv(c+(e1*math.cos(6.283*i/NS)+e2*fl*math.sin(6.283*i/NS))*r*rr) for i in range(NS)])
        tv=nv(b0+ax*L+(bend-ax)*(L*E('SBEND',.15)));bc=nv(b0-ax*.002)
        for i in range(NS):
            j=(i+1)%NS;bm.faces.new([rings[0][j],rings[0][i],bc])
            for q in range(len(rings)-1):bm.faces.new([rings[q][i],rings[q][j],rings[q+1][j],rings[q+1][i]])
            bm.faces.new([rings[-1][i],rings[-1][j],tv])
        nsp+=1
    print('SPIKES',nsp);return bm
NAME={'sidepart':'Side part','curly':'Curly top','buzz':'Buzz cut','crop':'Short crop','fade':'High fade','slick':'Slicked back','spiked':'Spiked','afro':'Afro'}
if AFRO:
    for k,v in dict(H0=.034,H1=.042,H2=.048,H3=.050,H4=.050,H5=.046,H6=.040,CGD=0,CRISE=0,CRW=.30,HC=.056,CFA=400,ANA=.18,ANF=200,CZ4=1.672,CZ5=1.618,CZ6=1.600,CNA=160).items():os.environ.setdefault(k,str(v))
    bm=scalp(lambda a,u:E('UT',.0024),edge=E('CEDGE',.06));bm=slick_cap(bm);col=COL['hair'];rough=1.
elif SIDEP:
    for k,v in dict(STYJ=0,STLV=.92,STLAYR=4,STLRK=.6,STLW=.85,STSH0=.72,STSH1=1.15,STSK0=.010,STSKD=.015,STY0=-.118,STSP=.022,STDY=-.10,STG0=.03,STGL=.06,PD=0.8,PW=0.009,STJ=0.008,STSM=8,STL=.32,STW=0.026,STDK=0.85,STGR=1.6,STPO=0.001,STFN=2,H0=.030,H1=.030,H2=.026,H3=.022,H4=.020,H5=.018,H6=.016,CGD=0,CK=26,CRISE=.08,CRW=.25,HC=.020,PB=90,PV=.4,CLIP=.35,CLS=.5,CZ1=1.698,CZ2=1.694,CZ3=1.678,CZ4=1.662,CZ5=1.620,CZ6=1.605).items():os.environ.setdefault(k,str(v))
    bm=scalp(lambda a,u:E('UT',.0024),edge=E('CEDGE',.06));bm=slick_cap(bm)
    if E('STRANDS',1):bm=strands(bm)
    col=COL['hair'];rough=E('SPRR',.55)
elif CURLY:
    for k,v in dict(H0=.030,H1=.032,H2=.028,H3=.022,H4=.018,H5=.012,H6=.010,CGD=0,CRISE=0,CRW=.08,HC=.032,CLIP=.30,CLS=.6,ANA=.28,ANF=230,CZ1=1.704,CZ2=1.708,CZ3=1.708,CZ4=1.700,CZ5=1.676,CZ6=1.666,CNA=160).items():os.environ.setdefault(k,str(v))
    bm=scalp(lambda a,u:E('UT',.0024),edge=E('CEDGE',.06));bm=slick_cap(bm);col=COL['hair'];rough=1.
elif SPIKE:  # the top piece is a thin textured layer under the spikes: no comb lines, no lift
    for k,v in dict(H0=.010,H1=.010,H2=.009,H3=.008,H4=.008,H5=.006,H6=.005,CGD=0,CRISE=0,CRW=.05,HC=.009).items():os.environ.setdefault(k,str(v))
    bm=scalp(lambda a,u:E('UT',.0024),edge=E('CEDGE',.06));bm=slick_cap(bm);bm=spikes(bm);col=COL['hair'];rough=E('SPR',.9)
elif SLICK:
    bm=scalp(lambda a,u:E('UT',.0024),edge=E('CEDGE',.06));bm=slick_cap(bm);col=COL['hair'];rough=E('SLR',.45)
elif STY=='buzz':
    setbox(E('BASE',.0012)+E('TB',.002));bm=scalp(lambda a,u:E('TB',.002));col=COL['hair'];rough=1.
elif CROP:
    HT=E('HT',1.)  # Cam 18:44 asked for .5; back to 1 at Cam 19:06 (the 18:42 version)
    setbox(E('BASE',.0012)+E('TB',.002)*HT*FHI_);bm=scalp(lambda a,u:E('TB',.002)*HT,edge=E('CEDGE',.06));col=COL['hair'];rough=1.
bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=1e-5);bmesh.ops.dissolve_degenerate(bm,edges=bm.edges[:],dist=1e-5)
bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
nm='Hair_'+STY;me=bpy.data.meshes.new(nm);bm.to_mesh(me);bm.free()
ob=bpy.data.objects.new(nm,me);sc.collection.objects.link(ob);ob.parent=rig
for g in hd.vertex_groups:ob.vertex_groups.new(name=g.name)
ob.modifiers.new('Armature','ARMATURE').object=rig
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in (1,3,5)];return [(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c]+[1]
mt=bpy.data.materials.new('hair_'+STY);mt.use_nodes=True;pb=mt.node_tree.nodes['Principled BSDF']
pb.inputs['Base Color'].default_value=lin(col);
if FADEST or (SIDEP and E('STRANDS',1)):  # the colour is in the vertices (hair colour fading to a skin-and-stubble tone), so the board shows it too
    nt=mt.node_tree;at=nt.nodes.new('ShaderNodeVertexColor');at.layer_name='Col';nt.links.new(at.outputs['Color'],pb.inputs['Base Color'])
pb.inputs['Roughness'].default_value=rough;pb.inputs['Specular IOR Level'].default_value=.15
me.materials.append(mt)
for p in me.polygons:p.use_smooth=True
try:me.set_sharp_from_angle(angle=math.radians(E('SHARP',38)))
except Exception as e:print('sharp',e)
tr=sum(len(p.vertices)-2 for p in me.polygons)
J=json.load(open(os.path.splitext(IN)[0]+'.json'));J['hair_name']=NAME[STY];J['hair']=tr
bpy.ops.wm.save_as_mainfile(filepath=OUT)
bpy.ops.object.select_all(action='DESELECT')
for o in sc.objects:o.hide_set(False);o.select_set(True)
rig.animation_data.action=None
bpy.ops.export_scene.gltf(filepath=OUT[:-6]+'.glb',use_selection=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_frame_range=False)
json.dump(J,open(OUT[:-6]+'.json','w'));print('HAIR',STY,'tris',tr)
