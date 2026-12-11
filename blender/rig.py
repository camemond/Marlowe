# Marlowe player in T-pose with a skeleton, then posed relaxed. Weights are painted by distance to each bone,
# limited per piece (head -> neck/head, hands -> hand/forearm, jeans -> hips/legs, hoodie -> spine/arms).
import math,os
os.environ['POSE']='T'
HSRC=open('/home/claude/work/blender/heads.py').read()
exec(HSRC[:HSRC.index("# light, camera")])
P=dict(HEADS[1]);P['mouth']='flat';k=P['k'];ctr=V((0,-.005,1.548+P['s'][2]*k*.98-.055))
HEAD=make_head(P,ctr);HEAD.name='Head'
# ---- sneakers: a lofted shoe per foot, 6 sides x 5 sections; the lower band is the sole ----
SH1=mat('shoe','#e8e4dc');SH2=mat('sole','#8e8a84');SH3=mat('laces','#c9c4ba')
def shoe(s):
    a=J['ank'+s];x0=a.x;import bmesh as B;bm=B.new()
    # (y offset from the ankle, half width, sole top, upper top)
    SEC=[(.075,.036,.022,.1),(.03,.042,.02,.115),(-.05,.045,.02,.08),(-.12,.047,.02,.06),(-.175,.036,.018,.038)]
    R=[]
    for dy,w,st,ut in SEC:
        y=a.y+dy;R.append([bm.verts.new(p) for p in((x0-w,y,0),(x0+w,y,0),(x0+w*1.04,y,st),(x0+w*.8,y,ut),(x0-w*.8,y,ut),(x0-w*1.04,y,st))])
    for r0,r1 in zip(R,R[1:]):
        for i in range(6):
            f=bm.faces.new((r0[i],r0[(i+1)%6],r1[(i+1)%6],r1[i]))
            f.material_index=1 if i in(0,1,5) else (2 if i==3 and r0 is R[1] or i==3 and r0 is R[2] else 0)
    for r,rev in((R[0],False),(R[-1],True)):
        f=bm.faces.new(r[::-1] if rev else r);f.material_index=0
    B.ops.triangulate(bm,faces=bm.faces[:]);B.ops.recalc_face_normals(bm,faces=bm.faces[:])
    me=bpy.data.meshes.new('shoe'+s);bm.to_mesh(me);bm.free();o=bpy.data.objects.new('shoe'+s,me);sc.collection.objects.link(o)
    for m in(SH1,SH2,SH3):o.data.materials.append(m)
    for p in me.polygons:p.use_smooth=True
    return o
SHOES=join('Shoes',[shoe('L'),shoe('R')])
for x in sc.objects:x.select_set(x==SHOES)
bpy.context.view_layer.objects.active=SHOES
try:bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
except Exception as e:print('sba',e)
for o in(TOP,BOT,HANDS,HEAD,SHOES):o.select_set(False)
print('TRIS head',tris(HEAD),'hands',tris(HANDS),'top',tris(TOP),'bot',tris(BOT),'shoes',tris(SHOES),'all',sum(tris(o) for o in(HEAD,HANDS,TOP,BOT,SHOES)))
exec(open('/home/claude/work/blender/hair.py').read())
exec(open('/home/claude/work/blender/facial.py').read())
# ---- skeleton ----
arm=bpy.data.armatures.new('Rig');rig=bpy.data.objects.new('Marlowe_rig',arm);sc.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
BN={}
def bone(n,h,t,par=None,conn=False):
    b=arm.edit_bones.new(n);b.head=h;b.tail=t;b.roll=0
    if par:b.parent=arm.edit_bones[par];b.use_connect=conn
    BN[n]=(V(h),V(t));return b
bone('hips',(0,0,.95),(0,0,1.1));bone('spine',(0,0,1.1),(0,0,1.3),'hips',True);bone('chest',(0,0,1.3),(0,.01,1.47),'spine',True)
bone('neck',(0,.01,1.47),(0,0,ctr.z-.1),'chest',True);bone('head',(0,0,ctr.z-.1),(0,0,ctr.z+.16),'neck',True)
for s,x in(('L',1),('R',-1)):
    bone('shoulder.'+s,(x*.04,.01,1.43),tuple(J['sh'+s]),'chest')
    bone('upper_arm.'+s,tuple(J['sh'+s]),tuple(J['el'+s]),'shoulder.'+s,True)
    bone('forearm.'+s,tuple(J['el'+s]),tuple(J['wr'+s]),'upper_arm.'+s,True)
    bone('hand.'+s,tuple(J['wr'+s]),tuple(J['wr'+s]+V((x*.12,0,0))),'forearm.'+s,True)
    bone('thigh.'+s,tuple(J['hip'+s]),tuple(J['knee'+s]),'hips')
    bone('shin.'+s,tuple(J['knee'+s]),tuple(J['ank'+s]),'thigh.'+s,True)
    bone('foot.'+s,tuple(J['ank'+s]),tuple(J['ank'+s]+V((0,-.13,-.06))),'shin.'+s,True)
bpy.ops.object.mode_set(mode='OBJECT')
# ---- weights ----
def dseg(p,a,b):
    ab=b-a;t=max(0,min(1,(p-a).dot(ab)/ab.length_squared));return (p-(a+ab*t)).length
ALLOW={**{h.name:['head'] for h in HAIROBJ+BEARDOBJ},'Shoes':['foot.L','foot.R'],'Head':['neck','head'],'Hands':['forearm.L','hand.L','forearm.R','hand.R'],
       'Bottom_jeans':['hips','thigh.L','shin.L','thigh.R','shin.R','foot.L','foot.R'],
       'Top_hoodie':['hips','spine','chest','neck','shoulder.L','upper_arm.L','forearm.L','shoulder.R','upper_arm.R','forearm.R']}
for o in(HEAD,HANDS,BOT,TOP,SHOES,*HAIROBJ,*BEARDOBJ):
    names=ALLOW[o.name];G={n:o.vertex_groups.new(name=n) for n in names}
    for v in o.data.vertices:
        p=v.co;ws=[]
        for n in names:
            if o.name in('Hands','Shoes') and (n[-1]=='L')!=(p.x>0):continue
            if o.name in('Bottom_jeans','Top_hoodie') and n[-2:] in('.L','.R') and (n[-1]=='L')!=(p.x>0):continue
            d=dseg(p,*BN[n]);ws.append((1/(d+.015)**4,n))
        ws.sort(reverse=True);ws=ws[:3];t=sum(w for w,_ in ws)
        for w,n in ws:
            if w/t>.02:G[n].add([v.index],w/t,'REPLACE')
    md=o.modifiers.new('rig','ARMATURE');md.object=rig;o.parent=rig
# ---- poses ----
from mathutils import Quaternion as Q, Matrix
def rot(bn,axis,deg):
    pb=rig.pose.bones[bn];pb.rotation_mode='QUATERNION';M=rig.data.bones[bn].matrix_local.to_3x3()
    Rw=Q(axis,math.radians(deg)).to_matrix();pb.rotation_quaternion=(M.inverted()@Rw@M).to_quaternion()
def relaxed():
    for s,x in(('L',1),('R',-1)):
        rot('upper_arm.'+s,(0,1,0),70*x);   # Cam, 11 Dec: 78 -> 70, arms a little out so the elbows no longer sink into the sides (standing pose only)
        rot('forearm.'+s,(0,0,1),-14*x);rot('hand.'+s,(1,0,0),8)
        rot('shoulder.'+s,(0,1,0),6*x)
    rot('thigh.L',(1,0,0),-6);rot('shin.L',(1,0,0),11);rot('foot.L',(1,0,0),-5)
    rot('thigh.R',(1,0,0),2);rot('hips',(0,1,0),-2);rot('chest',(0,1,0),2);rot('head',(0,0,1),-5)
# ---- animation: walk (swagger, confident) and jog (casual, athletic). In place; the game moves the character ----
from mathutils import Euler
def RX(d):return Matrix.Rotation(math.radians(d),3,'X')
def RY(d):return Matrix.Rotation(math.radians(d),3,'Y')
def RZ(d):return Matrix.Rotation(math.radians(d),3,'Z')
def setR(bn,R):
    pb=rig.pose.bones[bn];pb.rotation_mode='QUATERNION';M=rig.data.bones[bn].matrix_local.to_3x3()
    pb.rotation_quaternion=(M.inverted()@R@M).to_quaternion()
def setL(bn,w):
    pb=rig.pose.bones[bn];M=rig.data.bones[bn].matrix_local.to_3x3();pb.location=M.inverted()@V(w)
def cycle(p,kind):
    sn,cs=math.sin,math.cos
    W=kind=='walk'
    for s,ph,x in(('L',p,1),('R',p+math.pi,-1)):
        if W:th=-24*sn(ph)-2;kn=6+38*max(0,cs(ph))**1.6;ft=-.55*(th+kn)*.5+6*max(0,-cs(ph))*sn(ph)
        else:th=-32*sn(ph)-10;kn=24+68*max(0,cs(ph))**1.2;ft=-.45*(th+kn)*.5
        setR('thigh.'+s,RX(th));setR('shin.'+s,RX(kn));setR('foot.'+s,RX(ft))
        # arms swing against the legs
        if W:
            sw=26*sn(ph);down=80*x;fb=-(16+10*max(0,-sn(ph)))*x;across=Matrix.Identity(3)
        else:
            fwd=max(0,-sn(ph));sw=34*sn(ph) if sn(ph)<0 else 22*sn(ph)   # bigger swing forward than back
            lag=max(0,-sn(ph-.55))                                       # the forearm follows a beat behind: looser arms
            down=76*x;fb=-(62+38*lag)*x                                  # hand comes up high on the forward swing
            across=RZ(-24*x*fwd)                                         # and in toward the middle of the body
        setR('upper_arm.'+s,across@RX(sw)@RY(down));setR('forearm.'+s,RZ(fb));setR('hand.'+s,RX(8) if W else RX(10+8*max(0,sn(ph-.9))))
        setR('shoulder.'+s,RY(6*x)@RX(2*sn(ph)*(1.5 if W else 2)))
    if W:
        setR('hips',Matrix.Identity(3));setL('hips',(0,0,.014*cs(2*p)))   # no side-to-side sway or twist at all
        setR('spine',RX(2));setR('chest',RX(0))
        setR('neck',Matrix.Identity(3));setR('head',RX(-5))
    else:
        setR('hips',RZ(3*sn(p)));setL('hips',(0,0,-.035+.03*cs(2*p)))
        setR('spine',RX(7)@RZ(-2*sn(p)));setR('chest',RX(3)@RZ(-3*sn(p)))
        setR('neck',RX(-4)@RZ(1.5*sn(p)));setR('head',RX(-4)@RZ(1*sn(p)))
def make_action(name,kind,N):
    tpose()
    for pb in rig.pose.bones:pb.location=(0,0,0)
    act=bpy.data.actions.new(name);rig.animation_data.action=act
    for f in range(N+1):
        cycle(2*math.pi*f/N,kind)
        for pb in rig.pose.bones:
            pb.keyframe_insert('rotation_quaternion',frame=f+1)
            if pb.name=='hips':pb.keyframe_insert('location',frame=f+1)
    tr=rig.animation_data.nla_tracks.new();tr.name=name;tr.strips.new(name,1,act);rig.animation_data.action=None
    return act
def tpose():
    for pb in rig.pose.bones:pb.rotation_mode='QUATERNION';pb.rotation_quaternion=(1,0,0,0)
# ---- render ----
exec(HSRC[HSRC.index("# light, camera"):HSRC.index("HD=[]")])
def sh(name,c,s_,a,res,el):shoot(OUT+name+'.png',c,s_,a,res,el)
tpose();bpy.context.view_layer.update()
for a in(0,35):sh('rig_t_%d'%a,V((0,0,.98)),2.0,a,(720,720),86)
# skeleton picture: bones as thin sticks over a faded body
sticks=[]
for n,(h,t) in BN.items():
    L=(t-h).length;bpy.ops.mesh.primitive_cone_add(vertices=6,radius1=.022,radius2=.006,depth=L,location=(h+t)/2)
    o=bpy.context.object;o.rotation_mode='QUATERNION';o.rotation_quaternion=V((0,0,1)).rotation_difference((t-h).normalized());o.data.materials.append(mat('bone','#f0a030'));sticks.append(o)
for m in bpy.data.materials:
    if m.name in('bone','floor'):continue
    b=m.node_tree.nodes['Principled BSDF'];b.inputs['Alpha'].default_value=.22
sh('rig_bones',V((0,0,.98)),2.0,0,(720,720),88)
for o in sticks:bpy.data.objects.remove(o)
for m in bpy.data.materials:
    if m.use_nodes:m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=1
relaxed();bpy.context.view_layer.update()
for a in(0,35,90,180):sh('rig_r_%d'%a,V((0,0,.95)),2.05,a,(420,720),84)
sh('rig_r_hand',J['wrL']*0+V((.3,0,.82)),.42,40,(420,420),80)
for a in(0,40,140,180):sh('rig_hood_%d'%a,V((0,.02,1.45)),.7,a,(420,420),70)
for a in(30,150):sh('rig_thumb_%d'%a,V((.3,-.02,.8)),.3,a,(420,420),80)
for o in HAIROBJ:o.hide_render=True
for bi,b in enumerate(BEARDOBJ):
    for o in BEARDOBJ:o.hide_render=o is not b
    for a in(0,30,90):sh('beard_%d_%d'%(bi,a),V((0,-.03,ctr.z-.06)),.3,a,(360,360),86)
for o in BEARDOBJ:o.hide_render=True
for o in HAIROBJ:o.hide_render=o is not HAIROBJ[0]
for hi,h in enumerate(HAIROBJ):
    if True:continue
    for o in HAIROBJ:o.hide_render=o is not h
    for a in(20,-30,90,160):sh('hair_%d_%d'%(hi,a),V((0,-.005,ctr.z-.015)),.42,a,(360,360),78)
for o in HAIROBJ:o.hide_render=o is not HAIROBJ[0]
for a in(25,90,200):sh('rig_shoe_%d'%a,V((.06,-.03,.07)),.5,a,(420,300),70)
hd=HEAD.matrix_world
for a in(15,90):sh('rig_head_%d'%a,V((0,-.02,ctr.z-.04)),.45,a,(420,420),87)
bpy.data.objects.remove(fl)
# walk and jog cycles: render a strip of frames, then store them as actions
for kind,N in(('walk',26),('jog',18)):
    tpose()
    for pb in rig.pose.bones:pb.location=(0,0,0)
    for i in range(6):
        cycle(2*math.pi*i/6,kind);bpy.context.view_layer.update()
        sh('anim_%s_%d'%(kind,i),V((0,0,.95)),2.1,62,(300,560),84)
        sh('animf_%s_%d'%(kind,i),V((0,0,.95)),2.1,0,(300,560),84)
tpose()
for pb in rig.pose.bones:pb.location=(0,0,0)
# relaxed pose stored as a one-frame action so the game can apply it
relaxed();bpy.context.view_layer.update()
rig.animation_data_create();act=bpy.data.actions.new('Relaxed');rig.animation_data.action=act
for pb in rig.pose.bones:pb.keyframe_insert('rotation_quaternion',frame=1)
tr=rig.animation_data.nla_tracks.new();tr.name='Relaxed';tr.strips.new('Relaxed',1,act);rig.animation_data.action=None
make_action('Walk','walk',26);make_action('Jog','jog',18)
for x in sc.objects:x.select_set(x in(HEAD,HANDS,TOP,BOT,SHOES,rig,*HAIROBJ,*BEARDOBJ))
bpy.context.scene.render.fps=24
bpy.ops.export_scene.gltf(filepath=OUT+'Marlowe player relaxed.glb',use_selection=True,export_animations=True,export_animation_mode='NLA_TRACKS')
rig.animation_data.action=None
tpose();bpy.ops.wm.save_as_mainfile(filepath=OUT+'Marlowe player rigged.blend')
for x in sc.objects:x.select_set(x in(HEAD,HANDS,TOP,BOT,SHOES,rig,*HAIROBJ,*BEARDOBJ))
bpy.ops.export_scene.gltf(filepath=OUT+'Marlowe player rigged.glb',use_selection=True)
