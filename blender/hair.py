# Five haircuts from Lou's chair, modelled as shells over the head. Exec'd inside rig.py after HEAD and ctr exist.
import bmesh as HB
HAIRC='#8a6a4a'   # light brown for every style for now
def flat(m):
    b=m.node_tree.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=1.0
    for k in('Specular IOR Level','Specular'):
        if k in b.inputs:b.inputs[k].default_value=0.0
    return m
HM=flat(mat('hair',HAIRC))
def mix(a,b,t):
    a=[int(a[i:i+2],16) for i in(1,3,5)];b=[int(b[i:i+2],16) for i in(1,3,5)];return '#'+''.join('%02x'%round(a[i]+(b[i]-a[i])*t) for i in range(3))
STUB=flat(mat('stubble',mix('#c99a76',HAIRC,.45)))
BUZZ=flat(mat('buzz',mix('#c99a76',HAIRC,.55)))
def sstep(a,b,x):t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def hairline(dx,dy,dz):
    f=abs(math.atan2(dx,-dy))/math.pi           # 0 front, .5 sides, 1 back
    if f<.3:h=.58+.07*sstep(.06,.22,f)-.05*sstep(.22,.3,f)   # forehead, a little higher at the temples
    elif f<.42:h=.6-.32*sstep(.3,.42,f)                        # temples down toward the ears
    elif f<.62:h=.28                                           # just above the ears
    elif f<.8:h=.28-.6*sstep(.62,.8,f)                         # down behind the ears
    else:h=-.32                                                # level across the nape
    h-=.42*math.exp(-((f-.455)/.028)**2)                       # sideburn in front of the ear
    return h
def build_hair(name,thick,target,mats=None,extra=None,hlf=None,edge=.1):
    hlf=hlf or hairline
    """thick(dx,dy,dz,hl) -> thickness in metres for a unit direction from the head centre (front is -y)"""
    C=ctr+V((0,.004,.0));NA,NE=96,40;bm=HB.new();G=[];T=[]
    for j in range(NE+1):
        sj=j/NE;row=[];trow=[]
        for i in range(NA):
            az=2*math.pi*i/NA;z0=hlf(math.sin(az),-math.cos(az),0)   # rows follow the hairline, so the edge is clean
            z=z0+(.999-z0)*sj**.85;rr=math.sqrt(max(0,1-z*z));d=V((rr*math.sin(az),-rr*math.cos(az),z))
            ok,loc,nor,_=HEAD.ray_cast(C+d*.4,-d,distance=.4)   # from outside in: the outer skin
            if ok:   # ignore the ears: keep the shell on the skull's ellipsoid
                E=V((.102,.12,.145));re=1/math.sqrt((d.x/E.x)**2+(d.y/E.y)**2+(d.z/E.z)**2)+.004
                if (loc-C).length>re:loc=C+d*re
            hl=hlf(d.x,d.y,d.z)
            t=thick(d.x,d.y,d.z,hl) if ok else 0
            t*=sstep(0,edge,sj)
            p=(loc+d*(t+.0012)) if ok else C+d*.1
            row.append(bm.verts.new(p));trow.append(t if ok else 0)
        G.append(row);T.append(trow)
    for j in range(NE):
        for i in range(NA):
            q=(G[j][i],G[j][(i+1)%NA],G[j+1][(i+1)%NA],G[j+1][i]);tt=(T[j][i],T[j][(i+1)%NA],T[j+1][(i+1)%NA],T[j+1][i])
            if True:
                f=bm.faces.new(q);f.material_index=1 if (mats and sum(tt)/4<.0045) else 0
    top=G[-1];cv=bm.verts.new(sum((v.co for v in top),V())/len(top))
    for i in range(NA):
        f=bm.faces.new((top[i],top[(i+1)%NA],cv));f.material_index=0
    HB.ops.recalc_face_normals(bm,faces=bm.faces[:])
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();o=bpy.data.objects.new(name,me);sc.collection.objects.link(o)
    o.data.materials.append(mats[0] if mats else HM)
    if mats:o.data.materials.append(mats[1])
    for x in sc.objects:x.select_set(x==o)
    bpy.context.view_layer.objects.active=o
    md=o.modifiers.new('s','SMOOTH');md.factor=.5;md.iterations=2;bpy.ops.object.modifier_apply(modifier='s')
    t=tris(o);md=o.modifiers.new('d','DECIMATE');md.ratio=min(1,target/t);md.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
    if extra:o=join(name,[o]+extra())
    for p in o.data.polygons:p.use_smooth=True
    return o
# 1 Buzz cut, grown out: a few mm all over, the head shape shows through
def buzz(x,y,z,hl):return .0032+.0008*sstep(.5,.9,z)
# 2 Crew cut: short back and sides, a little longer on top, pushed lightly forward
def crew(x,y,z,hl):return .0032+.009*sstep(.62,.78,z)+.003*max(0,-y)*sstep(.65,.8,z)
# 3 Side part: tidy sides, a clean part on his left, the top combed across to the right
PX=.30   # unit x of the part line (his left is +x)
def part(x,y,z,hl):
    top=sstep(.5,.72,z);base=.006+.013*top
    if y<.35 and z>.45:
        d=x-PX
        if abs(d)<.045:return .002+.003*(abs(d)/.045)**2      # the part itself
        if d<0:base+=.009*top*sstep(-.5,-.04,d)                # the long side swells up toward the part
        else:base-=.003*top
    return base
def crew_sides(x,y,z,hl):return .0032
def crew_top_line(x,y,z):return .6 if y<0 else .6+.04*min(1,y/.6)
def crew_top(x,y,z,hl):return .006+.008*sstep(0,1,(z-crew_top_line(x,y,z))/.12)+.003*max(0,-y)*sstep(.65,.8,z)
def crew_extra():return [build_hair('crew_top',crew_top,110,None,None,crew_top_line)]
def nz(x,y,z,k=1):   # cheap smooth noise for choppy, uneven hair
    return (math.sin(17*x*k+1.3)*math.sin(15*y*k+.7)*math.sin(13*z*k+2.1)+.6*math.sin(29*x*k+4)*math.sin(23*z*k+1)*math.sin(19*y*k+3))/1.6
# 4 Textured crop: short sides, choppy uneven top pushed forward into a short fringe
def tcrop_line(x,y,z):
    f=abs(math.atan2(x,-y))/math.pi
    return hairline(x,y,z)-.07*(1-sstep(.05,.25,f))
def tcrop(x,y,z,hl):
    top=sstep(.45,.7,z)
    return .0045+top*(.013+.006*nz(x,y,z))+.006*max(0,-y)*sstep(.4,.62,z)
# 5 Swept back: medium length on top combed straight back, loose, sides a little shorter
def swept_line(x,y,z):
    f=abs(math.atan2(x,-y))/math.pi
    return hairline(x,y,z)+.05*(1-sstep(.05,.3,f))-.14*sstep(.75,1,f)   # high at the forehead, longer at the nape
def swept(x,y,z,hl):
    top=sstep(.35,.75,z)
    lift=.02*max(0,-y)*sstep(.55,.72,z)*sstep(.98,.82,z)              # lifted off the forehead
    back=.012*max(0,y)*sstep(-.3,.4,z)                                  # length gathering at the back
    return .007+top*.015+lift+back+.0015*nz(x,y,z,.5)
# 6 Messy medium: 5-8 cm all over, tousled, over the tops of the ears
def messy_line(x,y,z):
    f=abs(math.atan2(x,-y))/math.pi
    return hairline(x,y,z)-.08*(1-sstep(.05,.3,f))-.16*math.exp(-((f-.53)/.1)**2)-.1*sstep(.7,1,f)
def messy(x,y,z,hl):return .02+.01*sstep(.3,.9,z)+.01*nz(x,y,z)+.006*nz(x,y,z,2.2)
# 7 Shoulder length: middle part, straight hair falling past the jaw to the top of the shoulders
def long_line(x,y,z):
    f=abs(math.atan2(x,-y))/math.pi
    return hairline(x,y,z)-.05*(1-sstep(.05,.3,f))
def longtop(x,y,z,hl):
    part=max(0,-y)*sstep(.55,.8,z)*(1-sstep(.0,.06,abs(x)))   # middle part
    return .012+.006*sstep(.3,.9,z)-.008*part+.002*nz(x,y,z,.5)
def hang_extra(z_end=-.2,flare=1.12,f0=.3):
    """hair hanging straight down from the sides and back of the head"""
    C=ctr+V((0,.004,0));bm=HB.new();NA2=40;rows=7;G=[]
    for j in range(rows+1):
        row=[]
        for i in range(NA2+1):
            a=math.pi*(f0+(2-2*f0)*i/NA2)                       # from one temple round the back to the other
            sx,sy=math.sin(a),-math.cos(a)
            z0=hairline(sx,sy,0)+.16;rr=math.sqrt(max(0,1-z0*z0));d=V((rr*sx,rr*sy,z0))   # start tucked under the top layer
            ok,loc,nor,_=HEAD.ray_cast(C+d*.4,-d,distance=.4)
            top=(loc+d*.009) if ok else C+d*.12
            t=j/rows;out=V((sx,sy,0)).normalized()
            p=top.lerp(V((top.x*flare,top.y*flare+.01,C.z+z_end)),t)+out*(.012*math.sin(t*math.pi))
            row.append(bm.verts.new(p))
        G.append(row)
    for j in range(rows):
        for i in range(NA2):bm.faces.new((G[j][i],G[j][i+1],G[j+1][i+1],G[j+1][i]))
    HB.ops.recalc_face_normals(bm,faces=bm.faces[:])
    me=bpy.data.meshes.new('hang');bm.to_mesh(me);bm.free();o=bpy.data.objects.new('hang',me);sc.collection.objects.link(o);o.data.materials.append(HM2)
    for x in sc.objects:x.select_set(x==o)
    bpy.context.view_layer.objects.active=o
    md=o.modifiers.new('d','DECIMATE');md.ratio=min(1,110/tris(o));bpy.ops.object.modifier_apply(modifier='d')
    return [o]
HM2=flat(mat('hair_2side',HAIRC));HM2.use_backface_culling=False
def build_long(name,target=260,L=.19,flare=1.1):
    """shoulder-length hair as ONE surface: each column runs from the crown down over the head, past the
    hairline and straight on down to the ends; at the face the columns stop at the hairline"""
    C=ctr+V((0,.004,0));NA,NT,NB=72,28,10;bm=HB.new();G=[]
    for i in range(NA):
        a=2*math.pi*i/NA;sx,sy=math.sin(a),-math.cos(a);f=abs(math.atan2(sx,-sy))/math.pi
        z0=long_line(sx,sy,0);hang=sstep(.24,.36,f)            # how much of this column hangs below the hairline
        col=[]
        for j in range(NT+1):                                  # over the head, crown first
            sj=1-j/NT;z=z0+(.999-z0)*sj**.85;rr=math.sqrt(max(0,1-z*z));d=V((rr*sx,rr*sy,z))
            ok,loc,nor,_=HEAD.ray_cast(C+d*.4,-d,distance=.4)
            if ok:
                E=V((.102,.12,.145));re=1/math.sqrt((d.x/E.x)**2+(d.y/E.y)**2+(d.z/E.z)**2)+.004
                if (loc-C).length>re:loc=C+d*re
            else:loc=C+d*.12
            t=longtop(d.x,d.y,d.z,0)*max(hang,sstep(0,.04,sj))
            col.append(loc+d*(t+.0012))
        base=col[-1];out=V((sx,sy,0)).normalized()
        for j in range(1,NB+1):                                # straight on down to the ends
            t=j/NB;p=V((base.x*(1+(flare-1)*t*hang),base.y*(1+(flare-1)*t*hang)+.008*t*hang,base.z-L*t*hang))+out*(.01*math.sin(t*math.pi)*hang)
            col.append(p)
        G.append([bm.verts.new(p) for p in col])
    n=len(G[0])
    for i in range(NA):
        A,B=G[i],G[(i+1)%NA]
        for j in range(n-1):bm.faces.new((A[j],B[j],B[j+1],A[j+1]))
    top=[c[0] for c in G];cv=bm.verts.new(sum((v.co for v in top),V())/len(top))
    for i in range(NA):bm.faces.new((top[(i+1)%NA],top[i],cv))
    HB.ops.remove_doubles(bm,verts=bm.verts[:],dist=.0008)   # front columns collapse onto the hairline
    HB.ops.dissolve_degenerate(bm,edges=bm.edges[:],dist=.0005)
    HB.ops.recalc_face_normals(bm,faces=bm.faces[:])
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);o.data.materials.append(HM2)
    for x in sc.objects:x.select_set(x==o)
    bpy.context.view_layer.objects.active=o
    md=o.modifiers.new('s','SMOOTH');md.factor=.5;md.iterations=2;bpy.ops.object.modifier_apply(modifier='s')
    md=o.modifiers.new('d','DECIMATE');md.ratio=min(1,target/tris(o));md.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
    for p in o.data.polygons:p.use_smooth=True
    return o
# 8 Tied back: combed back close to the head into a low ponytail at the nape
def tied(x,y,z,hl):return .006+.005*sstep(.4,.9,z)
def tail_extra():
    out=[];b0=ctr+V((0,.118,-.045))
    pts=[b0,b0+V((0,.02,-.04)),b0+V((0,.03,-.09)),b0+V((0,.03,-.14)),b0+V((0,.025,-.17))];rad=[.024,.026,.022,.016,.008]
    bm=HB.new();R=[]
    for p,r in zip(pts,rad):R.append([bm.verts.new(p+V((r*math.cos(2*math.pi*k/7),r*.8*math.sin(2*math.pi*k/7),0))) for k in range(7)])
    for a,b in zip(R,R[1:]):
        for k in range(7):bm.faces.new((a[k],a[(k+1)%7],b[(k+1)%7],b[k]))
    bm.faces.new(R[-1][::-1]);HB.ops.recalc_face_normals(bm,faces=bm.faces[:])
    me=bpy.data.meshes.new('tail');bm.to_mesh(me);bm.free();o=bpy.data.objects.new('tail',me);sc.collection.objects.link(o);o.data.materials.append(HM);out.append(o)
    bpy.ops.mesh.primitive_torus_add(major_segments=8,minor_segments=4,major_radius=.022,minor_radius=.006,location=b0+V((0,.012,-.022)));r=bpy.context.object
    r.rotation_euler=(math.radians(25),0,0);bpy.ops.object.transform_apply(rotation=True);r.data.materials.append(mat('tie','#1c1b20'));out.append(r)
    return out
# 9 Receding hairline: short, the hairline pulled back at the temples, thin at the crown
def rec_line(x,y,z):
    f=abs(math.atan2(x,-y))/math.pi
    return hairline(x,y,z)+.12*(1-sstep(.0,.2,f))+.2*math.exp(-((f-.17)/.07)**2)   # deep temples, a widow's peak between
def receding(x,y,z,hl):
    crown=math.exp(-((x/.35)**2+((y-.35)/.4)**2))*sstep(.7,.92,z)   # thin patch on the crown
    return max(.0016,.0065+.003*sstep(.5,.9,z)-.008*crown)
HAIRS3D=[('Hair_buzz','Buzz cut',buzz,170,(BUZZ,BUZZ),None),('Hair_crew','Crew cut',crew_sides,90,(BUZZ,BUZZ),crew_extra),('Hair_part','Side part',part,200,None,None),
         ('Hair_tcrop','Textured crop',tcrop,200,None,None,tcrop_line,.04),('Hair_swept','Swept back',swept,200,None,None,swept_line,.06),('Hair_messy','Messy medium',messy,220,None,None,messy_line,.03),
         ('Hair_long','Shoulder length',None,260,None,None,None,None),('Hair_tied','Tied back',tied,160,None,tail_extra,None,.08),('Hair_recede','Receding hairline',receding,180,(HM,STUB),None,rec_line,.08)]
HAIROBJ=[]
for H3 in HAIRS3D:
    nm,lab,fn,tg,mt,ex=H3[:6];hlx=H3[6] if len(H3)>6 else None;eg=H3[7] if len(H3)>7 else .1
    o=build_long(nm,tg) if nm=='Hair_long' else build_hair(nm,fn,tg,mt,ex,hlx,eg);HAIROBJ.append(o);print('HAIR',nm,tris(o))
for o in HAIROBJ[1:]:o.hide_render=True
