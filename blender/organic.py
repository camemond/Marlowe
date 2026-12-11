import bpy, bmesh, math, json, os, sys
from mathutils import Vector, Quaternion, kdtree
OUT='/home/claude/work/blender/org/';os.makedirs(OUT,exist_ok=True)
STY=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'natural'
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def lin(h):
    h=h.lstrip('#');return tuple(((int(h[i:i+2],16)/255)/12.92 if int(h[i:i+2],16)/255<=.04045 else (((int(h[i:i+2],16)/255)+.055)/1.055)**2.4) for i in (0,2,4))+(1,)
COL={'skin':'#c99a76','hair':'#a8452f','hood':'#556040','hood2':'#47512f','jeans':'#34425e','jeans2':'#2c3852','shoe':'#e8e4dc','sole':'#a9a59e','eye':'#1a1412','lip':'#a06a58','cord':'#c8c2b4','brow':'#7a3020'}
MAT={}
for k,h in COL.items():
    m=bpy.data.materials.new(k);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=lin(h);b.inputs['Roughness'].default_value=.85;MAT[k]=m
V=Vector
# ---- pose: relaxed, weight on the right leg, elbows soft, head turned a touch ----
K=1.0 if STY=='natural' else 1.0
HK=1.0 if STY=='natural' else 1.18   # head size
HD=1.0 if STY=='natural' else 1.2    # hands
J={ 'pelvis':V((0,0,.98)),'waist':V((0,.005,1.1)),'chest':V((0,.0,1.3)),'neck':V((0,.015,1.5)),'head':V((.0,-.005,1.67)),
    'hipR':V((-.1,0,.93)),'kneeR':V((-.11,-.01,.52)),'ankR':V((-.115,.02,.1)),'toeR':V((-.12,-.12,.04)),
    'hipL':V((.1,0,.95)),'kneeL':V((.135,-.05,.53)),'ankL':V((.16,.03,.1)),'toeL':V((.19,-.09,.04)),
    'shR':V((-.2,.01,1.42)),'elR':V((-.27,.03,1.13)),'wrR':V((-.29,-.04,.87)),'hdR':V((-.3,-.05,.79)),
    'shL':V((.2,.01,1.42)),'elL':V((.27,.04,1.13)),'wrL':V((.285,-.02,.88)),'hdL':V((.295,-.03,.8))}
SEG=[] # (a,b,r0,r1,label)
def seg(a,b,r0,r1,lab,step=.35):SEG.append((V(a),V(b),r0,r1,lab))
P=J
# legs (jeans), feet (shoes)
for s in 'RL':
    seg(P['hip'+s],P['knee'+s],.088,.068,'jeans');seg(P['knee'+s],P['ank'+s],.066,.05,'jeans')
    a=P['ank'+s];t=P['toe'+s];seg(a+V((0,.04,-.035)),t+V((0,-.02,-.005)),.058,.052,'shoe')
# torso: stacked ellipsoids handled as segments with extra width via pairs
for x in (-.075,.075):
    seg(P['pelvis']+V((x,0,0)),P['waist']+V((x*1.05,0,0)),.11,.115,'hood' if True else 'jeans')
    seg(P['waist']+V((x*1.05,0,0)),P['chest']+V((x*1.2,0,0)),.115,.125,'hood')
    seg(P['chest']+V((x*1.2,0,0)),P['neck']+V((x*.6,.01,-.06)),.125,.09,'hood')
seg(P['pelvis']+V((0,0,-.04)),P['pelvis']+V((0,0,.0)),.14,.14,'jeans')
# hood bunched round the back of the neck
for i in range(7):
    a=math.pi*(.1+.8*i/6);seg(P['neck']+V((math.cos(a)*.1,math.sin(a)*.07+.02,-.02)),P['neck']+V((math.cos(a)*.1,math.sin(a)*.08+.03,.05)),.05,.045,'hood')
seg(P['neck']+V((0,.0,-.04)),P['head']+V((0,.01,-.08)),.055,.055,'skin')
# arms
for s in 'RL':
    seg(P['sh'+s],P['el'+s],.07,.06,'hood');seg(P['el'+s],P['wr'+s],.058,.05,'hood')
    seg(P['wr'+s],P['hd'+s],.04*HD,.042*HD,'skin')
    seg(P['hd'+s],P['hd'+s]+V((0,-.01,-.06*HD)),.038*HD,.03*HD,'skin')          # fingers curled
    sx=1 if s=='L' else -1
    seg(P['wr'+s]+V((-.02*sx,-.04,-.02)),P['wr'+s]+V((-.025*sx,-.065,-.07*HD)),.018*HD,.015*HD,'skin')  # thumb
# head: cranium, jaw, chin, nose, ears
H=P['head']
def hs(v):return H+(v)*HK
seg(hs(V((0,.012,.0))),hs(V((0,.01,.09))),.118,.112,'skin')
seg(hs(V((0,-.025,-.06))),hs(V((0,-.01,.0))),.085,.105,'skin')
seg(hs(V((0,-.07,-.075))),hs(V((0,-.06,-.07))),.042,.042,'skin')
seg(hs(V((0,-.115,.0))),hs(V((0,-.125,-.03))),.016,.02,'skin')
for x in(-1,1):seg(hs(V((x*.112,.015,.0))),hs(V((x*.12,.02,.03))),.022,.018,'skin')
# hair crop: cap over the top and back, fringe forward
seg(hs(V((0,.02,.06))),hs(V((0,.03,.1))),.122,.11,'hair')
seg(hs(V((0,.06,.0))),hs(V((0,.05,.06))),.112,.115,'hair')
for x in(-.05,0,.05):seg(hs(V((x,-.05,.1))),hs(V((x*1.1,-.075,.085))),.04,.03,'hair')
# ---- metaballs ----
mb=bpy.data.metaballs.new('mb');mb.resolution=.008;mb.render_resolution=.008;mb.threshold=.6
mo=bpy.data.objects.new('mbo',mb);sc.collection.objects.link(mo)
for a,b,r0,r1,lab in SEG:
    L=(b-a).length;n=max(1,int(L/(min(r0,r1)*.6)))
    for i in range(n+1):
        f=i/n;p=a.lerp(b,f);r=r0+(r1-r0)*f
        e=mb.elements.new();e.type='BALL';e.co=p;e.radius=r*1.55;e.stiffness=4.0
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(mo.evaluated_get(dg))
body=bpy.data.objects.new('body',me);sc.collection.objects.link(body);bpy.data.objects.remove(mo)
print('RAW',len(me.polygons))
bpy.context.view_layer.objects.active=body;body.select_set(True)
body.data.remesh_voxel_size=.007;bpy.ops.object.voxel_remesh()
m=body.modifiers.new('sm','SMOOTH');m.factor=.5;m.iterations=4;bpy.ops.object.modifier_apply(modifier='sm')
print('REM',len(body.data.polygons))
# ---- extras (separate small meshes): eyes, brows, mouth, drawstrings ----
def ell(c,sz,lab,rot=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=10,ring_count=6,location=c);o=bpy.context.object;o.scale=sz
    if rot:o.rotation_euler=rot
    bpy.ops.object.transform_apply(scale=True,rotation=True);o.data.materials.append(MAT[lab]);return o
EX=[]
def surf(x,z):
    ok,loc,nor,i=body.ray_cast(V((x,-1,z)),V((0,1,0)));return loc if ok else V((x,-.1,z))
for x in(-1,1):
    p=hs(V((x*.042,0,.012)));q=surf(p.x,p.z);EX.append(ell(q+V((0,.004,0)),(.014*HK,.007,.011*HK),'eye'))
    p=hs(V((x*.045,0,.042)));q=surf(p.x,p.z);EX.append(ell(q+V((0,.002,0)),(.026*HK,.008,.007*HK),'brow',(0,math.radians(-8*x),0)))
    p=P['chest']+V((x*.035,0,.0));q=surf(p.x,p.z);EX.append(ell(q+V((0,-.002,0)),(.006,.006,.055),'cord'))
p=hs(V((0,0,-.05)));q=surf(p.x,p.z);EX.append(ell(q+V((0,.003,0)),(.022*HK,.006,.005*HK),'lip'))
# ---- colour the body by nearest segment, plus bands (cuffs, pocket, soles, waistband) ----
LABS=list(COL);
for k in LABS:body.data.materials.append(MAT[k])
idx={k:i for i,k in enumerate(LABS)}
def dseg(p,a,b,r0,r1):
    ab=b-a;t=max(0,min(1,(p-a).dot(ab)/max(ab.length_squared,1e-9)));return (p-(a+ab*t)).length-(r0+(r1-r0)*t)
for f in body.data.polygons:
    p=f.center;best=min(SEG,key=lambda s:dseg(p,*s[:4]));lab=best[4]
    hz=H.z-((p.y-H.y)/.12)*.075*HK  # hairline: high at the front, low at the back
    if lab in('skin','hair') and ((p-H).length<.2*HK or p.z>H.z+.05*HK):lab='hair' if p.z>hz+.045*HK else 'skin'
    if lab in('hood','jeans') and abs(p.x)<.25 and .85<p.z<1.45:lab='jeans' if p.z<.925 else 'hood'
    if lab=='hood':
        if any(abs(p.z-(P['wr'+s].z+.03))<.03 and (p.xy-P['wr'+s].xy).length<.09 for s in 'RL'):lab='hood2'
        elif .93<p.z<.99 and abs(p.x)<.24:lab='hood2'
        elif 1.0<p.z<1.16 and p.y<-.08 and abs(p.x)<.13-(p.z-1.0)*.25:lab='hood2'
    if lab=='jeans' and p.z<.16:lab='jeans2'
    if lab=='shoe' and p.z<.025:lab='sole'
    f.material_index=idx[lab]
objs=[body]+EX
bpy.ops.object.select_all(action='DESELECT')
for o in objs:o.select_set(True)
bpy.context.view_layer.objects.active=body;bpy.ops.object.join();hero=body;hero.name='Marlowe_player'
mz=min(v.co.z for v in hero.data.vertices)
for v in hero.data.vertices:v.co.z-=mz
hero.data.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT+'hi_%s.blend'%STY)
print('HI',sum(len(p.vertices)-2 for p in hero.data.polygons))
