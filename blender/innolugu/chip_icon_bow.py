"""Icon-only wired compound bow with the chip and copper bands scaled up (x2.0 picked by Cam as A, 18 Dec 2026; x2.6 was B).
python3 -I chip_icon_bow.py <chip glb dir> <icons dir>  -> <icons dir>/items2.glb (Wired_cbow_x20, Wired_cbow_x26)"""
import bpy, sys, os
from mathutils import Vector, Matrix
CD, ID = sys.argv[-2:]
bpy.ops.wm.read_factory_settings(use_empty=True)
def imp(f):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(CD, f)); return [o for o in bpy.data.objects if o not in before]
b = imp('bwired_A.glb'); badd = next(o for o in b if o.name.startswith('bwired_add')); bbase = next(o for o in b if o is not badd)
out = []
for s in (2.0, 2.6):
    a2 = badd.copy(); a2.data = badd.data.copy(); bpy.context.scene.collection.objects.link(a2)
    vs = a2.data.vertices; c = sum((v.co for v in vs), Vector()) / len(vs)
    for v in vs: v.co = c + (v.co - c) * s
    b2 = bbase.copy(); b2.data = bbase.data.copy(); bpy.context.scene.collection.objects.link(b2)
    bpy.ops.object.select_all(action='DESELECT'); a2.select_set(True); b2.select_set(True); bpy.context.view_layer.objects.active = b2; bpy.ops.object.join(); b2.name = 'Wired_cbow_x%d' % round(s * 10); out.append(b2)
w = imp('bwired_A.glb'); 
bpy.ops.object.select_all(action='DESELECT')
for o in out: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(ID, 'items2.glb'), use_selection=True, export_yup=True)
