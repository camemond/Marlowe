# Facial hair, exec'd in rig.py after hair.py (uses HEAD, ctr, sstep, flat, mix, HAIRC).
# Built on a grid whose rows follow the beard's own edges (cheek line on top, jaw line below), so every edge is clean.
# The mouth is simply covered: no gap.
import bmesh as FB
STUBF=flat(mat('beard_stubble',mix('#c99a76',HAIRC,.42)))
BEARDM=flat(mat('beard',mix(HAIRC,'#5e4530',.35)))
MOUTH_Z=-.06;NOSE_Z=-.053
def surf(a,z):
    """point on the face at angle a (0 = straight ahead) and height z (metres from the head centre), plus its normal"""
    o=V((ctr.x,ctr.y+.01,ctr.z+z));d=V((math.sin(a),-math.cos(a),0))
    ok,loc,nor,_=HEAD.ray_cast(o,d,distance=.3)
    return (loc,nor) if ok else (o+d*.1,d)
def cheek_top(f):
    # up from the mouth corner along the cheek, then straight up in front of the ear to where the sideburn starts (temple hairline)
    if f<.09:return NOSE_Z+.004
    return -.049+.022*sstep(.09,.36,f)+.062*sstep(.36,.43,f)
def jaw_bot(f):return -.128+.09*sstep(.22,.44,f)+.012*sstep(.42,.45,f)                                  # under the chin, rising along the jaw to the ear
def build_patch(name,fmax,top,bot,thick,target,m,NA=40,NR=16):
    bm=FB.new();G=[]
    for i in range(NA+1):
        f=-fmax+2*fmax*i/NA;a=f*math.pi;col=[]
        z0,z1=top(abs(f)),bot(abs(f))
        for j in range(NR+1):
            s=j/NR;z=z0+(z1-z0)*s
            p,n=surf(a,z);t=thick(abs(f),s)
            col.append(bm.verts.new(p+n*(t+.0022)))
        G.append(col)
    for i in range(NA):
        for j in range(NR):bm.faces.new((G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]))
    FB.ops.recalc_face_normals(bm,faces=bm.faces[:])
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);o.data.materials.append(m)
    for x in sc.objects:x.select_set(x==o)
    bpy.context.view_layer.objects.active=o
    md=o.modifiers.new('s','SMOOTH');md.factor=.4;md.iterations=1;bpy.ops.object.modifier_apply(modifier='s')
    md=o.modifiers.new('d','DECIMATE');md.ratio=min(1,target/max(1,tris(o)));md.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
    for p in o.data.polygons:p.use_smooth=True
    return o
def stache(name):
    """moustache: from the nose down over the mouth, turning down a little at the corners"""
    top=lambda f:NOSE_Z+.006
    bot=lambda f:MOUTH_Z-.003-.008*sstep(.06,.1,f)
    return build_patch(name,.105,top,bot,lambda f,s:.0045*(1-.5*sstep(.07,.105,f)),70,BEARDM,NA=16,NR=6)
def stubble_patch(name):return build_patch(name,.45,cheek_top,jaw_bot,lambda f,s:.0,120,STUBF)
def beard_stubble():return stubble_patch('Beard_stubble')
def beard_stache():
    o=stubble_patch('Beard_stache');m=stache('stache_part');return join('Beard_stache',[o,m])
def beard_short():
    th=lambda f,s:.004*sstep(0,.12,s)*(1-.5*sstep(.4,.45,f))+.002*sstep(.7,1,s)*(1-sstep(.2,.3,f))+.0012
    o=build_patch('Beard_short',.45,cheek_top,jaw_bot,th,160,BEARDM);return o
FACIAL=[beard_stubble,beard_stache,beard_short]
BEARDOBJ=[]
for fn in FACIAL:
    o=fn();BEARDOBJ.append(o);print('BEARD',o.name,tris(o))
for o in BEARDOBJ[1:]:o.hide_render=True
