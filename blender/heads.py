# Five heads built from scratch, sized for the hoodie and jeans. Each ~350 tris with eyes, brows and mouth.
import math
src=open('/home/claude/work/blender/kit.py').read();exec(src[:src.index("# ---- render:")])
hs=open('/home/claude/work/blender/human.py').read()
exec(hs[hs.index("SK=mat("):hs.index("H=V(")])
exec(hs[hs.index("def disc("):hs.index("parts=[head]")])
exec(hs[hs.index("def hand(s):"):hs.index("HL=hand('L')")])
HANDS=join('Hands',[hand('L'),hand('R')])
def g(d2,s):return math.exp(-d2/(2*s*s))
HEADS=[ # name, size, (sx,sy,sz), jaw narrow, chin, brow, socket, cheek, nose (len,proj,width), ear, skin tweak
 dict(n='A  Square jaw',k=1.22,s=(.092,.108,.118),jaw=.12,chin=.014,brow=.013,sock=.012,cheek=.008,nose=(.05,.026,.75),ear=1.0,sq=1),
 dict(n='B  Long and lean',k=1.2,s=(.085,.1,.121),round=.07,jaw=.36,chin=.01,brow=.008,sock=.013,cheek=.013,nose=(.056,.015,.55),ear=.95,sq=0),
 dict(n='C  Round and young',k=1.24,s=(.096,.11,.114),jaw=.24,chin=.007,brow=.004,sock=.008,cheek=.004,nose=(.035,.018,.6),ear=1.0,sq=0,full=1),
 dict(n='D  Weathered',k=1.22,s=(.09,.11,.122),jaw=.2,chin=.012,brow=.016,sock=.017,cheek=.011,nose=(.058,.034,.85),ear=1.2,sq=.5),
 dict(n='E  Blocky OSRS',k=1.3,s=(.094,.106,.118),jaw=.1,chin=.016,brow=.012,sock=.01,cheek=.006,nose=(.05,.03,.9),ear=1.0,sq=1.4,tris=220),
]
def make_head(P,ctr):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=48,radius=1);hd=bpy.context.object
    k=P['k']
    for v in hd.data.vertices:
        x,y,z=v.co;fr=max(0,-y);lo=max(0,-z)
        sx,sy,sz=P['s']
        sx*=1-P['jaw']*lo**1.4;sy*=1-(.32*lo**1.3 if y>0 else .05*lo)
        if P.get('sq'):  # squarer: push the corners of the jaw and skull out
            q=P['sq'];sx*=1+.06*q*(abs(x)**.5)*(1-abs(z)**4)*(1 if z<.4 else .6)
        if P.get('full'):sx*=1+.06*fr*g((z+.25)**2,.3)
        if z>0:sy*=1+.06*z*(y>0)
        if P.get('round') and z>0:f=P['round']*math.sin(math.pi*min(1,z*1.1));sx*=1+f;sy*=1+f*.6  # fuller crown, less of a point
        p=V((x*sx,y*sy+.004*z,z*sz));n=V((x,y,z));dx,dz=p.x,p.z
        b=P['brow']*g((abs(dx)-.036)**2+(dz-.03)**2,.022)*fr
        b-=P['sock']*g((abs(dx)-.036)**2+(dz-.008)**2,.014)*fr
        b+=P['cheek']*g((abs(dx)-.052)**2+(dz+.02)**2,.02)*fr
        b+=P['chin']*g(dx**2*(2 if P.get('sq') else 1)+(dz+.08)**2,.02)*fr
        b+=.007*g(dx**2+(dz+.05)**2,.022)*fr
        L,pr,wd=P['nose'];top=.012;bot=top-L
        b+=pr*g((dx/wd)**2,.012)*max(0,min(1,(dz-bot)/(L*.5)))*max(0,min(1,(top-dz)/(L*.45)))*fr**3
        b-=.002*g(dx**2*.2+(dz+.052)**2,.004)*fr
        v.co=(p+n*b)*k
    hd.location=ctr;bpy.ops.object.transform_apply(location=True)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=.052*min(k,1.15),depth=.2,location=V((0,.008,ctr.z-.11*k)));nk=bpy.context.object
    E=[]
    for x in(-1,1):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=12,radius=1,location=ctr+V((x*(P['s'][0]-.003)*k,.016*k,0)));e=bpy.context.object
        e.scale=(.012*k,.022*k*P['ear'],.03*k*P['ear']);e.rotation_euler=(0,0,math.radians(-15*x));bpy.ops.object.transform_apply(location=False,scale=True,rotation=True);E.append(e)
    h=join('head_raw',[hd,nk]+E)
    h.data.remesh_voxel_size=.0035;bpy.ops.object.voxel_remesh()
    md=h.modifiers.new('s','SMOOTH');md.factor=.4;md.iterations=2;bpy.ops.object.modifier_apply(modifier='s')
    t=tris(h);md=h.modifiers.new('d','DECIMATE');md.ratio=P.get('tris',320)/t;md.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
    h.data.materials.clear();h.data.materials.append(SK)
    flat=P['n'].startswith('E')
    for p in h.data.polygons:p.use_smooth=not flat
    global head;head=h
    def onface(x,z):
        ok,loc,nor,_=h.ray_cast(V((x,-1,z)),V((0,1,0)));return loc,nor
    parts=[h]
    for x in(-1,1):
        c,n=onface(x*.036*k,ctr.z+.008*k);parts.append(disc('eye',c,n,.0105*k,.0105*k*1.35,EYE,n=8,push=.0015))
        c,n=onface(x*.038*k,ctr.z+.03*k);parts.append(disc('brow',c,n,.021*k,.0045*k*(1.4 if P['brow']>.012 else 1),BROW,push=.002))
    if P.get('mouth') in('flat','smile'):
        # a thin strip laid across the face: flat, or with the corners turned up a touch (Mona Lisa)
        import bmesh as Bm;bm=Bm.new();N_=7;top=[];bot=[]
        for i in range(N_):
            u=-1+2*i/(N_-1);x=u*.021*k
            lift=(abs(u)**2.2)*.0055*k if P['mouth']=='smile' else 0
            z=ctr.z-.05*k+lift;th=.0018*k*(1-.55*abs(u)**2)
            c,n=onface(x,z);c=c+n*.0018
            top.append(bm.verts.new(c+V((0,0,th))));bot.append(bm.verts.new(c-V((0,0,th))))
        for i in range(N_-1):bm.faces.new((bot[i],bot[i+1],top[i+1],top[i]))
        me=bpy.data.meshes.new('mouth');bm.to_mesh(me);bm.free();mo=bpy.data.objects.new('mouth',me);sc.collection.objects.link(mo);mo.data.materials.append(LIP);parts.append(mo)
    else:
        c,n=onface(0,ctr.z-.05*k);parts.append(disc('mouth',c,n,.02*k,.004*k,LIP,push=.002))
    return join('Head '+P['n'][0],parts)
# light, camera
bpy.ops.object.light_add(type='SUN');s=bpy.context.object;s.data.energy=3.0;s.rotation_euler=(math.radians(50),0,math.radians(30))
bpy.ops.object.light_add(type='SUN');s=bpy.context.object;s.data.energy=1.1;s.rotation_euler=(math.radians(60),0,math.radians(200))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.05,.05,.07,1);w.node_tree.nodes['Background'].inputs[1].default_value=.7
bpy.ops.mesh.primitive_plane_add(size=60);fl=bpy.context.object;fl.data.materials.append(mat('floor','#1c1c24'))
cam=bpy.data.cameras.new('c');cam.type='ORTHO';co=bpy.data.objects.new('cam',cam);sc.collection.objects.link(co);sc.camera=co
sc.render.engine='CYCLES';sc.cycles.samples=40;sc.view_settings.view_transform='Standard'
def shoot(fn,ctr,scale,ang,res,el):
    cam.ortho_scale=scale;sc.render.resolution_x,sc.render.resolution_y=res
    r=math.radians(ang-90);d=6;co.location=(ctr.x+d*math.cos(r)*math.sin(math.radians(el)),ctr.y+d*math.sin(r)*math.sin(math.radians(el)),ctr.z+d*math.cos(math.radians(el)));co.rotation_euler=(math.radians(el),0,r+math.pi/2)
    sc.render.filepath=fn;bpy.ops.render.render(write_still=True)
HD=[]
for i,P in enumerate(HEADS):
    k=P['k'];ctr=V((0,-.005,1.548+P['s'][2]*k*.98))
    h=make_head(P,ctr);HD.append(h);print('HEAD',P['n'],tris(h))
    for o in HD:o.hide_render=o is not h
    shoot(OUT+'hd%d_0.png'%i,ctr+V((0,0,-.04)),.5,25,(420,420),88)
    shoot(OUT+'hd%d_1.png'%i,ctr+V((0,0,-.04)),.5,90,(420,420),88)
    shoot(OUT+'hd%d_2.png'%i,V((0,0,.95)),2.05,20,(420,720),84)
    for x in sc.objects:x.select_set(x==h)
    bpy.ops.export_scene.gltf(filepath=OUT+'Head %s.glb'%P['n'][0],use_selection=True)
bpy.data.objects.remove(fl)
bpy.ops.wm.save_as_mainfile(filepath=OUT+'Marlowe heads.blend')
