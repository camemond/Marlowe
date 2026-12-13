"""Preview renders of a thrift hat on the player. Usage:
python3 -I render_hat.py <hat.blend> <hat object> <models dir> <outdir> <tag> [hair] [beard] [pose:frame]
Env: HATC (hex), KINDS (head,full), ANGS. Only the hair the hat covers is removed, as the game does while a hat is on."""
import bpy, bmesh, math, sys, os
from mathutils import Vector
A = sys.argv[1:]; HB, HO, MD, OUT, TAG = A[:5]
HAIR = A[5] if len(A) > 5 else 'crop'; BEARD = A[6] if len(A) > 6 else 'none'
POSE, FR = (A[7].split(':')[0], int(A[7].split(':')[1])) if len(A) > 7 else ('Relaxed', 1)
BACK = HO == 'Hat_back'
bpy.ops.wm.open_mainfile(filepath=HB)
RIG = bpy.data.objects['Marlowe_rig']
names = ['Head', 'Face', 'Top_plain', 'Skin_plain'] + (['Hair_' + HAIR] if HAIR != 'none' else []) + (['Beard_' + BEARD] if BEARD != 'none' else [])
with bpy.data.libraries.load(MD + '/Marlowe player story parts.blend', link=False) as (s, d):
    d.objects = names
objs = list(d.objects)
with bpy.data.libraries.load(MD + '/Marlowe player thrift pants.blend', link=False) as (s, d2):
    d2.objects = ['Bottom_jeans']
objs += list(d2.objects)
def ss(a, b, x):
    t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def bandz(y): return (1.672 - .14 * y) if BACK else (1.676 - .22 * y)
def hairclip(x, y):  # hair above this height is hidden under a cap; it rises into the strap opening at the back
    if BACK: return 1.672 - .14 * y + .035 * max(0, 1 - (x / .065) ** 2) * ss(.04, .12, -y)
    return 1.676 - .22 * y + .035 * max(0, 1 - (x / .065) ** 2) * ss(.04, .12, y)
from mathutils.bvhtree import BVHTree
with bpy.data.libraries.load(MD + '/Marlowe player story parts.blend', link=False) as (s0, dz):
    dz.objects = ['Hair_buzz', 'Head']
for o in dz.objects:
    bpy.context.scene.collection.objects.link(o)
    for m in list(o.modifiers): o.modifiers.remove(m)
_dg = bpy.context.evaluated_depsgraph_get()
TBZ = BVHTree.FromObject(dz.objects[0], _dg); THD = BVHTree.FromObject(dz.objects[1], _dg)
for o in list(dz.objects): bpy.data.objects.remove(o)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cap_hair.py')).read())
THAT = None
if HO in bpy.data.objects:
    _h = bpy.data.objects[HO]; _mods = [(m.type, m.object) for m in _h.modifiers]
    THAT = hat_bvh(_h, BACK, HO in ('Hat_snap', 'Hat_back', 'Hat_mail'))
def capped(o):  # remove only the hair the hat covers (the game does the same with a shape key)
    cut_key(o, THAT, THD, 'Cap'); o.data.shape_keys.key_blocks['Cap'].value = 1
    hd = [x for x in objs if x.name == 'Head'][0]
    sp = scalp_patch(hd, removed_points(o, 'Cap'), THD, 'Scalp_' + o.name[5:])
    if sp:
        sp.parent = RIG; md = sp.modifiers.new('Armature', 'ARMATURE'); md.object = RIG
for o in objs:
    bpy.context.scene.collection.objects.link(o); o.parent = RIG; o.matrix_parent_inverse.identity()
    for m in o.modifiers:
        if m.type == 'ARMATURE': m.object = RIG
    if o.name.startswith('Hair_') and HO in bpy.data.objects:
        capped(o)
if HO not in bpy.data.objects: print('no hat')
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.parent is None: bpy.data.objects.remove(o)
with bpy.data.libraries.load(MD + '/Marlowe player animations.blend', link=False) as (s, d3):
    d3.actions = [a for a in ('Jog', 'Walk') if a in s.actions and a not in bpy.data.actions]
def hexc(h, f=1.0):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x * f) / 12.92 if x * f <= .04045 else ((x * f + .055) / 1.055) ** 2.4) for x in c) + (1,)
HC = os.environ.get('HATC', 'a8282a')
COL = {'skin': hexc('c99a76'), 'tee': hexc('556040'), 'shoe': hexc('e8e4dc'), 'laces': hexc('e8e4dc', .86), 'sole': hexc('8e8a84'),
       'hair': hexc('3e2a1e'), 'brow': hexc('3e2a1e', .68), 'lip': hexc('b07a66'), 'beard': hexc('3e2a1e', .85)}
TINT = {'cap_crown': hexc(HC), 'cap_under': hexc(HC, .72), 'cap_strap': hexc(HC, .6), 'cap_band': hexc('2a2a2a'), 'cap_slide': hexc('b8902e'), 'cap_patch': hexc('e6dcc0'), 'mcap_crown': hexc(HC), 'mcap_under': hexc(HC, .72), 'mcap_strap': hexc(HC, .6), 'mcap_band': hexc('2a2a2a'), 'mcap_slide': hexc('b8902e'), 'mcap_patch': hexc('e6dcc0'), 'beanie_knit': hexc(HC), 'beanie_in': hexc(HC, .7), 'bucket': hexc(HC), 'bucket_under': hexc(HC, .8), 'bucket_band': hexc('2a2a2a'), 'jeans': hexc('34425e')}
for m in bpy.data.materials:
    n = m.name.split('.')[0]
    if not m.node_tree: continue
    bs = m.node_tree.nodes.get('Principled BSDF')
    if not bs: continue
    if n in COL and not bs.inputs['Base Color'].is_linked: bs.inputs['Base Color'].default_value = COL[n]
    if n.startswith('hair') or n.startswith('beard'): 
        if not bs.inputs['Base Color'].is_linked: bs.inputs['Base Color'].default_value = COL['hair']
    if n in TINT:
        nt = m.node_tree; tx = [x for x in nt.nodes if x.type == 'TEX_IMAGE']
        if not tx: bs.inputs['Base Color'].default_value = TINT[n]; continue
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
        nt.links.new(tx[0].outputs['Color'], mx.inputs['A']); mx.inputs['B'].default_value = TINT[n]
        nt.links.new(mx.outputs['Result'], bs.inputs['Base Color'])
act = bpy.data.actions[POSE]; RIG.animation_data_create(); RIG.animation_data.action = act
try: RIG.animation_data.action_slot = act.slots[0]
except Exception: pass
sc = bpy.context.scene; sc.frame_set(FR)
for o in list(bpy.data.objects):
    if o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
bpy.ops.object.light_add(type='SUN'); s = bpy.context.object; s.data.energy = 3.2; s.rotation_euler = (math.radians(50), 0, math.radians(25))
bpy.ops.object.light_add(type='SUN'); s = bpy.context.object; s.data.energy = 1.3; s.rotation_euler = (math.radians(60), 0, math.radians(200))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.20, .21, .24, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8
bpy.ops.mesh.primitive_plane_add(size=60); fl = bpy.context.object; m = bpy.data.materials.new('fl'); m.use_nodes = True
m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.06, .06, .07, 1); fl.data.materials.append(m)
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = 'CYCLES'; sc.cycles.samples = 40; sc.cycles.device = 'CPU'; sc.view_settings.view_transform = 'Standard'
KINDS = os.environ.get('KINDS', 'head,full').split(','); ANGS = [int(a) for a in os.environ.get('ANGS', '0,35,90,150,180').split(',')]
EL = float(os.environ.get('EL', '82'))
hz = (RIG.matrix_world @ RIG.pose.bones['head'].head).z + .14
for kind, scale, zc, rx, ry in (('head', .52, hz, 700, 700), ('full', 2.0, .95, 640, 1000)):
    if kind not in KINDS: continue
    cam.ortho_scale = scale; sc.render.resolution_x = rx; sc.render.resolution_y = ry
    for k, ang in enumerate(ANGS):
        r = math.radians(ang - 90); dd = 6; el = math.radians(EL)
        co.location = (dd * math.cos(r), dd * math.sin(r), zc + dd * math.cos(el)); co.rotation_euler = (el, 0, r + math.pi / 2)
        sc.render.filepath = os.path.join(OUT, '%s_%s_%d.png' % (TAG, kind, k)); bpy.ops.render.render(write_still=True)
print('done')
