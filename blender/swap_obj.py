"""Swap named objects in a model blend for the same-named objects from another blend (rebinding them to the
target's rig). Used to rebuild only the plate carrier on a new base without touching the approved helmet, leg
guards and knuckles.
Usage: python -I swap_obj.py target.blend source.blend Name [Name ...]   (saves target in place)
"""
import bpy, sys
TGT, SRC, NAMES = sys.argv[1], sys.argv[2], sys.argv[3:]
bpy.ops.wm.open_mainfile(filepath=TGT)
RIG = bpy.data.objects["Marlowe_rig"]
for n in NAMES:
    old = bpy.data.objects.get(n)
    assert old is not None, n
    bpy.data.objects.remove(old)
with bpy.data.libraries.load(SRC, link=False) as (src, dst):
    dst.objects = list(NAMES)
for o in dst.objects:
    bpy.context.scene.collection.objects.link(o)
    o.parent = RIG; o.matrix_parent_inverse.identity()
    for md in o.modifiers:
        if md.type == "ARMATURE": md.object = RIG
    # the appended copy brings its own materials as 'brass.002' etc.; use the target's own (the tier script
    # swaps materials by name, and found none on the renamed copies: the steel carrier came out brass)
    for i, m in enumerate(o.data.materials):
        base = m.name.split(".")[0] if m else None
        if base and base != m.name and bpy.data.materials.get(base): o.data.materials[i] = bpy.data.materials[base]
    o.data.calc_loop_triangles(); print("swapped", o.name, len(o.data.loop_triangles), "tris", [m.name for m in o.data.materials])
for o in list(bpy.data.objects):
    if o.type == "ARMATURE" and o is not RIG: bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=TGT)
