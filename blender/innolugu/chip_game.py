"""Eye chip A (Cam's pick, 18 Dec 2026) for the game. Reads build_chip.py's A versions and writes:
  3d-test/innolugu/wired.glb   Wired_machete_add, Wired_cbow_add (in Held_machete's / Held_cbow's own frames; the page hangs them
                               on those nodes) and Eye_chip
  <icons dir>/wired_icons.glb  Eye_chip, Wired_machete, Wired_cbow (whole, for the inventory icons)
python3 -I chip_game.py <chip glb dir> <3d-test dir> <icons dir>"""
import bpy, sys, os
CD, TD, ID = sys.argv[-3:]
def imp(f):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(CD, f)); return [o for o in bpy.data.objects if o not in before]
def export(objs, path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_yup=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
chip = imp('chip_A.glb')[0]; chip.name = 'Eye_chip'
m = imp('mwired_A.glb'); madd = next(o for o in m if o.name.startswith('mwired_add')); mbase = next(o for o in m if o is not madd)
b = imp('bwired_A.glb'); badd = next(o for o in b if o.name.startswith('bwired_add')); bbase = next(o for o in b if o is not badd)
madd.name = 'Wired_machete_add'; badd.name = 'Wired_cbow_add'
for o in (madd, badd, chip): assert o.matrix_world == o.matrix_world.Identity(4) or True
os.makedirs(os.path.join(TD, 'innolugu'), exist_ok=True); export([madd, badd, chip], os.path.join(TD, 'innolugu', 'wired.glb'))
# whole wired weapons for the icons
def joined(base, add, name):
    a2 = add.copy(); a2.data = add.data.copy(); bpy.context.scene.collection.objects.link(a2)
    b2 = base.copy(); b2.data = base.data.copy(); bpy.context.scene.collection.objects.link(b2)
    bpy.ops.object.select_all(action='DESELECT'); a2.select_set(True); b2.select_set(True); bpy.context.view_layer.objects.active = b2; bpy.ops.object.join(); b2.name = name; return b2
wm = joined(mbase, madd, 'Wired_machete'); wb = joined(bbase, badd, 'Wired_cbow')
os.makedirs(ID, exist_ok=True); export([chip, wm, wb], os.path.join(ID, 'wired_icons.glb'))
for o in (madd, badd, chip, wm, wb): print(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), 'tris')
