"""Preview renders of the thrift store Jeans on the player. Usage: python3 -I render_jeans.py <jeans.blend> <models dir> <outdir> <tag> [pose frame]"""
import bpy, math, sys, os
A = sys.argv[1:]; JB, MD, OUT, TAG = A[:4]
POSE, FR = (A[4].split(':')[0], int(A[4].split(':')[1])) if len(A) > 4 else ('Relaxed', 1)
bpy.ops.wm.open_mainfile(filepath=JB)
RIG = bpy.data.objects['Marlowe_rig']
with bpy.data.libraries.load(MD + '/Marlowe player story parts.blend', link=False) as (s, d):
    d.objects = ['Head', 'Face', 'Hair_crop', 'Top_plain', 'Skin_plain']
for o in d.objects:
    bpy.context.scene.collection.objects.link(o); o.parent = RIG; o.matrix_parent_inverse.identity()
    for m in o.modifiers:
        if m.type == 'ARMATURE': m.object = RIG
if os.environ.get('GUARDS'):
    with bpy.data.libraries.load(MD + '/Marlowe player brass set.blend', link=False) as (s, d):
        d.objects = ['Brass_leg_guards']
    for o in d.objects:
        bpy.context.scene.collection.objects.link(o); o.parent = RIG; o.matrix_parent_inverse.identity()
        for m in o.modifiers:
            if m.type == 'ARMATURE': m.object = RIG
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.parent is None: bpy.data.objects.remove(o)
with bpy.data.libraries.load(MD + '/Marlowe player animations.blend', link=False) as (s, d):
    d.actions = [a for a in ('Jog',) if a in s.actions and a not in bpy.data.actions]
def hexc(h, f=1.0):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x * f) / 12.92 if x * f <= .04045 else ((x * f + .055) / 1.055) ** 2.4) for x in c) + (1,)
COL = {'skin': hexc('c99a76'), 'tee': hexc('556040'), 'shoe': hexc('e8e4dc'), 'laces': hexc('e8e4dc', .86), 'sole': hexc('8e8a84'),
       'hair': hexc('3e2a1e'), 'brow': hexc('3e2a1e', .68), 'lip': hexc('b07a66')}
LEG = hexc(os.environ.get('LEGC', '34425e')); STRIPE = tuple(a * .15 + b * .85 for a, b in zip(LEG, hexc('f2efe8')))
for m in bpy.data.materials:
    n = m.name.split('.')[0]
    if not m.use_nodes: continue
    bs = m.node_tree.nodes.get('Principled BSDF')
    if not bs: continue
    if n in COL and not bs.inputs['Base Color'].is_linked: bs.inputs['Base Color'].default_value = COL[n]
    if n in ('jeans', 'ripped', 'cargo_twill', 'trackp_poly', 'trackp_stripe', 'chino_twill', 'shorts_canvas'):
        nt = m.node_tree; tx = [x for x in nt.nodes if x.type == 'TEX_IMAGE']
        if not tx: continue
        tx = tx[0]
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
        nt.links.new(tx.outputs['Color'], mx.inputs['A']); mx.inputs['B'].default_value = STRIPE if n == 'trackp_stripe' else LEG
        nt.links.new(mx.outputs['Result'], bs.inputs['Base Color'])
act = bpy.data.actions[POSE]; RIG.animation_data_create(); RIG.animation_data.action = act
try: RIG.animation_data.action_slot = act.slots[0]
except Exception: pass
sc = bpy.context.scene; sc.frame_set(FR)
for o in list(bpy.data.objects):
    if o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
bpy.ops.object.light_add(type='SUN'); s = bpy.context.object; s.data.energy = 3.2; s.rotation_euler = (math.radians(50), 0, math.radians(25))
bpy.ops.object.light_add(type='SUN'); s = bpy.context.object; s.data.energy = 1.2; s.rotation_euler = (math.radians(60), 0, math.radians(200))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.20, .21, .24, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8
bpy.ops.mesh.primitive_plane_add(size=60); fl = bpy.context.object; m = bpy.data.materials.new('fl'); m.use_nodes = True
m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.06, .06, .07, 1); fl.data.materials.append(m)
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.device = 'CPU'; sc.view_settings.view_transform = 'Standard'
sc.render.film_transparent = False
KINDS = os.environ.get('KINDS', 'full,legs').split(','); ANGS = [int(a) for a in os.environ.get('ANGS', '0,35,180').split(',')]
for kind, scale, zc, rx, ry in (('full', 2.0, .93, 640, 1000), ('legs', 1.05, .52, 640, 1000)):
    if kind not in KINDS: continue
    cam.ortho_scale = scale; sc.render.resolution_x = rx; sc.render.resolution_y = ry
    for k, ang in enumerate(ANGS):
        r = math.radians(ang - 90); dd = 6; el = math.radians(82)
        co.location = (dd * math.cos(r), dd * math.sin(r), zc + dd * math.cos(el)); co.rotation_euler = (el, 0, r + math.pi / 2)
        sc.render.filepath = os.path.join(OUT, '%s_%s_%d.png' % (TAG, kind, k)); bpy.ops.render.render(write_still=True)
print('done')
