"""Save one picked object of a preview blend as its own game blend: python3 -I pick_obj.py <in blend> <object> <new name> <out blend>"""
import bpy, sys
IN, OB, NEW, OUT = sys.argv[-4:]
bpy.ops.wm.open_mainfile(filepath=IN)
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name != OB: bpy.data.objects.remove(o)
o = bpy.data.objects[OB]; o.name = NEW; o.data.name = NEW
bpy.ops.wm.save_as_mainfile(filepath=OUT); print('saved', NEW, len(o.data.polygons), 'faces')
