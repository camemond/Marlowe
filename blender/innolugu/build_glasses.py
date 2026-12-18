"""Innolugu with hair C and the game's sunglasses (18 Dec 2026), plus where the glasses go when they come off at 30%:
  Shades        on (the game's 114-tri pair, unchanged)
  Shades_up     A: pushed up onto his forehead, under the front of the hair fan
  Shades_collar B: folded and hooked in the front of his shirt collar
  Shades_floor  C: folded, dropped on the floor by his feet
python3 -I build_glasses.py <models dir> <out blend> <out glb>   (designed by Claude, no reference)"""
import bpy, sys, os, math
from mathutils import Vector as V, Matrix as Mx
M, OB, OG = sys.argv[-3:]
bpy.ops.wm.open_mainfile(filepath=os.path.join(M, 'preview', 'innolugu', 'hair_v5.blend'))
for n in ('Hair_inno', 'Hair_innoB'): bpy.data.objects.remove(bpy.data.objects[n])
rig = bpy.data.objects['Marlowe_rig']
with bpy.data.libraries.load(os.path.join(M, 'Marlowe player sunglasses.blend')) as (a, b): b.objects = ['Shades']
sh = b.objects[0]; bpy.context.scene.collection.objects.link(sh)
mw = sh.matrix_world.copy(); sh.parent = rig; sh.matrix_world = mw
for md in sh.modifiers:
    if md.type == 'ARMATURE': md.object = rig
for o in list(bpy.data.objects):
    if o.name.startswith('Marlowe_rig.'): bpy.data.objects.remove(o)
def copy(name, bone):
    o = sh.copy(); o.data = sh.data.copy(); o.name = name; bpy.context.scene.collection.objects.link(o)
    for g in list(o.vertex_groups): o.vertex_groups.remove(g)
    if bone:
        g = o.vertex_groups.new(name=bone); g.add([v.index for v in o.data.vertices], 1., 'REPLACE')
    else:
        for md in list(o.modifiers): o.modifiers.remove(md)
        o.parent = None
    return o
def xf(o, m):
    for v in o.data.vertices: v.co = m @ v.co
def fold(o):
    """temples fold in behind the lenses at the hinges (x +-.1, y -.128)"""
    for v in o.data.vertices:
        if v.co.y > -.122:
            s = 1 if v.co.x > 0 else -1; hx, hy = .098 * s, -.128
            d = V((v.co.x - hx, v.co.y - hy)); a = math.radians(-88 * s if s > 0 else 88)
            a = math.radians(88) * s; ca, sa = math.cos(a), math.sin(a)
            # temple ran +y from the hinge; turn it to run toward the middle, a little behind each other
            nx, ny = d.x * ca - d.y * sa, d.x * sa + d.y * ca
            v.co.x, v.co.y = hx + nx, hy + ny + (.012 if s > 0 else .018)
# A: tipped back ~35 degrees round the ears and lifted onto the forehead
up = copy('Shades_up', 'head')
P = V((0, .02, 1.645)); R = Mx.Rotation(math.radians(-22), 4, 'X')
xf(up, Mx.Translation((0, -.012, .05)) @ Mx.Translation(P) @ R @ Mx.Translation(-P))
# B: folded, hooked by the bridge into the shirt's open collar, hanging a little crooked
col = copy('Shades_collar', 'chest'); fold(col)
c = V((0, -.135, 1.645))
xf(col, Mx.Translation((0, -.118 - c.y + .012, 1.425 - c.z)) @ Mx.Translation(c) @ Mx.Rotation(math.radians(9), 4, 'Y') @ Mx.Rotation(math.radians(8), 4, 'X') @ Mx.Translation(-c))
# C: folded, dropped flat on the floor lenses up, by his right foot
fl = copy('Shades_floor', None); fold(fl)
xf(fl, Mx.Translation((-.32, -.38, .012 - 1.645 + .03)) @ Mx.Translation(c) @ Mx.Rotation(math.radians(-90), 4, 'X') @ Mx.Rotation(math.radians(25), 4, 'Z') @ Mx.Translation(-c))
mn = min(v.co.z for v in fl.data.vertices)
for v in fl.data.vertices: v.co.z -= mn - .001
# Cam (18 Dec): one cyan eye, one purple eye. His left eye (+x) gets its own pupil material eye_black_L
fc = bpy.data.objects['Face']; eb = fc.data.materials.find('eye_black')
ml = bpy.data.materials['eye_black'].copy(); ml.name = 'eye_black_L'; fc.data.materials.append(ml); il = len(fc.data.materials) - 1
for pl in fc.data.polygons:
    if pl.material_index == eb and pl.center.x > 0: pl.material_index = il
# relaxed pose from the game's clip
with bpy.data.libraries.load(os.path.join(M, 'Marlowe player animations.blend')) as (a, b): b.actions = ['Relaxed']
rig.animation_data_create(); rig.animation_data.action = b.actions[0]
try:
    sl = rig.animation_data.action.slots
    if len(sl): rig.animation_data.action_slot = sl[0]
except Exception: pass
COL = {'skin': '#4a2e1e', 'shirt': '#9a9ca6', 'shirt_button': '#e0e0e0', 'jeans': '#8e909a', 'jeans_seam': '#7e808a', 'eye': '#f0f0f0',
       'brow': '#1a1210', 'lip': '#3a2018', 'eye_black': '#101010', 'eye_black_L': '#101010'}
h2 = lambda h: tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5))
for m in bpy.data.materials:
    if m.name in COL:
        m.use_nodes = True; bs = m.node_tree.nodes.get('Principled BSDF')
        for l in list(m.node_tree.links):
            if l.to_node == bs and l.to_socket.name == 'Base Color': m.node_tree.links.remove(l)
        bs.inputs['Base Color'].default_value = h2(COL[m.name]) + (1,); bs.inputs['Roughness'].default_value = 1; bs.inputs['Metallic'].default_value = 0
for o in bpy.data.objects:
    if o.type == 'MESH' and o.data.shape_keys:
        for k in o.data.shape_keys.key_blocks:
            if k.name == 'Blink': k.value = 0
bpy.ops.wm.save_as_mainfile(filepath=OB)
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.type in ('MESH', 'ARMATURE'): o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OG, use_selection=True, export_animations=True, export_morph=False, export_apply=False)
for o in (sh, up, col, fl): print(o.name, len(o.data.polygons), 'faces')
