# Facial hair, exec'd in rig.py after hair.py (uses HEAD, ctr, sstep, flat, mix, HAIRC).
# Built on a grid whose rows follow the beard's own edges (cheek line on top, jaw line below), so every edge is clean.
# The mouth is drawn on top of the facial hair (Cam, 11 Dec 2026): a thin dark strip laid on the beard surface, same
# shape as the head's flat-line mouth (mouth_on). Before that the mouth was simply covered.
import bmesh as FB
STUBF=flat(mat('beard_stubble',mix('#c99a76',HAIRC,.42)))
BEARDM=flat(mat('beard',mix(HAIRC,'#5e4530',.35)))
BMOUTH=flat(mat('beard_mouth',mix(mix(HAIRC,'#5e4530',.35),'#1a100c',.55)))   # mouth over facial hair: well darker than the beard so it reads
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
def build_patch(name,fmax,top,bot,thick,target,m,NA=40,NR=16,hang=None):
    # hang(f): extra length below the jaw line; those rows aren't cast onto the neck (that made a ragged edge),
    # they continue on from the jaw line, down and a little forward, so the hanging part is smooth
    bm=FB.new();G=[]
    for i in range(NA+1):
        f=-fmax+2*fmax*i/NA;a=f*math.pi;col=[]
        z0,z1=top(abs(f)),bot(abs(f));h=hang(abs(f)) if hang else 0
        pj,nj=surf(a,z1)
        for j in range(NR+1):
            s=j/NR;z=z0+(z1-h-z0)*s
            if z>=z1:p,n=surf(a,z)
            else:
                k=z1-z;p=pj+V((math.sin(a)*.7*k,-math.cos(a)*.7*k,-k));n=nj
            t=thick(abs(f),s)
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
def beard_full():
    """full beard (Cam, 11 Dec 2026): same clean edges as the short beard, but thick: about 5 mm on the cheeks
    building to about 2.3 cm under the chin; joined to a fuller moustache"""
    # a 2 cm hang below the jaw was tried first (not shown to Cam): it showed the neck behind it, so the fullness comes from thickness:
    # under the chin the surface faces down, so the thick rows there make the beard hang lower
    th=lambda f,s:(.0045+.006*sstep(.3,1,s)*(1-sstep(.25,.42,f))+.012*sstep(.5,1,s)*(1-sstep(.08,.3,f)))*(1-.45*sstep(.4,.45,f))+.0012
    o=build_patch('Beard_full',.45,cheek_top,jaw_bot,th,210,BEARDM,NR=18)
    m=build_patch('full_stache',.11,lambda f:NOSE_Z+.006,lambda f:MOUTH_Z-.004-.01*sstep(.06,.11,f),
                  lambda f,s:.0075*(1-.4*sstep(.07,.11,f)),70,BEARDM,NA=16,NR=6)
    return join('Beard_full',[o,m])
def beard_mustache():
    """moustache only (Cam, 11 Dec 2026): a full moustache on a clean-shaven face, a touch thicker than the one
    over stubble, with the ends turned a little further down past the mouth corners"""
    # a small grid (12 x 4) left undecimated: decimating it made the lower edge ragged
    return build_patch('Beard_mustache',.11,lambda f:NOSE_Z+.006-.007*sstep(.05,.11,f),lambda f:MOUTH_Z-.003-.011*sstep(.06,.11,f),
                       lambda f,s:.0062*(.25+.75*sstep(0,.45,s))*(1-.7*sstep(.06,.11,f)),999,BEARDM,NA=12,NR=4)   # thin at the top edge and the ends so it blends into the skin; full at the lip
FACIAL=[beard_stubble,beard_stache,beard_short,beard_full,beard_mustache]
BEARDOBJ=[]
for fn in FACIAL:
    o=fn();BEARDOBJ.append(o);print('BEARD',o.name,tris(o))
def mouth_on(o,dz=0,head_only=False):
    """the flat-line mouth (7 points, 4.3 cm wide, thinner at the corners) laid on the front of facial hair object o"""
    bm=FB.new();N_=7;top=[];bot=[];z=ctr.z+MOUTH_Z+dz
    for i in range(N_):
        u=-1+2*i/(N_-1);x=u*.0252;th=.00216*(1-.55*abs(u)**2)
        ok,loc,nor,_=(False,0,0,0) if head_only else o.ray_cast(V((x,-1,z)),V((0,1,0)))
        if not ok:ok,loc,nor,_=HEAD.ray_cast(V((x,-1,z)),V((0,1,0)))
        c=loc+nor*.0012
        top.append(bm.verts.new(c+V((0,0,th))));bot.append(bm.verts.new(c-V((0,0,th))))
    for i in range(N_-1):bm.faces.new((bot[i],bot[i+1],top[i+1],top[i]))
    me=bpy.data.meshes.new('mouth_'+o.name);bm.to_mesh(me);bm.free();mo=bpy.data.objects.new('mouth_'+o.name,me);sc.collection.objects.link(mo);mo.data.materials.append(BMOUTH)
    for p in mo.data.polygons:p.use_smooth=True
    return join(o.name,[o,mo])
BEARDOBJ=[mouth_on(o,-.0065 if o.name in('Beard_stache','Beard_mustache') else -.0085 if o.name=='Beard_full' else 0,o.name=='Beard_mustache') for o in BEARDOBJ]   # moustache only: mouth lies on the lip, not on the moustache ends   # under a moustache the mouth shows just below its edge
for o in BEARDOBJ:print('BEARD+mouth',o.name,tris(o))
for o in BEARDOBJ[1:]:o.hide_render=True
