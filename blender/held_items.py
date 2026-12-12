# Marlowe: held and thrown items for the 3D player. Cam approved all 19 on 12 Dec 2026 (review page "Marlowe held items.html").
# Every item is built along +X with its grip point at the origin (same convention as the approved preview props in
# fish/weld/pick/throw/slingshot final.py), then shown on its own and in Marlowe's hand at the matching approved key pose.
# Usage: python3 -I held_items.py <models/Marlowe player animations.blend> <outdir> [item ids comma-separated|all] [solo|held|both] [blend]
#   review renders (solo / held / both), or
#        python3 -I held_items.py <models/Marlowe player animations.blend> <models dir> all game blend
#   writes "Marlowe held items.blend" for the in-game 3D page: Held_* objects, each with its bone and its grip matrix
#   (from the approved key pose, in the bone's unscaled frame) stored as custom properties, read by export3d.py.
import bpy,bmesh,sys,math,os
from mathutils import Vector as V, Matrix, Quaternion as Q
SRC,OUT=sys.argv[-5],sys.argv[-4];ONLY=sys.argv[-3];WHAT=sys.argv[-2];SAVE=sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=SRC)
sc=bpy.context.scene;rig=bpy.data.objects['Marlowe_rig'];BD=rig.data.bones
ACT={a.name:a for a in bpy.data.actions}
GF=.55
ROD={'.R':V((1,.8,0)).normalized()}
_wr=BD['hand.R'].matrix_local.to_3x3()@ROD['.R'];ROD['.L']=(BD['hand.L'].matrix_local.to_3x3().inverted()@V((-_wr.x,_wr.y,_wr.z))).normalized()
R=math.radians
def rest_pose():
    rig.animation_data.action=None
    for pb in rig.pose.bones:pb.rotation_quaternion=(1,0,0,0);pb.location=(0,0,0);pb.scale=(1,1,1)
    bpy.context.view_layer.update()
# ---------------------------------------------------------------- materials
MATS={}
def mat(n,c,r=.6,met=0,rust=None,trans=0,alpha=1,bump=0,noise=None):
    if n in MATS:return MATS[n]
    m=bpy.data.materials.new('item_'+n);m.use_nodes=True;nt=m.node_tree;bs=nt.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=r;bs.inputs['Metallic'].default_value=met
    if trans:bs.inputs['Transmission Weight'].default_value=trans;bs.inputs['IOR'].default_value=1.45
    if alpha<1:bs.inputs['Alpha'].default_value=alpha
    if rust or noise:
        tc=nt.nodes.new('ShaderNodeTexCoord');nz=nt.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=(rust or noise)[1];nz.inputs['Detail'].default_value=6
        nt.links.new(tc.outputs['Object'],nz.inputs['Vector'])
        cr=nt.nodes.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=(rust or noise)[2];cr.color_ramp.elements[1].position=(rust or noise)[2]+.12
        cr.color_ramp.elements[0].color=(*c,1);cr.color_ramp.elements[1].color=(*(rust or noise)[0],1)
        nt.links.new(nz.outputs['Fac'],cr.inputs['Fac']);nt.links.new(cr.outputs['Color'],bs.inputs['Base Color'])
        if rust:
            mr=nt.nodes.new('ShaderNodeMapRange');mr.inputs['To Min'].default_value=met;mr.inputs['To Max'].default_value=0
            nt.links.new(cr.outputs['Alpha'] if False else nz.outputs['Fac'],mr.inputs['Value']);mr.inputs['From Min'].default_value=rust[2];mr.inputs['From Max'].default_value=rust[2]+.12
            nt.links.new(mr.outputs['Result'],bs.inputs['Metallic'])
    if bump:
        tc=nt.nodes.new('ShaderNodeTexCoord');nz=nt.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=bump[0];nt.links.new(tc.outputs['Object'],nz.inputs['Vector'])
        bp=nt.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump[1];bp.inputs['Distance'].default_value=.002
        nt.links.new(nz.outputs['Fac'],bp.inputs['Height']);nt.links.new(bp.outputs['Normal'],bs.inputs['Normal'])
    MATS[n]=m;return m
# ---------------------------------------------------------------- mesh helpers
class Mesh:
    def __init__(s,name):s.name=name;s.bm=bmesh.new();s.mats=[]
    def mi(s,m):
        if m not in s.mats:s.mats.append(m)
        return s.mats.index(m)
    def setmi(s,faces,m,smooth=True):
        i=s.mi(m)
        for f in faces:f.material_index=i;f.smooth=smooth
    def lathe(s,prof,m,seg=12,M=Matrix.Identity(4),smooth=True,caps=True):
        # prof: list of (x, r) along +X; rings around X
        bm=s.bm;rings=[]
        for x,r in prof:
            rings.append([bm.verts.new(M@V((x,r*math.cos(2*math.pi*i/seg),r*math.sin(2*math.pi*i/seg)))) for i in range(seg)])
        fs=[]
        for a,b in zip(rings,rings[1:]):
            for i in range(seg):fs.append(bm.faces.new((a[i],a[(i+1)%seg],b[(i+1)%seg],b[i])))
        if caps:
            if prof[0][1]>1e-5:fs.append(bm.faces.new(list(reversed(rings[0]))))
            if prof[-1][1]>1e-5:fs.append(bm.faces.new(rings[-1]))
        s.setmi(fs,m,smooth);bmesh.ops.remove_doubles(bm,verts=[v for r in rings for v in r],dist=1e-6);return rings
    def cyl(s,a,b,r1,r2,m,seg=8,smooth=True):
        a,b=V(a),V(b);d=b-a;Mx=Matrix.Translation(a)@V((1,0,0)).rotation_difference(d.normalized()).to_matrix().to_4x4()
        return s.lathe([(0,r1),(d.length,r2)],m,seg,Mx,smooth)
    def tube(s,pts,r,m,seg=8,smooth=True):
        # swept tube along a polyline (radius r or list)
        bm=s.bm;pts=[V(p) for p in pts];rings=[];prev=None
        for i,p in enumerate(pts):
            t=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
            if prev is None:prev=t.orthogonal().normalized()
            u=(prev-t*prev.dot(t)).normalized();w=t.cross(u);prev=u
            rr=r[i] if isinstance(r,(list,tuple)) else r
            rings.append([bm.verts.new(p+(u*math.cos(2*math.pi*k/seg)+w*math.sin(2*math.pi*k/seg))*rr) for k in range(seg)])
        fs=[]
        for a,b in zip(rings,rings[1:]):
            for k in range(seg):fs.append(bm.faces.new((a[k],a[(k+1)%seg],b[(k+1)%seg],b[k])))
        fs.append(bm.faces.new(list(reversed(rings[0]))));fs.append(bm.faces.new(rings[-1]))
        s.setmi(fs,m,smooth);return rings
    def box(s,c,size,m,rot=Matrix.Identity(4),smooth=False):
        g=bmesh.ops.create_cube(s.bm,size=1,matrix=Matrix.Translation(c)@rot@Matrix.Diagonal((*size,1)))
        fs=list({f for v in g['verts'] for f in v.link_faces});s.setmi(fs,m,smooth);return g['verts']
    def torus(s,c,R_,r,m,seg=16,rs=6,rot=Matrix.Identity(4)):
        bm=s.bm;rings=[]
        for i in range(seg):
            a=2*math.pi*i/seg;cen=V((R_*math.cos(a),R_*math.sin(a),0));out=V((math.cos(a),math.sin(a),0))
            rings.append([bm.verts.new(Matrix.Translation(c)@rot@(cen+out*r*math.cos(2*math.pi*k/rs)+V((0,0,r*math.sin(2*math.pi*k/rs))))) for k in range(rs)])
        fs=[]
        for i in range(seg):
            a,b=rings[i],rings[(i+1)%seg]
            for k in range(rs):fs.append(bm.faces.new((a[k],b[k],b[(k+1)%rs],a[(k+1)%rs])))
        s.setmi(fs,m,True);return rings
    def done(s):
        me=bpy.data.meshes.new(s.name);bmesh.ops.recalc_face_normals(s.bm,faces=s.bm.faces[:]);s.bm.to_mesh(me);s.bm.free()
        for m in s.mats:me.materials.append(m)
        o=bpy.data.objects.new(s.name,me);sc.collection.objects.link(o);return o
# ---------------------------------------------------------------- the items
def bat():
    # 30 in aluminum bat (2D colour #cfd4d8), black grip tape, end knob; grip point 7 cm up from the knob
    s=Mesh('Item_bat');alu=mat('bat_alu',(.78,.8,.82),.32,.9);tape=mat('bat_tape',(.03,.03,.035),.85,bump=(900,.4));cap=mat('bat_cap',(.12,.12,.13),.5)
    s.lathe([(-.085,0),(-.085,.022),(-.078,.027),(-.07,.025),(-.066,.0135)],cap,16)
    s.lathe([(-.066,.0135),(.20,.0135)],tape,16,caps=False)
    rings=s.lathe([(.20,.0128),(.30,.014),(.40,.021),(.47,.029),(.52,.0322)]+[(.52+.02*i,.0322) for i in range(1,8)],alu,16,caps=False)
    s.lathe([(.66,.0322),(.672,.03),(.678,.022),(.68,0)],cap,16)
    # two dents in the barrel
    for v in s.bm.verts:
        for cx,ang in((.58,0.6),(.62,3.4)):
            p=v.co;d=math.hypot(p.x-cx,.028*(math.atan2(p.z,p.y)-ang));
            if .5<p.x<.66 and d<.02 and p.length>0:
                k=(1-d/.02)**2*.004;rr=math.hypot(p.y,p.z);v.co.y*= (rr-k)/rr;v.co.z*=(rr-k)/rr
    return [s.done()]
def pipe():
    # 1 in steel pipe, 60 cm, threaded at both ends, a coupling on the far end (2D colour #6f767c)
    s=Mesh('Item_pipe');st=mat('pipe_steel',(.40,.42,.44),.5,.75,rust=((.33,.16,.07),18,.62));thr=mat('pipe_thread',(.30,.31,.32),.45,.8)
    s.lathe([(-.12,.0167),(-.12,.0105)],st,16,caps=False)
    prof=[(-.12+.004*i,.0167-(.0012 if i%2 else 0)) for i in range(0,7)]
    s.lathe(prof,thr,16,caps=False);s.lathe([(-.096,.0167),(.44,.0167)],st,16,caps=False)
    s.lathe([(.44,.0167),(.44,.0205),(.485,.0205),(.485,.0105)],thr,16,caps=False)
    s.lathe([(-.12,.0105),(.485,.0105)],mat('pipe_in',(.08,.07,.06),.9),16,caps=False)
    return [s.done()]
def rebar():
    # #5 rebar (16 mm), 70 cm, ribbed, grey duct tape on the handle end (2D colour #6a5040, rusty)
    s=Mesh('Item_rebar');ir=mat('rebar_iron',(.36,.24,.17),.75,.35,rust=((.42,.2,.09),25,.45));tp=mat('rebar_tape',(.42,.43,.42),.7,bump=(300,.25))
    s.lathe([(-.115,0),(-.115,.0125),(.11,.0125)],tp,14,caps=False)
    s.lathe([(.11,.0125),(.11,.008)],tp,14,caps=False)
    prof=[]
    x=.11
    while x<.585:prof+= [(x,.008),(x+.004,.0094),(x+.007,.0094),(x+.011,.008)];x+=.015
    s.lathe(prof+[(.59,.007),(.592,0)],ir,10)
    # two lengthwise ribs
    for a in(0,math.pi):s.box(V((.35,.0084*math.cos(a),.0084*math.sin(a))),(.48,.0026,.0026),ir,Matrix.Rotation(a,4,'X'))
    # tape wraps: slight spiral ridges
    for i in range(9):s.torus(V((-.1+i*.025,0,0)),.0126,.0009,tp,16,4,Matrix.Rotation(R(90),4,'Y')@Matrix.Rotation(R(8),4,'X'))
    return [s.done()]
def wraps():
    # cloth hand wraps: a copy of the hand mesh puffed out 3 mm, skinned like the hands, cream with darker wrap lines
    hn=bpy.data.objects['Hands'];o=hn.copy();o.data=hn.data.copy();o.name='Item_wraps';sc.collection.objects.link(o)
    m=bpy.data.materials.new('item_wraps');m.use_nodes=True;nt=m.node_tree;bs=nt.nodes['Principled BSDF'];bs.inputs['Roughness'].default_value=.95
    tc=nt.nodes.new('ShaderNodeTexCoord');wv=nt.nodes.new('ShaderNodeTexWave');wv.inputs['Scale'].default_value=55;wv.inputs['Distortion'].default_value=1.5;wv.bands_direction='DIAGONAL'
    nt.links.new(tc.outputs['Object'],wv.inputs['Vector']);cr=nt.nodes.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].color=(.62,.58,.5,1);cr.color_ramp.elements[0].position=.0;cr.color_ramp.elements[1].color=(.86,.83,.76,1);cr.color_ramp.elements[1].position=.25
    nt.links.new(wv.outputs['Fac'],cr.inputs['Fac']);nt.links.new(cr.outputs['Color'],bs.inputs['Base Color'])
    o.data.materials.clear();o.data.materials.append(m)
    bm=bmesh.new();bm.from_mesh(o.data);bm.normal_update()
    for v in bm.verts:v.co+=v.normal*.003
    dl=bm.verts.layers.deform.active;vg={g.index:g.name for g in o.vertex_groups};kill=[]
    for hs in('.L','.R'):
        b=BD['hand'+hs];hd=b.head_local;dv=(b.tail_local-b.head_local).normalized()
        vs=[v for v in bm.verts if max(((vg.get(k,''),w) for k,w in v[dl].items()),key=lambda t:t[1],default=('',0))[0].endswith(hs)]
        if not vs:continue
        ts=[(v.co-hd).dot(dv) for v in vs];tmax=max(ts)
        cut=tmax-.035
        kill+=[f for f in bm.faces if all((v.co-hd).dot(dv)>cut for v in f.verts if v in set(vs)) and any(v in set(vs) for v in f.verts) and sum((v.co-hd).dot(dv)>cut for v in f.verts)>=2]
    bmesh.ops.delete(bm,geom=list(set(kill)),context='FACES')
    bm.to_mesh(o.data);bm.free()
    return [o]
def slingshot_frame(rocket=False):
    if rocket:
        s=Mesh('Item_rocket');fr=mat('rocket_frame',(.40,.42,.45),.38,.85);foam=mat('rocket_foam',(.05,.05,.055),.95,bump=(500,.3))
        s.lathe([(-.075,.016),(-.07,.018),(.035,.018),(.04,.016)],foam,14,Matrix.Rotation(R(-90),4,'Y'))
        # bent steel rod: up out of the grip, splits into the fork; wrist brace back along the forearm
        s.tube([(0,0,.04),(0,0,.06),(.03,0,.085),(.05,0,.12),(.052,0,.175)],.0045,fr)
        s.tube([(0,0,.06),(-.03,0,.085),(-.05,0,.12),(-.052,0,.175)],.0045,fr)
        s.tube([(0,0,.03),(0,.04,.045),(0,.11,.035),(0,.165,.025)],.0045,fr)
        s.tube([(.045*math.cos(R(a)),.17,.045*math.sin(R(a))-.03) for a in range(0,181,15)],.011,mat('rocket_cuff',(.05,.05,.055),.9),8)
        for x in(.052,-.052):s.lathe([(0,.0062),(.016,.0062)],mat('rocket_cap',(.08,.08,.09),.6),10,Matrix.Translation((x,0,.168))@Matrix.Rotation(R(-90),4,'Y'))
        return s,(V((.052,0,.18)),V((-.052,0,.18)))
    s=Mesh('Item_slingshot');wd=mat('sling_wood',(.2,.11,.05),.85,bump=(220,.35),noise=((.29,.17,.08),40,.55));wr=mat('sling_wrap',(.55,.46,.33),.9,bump=(700,.5))
    J=V((0,0,.055))
    def stick(a,b,r1,r2):s.cyl(a,b,r1,r2,wd,10)
    stick((0,0,-.085),J,.013,.012);stick(J+V((0,0,-.01)),(.056,0,.15),.011,.0085);stick(J+V((0,0,-.01)),(-.056,0,.15),.011,.0085)
    s.lathe([(-.085,.012),(-.085,0)],wd,10,Matrix.Rotation(R(-90),4,'Y'))
    # string wrapped round the handle
    for i in range(7):s.torus(V((0,0,-.06+i*.009)),.0128,.0012,wr,14,4,Matrix.Rotation(R(6),4,'X'))
    # band ties at the fork tips
    for x in(.054,-.054):s.torus(V((x,0,.142)),.0095,.0018,mat('sling_band',(.09,.07,.06),.7),12,4,Matrix.Rotation(R(math.copysign(-20,x)),4,'Y'))
    return s,(V((.056,0,.146)),V((-.056,0,.146)))
def bands(s,tips,pouch,rocket):
    bandm=mat('rocket_tube',(.72,.42,.12),.45) if rocket else mat('sling_band',(.09,.07,.06),.7)
    pm=mat('sling_pouch',(.32,.2,.11),.85,bump=(400,.4))
    side=V((1,0,0))
    for t,sg in zip(tips,(1,-1)):
        e=pouch+side*sg*.014
        mid=(t+e)/2+V((0,0,-.012*(1-min(1,(t-e).length/.25))))
        s.tube([t,mid,e],.0035 if rocket else .0028,bandm,6)
    # pouch: a small curved leather patch
    pts=[pouch+side*.016,pouch+side*.006+V((0,.006,0)),pouch-side*.006+V((0,.006,0)),pouch-side*.016]
    s.tube(pts,[.004,.005,.005,.004],pm,6)
def slingshot():
    s,tips=slingshot_frame();bands(s,tips,V((0,.05,.10)),False);return [s.done()]
def rocket():
    s,tips=slingshot_frame(True);bands(s,tips,V((0,.05,.12)),True);return [s.done()]
def bottle():
    # long-neck beer bottle (2D colour #4a8a5a), neck in the grip like the approved throw preview, faded paper label
    s=Mesh('Item_bottle');gl=mat('bottle_glass',(.10,.34,.15),.08,trans=.75);lb=mat('bottle_label',(.78,.72,.55),.9,noise=((.6,.55,.42),60,.5))
    prof=[(0,.0),(.03,.0),(.0335,.004),(.0345,.012),(.0345,.13),(.031,.152),(.022,.168),(.0125,.185),(.0115,.235),(.0145,.238),(.0145,.248),(.011,.252),(.0,.252)]
    s.lathe([(h-.215,r) for r,h in prof],gl,16)
    s.lathe([(.04-.215,.0352),(.105-.215,.0352)],lb,16,caps=False)
    o=s.done();return [o]
def brick():
    # half a red clay brick (2D colour #9a4a32): one clean end, one broken end, a bit of old mortar
    s=Mesh('Item_brick');bk=mat('brick_clay',(.45,.17,.10),.95,bump=(160,.5),noise=((.35,.12,.07),14,.5));mo=mat('brick_mortar',(.62,.6,.55),.95,bump=(300,.6))
    g=bmesh.ops.create_cube(s.bm,size=1,matrix=Matrix.Diagonal((.105,.1,.062,1)))
    bmesh.ops.subdivide_edges(s.bm,edges=s.bm.edges[:],cuts=4,use_grid_fill=True)
    import random;random.seed(7)
    for v in s.bm.verts:
        if v.co.x>.05:v.co.x+=random.uniform(-.014,.008)-.01*abs(v.co.y)/.05
        if abs(v.co.x)<.05:v.co+=V((0,random.uniform(-.0008,.0008),random.uniform(-.0008,.0008)))
    s.setmi(s.bm.faces[:],bk,False)
    return [s.done()]
def rspike():
    # railroad spike: 16 mm square shank, 14 cm, offset head, point filed sharp (2D colour #5a3a2a, rusty)
    s=Mesh('Item_rspike');ir=mat('spike_iron',(.22,.16,.12),.8,.4,rust=((.40,.19,.08),30,.4))
    bm=s.bm;secs=[(-.05,.008),(.06,.008),(.075,.0055),(.09,.0016),(.093,.0005)]
    rings=[]
    for x,h in secs:rings.append([bm.verts.new((x,y*h,z*h)) for y,z in((1,1),(-1,1),(-1,-1),(1,-1))])
    fs=[]
    for a,b in zip(rings,rings[1:]):
        for i in range(4):fs.append(bm.faces.new((a[i],a[(i+1)%4],b[(i+1)%4],b[i])))
    fs.append(bm.faces.new(list(reversed(rings[0]))));fs.append(bm.faces.new(rings[-1]));s.setmi(fs,ir,False)
    # head: overhangs one side (the side that would bite the rail)
    s.box(V((-.056,.007,0)),(.012,.034,.022),ir,smooth=False)
    s.lathe([(-.062,.012),(-.0525,.012)],ir,10)
    return [s.done()]
def tknife():
    # throwing knife: 24 cm one-piece steel, spear blade, black cord-wrapped handle (2D colours #c8ccd0 / #2a2a2a)
    s=Mesh('Item_tknife');sl=mat('knife_steel',(.72,.74,.76),.28,1.);cd=mat('knife_cord',(.06,.06,.065),.95,bump=(800,.6))
    bm=s.bm
    # blade outline in the XY plane, 3 mm thick, bevelled edge by a thinner rim
    outl=[(.035,.0115),(.12,.012),(.15,.009),(.175,0),(.15,-.009),(.12,-.012),(.035,-.0115)]
    top=[bm.verts.new((x,y,.0015)) for x,y in outl];bot=[bm.verts.new((x,y,-.0015)) for x,y in outl]
    mid=[bm.verts.new((x*.98+.002,y*.55,0)) for x,y in outl]
    fs=[bm.faces.new(top),bm.faces.new(list(reversed(bot)))]
    n=len(outl)
    for i in range(n-1):fs.append(bm.faces.new((top[i],top[i+1],bot[i+1],bot[i])))
    fs.append(bm.faces.new((top[-1],top[0],bot[0],bot[-1])));s.setmi(fs,sl,False)
    # tang/handle steel, cord wrap
    s.box(V((-.015,0,0)),(.1,.02,.003),sl)
    for i in range(11):s.torus(V((-.06+i*.0085,0,0)),.0095,.0032,cd,12,5,Matrix.Rotation(R(90),4,'Y')@Matrix.Rotation(R(10),4,'X'))
    s.lathe([(-.075,.003),(-.068,.006),(-.062,.0035)],sl,10)  # lanyard hole ring
    return [s.done()]
def washers():
    s=Mesh('Item_washers');m=mat('washer_tin',(.62,.63,.62),.45,.8,noise=((.5,.5,.48),90,.5))
    s.lathe([(-.0012,.005),(-.0012,.0125),(.0012,.0125),(.0012,.005),(-.0012,.005)],m,24,Matrix.Rotation(R(90),4,'Y'),smooth=False,caps=False)
    return [s.done()]
def nuts():
    s=Mesh('Item_nuts');m=mat('nut_steel',(.42,.43,.45),.4,.9);bm=s.bm;af=.012/math.cos(math.pi/6);h=.0065
    outer=[[bm.verts.new((af*math.cos(math.pi/3*i),af*math.sin(math.pi/3*i),z)) for i in range(6)] for z in(-h,h)]
    inner=[[bm.verts.new((.0068*math.cos(math.pi/3*i),.0068*math.sin(math.pi/3*i),z)) for i in range(6)] for z in(-h,h)]
    fs=[]
    for i in range(6):
        j=(i+1)%6
        fs.append(bm.faces.new((outer[0][i],outer[0][j],outer[1][j],outer[1][i])))
        fs.append(bm.faces.new((inner[0][j],inner[0][i],inner[1][i],inner[1][j])))
        fs.append(bm.faces.new((outer[1][i],outer[1][j],inner[1][j],inner[1][i])))
        fs.append(bm.faces.new((outer[0][j],outer[0][i],inner[0][i],inner[0][j])))
    s.setmi(fs,m,False);return [s.done()]
def bearings():
    s=Mesh('Item_bearings');m=mat('bearing_brass',(.62,.44,.16),.32,.95)
    bmesh.ops.create_uvsphere(s.bm,u_segments=16,v_segments=10,radius=.0095);s.setmi(s.bm.faces[:],m,True);return [s.done()]
def rod():
    # cheap rod (approved preview look): cork grip, dark blank, small spinning reel under the rod, wire guides, line to the tip
    s=Mesh('Item_rod');cork=mat('rod_cork',(.55,.42,.28),.9,bump=(400,.5));blank=mat('rod_blank',(.08,.09,.1),.4);reel=mat('rod_reel',(.3,.31,.33),.35,.6)
    gd=mat('rod_guide',(.6,.62,.64),.3,1.);line=mat('rod_line',(.85,.85,.82),.5)
    s.lathe([(-.30,0),(-.30,.016),(-.27,.017),(-.06,.016),(-.04,.0105),(.06,.0105),(.08,.015),(.10,.014)],cork,12)
    s.lathe([(.10,.009),(.12,.008),(.6,.006),(1.2,.004),(1.5,.0015),(1.505,0)],blank,8)
    s.lathe([(-.05,.012),(.05,.012)],mat('rod_seat',(.12,.12,.13),.5,.4),12,caps=False)
    # reel: foot, stem, body, spool, handle
    s.box(V((.0,0,-.014)),(.05,.012,.006),reel);s.cyl((0,0,-.014),(0,0,-.05),.004,.004,reel)
    s.lathe([(-.03,.024),(.0,.026),(.012,.026)],reel,14,Matrix.Translation((0,0,-.062)))
    s.lathe([(.012,.02),(.03,.02),(.032,.022),(.034,.0)],mat('rod_spool',(.55,.56,.58),.3,.9),14,Matrix.Translation((0,0,-.062)))
    s.cyl((-.012,.026,-.062),(-.012,.05,-.062),.0025,.0025,reel);s.cyl((-.012,.05,-.062),(-.012,.05,-.035),.002,.002,reel)
    s.lathe([(0,.004),(.014,.004)],mat('rod_knob',(.05,.05,.05),.6),8,Matrix.Translation((-.012,.05,-.035))@Matrix.Rotation(R(-90),4,'Y'))
    gp=[(.28,.012),(.62,.009),(.92,.0075),(1.18,.006),(1.38,.005),(1.5,.004)]
    pts=[V((.034,0,-.062))]
    for x,r in gp:
        rr=r*1.2;rad=.007+.004*(1.5-x)/1.2;c=V((x,0,-(rad+.006)));pts.append(c)
        s.torus(c,rad,.0009,gd,10,4,Matrix.Rotation(R(90),4,'Y'))
        s.cyl((x,0,-.004),(x,0,-.006),.0012,.0012,gd,4)
    s.tube(pts,.0006,line,4)
    return [s.done()]
def handline():
    # hand line: wooden yo-yo spool with tan line wound on it, line running off to a small hook
    s=Mesh('Item_handline');wd=mat('spool_wood',(.45,.3,.16),.8,bump=(300,.3));ln=mat('handline_line',(.7,.65,.5),.8,bump=(1200,.6))
    s.lathe([(-.03,0),(-.03,.035),(-.022,.036),(-.02,.026),(.02,.026),(.022,.036),(.03,.035),(.03,0)],wd,16)
    s.lathe([(-.0205,.0262),(-.0205,.031),(.0205,.031),(.0205,.0262)],ln,16,caps=False)
    s.tube([(0,0,.031),(0,-.04,.03),(0,-.09,.02)],.0007,ln,4)
    return [s.done()]
def float_hook():
    # red-and-white float on a short line with a lead split shot and a hook (the 3D game already shows a float on the water)
    s=Mesh('Item_float');rd=mat('float_red',(.75,.07,.05),.35);wh=mat('float_white',(.9,.9,.88),.35);ln=mat('handline_line',(.7,.65,.5),.8);hk=mat('hook',(.45,.46,.48),.3,1.)
    M=Matrix.Rotation(R(-90),4,'Y')
    s.lathe([(0,0),(.004,.010),(.012,.017),(.02,.019)],wh,16,M,caps=False);s.lathe([(.02,.019),(.028,.017),(.036,.010),(.04,0)],rd,16,M,caps=False)
    s.cyl((0,0,.04),(0,0,.055),.0016,.0012,rd,6);s.cyl((0,0,0),(0,0,-.01),.0016,.0012,wh,6)
    s.tube([(0,0,-.01),(0,0,-.09)],.0005,ln,4)
    bmesh.ops.create_uvsphere(s.bm,u_segments=8,v_segments=6,radius=.0028,matrix=Matrix.Translation((0,0,-.07)))
    s.setmi([f for f in s.bm.faces if f.material_index==0 and all(abs(v.co.z+.07)<.004 for v in f.verts)],mat('split_shot',(.25,.26,.28),.5,.6))
    hp=[(0,0,-.09),(0,0,-.115)]+[(.006*math.sin(a),0,-.115-.006+.006*math.cos(a)) for a in [R(d) for d in range(30,300,30)]]
    s.tube(hp,.0006,hk,5)
    return [s.done()]
def torch():
    # MIG torch (approved weld preview look) with trigger, swan neck, copper nozzle and a cable hanging out the back
    s=Mesh('Item_torch');gun=mat('torch_body',(.07,.07,.075),.5);grip=mat('torch_grip',(.35,.22,.12),.8,bump=(500,.3));noz=mat('torch_nozzle',(.55,.36,.2),.3,.9);neck=mat('torch_neck',(.4,.41,.43),.35,.8)
    s.lathe([(-.13,.012),(-.06,.016)],gun,12,caps=False);s.lathe([(-.06,.019),(.05,.019)],grip,12)
    s.lathe([(.05,.017),(.10,.013)],gun,12)
    TL=.24
    # swan neck bends down 30 deg
    p0=V((.10,0,0));bend=[p0+V((.02*i,0,-.0035*i*i)) for i in range(5)]
    s.tube(bend,.008,neck,10)
    d=(bend[-1]-bend[-2]).normalized();n0=bend[-1]
    s.cyl(n0,n0+d*.055,.012,.009,noz,12);s.cyl(n0+d*.055,n0+d*.062,.004,.003,noz,8)
    s.box(V((.02,0,-.024)),(.03,.008,.014),gun);s.box(V((.0,0,-.03)),(.008,.006,.022),gun)
    # cable: out of the back, drooping down
    s.tube([(-.13,0,0),(-.17,0,-.004),(-.21,0,-.016),(-.24,0,-.035)],.011,mat('torch_cable',(.04,.04,.045),.7),10)
    return [s.done()]
HC=V((0,-.08,1.615))
def hood():
    # welding hood (approved preview shape) on a head band, flip hinge knobs, dark green lens; built on the head at rest
    s=Mesh('Item_hood');hoodm=mat('hood_shell',(.075,.078,.085),.55);lensm=mat('hood_lens',(.03,.09,.05),.12,.2);bandm=mat('hood_band',(.12,.12,.13),.7)
    rx,ry,rz=.135,.15,.17;NU,NV=14,12;rows=[];bm=s.bm
    for i in range(NV+1):
        el=R(-62+120*i/NV);rows.append([bm.verts.new(HC+V((rx*math.sin(R(-80+160*j/NU))*math.cos(el),-ry*math.cos(R(-80+160*j/NU))*math.cos(el)-.012,rz*math.sin(el)))) for j in range(NU+1)])
    fs=[bm.faces.new((rows[i][j],rows[i][j+1],rows[i+1][j+1],rows[i+1][j])) for i in range(NV) for j in range(NU)]
    s.setmi(fs,hoodm);ge=bmesh.ops.solidify(bm,geom=fs,thickness=.008)
    s.box(HC+V((0,-.176,.028)),(.10,.012,.045),lensm,Matrix.Rotation(R(-4),4,'X'))
    s.box(HC+V((0,-.172,.028)),(.118,.008,.06),bandm,Matrix.Rotation(R(-4),4,'X'))
    g=bmesh.ops.create_cone(bm,cap_ends=False,segments=20,radius1=.100,radius2=.097,depth=.022,matrix=Matrix.Translation(HC+V((0,.0,.07)))@Matrix.Rotation(R(8),4,'X'))
    for v in g['verts']:v.co.y=HC.y+(v.co.y-HC.y)*1.2
    s.setmi([f for f in bm.faces if all(v in g['verts'] for v in f.verts)],bandm)
    for x in(.118,-.118):s.lathe([(0,.012),(.012,.012),(.012,0)],bandm,10,Matrix.Translation(HC+V((x,0,.06)))@Matrix.Rotation(R(0 if x>0 else 180),4,'Z'))
    return [s.done()]
def pins():
    # bobby pins: one closed (as bought), and the two opened-out ones he uses: a pick with a tiny hook and an L-bent tension pin
    pm=mat('bobby_pin',(.05,.05,.06),.35,.8);tip=mat('pin_tip',(.08,.08,.08),.6)
    out=[]
    def wire(name,pts,r=.0013,tips=()):
        s=Mesh(name);s.tube(pts,r,pm,6)
        for t in tips:bmesh.ops.create_uvsphere(s.bm,u_segments=8,v_segments=5,radius=.0016,matrix=Matrix.Translation(t))
        s.setmi([f for f in s.bm.faces if f.material_index==0 and tips and any((v.co-V(tips[0])).length<.002 or (len(tips)>1 and (v.co-V(tips[1])).length<.002) for v in f.verts) and len(f.verts)>=3 and all(any((v.co-V(t)).length<.0025 for t in tips) for v in f.verts)],tip)
        return s.done()
    out.append(wire('Item_pick',[(-.02,0,0),(.056,0,0),(.06,0,.003)]))
    out.append(wire('Item_tension',[(-.015,0,-.004),(-.02,0,.0),(.072,0,0),(.075,0,0),(.0755,-.012,0)]))
    top=[(.028,0,.0035),(-.026,0,.0035)]
    bend=[(-.026-.0035*math.sin(a),0,.0035*math.cos(a)) for a in [math.pi*k/6 for k in range(1,6)]]
    bot=[(-.026+.0054*i,0,-.0035+.0011*math.sin(i*2.1)) for i in range(11)]
    out.append(wire('Item_pin_closed',top+bend+bot,tips=((.028,0,.0035),(bot[-1][0],0,bot[-1][2]))))
    return out
# ---------------------------------------------------------------- what to build and how it is held
ITEMS=[
 # id, title, builder, held: (hand, frame kind, action, frame, roll deg, offset along axis)
 ('bat','Aluminum bat',bat,('.R','hammer','Punch',9,0,0)),
 ('pipe','Steel pipe',pipe,('.R','hammer','Punch',9,0,0)),
 ('rebar','Rebar club',rebar,('.R','hammer','Punch',9,0,0)),
 ('wraps','Hand wraps',wraps,(None,'skin','Punch',9,0,0)),
 ('slingshot','Slingshot',slingshot,('.L','sling','Slingshot',26,0,0)),
 ('rocket','Wrist-rocket',rocket,('.L','sling','Slingshot',26,0,0)),
 ('washers','Tin washers (slingshot ammo)',washers,('.R','ammo','Slingshot',26,0,0)),
 ('nuts','Steel nuts (slingshot ammo)',nuts,('.R','ammo','Slingshot',26,0,0)),
 ('bearings','Brass ball bearings (wrist-rocket ammo)',bearings,('.R','ammo','Slingshot',26,0,0)),
 ('bottle','Glass bottle',bottle,('.R','throw','Throw',9,0,0)),
 ('brick','Brick',brick,('.R','throw','Throw',9,0,0)),
 ('rspike','Railroad spike',rspike,('.R','aim','Throw',9,0,0)),
 ('tknife','Throwing knife',tknife,('.R','aim','Throw',9,90,0)),
 ('rod','Cheap rod',rod,('.R','rod','FishWaitRod',1,0,0)),
 ('handline','Hand line',handline,('.L','spool','FishWaitLine',1,0,0)),
 ('float','Float and hook',float_hook,None),
 ('torch','Welding torch',torch,('.R','rod','WeldLoop',1,0,0)),
 ('hood','Welding hood',hood,(None,'head','WeldLoop',1,0,0)),
 ('bpins','Bobby pins',pins,('both','pins','PickLoop',1,0,0)),
]
if ONLY!='all':ITEMS=[it for it in ITEMS if it[0] in ONLY.split(',')]
# ---------------------------------------------------------------- render setup
for o in sc.objects:
    if o.type=='MESH' and (o.name.startswith('Hair_') or o.name.startswith('Beard_')):o.hide_render=o.name!='Hair_buzz'
cam=sc.camera or bpy.data.objects['cam'];cam.data.type='ORTHO';sc.render.engine='CYCLES';sc.cycles.samples=int(os.environ.get('SPP','48'));sc.cycles.device='CPU'
try:sc.cycles.use_denoising=True
except Exception:pass
sc.view_settings.view_transform='Standard';sc.render.film_transparent=False
w=sc.world or bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.30,.32,.36,1);w.node_tree.nodes['Background'].inputs[1].default_value=1.2
BODY=[o for o in sc.objects if o.type=='MESH' and not o.name.startswith('Item_')]
def look(dirv,pts,res,pad=1.18,minscale=.05):
    dirv=V(dirv).normalized();rot=(-dirv).to_track_quat('-Z','Y');cam.rotation_euler=rot.to_euler()
    Rm=rot.to_matrix();rx,uy=Rm.col[0],Rm.col[1]
    xs=[p.dot(rx) for p in pts];ys=[p.dot(uy) for p in pts]
    cx,cy=(min(xs)+max(xs))/2,(min(ys)+max(ys))/2;wd,ht=max(xs)-min(xs),max(ys)-min(ys);asp=res[0]/res[1]
    sc.render.resolution_x,sc.render.resolution_y=res
    cam.data.ortho_scale=max(minscale,max(wd,ht*asp)*pad) if asp>=1 else max(minscale,max(wd/asp,ht)*pad)
    c=rx*cx+uy*cy;dd=sum((p.dot(dirv) for p in pts))/len(pts);cam.location=c+dirv*(dd)+dirv*-0+(dirv*0);cam.location=rx*cx+uy*cy+dirv*(dd)+dirv*4
    cam.data.clip_end=20
def corners(objs):
    bpy.context.view_layer.update();out=[]
    for o in objs:
        if o.type!='MESH':continue
        if o.name=='Item_wraps':continue
        out+=[o.matrix_world@V(c) for c in o.bound_box]
    return out
def render(fn):sc.render.filepath=fn;bpy.ops.render.render(write_still=True);print('WROTE',fn,flush=True)
def show(objs):
    keep=set(objs)
    for o in sc.objects:
        if o.type=='MESH' and (o.name.startswith('Item_')):o.hide_render=o not in keep
def body(vis):
    for o in BODY:
        if o.name.startswith('Hair_') or o.name.startswith('Beard_'):o.hide_render=(o.name!='Hair_buzz') or not vis
        else:o.hide_render=not vis
# ---------------------------------------------------------------- build, solo renders
rest_pose()
BUILT={}
for iid,title,fn,held in ITEMS:BUILT[iid]=fn()
SOLO_DIR={'default':(1,-1.4,.9)}
if WHAT in('solo','both'):
    body(False)
    for iid,title,fn,held in ITEMS:
        objs=BUILT[iid]
        if iid=='wraps':
            body(True);show(objs);rest_pose()
            for o in BODY:o.hide_render=True
            hd=rig.pose.bones['hand.R'];pts=[rig.matrix_world@hd.head,rig.matrix_world@hd.tail];pts=[p+V(d) for p in pts for d in((.05,.05,.05),(-.05,-.05,-.05))]
            look((-.5,-1,.35),pts,(640,640),1.1);render(OUT+'/%s solo.png'%title);body(False);continue
        show(objs)
        saved=[o.matrix_world.copy() for o in objs]
        if iid=='hood':
            for o in objs:o.matrix_world=Matrix.Translation(-HC)@o.matrix_world
        if iid=='bpins':
            for o,dy in zip(objs,(0,.018,.036)):o.matrix_world=Matrix.Translation((0,dy,0))@o.matrix_world
        pts=corners(objs);dirv=(1,-1.4,.9)
        if iid in('slingshot','rocket'):dirv=(.9,-1.6,.5)
        if iid=='hood':dirv=(-.9,-1.4,.35)
        if iid in('washers','nuts','bearings'):dirv=(.8,-1,1.1)
        if iid=='bpins':dirv=(.3,-.5,1.3)
        look(dirv,pts,(640,640),1.25,.03);render(OUT+'/%s solo.png'%title)
        for o,m in zip(objs,saved):o.matrix_world=m
# ---------------------------------------------------------------- held renders
def handmat(s):
    pb=rig.pose.bones['hand'+s];HM=rig.matrix_world@pb.matrix;L=pb.bone.length
    pos=HM@V((0,L*GF,0));Rn=HM.to_3x3().normalized()
    return pos,Rn,HM,L
def attach(o,bone,W):
    o.parent=rig;o.parent_type='BONE';o.parent_bone=bone;bpy.context.view_layer.update();o.matrix_world=W
def place_rod(o,s,roll,off,axis=None):
    pos,Rn,_,_=handmat(s);RM=V((1,0,0)).rotation_difference(axis or ROD[s]).to_matrix()
    attach(o,'hand'+s,Matrix.Translation(pos)@(Rn@RM@Matrix.Rotation(R(roll),3,'X')).to_4x4()@Matrix.Translation((off,0,0)))
def place_throw(o,s,iid):
    pos,Rn,_,_=handmat(s);rz=Matrix.Rotation(R(-25),3,'Z') if iid=='bottle' else Matrix.Identity(3)
    attach(o,'hand'+s,Matrix.Translation(pos)@(Rn@rz).to_4x4())
def sling_world():
    pbL=rig.pose.bones['hand.L'];HL=rig.matrix_world@pbL.matrix;return HL@V((0,pbL.bone.length*.55,0))
def pinch():
    pbR=rig.pose.bones['hand.R'];HR=rig.matrix_world@pbR.matrix;return HR@V((0,pbR.bone.length*.7,0))
HELD_DIR={'.R':(-1,-1.5,.5),'.L':(1,-1.5,.5)}
if WHAT in('held','both'):
    body(True)
    for iid,title,fn,held in ITEMS:
        if not held:continue
        s,kind,an,fr,roll,off=held
        rest_pose();rig.animation_data.action=ACT[an];sc.frame_set(fr);bpy.context.view_layer.update()
        objs=[]
        if kind=='skin':objs=BUILT[iid]
        elif kind=='head':
            # hood: parent to the head bone in rest pose (as the approved weld preview did), then pose
            rest_pose();hb=[]
            for o in BUILT[iid]:
                c=o.copy();sc.collection.objects.link(c);attach(c,'head',o.matrix_world.copy());hb.append(c)
            rig.animation_data.action=ACT[an];sc.frame_set(fr);bpy.context.view_layer.update();objs=hb
            # the torch goes with the hood in the welding picture
            for it in ITEMS:
                pass
            if 'torch' in BUILT:
                t=BUILT['torch'][0].copy();sc.collection.objects.link(t);place_rod(t,'.R',0,0);objs.append(t)
        elif kind in('rod','throw','spool','hammer','aim'):
            for o in BUILT[iid]:
                c=o.copy();sc.collection.objects.link(c)
                if kind=='rod':place_rod(c,s,roll,off)
                elif kind=='aim':
                    _,Rn,_,_=handmat(s);place_rod(c,s,roll,off,(Rn.inverted()@V((-.25,.45,1)).normalized()))
                elif kind=='hammer':place_rod(c,s,roll,off,V((-ROD[s].x,ROD[s].y,ROD[s].z)).normalized())
                elif kind=='throw':place_throw(c,s,iid)
                else:place_rod(c,s,0,0)
                objs.append(c)
        elif kind=='pins':
            for o in BUILT[iid]:
                if o.name.startswith('Item_pin_closed'):continue
                c=o.copy();sc.collection.objects.link(c);place_rod(c,'.R' if 'pick' in o.name else '.L',0,0);objs.append(c)
        elif kind in('sling','ammo'):
            frame_id='rocket' if iid in('rocket','bearings') else 'slingshot'
            sm,tips=slingshot_frame(frame_id=='rocket');C=sling_world();P=pinch()-C
            bands(sm,tips,P+V((0,-.016,0)),frame_id=='rocket');o=sm.done();o.name='Item_held_'+frame_id
            attach(o,'hand.L',Matrix.Translation(C));objs.append(o)
            if kind=='ammo' or True:
                am={'slingshot':'washers','rocket':'bearings'}[frame_id] if kind=='sling' else iid
                if am in BUILT:
                    a=BUILT[am][0].copy();sc.collection.objects.link(a);attach(a,'hand.R',Matrix.Translation(pinch()+V((0,-.016,.004))));objs.append(a)
                elif kind=='ammo':pass
        show(objs)
        pts=corners([o for o in objs])
        hb_=rig.pose.bones['head'];pts+=[rig.matrix_world@hb_.head+V((0,0,.12)),rig.matrix_world@rig.pose.bones['chest'].head]
        if kind=='skin':pts+=[rig.matrix_world@rig.pose.bones[b].tail for b in('hand.R','hand.L')]
        hand=s if s in('.R','.L') else '.R'
        dirv=HELD_DIR[hand]
        if kind=='pins':dirv=(-1.2,-1,.7)
        if kind in('sling','ammo'):dirv=(1.4,-1.1,.35)
        if kind=='head':dirv=(-1.2,-1.2,.45)
        if an=='Throw':dirv=(-1.5,-.5,.35)
        if kind=='aim':
            ax=(objs[0].matrix_world.to_3x3()@V((1,0,0))).normalized();print('AXIS',iid,tuple(round(c,2) for c in ax))
            d=ax.cross(V((0,0,1)));d=d.normalized() if d.length>.2 else V((-1,0,0))
            if d.y>0:d=-d
            dirv=tuple(d*1.0+V((-.6,0,.25)))
        look(dirv,pts,(640,720),1.15,.9);render(OUT+'/%s held.png'%title)
        if kind=='ammo':
            look((-1,.15,.6),[pinch()+V((0,-.02,0))+V(d) for d in((.05,.05,.05),(-.05,-.05,-.05))],(640,640),1.0);render(OUT+'/%s held close.png'%title)
        if kind in('pins','spool'):
            hp=[rig.matrix_world@rig.pose.bones['hand'+x].tail for x in('.R','.L')]
            look(dirv if kind=='spool' else (-.5,-1.3,.45),[p+V(d) for p in hp for d in(((.07,.07,.07),(-.07,-.07,-.07)) if kind=='spool' else ((.045,.045,.045),(-.045,-.045,-.045)))],(640,640),1.0);render(OUT+'/%s held close.png'%title)
        if an=='Throw':
            hp=rig.matrix_world@rig.pose.bones['hand.R'].tail
            look(dirv,[hp+V(d) for d in((.13,.13,.13),(-.13,-.13,-.13))],(640,640),1.0);render(OUT+'/%s held close.png'%title)
        if kind=='head':
            look((-.35,-1.3,.15),[rig.matrix_world@rig.pose.bones['head'].head+V(d) for d in((.25,.25,.3),(-.25,-.25,-.25))],(640,640),1.0);render(OUT+'/%s held close.png'%title)
        for o in objs:
            if o not in BUILT.get(iid,[]):bpy.data.objects.remove(o)
if SAVE=='blend' and WHAT!='game':
    rest_pose();bpy.ops.wm.save_as_mainfile(filepath=OUT+'/Marlowe held items.blend')

# ---------------------------------------------------------------- game export (12 Dec 2026, after Cam's "Items look good")
if WHAT=='game':
    def unscaled(M):
        l,r,_=M.decompose();return Matrix.Translation(l)@r.to_matrix().to_4x4()
    def pose(an,fr):
        rest_pose();rig.animation_data.action=ACT[an];sc.frame_set(fr);bpy.context.view_layer.update()
    def rodW(s,roll=0,off=0,axis=None):
        pos,Rn,_,_=handmat(s);RM=V((1,0,0)).rotation_difference(axis or ROD[s]).to_matrix()
        return Matrix.Translation(pos)@(Rn@RM@Matrix.Rotation(R(roll),3,'X')).to_4x4()@Matrix.Translation((off,0,0))
    OUTS=[]
    def keep(name,src,bone,W):
        # src: an Item_* object (mesh shared) or None for an empty; W: its world matrix in the current pose
        o=bpy.data.objects.new(name,src.data if src else None);sc.collection.objects.link(o)
        if not src:o.empty_display_size=.02
        if bone:
            pb=rig.pose.bones[bone];loc=unscaled(rig.matrix_world@pb.matrix).inverted()@W
            o['bone']=bone;o['grip']=[loc[i][j] for i in range(4) for j in range(4)]
        else:o.matrix_world=W
        OUTS.append(o);return o
    B={k:v[0] for k,v in BUILT.items() if v}
    # melee: hammer grip at the Punch hit frame (9)
    pose('Punch',9)
    for k in('bat','pipe','rebar'):keep('Held_'+k,B[k],'hand.R',rodW('.R',axis=V((-ROD['.R'].x,ROD['.R'].y,ROD['.R'].z)).normalized()))
    # thrown: in the hand at the Throw load frame (9)
    pose('Throw',9)
    for k in('bottle','brick'):
        pos,Rn,_,_=handmat('.R');rz=Matrix.Rotation(R(-25),3,'Z') if k=='bottle' else Matrix.Identity(3)
        keep('Held_'+k,B[k],'hand.R',Matrix.Translation(pos)@(Rn@rz).to_4x4())
    _,Rn,_,_=handmat('.R');aim=(Rn.inverted()@V((-.25,.45,1))).normalized()
    keep('Held_rspike',B['rspike'],'hand.R',rodW('.R',0,0,aim));keep('Held_tknife',B['tknife'],'hand.R',rodW('.R',90,0,aim))
    # slingshot and wrist-rocket: frame upright in the left fist at full draw (26); bands and pouch drawn by the page
    pose('Slingshot',26);C=sling_world();P=pinch()
    TIPS={'slingshot':(V((.056,0,.146)),V((-.056,0,.146))),'rocket':(V((.052,0,.18)),V((-.052,0,.18)))}
    REST={'slingshot':V((0,.035,.095)),'rocket':V((0,.035,.13))}
    for k in('slingshot','rocket'):
        fr,_=slingshot_frame(k=='rocket');fr.name='Item_frame_'+k;o=fr.done()
        keep('Held_'+k,o,'hand.L',Matrix.Translation(C))
        for i,t in enumerate(TIPS[k]):keep('Held_%s_tip%d'%(k,i+1),None,'hand.L',Matrix.Translation(C+t))
        keep('Held_%s_rest'%k,None,'hand.L',Matrix.Translation(C+REST[k]))
        rk=k=='rocket'
        bm_=Mesh('Item_band_'+k);bm_.cyl((0,0,0),(1,0,0),.0035 if rk else .0028,.0035 if rk else .0028,mat('rocket_tube',(.72,.42,.12),.45) if rk else mat('sling_band',(.09,.07,.06),.7),6)
        keep('Held_band_'+k,bm_.done(),None,Matrix.Identity(4))
        pm=Mesh('Item_pouch_'+k);side=V((1,0,0))
        pm.tube([side*.016,side*.006+V((0,.006,0)),-side*.006+V((0,.006,0)),-side*.016],[.004,.005,.005,.004],mat('sling_pouch',(.32,.2,.11),.85),6)
        keep('Held_pouch_'+k,pm.done(),None,Matrix.Identity(4))
    keep('Held_pinch',None,'hand.R',Matrix.Translation(P+V((0,-.016,0))))
    for k in('washers','nuts','bearings'):keep('Held_'+k,B[k],'hand.R',Matrix.Translation(P+V((0,-.016,.004))))
    # fishing: rod in the right hand, hand line spool in the left, the float on its own (the page moves it on the water)
    pose('FishWaitRod',1);W=rodW('.R');keep('Held_rod',B['rod'],'hand.R',W);keep('Held_rod_tip',None,'hand.R',W@Matrix.Translation((1.505,0,0)))
    pose('FishWaitLine',1);keep('Held_spool',B['handline'],'hand.L',rodW('.L'))
    keep('Held_float',B['float'],None,Matrix.Identity(4))
    # welding: torch in the right hand, hood on the head (built on the head at rest)
    pose('WeldLoop',1);keep('Held_torch',B['torch'],'hand.R',rodW('.R'))
    rest_pose();keep('Held_hood',B['hood'],'head',B['hood'].matrix_world.copy())
    # lockpicking: pick in the right hand, tension pin in the left
    pose('PickLoop',1);PN={o.name:o for o in BUILT['bpins']}
    keep('Held_pick',PN['Item_pick'],'hand.R',rodW('.R'));keep('Held_tension',PN['Item_tension'],'hand.L',rodW('.L'))
    # hand wraps: skinned like the hands
    w=B['wraps'];w.name='Held_wraps';OUTS.append(w)
    # plain materials for glTF: no procedural textures (base colour = the main colour), the bottle as see-through glass
    for m in bpy.data.materials:
        if not m.name.startswith('item_') or not m.use_nodes:continue
        nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
        if not bs:continue
        for inp in('Base Color','Metallic','Normal'):
            for l in list(bs.inputs[inp].links):
                if inp=='Base Color':
                    fn=l.from_node;col=fn.color_ramp.elements[0].color if fn.type=='VALTORGB' else (.8,.76,.68,1)
                    nt.links.remove(l);bs.inputs['Base Color'].default_value=col
                else:nt.links.remove(l)
        if bs.inputs['Transmission Weight'].default_value>0:
            bs.inputs['Transmission Weight'].default_value=0;bs.inputs['Alpha'].default_value=.62
            try:m.surface_render_method='BLENDED'
            except Exception:m.blend_method='BLEND'
    keepset=set(OUTS)
    for o in list(sc.objects):
        if o.name.startswith('Item_') and o not in keepset:bpy.data.objects.remove(o)
    # in rest pose, parent each to its bone so the blend opens with everything in place
    rest_pose()
    for o in OUTS:
        if 'bone' in o:
            g=o['grip'];loc=Matrix([g[0:4],g[4:8],g[8:12],g[12:16]]);bn=rig.data.bones[o['bone']]
            o.parent=rig;o.parent_type='BONE';o.parent_bone=o['bone'];bpy.context.view_layer.update()
            o.matrix_world=unscaled(rig.matrix_world@bn.matrix_local)@loc
    for o in list(sc.objects):
        if o not in keepset and o is not rig:bpy.data.objects.remove(o)
    for a in list(bpy.data.actions):bpy.data.actions.remove(a)
    bpy.data.orphans_purge(do_recursive=True)
    print('HELD',len(OUTS),[o.name for o in OUTS])
    bpy.ops.wm.save_as_mainfile(filepath=OUT+'/Marlowe held items.blend')
