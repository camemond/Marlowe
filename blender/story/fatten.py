# Heavy (fat) body style: Manny's belly field from story.py applied to every body/clothing mesh except head, shoes and hair.
# python3 -I fatten.py <in.blend> <out.blend> [export glb: 1]
import bpy,sys,math
from mathutils import Vector as V
def g(d2,s):return math.exp(-d2/(2*s*s))
def cl(x,a=0,b=1):return max(a,min(b,x))
def sm(x):x=cl(x);return x*x*(3-2*x)
def body(co):
    x,y,z=co
    k=g(x*x*.5+(z-1.08)**2,.14)*(1-sm((abs(x)-.26)/.06))
    if y<.03:y-=.1*k*cl((.03-y)/.12)
    x*=1+.16*k;y*=1+.06*k
    return V((x,y,z))
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);sc=bpy.context.scene
n=0
for o in sc.objects:
    if o.type=='MESH' and o.name not in('Head','Shoes') and not o.name.startswith(('Hair','Beard')):
        for v in o.data.vertices:v.co=body(v.co)
        n+=1
print('fattened',n)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2])
if len(sys.argv)>3:
    rig=bpy.data.objects.get('Marlowe_rig')
    if rig and rig.animation_data:rig.animation_data.action=None
    bpy.ops.object.select_all(action='DESELECT')
    for o in sc.objects:o.hide_set(False);o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=sys.argv[2][:-6]+'.glb',use_selection=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_frame_range=False)
