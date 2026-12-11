# The full Marlowe player: hoodie, jeans, hands and head B (long and lean) with a shorter neck.
import math
HSRC=open("/home/claude/work/blender/heads.py").read()
exec(HSRC[:HSRC.index("# light, camera")])          # kit (top, bottom), hands, head builder, HEADS
P=dict(HEADS[1]);k=P['k']
NECK=float(__import__('os').environ.get('NECK','.04'))     # how much lower the head sits than before
ctr=V((0,-.005,1.548+P['s'][2]*k*.98-NECK))
HEAD=make_head(P,ctr);HEAD.name='Head'
print('HEAD',tris(HEAD),'HANDS',tris(HANDS),'TOP',tris(TOP),'BOT',tris(BOT),'ALL',tris(HEAD)+tris(HANDS)+tris(TOP)+tris(BOT))
exec(HSRC[HSRC.index("# light, camera"):HSRC.index("HD=[]")])
R=[]
def sh(name,c,sc_,ang,res,el):fn=OUT+name+'.png';shoot(fn,c,sc_,ang,res,el);R.append(fn)
for a in(0,35,90,180):sh('pl_full_%d'%a,V((0,0,.95)),2.05,a,(420,720),84)
for a in(0,40,90,140,180,270):sh('pl_waist_%d'%a,V((0,0,.98)),.75,a,(420,420),80)
for a in(15,90):sh('pl_head_%d'%a,ctr+V((0,0,-.06)),.5,a,(420,420),86)
bpy.data.objects.remove(fl)
bpy.ops.wm.save_as_mainfile(filepath=OUT+'Marlowe player.blend')
for x in sc.objects:x.select_set(x in(HEAD,HANDS,TOP,BOT))
bpy.ops.export_scene.gltf(filepath=OUT+'Marlowe player.glb',use_selection=True)
