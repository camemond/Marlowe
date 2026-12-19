"""Lighter short haircuts, preview only (Marlowe 26, 18 Dec: FPS fix 2, "Lighter distant people").
The short cuts are 8,726 (buzz, crop, fade) to 42,568 (sidepart) triangles: 65-85% of every person in town.
Decimates each cut (collapse) to a few triangle targets on the approved head and renders a sheet: rows = cuts, columns = levels.
blender -b --factory-startup --python blender/hair_lod/preview.py -- <story parts.blend> <out dir> [cuts]"""
import bpy, sys, os, math
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = a[0], a[1]
GLB = os.environ.get('HAIR_GLB')
if GLB: os.makedirs(GLB, exist_ok=True)
CUTS = a[2].split(',') if len(a) > 2 else ['buzz', 'crop', 'fade', 'slick', 'spiked', 'afro', 'sidepart']
LEVELS = [0, 2000, 1000, 500]   # 0 = as now
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
for o in list(sc.objects):
    if o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
keep = {'Head', 'Face'} | {'Hair_' + c for c in CUTS}
for o in sc.objects:
    if o.type == 'MESH': o.hide_render = o.name not in keep; o.hide_viewport = o.hide_render
head, face = bpy.data.objects['Head'], bpy.data.objects['Face']
for o in (head, face):   # basis only (no shape keys showing), rest pose
    if o.data.shape_keys:
        for k in o.data.shape_keys.key_blocks: k.value = 0
rig = head.parent
if rig and rig.type == 'ARMATURE': rig.data.pose_position = 'REST'
res = {}
# light, world, camera: one head at a time, close up, perspective like the game camera
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.62, .66, .68, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .9
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 3.2; sc.collection.objects.link(sun); sun.rotation_euler = (math.radians(50), 0, math.radians(-35))
engs = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in engs else 'BLENDER_EEVEE_NEXT'
camd = bpy.data.cameras.new('cam'); camd.lens = 85
cam = bpy.data.objects.new('cam', camd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.resolution_x = sc.render.resolution_y = 320
import mathutils
bpy.context.view_layer.update()
hb = [head.matrix_world @ mathutils.Vector(v.co) for v in head.data.vertices]
top = max(v.z for v in hb); HC = mathutils.Vector((sum(v.x for v in hb if v.z > top - .25) / max(1, sum(1 for v in hb if v.z > top - .25)), sum(v.y for v in hb if v.z > top - .25) / max(1, sum(1 for v in hb if v.z > top - .25)), top - .11))
VIEWS = (('front', 30), ('back', 200))
for c_ in CUTS: bpy.data.objects['Hair_' + c_].hide_render = True
for cut in CUTS:
    hs = bpy.data.objects['Hair_' + cut]; n0 = tris(hs)
    for tgt in LEVELS:
        h = hs.copy(); h.data = hs.data.copy(); sc.collection.objects.link(h); h.hide_render = False
        for m in list(h.modifiers):
            if m.type != 'ARMATURE': h.modifiers.remove(m)
        if tgt and tgt < n0:
            d = h.modifiers.new('dec', 'DECIMATE'); d.ratio = tgt / n0; d.use_collapse_triangulate = True
            bpy.context.view_layer.objects.active = h
            for s_ in bpy.context.selected_objects: s_.select_set(False)
            h.select_set(True); bpy.ops.object.modifier_apply(modifier='dec')
        res[(cut, tgt)] = tris(h)
        head.hide_render = face.hide_render = False
        for name, yaw in VIEWS:
            t = math.radians(yaw); dist = 1.15
            cam.location = HC + mathutils.Vector((-dist * math.sin(t), -dist * math.cos(t), .12))
            cam.rotation_euler = (HC - cam.location).to_track_quat('-Z', 'Y').to_euler()
            sc.render.filepath = os.path.join(OUT, 'tiles', f'{cut}_{tgt}_{name}.png'); bpy.ops.render.render(write_still=True)
        if GLB:   # viewer: head, face and this hair, rest pose, no rig
            for s_ in bpy.context.selected_objects: s_.select_set(False)
            for o in (head, face, h): o.hide_set(False); o.hide_viewport = False; o.select_set(True)
            bpy.context.view_layer.objects.active = h
            bpy.ops.export_scene.gltf(filepath=os.path.join(GLB, f'hair_{cut}_{tgt}.glb'), export_format='GLB', use_selection=True, export_apply=True,
                                      export_skins=False, export_animations=False, export_morph=False, export_yup=True)
        bpy.data.objects.remove(h)
print('TRIS', {f'{k[0]}@{k[1]}': v for k, v in res.items()})
