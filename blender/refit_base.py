"""A copy of the rigged base wearing one of the new thrift tops (and the new jeans) under the old names, so the approved
armor scripts (brass_set.py, carrier_fit.py) fit to it unchanged: Top_<key> -> Top_hoodie, story Bottom_jeans -> Bottom_jeans.
Usage: python -I refit_base.py "Marlowe player rigged.blend" "Marlowe player story parts.blend" <key> out.blend"""
import bpy, sys
BASE, PARTS, KEY, OUT = sys.argv[1:5]
bpy.ops.wm.open_mainfile(filepath=BASE)
RIG = bpy.data.objects["Marlowe_rig"]
for n in ("Top_hoodie", "Bottom_jeans"):
    bpy.data.objects.remove(bpy.data.objects[n])
with bpy.data.libraries.load(PARTS, link=False) as (s, d):
    d.objects = ["Top_" + KEY, "Bottom_jeans"]
for o, n in zip(d.objects, ("Top_hoodie", "Bottom_jeans")):
    bpy.context.scene.collection.objects.link(o); o.name = n
    o.parent = RIG; o.matrix_parent_inverse.identity()
    for md in o.modifiers:
        if md.type == "ARMATURE": md.object = RIG
for o in list(bpy.data.objects):
    if o.type == "ARMATURE" and o is not RIG: bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
