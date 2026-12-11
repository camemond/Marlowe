# The human part of the Marlowe player: bald head with neck, and two hands. Only what shows outside the clothes.
import math
src=open('/home/claude/work/blender/kit.py').read();src=src[:src.index("# ---- render:")]
exec(src)
from mathutils import Vector as V, Matrix
SK=mat('skin','#c99a76');EYE=mat('eye','#1a1412');BROW=mat('brow','#5e4530');LIP=mat('lip','#5c3f31')
H=V((0,-.005,1.665))  # head centre
# ---- head: a sphere shaped by hand (jaw, chin, cheekbones, brow, eye sockets, nose, back of the skull), neck, ears ----
def g(d2,s):return math.exp(-d2/(2*s*s))
bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=48,radius=1,location=(0,0,0));hd=bpy.context.object
for v in hd.data.vertices:
    x,y,z=v.co;fr=max(0,-y)                       # fr: how much this point faces forward (-y)
    sx,sy,sz=.09,.108,.118
    lo=max(0,-z)                                   # lower half: narrow the jaw toward the chin
    sx*=1-.30*lo**1.4-.08*lo*fr;sy*=1-(.32*lo**1.3 if y>0 else .05*lo)
    if z>0:sy*=1+.06*z*(y>0)                      # back of the skull rounder and fuller
    p=V((x*sx,y*sy+.004*z,z*sz))
    n=V((x,y,z))
    dx=p.x;dz=p.z
    bump=0
    bump+=.009*g((abs(dx)-.036)**2+(dz-.03)**2,.022)*fr      # brow ridge
    bump-=.012*g((abs(dx)-.036)**2+(dz-.008)**2,.014)*fr     # eye sockets
    bump+=.010*g((abs(dx)-.052)**2+(dz+.02)**2,.02)*fr       # cheekbones
    bump+=.012*g(dx**2+(dz+.08)**2,.02)*fr                  # chin
    bump+=.007*g(dx**2+(dz+.05)**2,.022)*fr                    # mouth area
    nose=.030*g((dx/.55)**2,.014)*max(0,min(1,(dz+.03)/.035))*max(0,min(1,(.012-dz)/.012))*fr**3
    bump+=nose
    bump-=.002*g(dx**2*.2+(dz+.052)**2,.004)*fr               # line of the mouth
    v.co=p+n*bump
hd.location=H+V((0,.0,.0))
bpy.ops.object.transform_apply(location=True)
bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=.052,depth=.16,location=V((0,.008,H.z-.11)));nk=bpy.context.object
def ear(x):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=12,radius=1,location=H+V((x*.089,.016,.0)));e=bpy.context.object
    e.scale=(.012,.022,.03);e.rotation_euler=(0,0,math.radians(-15*x));bpy.ops.object.transform_apply(location=False,scale=True,rotation=True);return e
E1=ear(-1);E2=ear(1)
head=join('head_raw',[hd,nk,E1,E2])
head.data.remesh_voxel_size=.0035;bpy.ops.object.voxel_remesh()
md=head.modifiers.new('s','SMOOTH');md.factor=.4;md.iterations=2;bpy.ops.object.modifier_apply(modifier='s')
t=tris(head);md=head.modifiers.new('d','DECIMATE');md.ratio=320/t;md.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
head.data.materials.clear();head.data.materials.append(SK)
for p in head.data.polygons:p.use_smooth=True
# face details sit on the surface (ray cast from the front)
def onface(x,z):
    ok,loc,nor,_=head.ray_cast(V((x,-1,z)),V((0,1,0)));return loc,nor
def disc(name,c,nor,rx,rz,m,n=6,push=.002):
    """a small flat oval facing out of the face"""
    import bmesh as B;bm=B.new();u=V((1,0,0));w=nor.cross(u).normalized();u=w.cross(nor).normalized()
    ctr=bm.verts.new(c+nor*push);R=[bm.verts.new(c+nor*push*.5+u*rx*math.cos(2*math.pi*i/n)+w*rz*math.sin(2*math.pi*i/n)) for i in range(n)]
    for i in range(n):bm.faces.new((ctr,R[i],R[(i+1)%n]))
    me=bpy.data.meshes.new(name);bm.to_mesh(me);o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);o.data.materials.append(m)
    for p in me.polygons:p.use_smooth=True
    return o
parts=[head]
for x in(-1,1):
    c,n=onface(x*.036,H.z+.008);parts.append(disc('eye',c,n,.01,.007,EYE,push=.0015))
    c,n=onface(x*.038,H.z+.03);parts.append(disc('brow',c,n,.021,.0045,BROW,push=.002))
c,n=onface(0,H.z-.05);parts.append(disc('mouth',c,n,.02,.004,LIP,push=.002))
HEAD=join('Head',parts)
# ---- hands: palm, four fingers curled in, thumb, all following the forearm ----
def hand(s):
    wr=J['wr'+s];d=(J['wr'+s]-J['el'+s]).normalized()   # forearm direction (down)
    side=1 if s=='L' else -1
    out=V((side,0,0)) if abs(d.x)<.7 else V((0,0,1))  # relaxed: back of the hand faces out; T-pose: back of the hand faces up
    out=(out-d*out.dot(d)).normalized();fw=d.cross(out).normalized()*-side
    if fw.y>0:fw=-fw
    P=lambda a,b,c:wr+d*a+out*b+fw*c
    S=[(P(.0,0,0),P(.02,0,0),.03,.032),                              # wrist
       (P(.03,-.005,0),P(.075,-.005,.0),.036,.034)]                  # palm (flattened by the finger spread)
    for i,f in enumerate((-.022,-.007,.008,.022)):                    # fingers, curled toward the palm
        L=1-.12*abs(i-1.5)
        S+=[(P(.08,-.004,f),P(.115*L,-.008,f),.0135,.0125),(P(.115*L,-.008,f),P(.135*L,-.026,f*.9),.0125,.011)]
    S+=[(P(.025,-.018,.032),P(.06,-.03,.052),.017,.015),(P(.06,-.03,.052),P(.085,-.036,.05),.014,.012)]  # thumb, on the front side of the hand
    return blob('hand'+s,S,.004,96,SK,smooth=2)
HL=hand('L');HR=hand('R');HANDS=join('Hands',[HL,HR])
print('HEAD',tris(HEAD),'HANDS',tris(HANDS),'TOP',tris(TOP),'BOT',tris(BOT),'ALL',tris(HEAD)+tris(HANDS)+tris(TOP)+tris(BOT))
# ---- render ----
bpy.ops.object.light_add(type='SUN');s=bpy.context.object;s.data.energy=3.0;s.rotation_euler=(math.radians(50),0,math.radians(30))
bpy.ops.object.light_add(type='SUN');s=bpy.context.object;s.data.energy=1.1;s.rotation_euler=(math.radians(60),0,math.radians(200))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.05,.05,.07,1);w.node_tree.nodes['Background'].inputs[1].default_value=.7
bpy.ops.mesh.primitive_plane_add(size=60);fl=bpy.context.object;fl.data.materials.append(mat('floor','#1c1c24'))
cam=bpy.data.cameras.new('c');cam.type='ORTHO';co=bpy.data.objects.new('cam',cam);sc.collection.objects.link(co);sc.camera=co
sc.render.engine='CYCLES';sc.cycles.samples=40;sc.view_settings.view_transform='Standard'
def shoot(tag,show,ctr,scale,angs,res=(420,700),el=84):
    for o in(TOP,BOT,HEAD,HANDS):o.hide_render=o not in show
    cam.ortho_scale=scale;sc.render.resolution_x,sc.render.resolution_y=res
    for k,ang in enumerate(angs):
        r=math.radians(ang-90);d=6;co.location=(ctr.x+d*math.cos(r)*math.sin(math.radians(el)),ctr.y+d*math.sin(r)*math.sin(math.radians(el)),ctr.z+d*math.cos(math.radians(el)));co.rotation_euler=(math.radians(el),0,r+math.pi/2)
        sc.render.filepath=OUT+'%s_%d.png'%(tag,k);bpy.ops.render.render(write_still=True)
shoot('head',[HEAD],H+V((0,0,-.05)),.42,[0,35,90,180],(420,420),88)
shoot('hands',[HANDS],J['wrL']+V((0,0,-.06)),.24,[0,90,180,270],(420,420),80)
shoot('full',[TOP,BOT,HEAD,HANDS],V((0,0,.92)),2.0,[0,35,180])
bpy.data.objects.remove(fl)
bpy.ops.wm.save_as_mainfile(filepath=OUT+'Marlowe player kit.blend')
for o in(HEAD,HANDS):
    for x in sc.objects:x.select_set(x==o)
    bpy.ops.export_scene.gltf(filepath=OUT+'%s.glb'%o.name,use_selection=True)
