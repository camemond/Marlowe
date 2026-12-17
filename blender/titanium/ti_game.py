"""Put Cam's titanium picks into the game's blends (17 Dec 2026).
  1. models/Marlowe player titanium set.blend: TiB (heat-tinted, lighter blue) plate carrier (with its Fit_<top> keys, copied
     from the brass carrier) and leg guards, and helmet 1 (visor + cage, 222 tris), renamed Titanium_plate_carrier,
     Titanium_leg_guards, Titanium_plated_helmet.
  2. Held_grinder in "Marlowe held items.blend": the cordless grinder, more triangles (Tool_grinder_cordless_hi), held by the
     motor body in the right fist like the hacksaw (blender/tools/tools_game.py grip code).
Usage: blender -b --factory-startup --python blender/run_bpy.py -- blender/titanium/ti_game.py <models dir> <ti.blend> <grinder preview.blend>"""
import bpy, sys, os
from mathutils import Matrix
MD, TI, GB = sys.argv[-3:]
# 1. the armor
bpy.ops.wm.open_mainfile(filepath=TI)
keep = {'TiB_plate_carrier': 'Titanium_plate_carrier', 'TiB_leg_guards': 'Titanium_leg_guards', 'TiB_helmet_1': 'Titanium_plated_helmet'}
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name not in keep: bpy.data.objects.remove(o)
for a, b in keep.items():
    o = bpy.data.objects[a]; o.name = o.data.name = b; o.hide_render = False; o.hide_set(False)
    o['item'] = b.replace('_', ' '); o['level'] = 40
    o.data.calc_loop_triangles(); print(b, len(o.data.loop_triangles), 'tris', [k.name for k in o.data.shape_keys.key_blocks][:3] if o.data.shape_keys else '')
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(MD, 'Marlowe player titanium set.blend'))
# 2. the grinder: the fist frame from tools_game.py
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools', 'tools_game.py'), encoding='utf-8').read()
part = src[src.index('bpy.ops.wm.open_mainfile'):src.index("OFF = {")]
sys.argv = sys.argv[:-3] + [MD, 'unused']
g = {'__name__': 'tg'}; exec('import bpy, sys, os, math\nimport numpy as np\nfrom mathutils import Matrix, Vector\nMD, TB = sys.argv[-2:]\n' + part, g)
# the grinder's motor body runs -.15 .. .055 along its +Z; the fist goes round the middle of it (z -.05)
Wm = g['frame'](g['K'], g['D'], g['FC'] + g['D'] * .05)
GR = ('hand.R', g['grip']('hand.R', Wm))
bpy.ops.wm.open_mainfile(filepath=os.path.join(MD, 'Marlowe held items.blend'))
old = bpy.data.objects.get('Held_grinder')
if old: bpy.data.objects.remove(old)
with bpy.data.libraries.load(GB, link=False) as (s, d): d.objects = ['Tool_grinder_cordless_hi']
o = d.objects[0]; bpy.context.scene.collection.objects.link(o); o.name = o.data.name = 'Held_grinder'; o.matrix_world = Matrix.Identity(4)
o['bone'], o['grip'] = GR
print('Held_grinder', len(o.data.polygons), 'tris')
bpy.ops.wm.save_mainfile()
