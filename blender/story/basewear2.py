# Base T-shirt and arms, built from scratch (no earlier shirt or arm meshes, no copied weights).
# Uses only the rig skeleton, Head (with neck), Hands, Shoes, jeans and buzz hair from the rigged player.
# python3 -I basewear.py <design 1-5> <level tris e.g. 600> <out dir>
# Writes <out>/bw_d<design>_<level>.blend and .glb (clips Relaxed and Walk).
import bpy,bmesh,sys,math,os
import numpy as np
from mathutils import Vector as V
def P(xs,ys,extrapolate=True):
    xs=np.asarray(xs,float);ys=np.asarray(ys,float);hh=np.diff(xs);dl=np.diff(ys)/hh;n=len(xs);m=np.zeros(n)
    m[0]=dl[0];m[-1]=dl[-1]
    for i in range(1,n-1):m[i]=0 if dl[i-1]*dl[i]<=0 else 3*(hh[i-1]+hh[i])/((2*hh[i]+hh[i-1])/dl[i-1]+(hh[i]+2*hh[i-1])/dl[i])
    def f(x):
        x=np.asarray(x,float);i=np.clip(np.searchsorted(xs,x)-1,0,n-2);t=np.clip((x-xs[i])/hh[i],0,1);H=hh[i]
        return (2*t**3-3*t**2+1)*ys[i]+(t**3-2*t**2+t)*H*m[i]+(-2*t**3+3*t**2)*ys[i+1]+(t**3-t**2)*H*m[i+1]
    return f
a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
D=int(a[0]);LV=int(a[1]);OUT=a[2];os.makedirs(OUT,exist_ok=True)
RIG=os.environ.get('RIG','/home/claude/camemond/marlowe/models/Marlowe player rigged.blend')
bpy.ops.wm.open_mainfile(filepath=RIG);sc=bpy.context.scene
KEEP={'Marlowe_rig','Head','Hands','Shoes','Bottom_jeans','Hair_buzz'}
for o in list(sc.objects):
    if o.name not in KEEP:bpy.data.objects.remove(o)
rig=bpy.data.objects['Marlowe_rig']
AY,AZ=.01,1.41   # arm bone axis (rest T-pose, arms along x)

# ---------- the five designs ----------
# torso rings: z -> (half width, half depth, centre y); p = squareness; top = shoulder cap height at centre
# sleeve: end x, radius profile; neck: (front depth, back height, side height, shape)
DES={
1:dict(name='Fitted crew',col='#e9e6df',
  ring={.95:(.162,.112,.004),1.05:(.158,.110,.004),1.18:(.160,.111,.002),1.30:(.168,.116,.0),1.38:(.164,.112,.002)},p=2.3,
  top=1.476,slope=.9,sl_end=.36,sl_r={.10:.078,.20:.066,.30:.061,.36:.060},sl_drop=0,
  neck=dict(kind='crew',ax=.080,af=.090,ab=.072),hem=.97),
2:dict(name='Slim V-neck',col='#2f3a4a',
  ring={.95:(.160,.111,.004),1.05:(.150,.106,.004),1.18:(.154,.108,.002),1.30:(.166,.115,.0),1.38:(.162,.111,.002)},p=2.2,
  top=1.474,slope=.95,sl_end=.34,sl_r={.10:.068,.20:.055,.30:.050,.34:.049},sl_drop=0,
  neck=dict(kind='v',ax=.078,af=.080,ab=.070,vz=1.36,vw=.075),hem=.975),
3:dict(name='Relaxed drop shoulder',col='#8a9a7b',
  ring={.95:(.168,.116,.004),1.05:(.166,.115,.004),1.18:(.167,.115,.002),1.30:(.172,.118,.0),1.38:(.168,.114,.002)},p=2.6,
  top=1.472,slope=.7,sl_end=.40,sl_r={.10:.078,.22:.066,.32:.060,.40:.058},sl_drop=.06,
  neck=dict(kind='crew',ax=.084,af=.094,ab=.074),hem=.955),
4:dict(name='Boxy cropped',col='#c9a65a',
  ring={1.00:(.176,.120,.004),1.10:(.176,.120,.004),1.20:(.176,.120,.002),1.30:(.178,.120,.0),1.38:(.172,.116,.002)},p=3.0,
  top=1.474,slope=.75,sl_end=.33,sl_r={.10:.078,.20:.066,.28:.062,.33:.061},sl_drop=.03,
  neck=dict(kind='crew',ax=.086,af=.086,ab=.074),hem=1.025),
5:dict(name='Wide neck long',col='#b5524a',
  ring={.92:(.162,.113,.004),1.05:(.153,.108,.004),1.18:(.156,.109,.002),1.30:(.167,.115,.0),1.38:(.163,.111,.002)},p=2.2,
  top=1.474,slope=.95,sl_end=.35,sl_r={.10:.070,.20:.056,.30:.051,.35:.050},sl_drop=0,
  neck=dict(kind='crew',ax=.100,af=.100,ab=.078),hem=.935,hem_curve=.035),
}
DES[6]=dict(DES[1]);DES[6].update(name='Fitted long sleeve',sl_end=.70,sl_r={.10:.078,.20:.066,.30:.061,.40:.056,.47:.052,.55:.051,.63:.043,.70:.032})
d=DES[D]
if os.environ.get('SLEND'):d=dict(d);d['sl_end']=float(os.environ['SLEND'])
if os.environ.get('RINGA'):  # half widths by height, e.g. .95:.163,1.05:.164
    for kv in os.environ['RINGA'].split(','):
        z_,a_=kv.split(':');z_=float(z_);ab_=[float(t) for t in a_.split('/')];b_=d['ring'][z_];d['ring'][z_]=tuple(ab_)+tuple(b_[len(ab_):])
WMA,WMB=map(float,os.environ.get('WAISTMIN','.169,.121').split(','))

rx=[.13,.20,.30,.40,.47,.55,.63,.70];rr=[.030,.041,.039,.036,.032,.034,.029,.0228];ARMK=float(os.environ.get('ARMK','1.25'));rr=[r*ARMK for r in rr[:-2]]+[rr[-2]*(1+(ARMK-1)*.6),max(.0228,min(.0255,.0228*ARMK))]
fr_=P(rx,rr)
# ---------- signed distance field ----------
def smin(a,b,k):
    h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k):return -smin(-a,-b,k)
zs=sorted(d['ring']);R=np.array([d['ring'][z] for z in zs])
fa,fb,fc=(P(zs,R[:,i],extrapolate=True) for i in range(3))
TORSO_ONLY=False
def sl_sdf(x,y,z):
    ax=np.abs(x);ks=sorted(d['sl_r']);rr=P(ks,[d['sl_r'][k] for k in ks],extrapolate=True)(np.clip(ax,ks[0],ks[-1]))
    ra=fr_(np.clip(ax,.2,.7));zax=AZ-np.clip(rr-ra-.014,0,None)*.75-d['sl_drop']*np.clip(ax-.18,0,None)
    return np.maximum(np.sqrt((y-AY)**2+(z-zax)**2)-rr,ax-(d['sl_end']+.05))
def sdf(x,y,z):
    zc=np.clip(z,zs[0]-.1,zs[-1]);A=fa(zc);B=fb(zc);C=fc(zc);p=d['p']
    w_=np.clip((1.065-z)/.05,0,1);A=np.maximum(A,WMA*w_+A*(1-w_));B=np.maximum(B,WMB*w_+B*(1-w_))  # room for the jeans waist
    q=(np.abs(x)/A)**p+(np.abs(y-C)/B)**p
    side=(q**(1/p)-1)*np.minimum(A,B)
    top=z-(d['top']-d['slope']*x*x-1.6*(y-.004)**2)
    tor=smax(side,top,.045)
    if TORSO_ONLY:return np.maximum(tor,(d['hem']-d.get('hem_curve',0)-.07)-z)
    ax=np.abs(x);xe=d['sl_end']+.05
    ks=sorted(d['sl_r']);rr=P(ks,[d['sl_r'][k] for k in ks],extrapolate=True)(np.clip(ax,ks[0],ks[-1]))
    ra=fr_(np.clip(ax,.2,.7))
    zax=AZ-np.clip(rr-ra-.014,0,None)*.75-d['sl_drop']*np.clip(ax-.18,0,None)
    sl=np.sqrt((y-AY)**2+(z-zax)**2)-rr
    sl=np.maximum(sl,ax-xe);sl=np.where(ax<.06,1.0,sl)
    return np.maximum(smin(tor,sl,.03),(d['hem']-d.get('hem_curve',0)-.07)-z)
h=.0045
X=np.arange(-.50,.50+h,h);Y=np.arange(-.20,.20+h,h);Z=np.arange(.86,1.56+h,h)
gx,gy,gz=np.meshgrid(X,Y,Z,indexing='ij');F=sdf(gx,gy,gz)
F[0,:,:]=F[-1,:,:]=F[:,0,:]=F[:,-1,:]=F[:,:,0]=F[:,:,-1]=1
# surface nets
nx,ny,nz=F.shape;inside=F<0
cid=-np.ones((nx-1,ny-1,nz-1),int)
c=np.zeros((nx-1,ny-1,nz-1),bool);allin=np.ones_like(c)
for di in (0,1):
    for dj in (0,1):
        for dk in (0,1):
            s=inside[di:nx-1+di,dj:ny-1+dj,dk:nz-1+dk];c|=s;allin&=s
act=c&~allin;idx=np.argwhere(act);cid[act]=np.arange(len(idx))
acc=np.zeros((len(idx),3));cnt=np.zeros(len(idx))
G=(X,Y,Z)
for ax_ in range(3):
    sl0=[slice(None)]*3;sl1=[slice(None)]*3;sl0[ax_]=slice(0,-1);sl1[ax_]=slice(1,None)
    f0=F[tuple(sl0)];f1=F[tuple(sl1)];m=(f0<0)!=(f1<0);e=np.argwhere(m)
    t=f0[m]/(f0[m]-f1[m]);pt=np.stack([G[k][e[:,k]] for k in range(3)],1);pt[:,ax_]+=t*h
    o=[k for k in range(3) if k!=ax_]
    for da in (0,1):
        for db in (0,1):
            cc=e.copy();cc[:,o[0]]-=da;cc[:,o[1]]-=db
            ok=(cc>=0).all(1)&(cc[:,0]<nx-1)&(cc[:,1]<ny-1)&(cc[:,2]<nz-1)
            ids=cid[cc[ok,0],cc[ok,1],cc[ok,2]];g=ids>=0
            np.add.at(acc,ids[g],pt[ok][g]);np.add.at(cnt,ids[g],1)
verts=acc/np.maximum(cnt,1)[:,None]
faces=[]
for ax_ in range(3):
    sl0=[slice(None)]*3;sl1=[slice(None)]*3;sl0[ax_]=slice(0,-1);sl1[ax_]=slice(1,None)
    f0=F[tuple(sl0)];f1=F[tuple(sl1)];m=(f0<0)!=(f1<0);e=np.argwhere(m);neg=f0[m]<0
    u,v=[k for k in range(3) if k!=ax_]
    if ax_==1:u,v=v,u
    quad=[]
    for du,dv in ((1,1),(0,1),(0,0),(1,0)):
        cc=e.copy();cc[:,u]-=du;cc[:,v]-=dv;quad.append(cid[cc[:,0],cc[:,1],cc[:,2]])
    q=np.stack(quad,1)
    q=np.where(neg[:,None],q,q[:,::-1])
    faces+=q.tolist()
me=bpy.data.meshes.new('Tee');me.from_pydata(verts.tolist(),[],faces);me.update()
tee=bpy.data.objects.new('Tee',me);sc.collection.objects.link(tee)
bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
# keep largest piece
bm.verts.ensure_lookup_table()
for _ in range(3):bmesh.ops.smooth_vert(bm,verts=bm.verts,factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)

def loops(bm):
    be=set(e for e in bm.edges if e.is_boundary);out=[]
    while be:
        e=be.pop();lp={e};st=[e]
        while st:
            x=st.pop()
            for v in x.verts:
                for y in v.link_edges:
                    if y in be:be.discard(y);lp.add(y);st.append(y)
        out.append(lp)
    return sorted(out,key=len)
def fill_small(bm):
    L=loops(bm)
    for lp in L[:-4]:bmesh.ops.holes_fill(bm,edges=list(lp),sides=0)
    print('LOOPS',[len(l) for l in L])
# ---------- openings: cut along implicit curves ----------
NK=dict(d['neck'])
if os.environ.get('NECK'):NK.update(dict(zip(('ax','af','ab'),map(float,os.environ['NECK'].split(',')))))
def neckline_z(x,y):
    th=math.atan2(x,-(y-.006))  # 0 = front
    fr,bk,sd=NK['front'],NK['back'],NK['side'];c=math.cos(th)
    base=(sd+(bk-sd)*(-c) if c<0 else sd+(fr-sd)*c*c*(1.6-.6*c))
    if NK['kind']=='v':
        w=abs(x)/NK['vw']
        if y<0 and w<1:base=min(base,fr+(sd-fr)*w**1.15+ .0)
    if NK['kind']=='scoop':
        w=abs(x)/NK['sw']
        if y<0 and w<1:base=min(base,fr+(sd-fr)*w**2.6)
    return base
def g_neck(p):
    if p.z<1.30 or abs(p.x)>.2:return -1
    yc=.008;ay=NK['af'] if p.y<yc else NK['ab']
    g=1-math.sqrt((p.x/NK['ax'])**2+((p.y-yc)/ay)**2)
    if NK['kind']=='v' and p.y<yc:
        zv=NK['vz']+(1.47-NK['vz'])*abs(p.x)/NK['vw'];g=max(g,(p.z-zv)*6)
    if NK['kind']=='scoop' and p.y<yc:
        zv=NK['vz']+(1.47-NK['vz'])*(abs(p.x)/NK['vw'])**2;g2=(p.z-zv)*6;kk=.25;hh=max(0,min(1,.5+.5*(g2-g)/kk));g=g*(1-hh)+g2*hh+kk*hh*(1-hh)
    return g
def g_hem(p):
    zh=d['hem']+d.get('hem_curve',0)*(1-(p.x/.17)**2)*(-1 if p.y<0 else -.3)
    return zh-p.z
def g_sl(p):return abs(p.x)-d['sl_end']
def cut(bm,g):
    for v in bm.verts:v[GL]=g(v.co)
    new=[]
    for e in list(bm.edges):
        a_,b_=e.verts;ga,gb=a_[GL],b_[GL]
        if (ga>0)!=(gb>0) and abs(ga)>1e-7 and abs(gb)>1e-7:
            t=ga/(ga-gb);ne,nv=bmesh.utils.edge_split(e,a_,t);nv[GL]=0;new.append(nv)
    ns=set(new)
    for f in list(bm.faces):
        vs=[v for v in f.verts if v in ns]
        if len(vs)==2:
            try:bmesh.ops.connect_vert_pair(bm,verts=vs)
            except Exception:pass
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v[GL]>1e-6],context='VERTS')
# drop stray islands (keep the shirt)
bm.verts.ensure_lookup_table();seen=set();isl=[]
for v in bm.verts:
    if v in seen:continue
    st=[v];comp=[];seen.add(v)
    while st:
        u=st.pop();comp.append(u)
        for e in u.link_edges:
            w=e.other_vert(u)
            if w not in seen:seen.add(w);st.append(w)
    isl.append(comp)
isl.sort(key=len)
for comp in isl[:-1]:bmesh.ops.delete(bm,geom=comp,context='VERTS')
bm.to_mesh(me);bm.free()
# ---------- remesh to the level ----------
bpy.context.view_layer.objects.active=tee;tee.select_set(True)
RIMF=lambda lv:1  # one rim row on every opening
def remesh(target):
    bpy.ops.object.mode_set(mode='OBJECT')
    m0=me.copy()
    ok=True
    try:
        bpy.ops.object.quadriflow_remesh(mode='FACES',target_faces=int(target),use_mesh_symmetry=True,use_preserve_boundary=True,use_preserve_sharp=False,smooth_normals=False,seed=0)
    except Exception as ex:
        print('QF fail',ex);ok=False
    return m0,ok
src=me.copy()
def S_(p):return sdf(p[:,0],p[:,1],p[:,2])
def grad(f,p,e=.0008):
    g=np.zeros_like(p)
    for k in range(3):
        dp=np.zeros(3);dp[k]=e;g[:,k]=(f(p+dp)-f(p-dp))/(2*e)
    return g
def onsurf(p,it=3):
    for _ in range(it):
        g=grad(S_,p);p=p-(S_(p)/np.maximum((g*g).sum(1),1e-9))[:,None]*g
    return p
GF=(g_hem,g_sl,g_neck)
def GV(f):return lambda p:np.array([f(V(q)) for q in p])
def seamE(e):return e.verts[0].co.x==0 and e.verts[1].co.x==0
def cut_snap(mesh):
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,0),plane_no=(1,0,0),clear_inner=True,dist=1e-5)
    for v in bm.verts:
        if abs(v.co.x)<2e-4:v.co.x=0
    for f_ in GF:
        dead=[f for f in bm.faces if f_(f.calc_center_median())>0]
        bmesh.ops.delete(bm,geom=dead,context='FACES')
    # keep the largest piece
    bm.verts.ensure_lookup_table();seen=set();isl=[]
    for v in bm.verts:
        if v in seen:continue
        st=[v];comp=[];seen.add(v)
        while st:
            u=st.pop();comp.append(u)
            for e in u.link_edges:
                w=e.other_vert(u)
                if w not in seen:seen.add(w);st.append(w)
        isl.append(comp)
    isl.sort(key=len)
    for comp in isl[:-1]:bmesh.ops.delete(bm,geom=comp,context='VERTS')
    # faces hanging by one corner on a boundary make spikes; drop them
    for _ in range(2):
        bad=[f for f in bm.faces if sum(1 for e in f.edges if e.is_boundary and not seamE(e))>=2]
        bmesh.ops.delete(bm,geom=bad,context='FACES')
        bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bm.verts.ensure_lookup_table()
    B=[v for v in bm.verts if any(e.is_boundary and not seamE(e) for e in v.link_edges)];Bs=set(B);I=[v for v in bm.verts if v not in Bs]
    def which(v):
        p=v.co
        if abs(p.x)>d['sl_end']-.05 and p.z>1.2:return 1
        if p.z>1.33 and math.hypot(p.x,p.y)<.2:return 2
        return 0
    grp={v:which(v) for v in B}
    for rnd in range(8):
        # relax along each boundary loop, then snap onto the opening curve and the surface
        P0=np.array([v.co for v in B])
        nbr=[[e.other_vert(v) for e in v.link_edges if e.is_boundary and not seamE(e)] for v in B]
        mid=np.array([(sum((n.co for n in nb),V())/len(nb)) if nb else v.co for v,nb in zip(B,nbr)])
        p=P0*.5+mid*.5
        for k,f_ in enumerate(GF):
            m=np.array([grp[v]==k for v in B])
            if not m.any():continue
            q=p[m];gf=GV(f_)
            for _ in range(4):
                n=grad(S_,q);n/=np.linalg.norm(n,axis=1)[:,None]
                g=grad(gf,q);g=g-(g*n).sum(1)[:,None]*n
                q=q-(gf(q)/np.maximum((g*g).sum(1),1e-9))[:,None]*g
                q=onsurf(q,2)
            p[m]=q
        for v,c in zip(B,p):
            sx=v.co.x==0;v.co=V(c)
            if sx:v.co.x=0
        # even out the inside, kept on the surface
        Pi=np.array([v.co for v in I])
        mi=np.array([sum((e.other_vert(v).co for e in v.link_edges),V())/len(v.link_edges) for v in I])
        Pi=onsurf(Pi*.6+mi*.4,2)
        for v,c in zip(I,Pi):
            sx=v.co.x==0;v.co=V(c)
            if sx:v.co.x=0
    # mirror the half
    half=bm.verts[:]+bm.edges[:]+bm.faces[:]
    r=bmesh.ops.duplicate(bm,geom=half);nv=[g for g in r['geom'] if isinstance(g,bmesh.types.BMVert)]
    for v in nv:v.co.x=-v.co.x
    bmesh.ops.reverse_faces(bm,faces=[g for g in r['geom'] if isinstance(g,bmesh.types.BMFace)])
    bmesh.ops.remove_doubles(bm,verts=[v for v in bm.verts if v.co.x==0],dist=1e-5)
    bm.to_mesh(mesh);bm.free()
def build(target):
    tee.data=src.copy()
    bpy.ops.object.quadriflow_remesh(mode='FACES',target_faces=int(target),use_mesh_symmetry=os.environ.get('QFSYM','1')=='1',use_preserve_boundary=True,seed=0)
    _b=bmesh.new();_b.from_mesh(tee.data);print('QFB',sum(1 for e in _b.edges if e.is_boundary),len(_b.faces));_b.free()
    return tee.data
def add_rims(mesh):
    TH=float(os.environ.get('THIN','1'))
    bm=bmesh.new();bm.from_mesh(mesh);fill_small(bm);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
    bnd=[e for e in bm.edges if e.is_boundary]
    r=bmesh.ops.extrude_edge_only(bm,edges=bnd)
    nv=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)]
    for v in nv:
        p=v.co
        if p.z<1.08 and abs(p.x)<.25:v.co=V((p.x*(1-.035*TH),(p.y-.003)*(1-.045*TH)+.003,p.z+.012*TH))   # hem: fold up inside
        elif abs(p.x)>.24:  # sleeve: fold back into the sleeve
            ax=abs(p.x);rs=float(P(sorted(d['sl_r']),[d['sl_r'][k] for k in sorted(d['sl_r'])])(ax));ra=float(fr_(min(ax,.7)));zc=AZ-max(0,rs-ra-.014)*.75-d['sl_drop']*max(0,ax-.18)
            dy=p.y-AY;dz=p.z-zc;k=1-.16*TH;v.co=V((p.x-math.copysign(.012*TH,p.x),AY+dy*k,zc+dz*k))
        else:  # neck: a band turning inward and down
            gg=grad(S_,np.array([[p.x,p.y,p.z]]))[0];gg=gg/np.linalg.norm(gg);v.co=V((p.x-gg[0]*.009*TH,p.y-gg[1]*.009*TH,p.z-gg[2]*.009*TH-.005*TH))
    bm.to_mesh(mesh);bm.free()
def tris(mesh):return sum(len(p.vertices)-2 for p in mesh.polygons)
# ---------- structured low-poly topology: torso rings, yoke over the shoulders, sleeve tubes ----------
def relax(bm,rounds=10,lam=.4):
    B=[v for v in bm.verts if v.is_boundary];Bs=set(B);I=[v for v in bm.verts if v not in Bs]
    def which(v):
        p=v.co
        if abs(p.x)>d['sl_end']-.06 and p.z>1.2:return 1
        if p.z>1.33 and math.hypot(p.x,p.y)<.2:return 2
        return 0
    grp={v:which(v) for v in B}
    for rnd in range(rounds):
        P0=np.array([v.co for v in B])
        nbr=[[e.other_vert(v) for e in v.link_edges if e.is_boundary] for v in B]
        mid=np.array([(sum((n.co for n in nb),V())/len(nb)) for v,nb in zip(B,nbr)])
        p=P0*.5+mid*.5
        for k,f_ in enumerate(GF):
            m=np.array([grp[v]==k for v in B])
            if not m.any():continue
            q=p[m];gf=GV(f_)
            for _ in range(4):
                n=grad(S_,q);n/=np.linalg.norm(n,axis=1)[:,None]
                g=grad(gf,q);g=g-(g*n).sum(1)[:,None]*n
                q=q-(gf(q)/np.maximum((g*g).sum(1),1e-9))[:,None]*g
                q=onsurf(q,2)
            p[m]=q
        for v,c in zip(B,p):v.co=V(c)
        Pi=np.array([v.co for v in I])
        mi=np.array([sum((e.other_vert(v).co for e in v.link_edges),V())/len(v.link_edges) for v in I])
        Pi=onsurf(Pi*(1-lam)+mi*lam,3)
        for v,c in zip(I,Pi):v.co=V(c)
def count(N,R1,R2,k,R2a,Rs):
    S=4*k+2*R2a;q=N*R1+N*R2-2*(2*k*R2a)+2*S*Rs+2*N+2*S;return 2*q,S
def choose(T):
    best=None
    NF=os.environ.get('NFIX')
    for N in ((int(NF),) if NF else ({200:12,400:16,600:16,800:20,1000:24}[T],) if T in (200,400,600,800,1000) else (8,12,16,20,24,28,32)):
        for R1 in range(2,12):
            for R2 in range(2,8):
                for k in range(1,4):
                    for R2a in range(1,R2):
                        for Rs in range(1,int(os.environ.get('RSMAX','6'))):
                            n,S=count(N,R1,R2,k,R2a,Rs)
                            if 2*k>=N//4+1:continue
                            L=[.9/N,(1.31-d['hem'])/R1,.24/R2,(2*k*.9/N),(.15/max(R2a,1)),(d['sl_end']-.17)/Rs,.34/S]
                            mL=sum(L)/len(L);pen=sum(abs(math.log(l/mL)) for l in L)/len(L)
                            # armhole should be about as deep front-to-back as the sleeve and reach most of the way up
                            pen+=abs(2*k*.9/N-.13)*6+abs(R2a/R2-.62)*.6
                            sc_=abs(n-T)/T*4+pen
                            if best is None or sc_<best[0]:best=(sc_,N,R1,R2,k,R2a,Rs,n)
    return best
def build_struct(N,R1,R2,k,R2a,Rs):
    bm=bmesh.new();za=1.31;rows=[]
    th=[2*math.pi*j/N for j in range(N)]
    for i in range(R1+1):
        z=d['hem']+(za-d['hem'])*i/R1;A=float(fa(z));Bq=float(fb(z));C=float(fc(z))
        rows.append(np.array([[A*math.cos(t),C+Bq*math.sin(t),z] for t in th]))
    rows[-1]=onsurf(rows[-1],4)
    P0=rows[-1]
    P1=np.array([[NK['ax']*math.cos(t),.008+(NK['ab'] if math.sin(t)>0 else NK['af'])*math.sin(t),1.47] for t in th])
    for r in range(1,R2+1):
        t=r/R2;bump=math.sin(math.pi*t)*.05
        PP=P0*(1-t)+P1*t+bump*np.stack([np.cos(th)*.5,np.sin(th)*.3,np.ones(N)],1)
        rows.append(PP if r==R2 else onsurf(PP,4))
    rows=[onsurf(r,4) if i<len(rows)-1 else r for i,r in enumerate(rows)]
    VV=[[bm.verts.new(V(p)) for p in r] for r in rows]
    ra_=R1
    def inpatch(rho,j):
        for c in (0,N//2):
            dj=(j-c)%N
            if dj>=N-k or dj<k:
                if ra_<=rho<ra_+R2a:return True
        return False
    for rho in range(len(VV)-1):
        for j in range(N):
            if inpatch(rho,j):continue
            bm.faces.new((VV[rho][j],VV[rho][(j+1)%N],VV[rho+1][(j+1)%N],VV[rho+1][j]))
    # sleeves
    for c,sg in ((0,1),(N//2,-1)):
        J=lambda o:(c+o)%N
        loop=[VV[ra_][J(o)] for o in range(-k,k+1)]+[VV[ra_+r][J(k)] for r in range(1,R2a+1)]+[VV[ra_+R2a][J(o)] for o in range(k-1,-k-1,-1)]+[VV[ra_+r][J(-k)] for r in range(R2a-1,0,-1)]
        xa=sum(abs(v.co.x) for v in loop)/len(loop)
        prev=loop;phi=[math.atan2(v.co.z-AZ,v.co.y-AY) for v in loop];S=len(loop)
        un=[phi[0]]
        for i in range(1,S):
            dd=(phi[i]-phi[i-1]+math.pi)%(2*math.pi)-math.pi;un.append(un[-1]+dd)
        phi=un;sgn_=1 if (phi[-1]-phi[0])>0 else -1
        uni=[phi[0]+sgn_*2*math.pi*i/S for i in range(S)]
        off=sum(p_-u_ for p_,u_ in zip(phi,uni))/S;uni=[u_+off for u_ in uni]
        ks=sorted(d['sl_r']);rrf=P(ks,[d['sl_r'][q] for q in ks])
        for m in range(1,Rs+1):
            u=m/Rs;x=xa+(d['sl_end']-xa)*u;rs=float(rrf(x));ra=float(fr_(min(x,.7)))
            zc=AZ-max(0,rs-ra-.014)*.75-d['sl_drop']*max(0,x-.18)
            ring=[]
            for i in range(S):
                f=phi[i]*(1-u)+uni[i]*u
                ring.append(V((sg*x,AY+rs*math.cos(f),zc+rs*math.sin(f))))
            arr=np.array([list(p) for p in ring])
            if m<Rs:arr=onsurf(arr,4)
            cur=[bm.verts.new(V(p)) for p in arr]
            for i in range(S):bm.faces.new((prev[i],prev[(i+1)%S],cur[(i+1)%S],cur[i]))
            prev=cur
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    relax(bm,12)
    me2=bpy.data.meshes.new('Tee');bm.to_mesh(me2);bm.free();return me2
best=choose(int(os.environ.get('TT',LV)));print('CHOSE',best)
_,N,R1,R2,k,R2a,Rs,_n=best
tee.data=build_struct(N,R1,R2,k,R2a,Rs);add_rims(tee.data)
def symmesh(mesh):
    # keep the +x half and mirror it, so both sides are identical
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,0),plane_no=(1,0,0),clear_inner=True,dist=1e-5)
    for v in bm.verts:
        if abs(v.co.x)<1e-5:v.co.x=0
    bmesh.ops.mirror(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],axis='X',merge_dist=1e-5)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(mesh);bm.free()
if os.environ.get('SYM','1')=='1':symmesh(tee.data)
REF0={'Tee':np.array([v.co[:] for v in tee.data.vertices])}
TT=tris(tee.data)
for p in tee.data.polygons:p.use_smooth=True
# ---------- arms ----------
ARMS={200:(6,5),400:(8,6),600:(8,8),800:(10,9),1000:(12,10)}
S,NR=ARMS[LV]
FA=float(os.environ.get('FOREARM','0'));X0=.13;FAS=1.0
if FA:X0=FA;NR=int(os.environ.get('FANR','4'));FAS=float(os.environ.get('FAS','.92'))
am=bpy.data.meshes.new('Arms');bm=bmesh.new()
for sgn in (1,-1):
    rings=[]
    for i in range(NR):
        u=i/(NR-1);x=X0+(.70-X0)*(u**.92);r=float(fr_(x))*(FAS if x<.68 else 1.0)
        ring=[]
        for j in range(S):
            th=2*math.pi*(j+.5)/S
            ring.append(bm.verts.new((sgn*x,AY+r*math.cos(th),AZ+.95*r*math.sin(th))))
        rings.append(ring)
    for i in range(NR-1):
        for j in range(S):
            q=[rings[i][j],rings[i][(j+1)%S],rings[i+1][(j+1)%S],rings[i+1][j]]
            if sgn<0:q=q[::-1]
            bm.faces.new(q)
bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
bm.to_mesh(am);bm.free();REF0['Arms']=np.array([v.co[:] for v in am.vertices]);arms=bpy.data.objects.new('Arms',am);sc.collection.objects.link(arms)
for p in am.polygons:p.use_smooth=True
from mathutils.bvhtree import BVHTree
TB=BVHTree.FromPolygons([v.co for v in tee.data.vertices],[tuple(p.vertices) for p in tee.data.polygons])
GAP=.011+(.015 if LV<=200 else .010 if LV<=400 else .006 if LV<=600 else .003);fit=0
for v in am.vertices:
    ax=abs(v.co.x)
    if ax>d['sl_end']+.004:continue
    c=V((v.co.x,AY,AZ));dv=v.co-c;L=dv.length
    h=TB.ray_cast(c,dv/L,.2)
    if h[0] is None:continue
    hd=(h[0]-c).length
    gp=.011+(GAP-.011)*max(0,min(1,(d['sl_end']-.008-ax)/.035))+.014*max(0,min(1,(.27-ax)/.07))
    if hd-gp<L:v.co=c+dv/L*max(.012,hd-gp);fit+=1
print('ARMFIT',fit)
AT=tris(am)
# ---------- one shared weight function ----------
def ss(a,b,x):t=min(1,max(0,(x-a)/(b-a)));return t*t*(3-2*t)
def weights(p):
    side='L' if p.x>=0 else 'R';ax=abs(p.x)
    WB=[float(t) for t in os.environ.get('WB','.13,.215,1.22,1.33').split(',')]
    arm=ss(WB[0],WB[1],ax)*ss(WB[2],WB[3],p.z)
    if ax>.24:arm=1.0
    w={}
    hips=1-ss(1.02,1.14,p.z);chest=ss(1.22,1.34,p.z);spine=max(0,1-hips-chest)
    for n,v in (('hips',hips),('spine',spine),('chest',chest)):
        if v*(1-arm)>1e-4:w[n]=v*(1-arm)
    ua=ss(.20,.31,ax);fa_=ss(.43,.51,ax)
    for n,v in (('shoulder',arm*(1-ua)),('upper_arm',arm*ua*(1-fa_)),('forearm',arm*ua*fa_)):
        if v>1e-4:w[n+'.'+side]=v
    return w
for o in (tee,arms):
    for v in o.data.vertices:
        for n,wv in weights(v.co).items():
            g=o.vertex_groups.get(n) or o.vertex_groups.new(name=n);g.add([v.index],wv,'REPLACE')
    o.parent=rig;mod=o.modifiers.new('Armature','ARMATURE');mod.object=rig
def mirror_obj(o):
    P_=np.array([v.co[:] for v in o.data.vertices]);Q_=REF0[o.name];assert len(Q_)==len(P_);pos=np.where(Q_[:,0]>1e-6)[0];neg=np.where(Q_[:,0]<-1e-6)[0]
    from mathutils.kdtree import KDTree
    kd=KDTree(len(pos))
    for n_,i in enumerate(pos):kd.insert(V(Q_[i]*[-1,1,1]),n_)
    kd.balance()
    # pair by the original (pre-fit) layout: nearest mirrored +x vertex
    gi={g.index:g.name for g in o.vertex_groups};worst=0
    for j in neg:
        co,n_,dist=kd.find(V(Q_[j]));i=pos[n_];worst=max(worst,dist)
        o.data.vertices[j].co=V(P_[i]*[-1,1,1])
        for g in o.vertex_groups:
            try:g.remove([int(j)])
            except Exception:pass
        for g in o.data.vertices[i].groups:
            nm=gi[g.group];nm2=nm[:-2]+'.R' if nm.endswith('.L') else nm
            (o.vertex_groups.get(nm2) or o.vertex_groups.new(name=nm2)).add([int(j)],g.weight,'REPLACE')
    for v in o.data.vertices:
        if abs(Q_[v.index][0])<=1e-6:v.co.x=0
    print('MIRROR',o.name,'worst pair',round(worst,4))
# ---------- bind to the standing pose: shape the shirt for arms-down, so the armpit has no dents ----------
BIND=os.environ.get('BIND','1')=='1'
if BIND:
    ad0=rig.animation_data or rig.animation_data_create();ad0.action=bpy.data.actions['Relaxed']
    try:ad0.action_slot=ad0.action_suitable_slots[0]
    except Exception:pass
    sc.frame_set(1);bpy.context.view_layer.update()
    MB={b.name:np.array(rig.pose.bones[b.name].matrix@b.matrix_local.inverted()) for b in rig.data.bones}
    def Mvs(o):
        gi={g.index:g.name for g in o.vertex_groups};out=[]
        for v in o.data.vertices:
            M=np.zeros((4,4));t=0
            for g in v.groups:
                if g.weight>0:M+=g.weight*MB[gi[g.group]];t+=g.weight
            out.append(M/t if t>0 else np.eye(4))
        return np.array(out)
    def apply(Ms,p):return np.einsum('nij,nj->ni',Ms,np.c_[p,np.ones(len(p))])[:,:3]
    def unapply(Ms,p):return np.einsum('nij,nj->ni',np.linalg.inv(Ms),np.c_[p,np.ones(len(p))])[:,:3]
    INV={s:np.linalg.inv(MB['upper_arm.'+s]) for s in 'LR'}
    PARTS=False
    def sdf_pose(p,PARTS=False):
        TORSO_ONLY_=True
        globals()['TORSO_ONLY']=True;tor=sdf(p[:,0],p[:,1],p[:,2]);globals()['TORSO_ONLY']=False
        sl=np.full(len(p),1.0)
        for s,sg in (('L',1),('R',-1)):
            q=np.einsum('ij,nj->ni',INV[s],np.c_[p,np.ones(len(p))])[:,:3]
            a_=sl_sdf(q[:,0],q[:,1],q[:,2]);a_=np.maximum(a_,.2-sg*q[:,0])
            J=(MB['upper_arm.'+s]@np.array([sg*.2,AY,AZ,1]))[:3];rj=float(P(sorted(d['sl_r']),[d['sl_r'][k] for k in sorted(d['sl_r'])])(.2))
            a_=np.minimum(a_,np.linalg.norm(p-J,axis=1)-rj)
            a_=np.where(sg*p[:,0]>0,a_,1.0);sl=np.minimum(sl,a_)
        if PARTS:return tor,sl
        return np.maximum(smin(tor,sl,float(os.environ.get('BK','.03'))),(d['hem']-d.get('hem_curve',0)-.07)-p[:,2])
    def gradf(f,p,e=.0008):
        g=np.zeros_like(p)
        for k in range(3):
            dp=np.zeros(3);dp[k]=e;g[:,k]=(f(p+dp)-f(p-dp))/(2*e)
        return g
    def f_cls(cls):
        def f(p):
            t_,s_=sdf_pose(p,PARTS=True);u_=sdf_pose(p)
            return np.where(cls==0,t_,np.where(cls==1,s_,u_))
        return f
    def proj(p,it=4,cls=None):
        f=sdf_pose if cls is None else f_cls(cls)
        for _ in range(it):
            g=gradf(f,p);p=p-(f(p)/np.maximum((g*g).sum(1),1e-9))[:,None]*g
        return p
    me_=tee.data;R0=np.array([v.co[:] for v in me_.vertices]);MT=Mvs(tee);PT=apply(MT,R0)
    bnd=set();nb=[set() for _ in R0]
    for e in me_.edges:
        a_,b_=e.vertices;nb[a_].add(b_);nb[b_].add(a_)
    ec={}
    for p_ in me_.polygons:
        for k_ in p_.edge_keys:ec[k_]=ec.get(k_,0)+1
    for k_,c_ in ec.items():
        if c_==1:bnd.update(k_)
    rest_sdf=sdf(R0[:,0],R0[:,1],R0[:,2])
    reg=np.array([(abs(r[0])>.095 and r[2]>1.17 and abs(r[0])<min(d['sl_end']-.02,float(os.environ.get('REGX','9'))) and i not in bnd and abs(rest_sdf[i])<.004) for i,r in enumerate(R0)])
    print('BIND region',reg.sum())
    idx=np.where(reg)[0];T=PT.copy()
    CLS=None
    if os.environ.get('SPLIT','1')=='1':
        globals()['TORSO_ONLY']=True;ts_=sdf(R0[idx,0],R0[idx,1],R0[idx,2]);globals()['TORSO_ONLY']=False
        ss_=sl_sdf(R0[idx,0],R0[idx,1],R0[idx,2]);ss_=np.where(np.abs(R0[idx,0])<.2,np.maximum(ss_,.2-np.abs(R0[idx,0])),ss_)
        ss_=np.minimum(ss_,np.linalg.norm(R0[idx]-np.c_[np.sign(R0[idx,0])*.2,np.full(len(idx),AY),np.full(len(idx),AZ)],axis=1)-float(P(sorted(d['sl_r']),[d['sl_r'][k] for k in sorted(d['sl_r'])])(.2)))
        SM_=float(os.environ.get('SPLITM','.012'))
        CLS=np.where(ts_<ss_-SM_,0,np.where(ss_<ts_-SM_,1,2));print('SPLIT classes',np.bincount(CLS,minlength=3))
    T[idx]=proj(T[idx],cls=CLS)
    for _ in range(int(os.environ.get('BINDSM','6'))):
        L=np.array([T[list(nb[i])].mean(0) for i in idx]);T[idx]=T[idx]+.35*(L-T[idx]);T[idx]=proj(T[idx],cls=CLS)
    PW=float(os.environ.get('PW','0'))
    if PW>0:
        tor_,sl_=sdf_pose(T[idx],PARTS=True);dd=tor_-sl_
        gi={g.name:g for g in tee.vertex_groups}
        for n,i in enumerate(idx):
            r=R0[i];ax=abs(r[0]);side='L' if r[0]>=0 else 'R'
            t=min(1,max(0,.5+dd[n]/(2*PW)));a_=t*t*(3-2*t)
            w=weights(V(r))
            arm_old=sum(v for k,v in w.items() if '.' in k)
            tw={k:v for k,v in w.items() if '.' not in k};ts=sum(tw.values())
            if ts<1e-6:tw={'chest':1.0};ts=1.0
            ua=ss(.20,.31,ax);fa_=ss(.43,.51,ax)
            nw={k:v/ts*(1-a_) for k,v in tw.items()}
            for k,v in (('shoulder',a_*(1-ua)),('upper_arm',a_*ua*(1-fa_)),('forearm',a_*ua*fa_)):nw[k+'.'+side]=v
            for g in tee.vertex_groups:
                try:g.remove([int(i)])
                except Exception:pass
            for k,v in nw.items():
                if v>1e-4:(gi.get(k) or tee.vertex_groups.new(name=k)).add([int(i)],v,'REPLACE');gi={g.name:g for g in tee.vertex_groups}
        MT=Mvs(tee)
    R1=unapply(MT,T)
    for i in idx:me_.vertices[i].co=V(R1[i])
    if os.environ.get('SYM','1')=='1':
        mirror_obj(tee);MT=Mvs(tee);T=apply(MT,np.array([v.co[:] for v in me_.vertices]))
    # ---------- skin shoulders under the shirt, joined to the base neck ----------
    if os.environ.get('SHOULDERS','1')=='1' and 'chest' not in bpy.data.objects['Head'].vertex_groups:
        hd=bpy.data.objects['Head'];hm=hd.data;hgi={g.index:g.name for g in hd.vertex_groups}
        ring0=[v.index for v in hm.vertices if v.co.z<1.43]
        ring0.sort(key=lambda i:math.atan2(hm.vertices[i].co.y-.008,hm.vertices[i].co.x))
        NN=len(ring0);OFF=float(os.environ.get('SOFF','.016'))
        def projo(p,it=6):
            for _ in range(it):
                g=gradf(sdf_pose,p);p=p-((sdf_pose(p)+OFF)/np.maximum((g*g).sum(1),1e-9))[:,None]*g
            return p
        P0=np.array([hm.vertices[i].co[:] for i in ring0])
        dirs=P0[:,:2]-[0,.008];dirs/=np.linalg.norm(dirs,axis=1)[:,None]
        # ring 1: a floor under the collar; ring 2: over the shoulders and chest
        G1R=float(os.environ.get('G1R','.092'));g1=np.c_[dirs[:,0]*G1R,.008+dirs[:,1]*G1R,np.full(NN,1.44)]
        g2=np.c_[dirs[:,0]*.165,.008+dirs[:,1]*.115,np.full(NN,1.36)]
        TP=T  # posed shirt (standing)
        OFF=float(os.environ.get('SOFF1','.009'));p1=projo(apply(np.array([MB['chest']]*NN),g1))
        rim=np.array([T[i] for i in bnd if T[i][2]>1.38 and abs(T[i][0])<.13])
        ra_=np.arctan2(rim[:,1]-.008,rim[:,0])
        for n_ in range(NN):
            a1=math.atan2(p1[n_,1]-.008,p1[n_,0]);dd_=np.abs((ra_-a1+np.pi)%(2*np.pi)-np.pi);near=rim[np.argsort(dd_)[:2]]
            p1[n_,2]=min(p1[n_,2],near[:,2].min()-float(os.environ.get('RIMDROP','.008')))
        if os.environ.get('FLAT','1')=='1':p1[:,2]=np.minimum(p1[:,2],rim[:,2].min()-float(os.environ.get('RIMDROP','.008')))
        OFF=float(os.environ.get('SOFF','.005'));p2=projo(apply(np.array([MB['chest']]*NN),g2))
        from mathutils.kdtree import KDTree
        kdT=KDTree(len(TP))
        for i,q in enumerate(TP):kdT.insert(V(q),i)
        kdT.balance()
        tgi={g.index:g.name for g in tee.vertex_groups}
        def tee_w(q):
            acc={};tw=0
            for co,i,dd in kdT.find_n(V(q),3):
                ww=1/(dd+1e-3);tw+=ww
                for g in tee.data.vertices[i].groups:acc[tgi[g.group]]=acc.get(tgi[g.group],0)+ww*g.weight
            return {k:v/tw for k,v in acc.items()}
        W1=[];W2=[]
        for q in p2:W2.append(tee_w(q))
        for q in p1:w=tee_w(q);w={k:v*.6 for k,v in w.items()};w['neck']=w.get('neck',0)+.4;W1.append(w)
        def M_of(w):
            M=np.zeros((4,4));t=0
            for k,v in w.items():M+=v*MB[k];t+=v
            return M/t
        r1=unapply(np.array([M_of(w) for w in W1]),p1);r2=unapply(np.array([M_of(w) for w in W2]),p2)
        sm=bpy.data.meshes.new('Shoulders');bm=bmesh.new()
        R_=[[bm.verts.new(tuple(r)) for r in RR] for RR in (P0,r1,r2)]
        for a_ in range(2):
            for j in range(NN):
                bm.faces.new((R_[a_][j],R_[a_][(j+1)%NN],R_[a_+1][(j+1)%NN],R_[a_+1][j]))
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(sm);bm.free()
        # normals point out (away from the body)
        cen=np.array([0,.008,1.30]);fl=0
        for p_ in sm.polygons:
            fl+=np.dot(np.array(p_.normal[:]),np.array(p_.center[:])-cen)<0
        if fl>len(sm.polygons)/2:sm.flip_normals()
        SH=bpy.data.objects.new('Shoulders',sm);sc.collection.objects.link(SH)
        for p_ in sm.polygons:p_.use_smooth=True
        WW=[{hgi[g.group]:g.weight for g in hm.vertices[i].groups} for i in ring0]+W1+W2
        for vi,w in enumerate(WW):
            for k,v in w.items():
                if v>1e-4:(SH.vertex_groups.get(k) or SH.vertex_groups.new(name=k)).add([vi],v,'REPLACE')
        SH.parent=rig;SH.modifiers.new('Armature','ARMATURE').object=rig
        SH.data.materials.append(hm.materials[0])
        SHRING0=ring0
        print('SHOULDERS tris',sum(len(p_.vertices)-2 for p_ in sm.polygons))
    # arms: fit inside the standing sleeve
    TB2=BVHTree.FromPolygons([V(q) for q in T],[tuple(p.vertices) for p in me_.polygons])
    RA=np.array([v.co[:] for v in am.vertices]);MA=Mvs(arms);PA=apply(MA,RA);fit2=0
    for i,r in enumerate(RA):
        ax=abs(r[0])
        if ax>d['sl_end']+.004:continue
        c=apply(MA[i:i+1],np.array([[r[0],AY,AZ]]))[0];dv=PA[i]-c;Lr=np.linalg.norm(dv)
        h=TB2.ray_cast(V(c),V(dv/Lr),.2)
        if h[0] is None:continue
        hd=(np.array(h[0][:])-c).dot(dv/Lr);gp=.010+.006*max(0,min(1,(d['sl_end']-.008-ax)/.035))
        if hd-gp<Lr:PA[i]=c+dv/Lr*max(.012,hd-gp);fit2+=1
    RA2=unapply(MA,PA)
    for i,v in enumerate(am.vertices):v.co=V(RA2[i])
    print('ARMFIT2',fit2)
    # walking: shrink any arm vertex that would show through the sleeve in the walk cycle
    me_.update();TF=[tuple(p.vertices) for p in me_.polygons];RT=np.array([v.co[:] for v in me_.vertices]);RA=np.array([v.co[:] for v in am.vertices])
    sc_=np.ones(len(RA));ad0.action=bpy.data.actions['Walk']
    try:ad0.action_slot=ad0.action_suitable_slots[0]
    except Exception:pass
    for fr in range(1,28,2):
        sc.frame_set(fr);bpy.context.view_layer.update()
        MB.update({b.name:np.array(rig.pose.bones[b.name].matrix@b.matrix_local.inverted()) for b in rig.data.bones})
        PTf=apply(Mvs(tee),RT);MAf=Mvs(arms);PAf=apply(MAf,RA)
        TBf=BVHTree.FromPolygons([V(q) for q in PTf],TF)
        for i,r in enumerate(RA):
            ax=abs(r[0])
            if ax>d['sl_end']+.004 or ax<.2:continue
            c=apply(MAf[i:i+1],np.array([[r[0],AY,AZ]]))[0];dv=PAf[i]-c;Lr=np.linalg.norm(dv)
            h=TBf.ray_cast(V(c),V(dv/Lr),.2)
            if h[0] is None:continue
            hd=np.linalg.norm(np.array(h[0][:])-c);gp=.006
            if hd-gp<Lr:sc_[i]=min(sc_[i],max(.35,(hd-gp)/Lr))
    for i,v in enumerate(am.vertices):
        if sc_[i]<1:r=RA[i];c=np.array([r[0],AY,AZ]);v.co=V(c+(r-c)*sc_[i])
    print('WALKFIT',(sc_<1).sum(),sc_.min())
    ad0.action=None;sc.frame_set(1)
def lin(hx):
    c=[int(hx[i:i+2],16)/255 for i in (1,3,5)];return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
def mat(n,hx,rough=.85):
    m=bpy.data.materials.new(n);m.use_nodes=True;pb=m.node_tree.nodes['Principled BSDF']
    pb.inputs['Base Color'].default_value=lin(hx);pb.inputs['Roughness'].default_value=rough;return m
tee.data.materials.append(mat('tee_d%d'%D,d['col']))
skin=bpy.data.objects['Hands'].data.materials[0] if bpy.data.objects['Hands'].data.materials else mat('skin','#c99a7a',.6)
arms.data.materials.append(skin)
print('RESULT',D,LV,'tee',TT,'arms',AT)
if os.environ.get('SYM','1')=='1':
    for o in (tee,arms):mirror_obj(o)
if bpy.data.objects.get('Shoulders'):
    hd=bpy.data.objects['Head'];bm=bmesh.new();bm.from_mesh(hd.data);bm.verts.ensure_lookup_table()
    REFN=[hd.data.vertices[i].co[:] for i in SHRING0];rs=set(SHRING0);cap=[f for f in bm.faces if all(v.index in rs for v in f.verts)]
    bmesh.ops.delete(bm,geom=cap,context='FACES');bm.to_mesh(hd.data);bm.free();print('neck cap faces removed',len(cap))
    bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=hd;hd.select_set(True);bpy.data.objects['Shoulders'].select_set(True)
    bpy.ops.object.join()
    bm=bmesh.new();bm.from_mesh(hd.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bm.to_mesh(hd.data);bm.free()
    # keep the neck's own shading: a sharp seam where the shoulders meet the neck
    P_=hd.data.vertices;rp=[tuple(np.round(REFN[i],5)) for i in range(len(REFN))]
    rs2={i for i,v in enumerate(P_) if tuple(np.round(v.co[:],5)) in set(rp)}
    ns=0
    for e in hd.data.edges:
        if e.vertices[0] in rs2 and e.vertices[1] in rs2:e.use_edge_sharp=True;ns+=1
    print('sharp neck seam edges',ns)
    print('HEAD tris',sum(len(p.vertices)-2 for p in hd.data.polygons))
if os.environ.get('NOARMS')=='1':bpy.data.objects.remove(arms);AT=0;print('arms removed (long sleeves)')
# NLA: Relaxed + Walk
rig.animation_data_create();ad=rig.animation_data;ad.action=None
for tr in list(ad.nla_tracks):ad.nla_tracks.remove(tr)
for nm in ('Relaxed','Walk'):
    A=bpy.data.actions[nm];tr=ad.nla_tracks.new();tr.name=nm;tr.strips.new(nm,int(A.frame_range[0]),A);tr.mute=True
for o in list(sc.objects):
    if o.type in('CAMERA','LIGHT'):bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=OUT+'/bw_d%d_%d.blend'%(D,LV))
bpy.ops.object.select_all(action='DESELECT')
for o in sc.objects:o.hide_set(False);o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT+'/bw_d%d_%d.glb'%(D,LV),use_selection=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_frame_range=False)
open(OUT+'/bw_d%d_%d.json'%(D,LV),'w').write('{"tee":%d,"arms":%d,"sl_end":%.3f,"hem":%.3f,"name":"%s","col":"%s"}'%(TT,AT,d['sl_end'],d['hem'],d['name'],d['col']))
