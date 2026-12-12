# FINAL (Cam approved 12 Dec 2026: "looks right"). Do not change this welding animation unless Cam asks.
# Marlowe: welding at Sal's bench (Fabrication). Adds two actions to the player rig, keyed with bpy, in place:
#   WeldStart (26 f, once): hands come up to the work, head lifts and nods to flip the hood down.
#   WeldLoop (48 f loop): torch runs a short bead along the seam with a small weave, lifts off and goes back.
# Source blend = the fishing blend ("fish final.py" export). Relaxed, Walk, Jog, Punch, Throw and the four fishing actions are kept untouched.
# Usage: python3 -I weld.py <fishing blend> <outdir> export|test|props
import bpy,sys,math
from mathutils import Vector as V, Matrix, Quaternion as Q
SRC,OUT,MODE=sys.argv[-3],sys.argv[-2],sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=SRC)
sc=bpy.context.scene;rig=bpy.data.objects['Marlowe_rig'];BD=rig.data.bones
ORDER=['hips','spine','chest','neck','head']+[b+s for s in('.L','.R') for b in('shoulder','upper_arm','forearm','hand','thigh','shin','foot')]
def RX(d):return Matrix.Rotation(math.radians(d),3,'X')
def RZ(d):return Matrix.Rotation(math.radians(d),3,'Z')
I3=Matrix.Identity(3)
def rest_dir(n):b=BD[n];return (b.tail_local-b.head_local).normalized()
def blen(n):b=BD[n];return (b.tail_local-b.head_local).length
def aim(n,d,roll=0):
    d=V(d).normalized();G=rest_dir(n).rotation_difference(d).to_matrix()
    return Q(d,math.radians(roll)).to_matrix()@G
def lerp(a,b,t):
    if isinstance(a,(int,float)):return a+(b-a)*t
    return type(a)(lerp(x,y,t) for x,y in zip(a,b))
def ik(S,T,l1,l2,pole):
    S=V(S);T=V(T);d=min((T-S).length,l1+l2-1e-3);u=(T-S).normalized();a=(l1*l1-l2*l2+d*d)/(2*d);h=math.sqrt(max(0,l1*l1-a*a))
    pole=V(pole);w=(pole-u*pole.dot(u)).normalized();return S+u*a+w*h,S+u*d
ROD=V((1,.8,0)).normalized()  # torch axis in the right hand bone frame: out of the fist on the thumb side (same grip as the approved fishing rod)
def solve(p):
    G,q,pos={},{},{}
    def put(n,Gn):
        b=BD[n];par=b.parent.name if b.parent else None;Gp=G[par] if par else I3
        Mr=b.matrix_local.to_3x3();q[n]=(Mr.inverted()@Gp.inverted()@Gn@Mr).to_quaternion();G[n]=Gn
    rel={'hips':RZ(p['hip'][0])@RX(p['hip'][1]),'spine':RZ(p['spine'][0])@RX(p['spine'][1]),'chest':RZ(p['chest'][0])@RX(p['chest'][1]),
         'neck':RZ(p['neck'][0])@RX(p['neck'][1]),'head':RZ(p['head'][0])@RX(p['head'][1]),'shoulder.L':RZ(p['sh'][0]),'shoulder.R':RZ(p['sh'][1])}
    for n in ORDER:
        b=BD[n];par=b.parent.name if b.parent else None;Gp=G[par] if par else I3
        pos[n]=b.head_local+V((0,p.get('dy',0),p['dz'])) if not par else pos[par]+Gp@(b.head_local-BD[par].head_local)
        s=n[-2:];S=s[-1];base=n[:-2]
        if base in('shin','foot','forearm','hand'):continue
        if base=='thigh':
            T=V(p['ank'+S]);Hh=pos[n];K,F=ik(Hh,T,blen(n),blen('shin'+s),(.2 if s=='.L' else -.2,-1,0))
            put(n,aim(n,K-Hh));pos['shin'+s]=K;put('shin'+s,aim('shin'+s,F-K));pos['foot'+s]=F
            put('foot'+s,RZ(p['turn'+S])@RX(p['pitch'+S]));continue
        if base=='upper_arm':
            m=1 if s=='.L' else -1;roll=p['roll'+S]*m;Sh=pos[n]
            K,F=ik(Sh,p['tgt'+S],blen(n),blen('forearm'+s),p['pole'+S])
            put(n,aim(n,K-Sh,roll*.4));pos['forearm'+s]=K;put('forearm'+s,aim('forearm'+s,F-K,roll));pos['hand'+s]=F
            hn='hand'+s;hd=(F-K).normalized()
            if 'bend'+S in p:hd=(hd+V(p['bend'+S])).normalized()
            put(hn,aim(hn,hd,roll))
            if s=='.R' and p.get('rw',0)>0:  # turn the forearm (twist) and then the wrist so the rod points where the pose says
                D=V(p['rod']).normalized();ax=(F-K).normalized()
                cur=(G[hn]@BD[hn].matrix_local.to_3x3()@ROD).normalized()
                a=(cur-ax*cur.dot(ax));b=(D-ax*D.dot(ax))
                if a.length>1e-4 and b.length>1e-4:
                    ang=a.angle(b)*(1 if a.cross(b).dot(ax)>0 else -1)*p['rw'];TW=Q(ax,ang).to_matrix()
                    put('forearm'+s,TW@G['forearm'+s]);put(hn,TW@G[hn])
                G0=G[hn];cur=(G0@BD[hn].matrix_local.to_3x3()@ROD).normalized()
                put(hn,Q((1,0,0,0)).slerp(cur.rotation_difference(V(p['rod']).normalized()),p['rw']).to_matrix()@G0)
            continue
        put(n,Gp@rel.get(n,I3))
    G['_']=None
    return q,pos,G
def rodinfo(p):
    q,pos,G=solve(p);hn='hand.R';Mr=BD[hn].matrix_local.to_3x3()
    rd=(G[hn]@Mr@ROD).normalized();hb=(G[hn]@Mr@V((0,1,0))).normalized();fb=(pos['hand.R']-pos['forearm.R']).normalized()
    grip=pos['hand.R']+hb*blen(hn)*.55
    return grip,rd,math.degrees(hb.angle(fb))

TL=.22   # grip to nozzle tip along the torch
def tipinfo(p):
    g,rd,wb=rodinfo(p);return g+rd*TL,rd,wb
def fix(p):
    # move the right wrist target until the nozzle tip sits where the pose says (the wrist solve changes with the target)
    p=dict(p)
    if 'tip' not in p:return p
    for _ in range(8):
        t,_r,_w=tipinfo(p);e=V(p['tip'])-t
        p['tgtR']=tuple(V(p['tgtR'])+e)
        if e.length<1e-4:break
    return p
LANK=(.13,-.10,.1);RANK=(-.14,.10,.1)
def P(base,**k):d=dict(base);d.update(k);return d
BODY=dict(dy=0,dz=-.02,hip=(-4,0),spine=(0,2),chest=(0,0),neck=(2,0),head=(2,-3),sh=(0,0),
    ankL=(.12,-.11,.1),turnL=-2,pitchL=0,ankR=(-.13,.13,.1),turnR=-14,pitchR=0,rollL=0,rollR=0,rw=0,rod=(0,-.6,-.8))
START=P(BODY,bendL=(0,0,0),tgtL=(.29,-.12,.92),poleL=(.3,.6,0),tgtR=(-.29,-.12,.92),poleR=(-.3,.6,0))
# The bench top is at z .86 with its front edge 0.30 m in front of him; the seam runs left-right at y -.48.
SEAMY,SEAMZ=-.48,.868
TORCH=(.20,-.48,-.85)       # torch points forward and down at the seam, leaning a little toward the travel
# welding stance: feet a bit wider, knees soft, hips back a touch, leaning over the work and looking down at it;
# right elbow tucked in by his side, left hand flat on the bench steadying him just left of the work
WB=P(BODY,dy=.02,dz=-.045,hip=(-2,3),spine=(0,9),chest=(-3,7),neck=(0,9),head=(2,16),sh=(0,0),
    ankL=LANK,turnL=-6,ankR=RANK,turnR=-12,
    rw=1,rod=TORCH,tgtR=(-.12,-.32,1.06),poleR=(-.6,.5,-.6),rollR=-20,
    tgtL=(.15,-.40,.905),poleL=(.7,.4,-.5),rollL=10,bendL=(-.1,-.4,-.35))
def W(x,lift=0,**k):return P(WB,tip=(x,SEAMY,SEAMZ+.012+lift),**k)
X0,X1=-.02,.07
# ---- WeldStart: from relaxed, bring the torch to the start of the seam, then the welder's nod: chin up, sharp nod down (hood drops)
S1=P(START)
S2=W(X0,.05,head=(4,10),neck=(2,6),spine=(0,6),chest=(-2,5))         # hands up, torch near the work, hood still up, looking down
S3=W(X0,.03,head=(3,-2),neck=(1,2))                                  # chin comes up
S4=W(X0,.02,head=(2,22),neck=(0,11))                                 # quick nod down: the hood falls closed here
S5=W(X0,0)
WELDSTART=[(1,S1),(10,S2),(15,S3),(18,S4),(22,P(S5,head=(2,14))),(26,S5)]
WELDSTART_E={10:'io',15:'io',18:'in',22:'out',26:'io'}
# ---- WeldLoop: the bead runs from X0 to X1 over frames 1-38 with a small side-to-side weave (the page turns the arc on
# for frames 1-38). Then the torch lifts 3 cm and goes back to X0 for the next pass. Body breathes, head follows the puddle.
LOOP=[]
for f in range(1,39,3):
    u=(f-1)/37;x=X0+(X1-X0)*u;wv=.004*math.sin(u*math.pi*2*6)
    k=W(x,0,head=(2+4*u,14+math.sin(u*math.pi)*1.5),dz=-.045-.004*math.sin(u*math.pi*2))
    k['tip']=(x,SEAMY+wv,SEAMZ+.012);LOOP.append((f,k))
LOOP.append((38,W(X1,0,head=(6,14))))
LOOP.append((41,W(X1,.03,head=(6,13))))
LOOP.append((45,W((X0+X1)/2,.035,head=(3,13))))
LOOP.append((48,W(X0,0)))
# drop duplicate frames (38 twice) keeping the last
seen={};[seen.__setitem__(f,k) for f,k in LOOP];LOOP=sorted(seen.items())
WELDLOOP=LOOP
WELDLOOP_E={f:'io' for f,_ in LOOP};WELDLOOP_E.update({f:'lin' for f,_ in LOOP if f<=38})
CLIPS=[('WeldStart',WELDSTART,WELDSTART_E),('WeldLoop',WELDLOOP,WELDLOOP_E)]
def ease(t,k):return t if k=='lin' else (1-(1-t)**3 if k=='out' else (t*t if k=='in' else t*t*(3-2*t)))
def at(keys,E,fr):
    for (f0,a),(f1,b) in zip(keys,keys[1:]):
        if f0<=fr<=f1:
            t=ease((fr-f0)/(f1-f0),E[f1])
            return {k:(V(a[k]).normalized().lerp(V(b[k]).normalized(),t) if k in('rod','poleL','poleR') else lerp(a[k],b[k],t)) for k in a}
GRIP=(1.06,.8,1.06)
def apply(p):
    q,pos,G=solve(p)
    for n in ORDER:
        pb=rig.pose.bones[n];pb.rotation_mode='QUATERNION';pb.rotation_quaternion=q[n];pb.location=(0,0,0)
        if n in('hand.R','hand.L'):pb.scale=GRIP if n=='hand.R' else (1,1,1)  # torch hand closed, left hand open and flat on the bench
    M=BD['hips'].matrix_local.to_3x3();rig.pose.bones['hips'].location=M.inverted()@V((0,p.get('dy',0),p['dz']))

for name,keys,E in CLIPS:
    keys[:]=[(f,fix(k)) for f,k in keys]
rig.animation_data_create();ACTS={}
for name,keys,E in CLIPS:
    for f,k in keys:
        t,rd,wb=tipinfo(k);q,pos,_=solve(k)
        print(name,f,'tip',tuple(round(c,3) for c in t),'wristbend',round(wb),'elbowR',tuple(round(c,2) for c in pos['forearm.R']),'handL',tuple(round(c,2) for c in pos['hand.L']),'head',tuple(round(c,2) for c in pos['head']))
    rig.animation_data.action=None;act=bpy.data.actions.new(name);rig.animation_data.action=act;ACTS[name]=act
    for fr in range(1,keys[-1][0]+1):
        p=at(keys,E,fr)
        if 'tip' in keys[0][1] or fr>1:
            pass
        apply(p)
        for pb in rig.pose.bones:
            pb.keyframe_insert('rotation_quaternion',frame=fr)
            if pb.name=='hips':pb.keyframe_insert('location',frame=fr)
            if pb.name in('hand.R','hand.L'):pb.keyframe_insert('scale',frame=fr)
rig.animation_data.action=None
def mat(n,c,r=.6,met=0,em=None):
    m=bpy.data.materials.new(n);m.use_nodes=True;bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=r;bs.inputs['Metallic'].default_value=met
    return m
def add_props():
    # preview-only: welding hood on a head band, MIG torch in the right hand; empties mark the hood hinge, nozzle tip and cable end
    import bmesh
    rig.animation_data.action=None
    for pb in rig.pose.bones:pb.rotation_quaternion=(1,0,0,0);pb.location=(0,0,0);pb.scale=(1,1,1)
    bpy.context.view_layer.update()
    hoodm=mat('hood_shell',(.075,.078,.085),.55);lensm=mat('hood_lens',(.03,.07,.05),.15,.2);bandm=mat('hood_band',(.12,.12,.13),.7)
    gunm=mat('torch_body',(.07,.07,.075),.5);handm=mat('torch_grip',(.35,.22,.12),.8);nozm=mat('torch_nozzle',(.55,.45,.3),.3,.9);neckm=mat('torch_neck',(.4,.41,.43),.35,.8)
    # head centre in rest pose, from the head mesh: ears at x +-.11, nose at y -.205, back of the head y +.047, crown 1.744, chin about 1.50
    HC=V((0,-.08,1.615))
    def shell():
        me=bpy.data.meshes.new('Prop_hood');bm=bmesh.new();rx,ry,rz=.135,.15,.17;NU,NV=14,12;rows=[]
        # front half of an ellipsoid: azimuth -80..80 deg around the front, elevation -62..58 deg
        for i in range(NV+1):
            el=math.radians(-62+120*i/NV);row=[]
            for j in range(NU+1):
                az=math.radians(-80+160*j/NU)
                row.append(bm.verts.new(HC+V((rx*math.sin(az)*math.cos(el),-ry*math.cos(az)*math.cos(el)-.012,rz*math.sin(el)))))
            rows.append(row)
        for i in range(NV):
            for j in range(NU):f=bm.faces.new((rows[i][j],rows[i][j+1],rows[i+1][j+1],rows[i+1][j]));f.smooth=True
        bmesh.ops.solidify(bm,geom=bm.faces[:],thickness=.008)
        bm.to_mesh(me);bm.free();me.materials.append(hoodm);return me
    def lens():
        me=bpy.data.meshes.new('Prop_hood_lens');bm=bmesh.new()
        bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation(HC+V((0,-.172,.028)))@Matrix.Rotation(math.radians(-4),4,'X')@Matrix.Diagonal((.10,.012,.045,1)))
        bm.to_mesh(me);bm.free();me.materials.append(lensm);return me
    def band():
        me=bpy.data.meshes.new('Prop_hood_band');bm=bmesh.new()
        bmesh.ops.create_cone(bm,cap_ends=False,segments=20,radius1=.100,radius2=.097,depth=.022,matrix=Matrix.Translation(HC+V((0,.0,.07)))@Matrix.Rotation(math.radians(8),4,'X'))
        for v in bm.verts:v.co.y=HC.y+(v.co.y-HC.y)*1.2
        bm.to_mesh(me);bm.free();me.materials.append(bandm);return me
    def torch():
        # along +X: cable end -0.12, grip -0.06..0.05, body to 0.10, bent neck, copper nozzle at TL
        me=bpy.data.meshes.new('Prop_torch');bm=bmesh.new()
        def cyl(x0,x1,r0,r1,mi,seg=10):
            g=bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r0,radius2=r1,depth=x1-x0,matrix=Matrix.Translation(((x0+x1)/2,0,0))@Matrix.Rotation(math.pi/2,4,'Y'))
            for f in bm.faces:
                if f.material_index==0 and all(v in g['verts'] for v in f.verts):f.material_index=mi
        cyl(-.13,-.06,.012,.016,1);cyl(-.06,.05,.019,.019,1);cyl(.05,.10,.017,.013,0);cyl(.10,.185,.008,.008,3);cyl(.185,TL,.012,.009,2)
        # trigger
        bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation((.02,0,-.024))@Matrix.Diagonal((.03,.008,.014,1)))
        bm.to_mesh(me);bm.free()
        for m in(gunm,handm,nozm,neckm):me.materials.append(m)
        return me
    objs=[]
    hp=bpy.data.objects.new('HoodPivot',None);hp.empty_display_size=.03;sc.collection.objects.link(hp)
    # hinge at the temples of the head band, a little above and in front of the ears
    hp.matrix_world=Matrix.Translation(HC+V((0,0,.06)))
    pb=rig.pose.bones['head'];hp.parent=rig;hp.parent_type='BONE';hp.parent_bone='head';hp.matrix_world=Matrix.Translation(HC+V((0,0,.06)));hp['weld']=1
    for nm,me in(('Prop_hood',shell()),('Prop_hood_lens',lens())):
        o=bpy.data.objects.new(nm,me);sc.collection.objects.link(o);mw=o.matrix_world.copy();o.parent=hp;o.matrix_world=Matrix.Identity(4);o['weld']=1
    o=bpy.data.objects.new('Prop_hood_band',band());sc.collection.objects.link(o);o.parent=rig;o.parent_type='BONE';o.parent_bone='head';o.matrix_world=Matrix.Identity(4);o['weld']=1
    # torch: placed in the fist as the fishing rod was (55% along the hand bone, axis ROD in the hand frame)
    pbh=rig.pose.bones['hand.R'];HM=rig.matrix_world@pbh.matrix;L=pbh.bone.length
    RM=V((1,0,0)).rotation_difference(ROD).to_matrix().to_4x4()
    for nm,me,loc in(('Prop_torch',torch(),0),('TorchTip',None,TL),('TorchCable',None,-.13)):
        o=bpy.data.objects.new(nm,me);sc.collection.objects.link(o)
        if me is None:o.empty_display_size=.01
        o.parent=rig;o.parent_type='BONE';o.parent_bone='hand.R';o.matrix_world=HM@Matrix.Translation((0,L*.55,0))@RM@Matrix.Translation((loc,0,0));o['weld']=1
def setup_render():
    for o in sc.objects:
        if o.type=='MESH' and (o.name.startswith('Hair_') or o.name.startswith('Beard_')):o.hide_render=o.name!='Hair_buzz'
    import bmesh
    me=bpy.data.meshes.new('bench');bm=bmesh.new()
    bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation((0,-.62,.835))@Matrix.Diagonal((1.3,.64,.05,1)))
    bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation((-.03,-.48,.864))@Matrix.Diagonal((.32,.20,.008,1)))
    bm.to_mesh(me);bm.free();b=bpy.data.objects.new('bench',me);sc.collection.objects.link(b);b.data.materials.append(mat('benchm',(.3,.3,.32),.6))
    cam=sc.camera or bpy.data.objects['cam'];cam.data.type='ORTHO';sc.render.engine='CYCLES';sc.cycles.samples=8;sc.cycles.device='CPU'
    sc.view_settings.view_transform='Standard'
    w=sc.world or bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.37,.42,1)
    def shoot(fn,ang,el=84,scale=2.0,ctr=V((0,-.3,1.15)),res=(300,340)):
        cam.data.ortho_scale=scale;sc.render.resolution_x,sc.render.resolution_y=res
        r=math.radians(ang-90);d=6;cam.location=(ctr.x+d*math.cos(r)*math.sin(math.radians(el)),ctr.y+d*math.sin(r)*math.sin(math.radians(el)),ctr.z+d*math.cos(math.radians(el)));cam.rotation_euler=(math.radians(el),0,r+math.pi/2)
        sc.render.filepath=fn;bpy.ops.render.render(write_still=True)
    return shoot
if MODE in('test','props'):add_props()
if MODE=='test':
    shoot=setup_render();FR=eval(sys.argv[-4]) if len(sys.argv)>4 and sys.argv[-4].startswith('{') else {'WeldStart':(1,10,15,26),'WeldLoop':(20,)}
    hp=bpy.data.objects['HoodPivot'];B0=hp.matrix_basis.copy();HUP=float(sys.argv[-5]) if len(sys.argv)>5 and sys.argv[-5][0] in '-0123456789' else -105
    for nm,frs in FR.items():
        rig.animation_data.action=ACTS[nm]
        for fr in frs:
            hp.matrix_basis=B0@Matrix.Rotation(math.radians(HUP if (nm=='WeldStart' and fr<18) else 0),4,'X')
            sc.frame_set(fr)
            for ang in(0,90,45):shoot(OUT+'/%s_%02d_%d.png'%(nm,fr,ang),ang)
    sys.exit()
rig.animation_data.action=None
for name,_,_ in CLIPS:
    tr=rig.animation_data.nla_tracks.new();tr.name=name;tr.strips.new(name,1,ACTS[name])
print('TRACKS',[t.name for t in rig.animation_data.nla_tracks])
for x in sc.objects:x.select_set(x.type in('MESH','ARMATURE') or (MODE=='props' and x.type=='EMPTY' and x.get('weld')))
sc.render.fps=24
fn='/Marlowe player welding.glb' if MODE=='export' else '/Marlowe welding preview props.glb'
bpy.ops.export_scene.gltf(filepath=OUT+fn,use_selection=True,export_animations=True,export_animation_mode='NLA_TRACKS')
if MODE=='export':
    for pb in rig.pose.bones:pb.rotation_quaternion=(1,0,0,0);pb.location=(0,0,0);pb.scale=(1,1,1)
    bpy.ops.wm.save_as_mainfile(filepath=OUT+'/Marlowe player welding.blend')
