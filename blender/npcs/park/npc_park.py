# Marlowe Park animals for 3D (15 Dec 2026, Cam's goal "convert all of the 2d game to 3d"): stray dog, coyote, Canada goose.
# Designed by Claude from the 2D drawings (_drawDog, _drawGoose in index.html: colours, chewed ear, coyote's bushy tail
# with a dark tip and cream belly, goose's black neck with a white chinstrap). PREVIEW: waiting on Cam's picks.
# Same method as ../npc_animals.py (skin-modifier skeleton -> subdivided mesh -> decimated, regions coloured by face).
#   blender -b --factory-startup --python blender/run_bpy.py -- blender/npcs/park/npc_park.py <sdog|coyote|goose> <outdir> <render|blend|anim> [hi|mid|lo] [test]
# Animals face -Y (nose at -Y), feet on z 0, metres. Triangle budgets: hi / mid / lo.
import bpy, bmesh, sys, math, os
from mathutils import Vector as V
KEY, OUT, MODE = sys.argv[1], sys.argv[2], sys.argv[3]
LEVEL = sys.argv[4] if len(sys.argv) > 4 else 'hi'
MODE2 = sys.argv[5] if len(sys.argv) > 5 else ''
os.makedirs(OUT, exist_ok=True)


def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in c) + (1,)


bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
MATS = {}


def mat(n, h, r=.9):
    if n in MATS: return MATS[n]
    m = bpy.data.materials.new(KEY + '_' + n); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = lin(h); p.inputs['Roughness'].default_value = r; m.diffuse_color = lin(h); MATS[n] = m; return m


# spine: tail tip (+Y) ... nose (-Y); (x, y, z, rx, rz). hind: thigh top, stifle, hock, toe. front: shoulder, elbow, paw.
DOG = dict(
    spine=[(0, .66, .60, .013, .013), (0, .60, .62, .020, .020), (0, .52, .60, .026, .026), (0, .43, .55, .032, .032),
           (0, .34, .50, .088, .100), (0, .17, .47, .092, .104), (0, .00, .48, .108, .132), (0, -.13, .50, .104, .135),
           (0, -.24, .61, .066, .074), (0, -.31, .68, .080, .084), (0, -.39, .665, .066, .066), (0, -.46, .64, .040, .040),
           (0, -.51, .63, .022, .022)],
    hind=[(.062, .29, .42, .060, .070), (.068, .23, .24, .036, .038), (.068, .33, .10, .025, .024), (.068, .29, .012, .026, .013)],
    front=[(.064, -.13, .40, .052, .056), (.068, -.12, .20, .032, .033), (.068, -.15, .012, .028, .013)],
    hip_i=4, chest_i=7, tailcut=.40, nosecut=-.48, legz=.20,
    col='#6a5038', dk='#3a2a1e', belly='#7e6448', nose='#141010',
    ears=[(.046, -.30, .755, .037, .066, 0), (-.046, -.30, .755, .037, .048, 1)],   # the right ear is the chewed one
    eye=(.034, -.386, .695, .0085), eyec='#3a2414')
COY = dict(
    spine=[(0, .72, .20, .032, .032), (0, .67, .30, .044, .044), (0, .60, .40, .048, .048), (0, .51, .49, .040, .040),
           (0, .40, .53, .080, .090), (0, .22, .51, .082, .092), (0, .04, .53, .094, .116), (0, -.11, .55, .092, .118),
           (0, -.23, .66, .058, .064), (0, -.30, .73, .070, .072), (0, -.38, .72, .055, .055), (0, -.47, .69, .030, .031),
           (0, -.53, .675, .018, .018)],
    hind=[(.058, .35, .46, .054, .062), (.064, .28, .27, .031, .033), (.064, .39, .11, .021, .021), (.064, .35, .012, .023, .012)],
    front=[(.060, -.11, .44, .046, .050), (.064, -.10, .22, .027, .028), (.064, -.13, .012, .024, .012)],
    hip_i=4, chest_i=7, tailcut=.45, nosecut=-.50, legz=.22,
    col='#9a8262', dk='#5a4a38', belly='#d8c8a8', nose='#141010', tip='#2a2018',
    ears=[(.040, -.29, .81, .033, .080, 0), (-.040, -.29, .81, .033, .080, 0)],
    eye=(.031, -.375, .745, .0080), eyec='#e8c060')
# goose: spine tail (+Y) -> body -> neck up -> head -> bill; two legs
GOOSE = dict(
    spine=[(0, .36, .34, .025, .012), (0, .30, .32, .060, .045), (0, .18, .28, .125, .100), (0, .02, .27, .140, .115),
           (0, -.12, .29, .120, .100), (0, -.21, .36, .060, .060), (0, -.25, .46, .033, .033), (0, -.265, .56, .028, .028),
           (0, -.27, .65, .027, .027), (0, -.285, .72, .036, .038), (0, -.33, .74, .034, .032), (0, -.375, .725, .020, .015),
           (0, -.405, .718, .011, .007)],
    legs=[(.055, .06, .20, .040, .045), (.055, .07, .10, .016, .016), (.055, .05, .02, .012, .012), (.055, -.03, .008, .020, .006)],
    hip_i=3, chest_i=5, head_i=9, tailcut=.30, billcut=-.355,
    col='#7a6a58', wing='#5e5244', chest='#ece6da', neck='#1a1614', cheek='#efe8dc', bill='#1a1614', leg='#2a2420',
    eye=(.030, -.305, .745, .0060))
D = {'sdog': DOG, 'coyote': COY, 'goose': GOOSE}[KEY]
BUDGET = {'sdog': (900, 600, 400), 'coyote': (900, 600, 400), 'goose': (700, 450, 300)}[KEY][('hi', 'mid', 'lo').index(LEVEL)]

# ---- skin skeleton
bm = bmesh.new()


def chain(pts, start=None):
    vs = []; prev = start
    for p in pts:
        v = bm.verts.new(V(p[:3])); vs.append((v, p))
        if prev: bm.edges.new((prev, v))
        prev = v
    return vs


sp = chain(D['spine']); legs = []
for s in (1, -1):
    if KEY == 'goose':
        legs += chain([(x * s, y, z, rx, rz) for x, y, z, rx, rz in D['legs']], sp[D['hip_i']][0])
    else:
        for key, ai in (('hind', 'hip_i'), ('front', 'chest_i')):
            legs += chain([(x * s, y, z, rx, rz) for x, y, z, rx, rz in D[key]], sp[D[ai]][0])
me = bpy.data.meshes.new('body'); bm.to_mesh(me); bm.free()
ob = bpy.data.objects.new('Body', me); sc.collection.objects.link(ob)
sk = ob.modifiers.new('skin', 'SKIN'); sk.use_smooth_shade = True
for i, (v, p) in enumerate(sp + legs):
    me.skin_vertices[0].data[i].radius = (p[3], p[4])
me.skin_vertices[0].data[D['hip_i']].use_root = True
sub = ob.modifiers.new('sub', 'SUBSURF'); sub.levels = 2
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
bpy.ops.object.modifier_apply(modifier='skin'); bpy.ops.object.modifier_apply(modifier='sub')
# the goose's wings: folded along the body, a flat lens on each side lying over the back half
if KEY == 'goose':
    for s in (1, -1):
        b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=10, v_segments=6, radius=1)
        for v in b.verts: v.co = V((v.co.x * .016, v.co.y * .19, v.co.z * .055))
        m2 = bpy.data.meshes.new('wing'); b.to_mesh(m2); b.free(); o = bpy.data.objects.new('Wing', m2); sc.collection.objects.link(o)
        o.location = (s * .104, .11, .315); o.rotation_euler = (math.radians(-12), math.radians(-14 * s), math.radians(4 * s))
        o['wing'] = 1
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        bpy.ops.object.join()
tri = sum(len(p.vertices) - 2 for p in me.polygons)
dm = ob.modifiers.new('d', 'DECIMATE'); dm.ratio = min(1, BUDGET * .92 / tri); dm.use_symmetry = True; dm.symmetry_axis = 'X'
bpy.ops.object.modifier_apply(modifier='d')
me.validate(); me.update()
for p in me.polygons: p.use_smooth = True

# ---- region colours (by face position, like the rat and raccoon)
for n in ('col', 'dk', 'belly', 'nose', 'tip', 'wing', 'chest', 'neck', 'cheek', 'bill', 'leg'):
    if n in D: me.materials.append(mat(n, D[n]))
mi = {m.name[len(KEY) + 1:]: i for i, m in enumerate(me.materials)}
for p in me.polygons:
    c = p.center; n = p.normal; m = 'col'
    if KEY == 'sdog':
        if c.y > D['tailcut']: m = 'dk'
        elif c.z < D['legz']: m = 'dk'
        elif c.y < D['nosecut']: m = 'nose'
        elif n.z > .55 and -.05 < c.y < .36: m = 'dk'              # the dark saddle on the back
        elif n.z < -.5 and c.z < .5: m = 'belly'
    elif KEY == 'coyote':
        if c.y > D['tailcut']: m = 'tip' if c.z < .26 else 'col'   # bushy tail with a dark tip
        elif c.y < D['nosecut']: m = 'nose'
        elif (n.z < -.35 and c.z > .40 and abs(c.x) < .07 and -.2 < c.y < .4) or (c.y < -.40 and c.z < .675 and c.z > .6): m = 'belly'   # cream belly and jaw
        elif n.z > .6 and -.05 < c.y < .40: m = 'dk'
    else:
        if c.z < .15 and abs(c.x) < .08: m = 'leg'
        elif c.y < D['billcut']: m = 'bill'
        elif c.z > .40: m = 'cheek' if (c.z < .74 and c.y < -.27 and c.y > -.33 and abs(c.x) > .02 and c.z > .695) else 'neck'
        elif abs(c.x) > .10 and c.z > .24 and c.y > -.08: m = 'wing'
        elif c.y < -.02 and (n.y < -.2 or c.z < .28): m = 'chest'
        elif n.z < -.4: m = 'chest'
        elif c.y > D['tailcut']: m = 'neck'                       # black tail
    p.material_index = mi[m]

# ---- ears (dogs): flat cones; the stray's right ear is chewed (shorter, cut). Eyes: low spheres.
parts = [ob]
if KEY != 'goose':
    for (x, y, z, w, h, chewed) in D['ears']:
        s = 1 if x > 0 else -1
        b = bmesh.new(); bmesh.ops.create_cone(b, cap_ends=True, segments=8, radius1=w, radius2=.003 if not chewed else w * .45, depth=h)
        for v in b.verts: v.co.y *= .4
        m2 = bpy.data.meshes.new('ear'); b.to_mesh(m2); b.free(); o = bpy.data.objects.new('Ear', m2); sc.collection.objects.link(o)
        o.location = (x, y, z); o.rotation_euler = (math.radians(-10), math.radians(-14 * s), math.radians(10 * s))
        m2.materials.append(mat('dk', D['dk'])); parts.append(o)
ex, ey, ez, er = D['eye']
for s in (1, -1):
    b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=6, v_segments=4, radius=er)
    m2 = bpy.data.meshes.new('eye'); b.to_mesh(m2); b.free(); o = bpy.data.objects.new('Eye', m2); sc.collection.objects.link(o)
    o.location = (ex * s, ey, ez); m2.materials.append(mat('eye', D.get('eyec', '#0e0c0c'), .25)); parts.append(o)
bpy.ops.object.select_all(action='DESELECT')
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = ob; bpy.ops.object.join()
ob.name = {'sdog': 'Stray_dog', 'coyote': 'Coyote', 'goose': 'Goose'}[KEY]
tris = sum(len(p.vertices) - 2 for p in ob.data.polygons); print('TRIS', KEY, LEVEL, tris)
if MODE == 'anim':
    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'npc_park_anim.py')).read()); sys.exit()
if MODE == 'blend':
    bpy.ops.wm.save_as_mainfile(filepath=OUT + '/npc_%s_%s.blend' % (KEY, LEVEL)); sys.exit()
# render: three views
NAME = {'sdog': 'Stray dog', 'coyote': 'Coyote', 'goose': 'Goose'}[KEY]
bpy.ops.object.light_add(type='SUN'); s = bpy.context.object; s.data.energy = 3.0; s.rotation_euler = (math.radians(50), 0, math.radians(30))
bpy.ops.object.light_add(type='SUN'); s = bpy.context.object; s.data.energy = 1.1; s.rotation_euler = (math.radians(60), 0, math.radians(200))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.25, .27, .32, 1)
bpy.ops.mesh.primitive_plane_add(size=60); fl = bpy.context.object; m = bpy.data.materials.new('fl'); m.use_nodes = True
m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.06, .06, .07, 1); fl.data.materials.append(m)
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'CYCLES'
sc.view_settings.view_transform = 'Standard'
bb = [ob.matrix_world @ V(c) for c in ob.bound_box]; ctr = sum(bb, V()) / 8; L = max(max(c.y for c in bb) - min(c.y for c in bb), max(c.z for c in bb))
cam.ortho_scale = L * 1.25; sc.render.resolution_x, sc.render.resolution_y = 520, 420
for lab, ang, el in (('side', 90, 84), ('three-quarter', 40, 70)):
    r = math.radians(ang - 90); d = 4
    co.location = (ctr.x + d * math.cos(r) * math.sin(math.radians(el)), ctr.y + d * math.sin(r) * math.sin(math.radians(el)), ctr.z + d * math.cos(math.radians(el)))
    co.rotation_euler = (math.radians(el), 0, r + math.pi / 2)
    sc.render.filepath = OUT + '/%s %s %s.png' % (NAME, LEVEL, lab); bpy.ops.render.render(write_still=True)
