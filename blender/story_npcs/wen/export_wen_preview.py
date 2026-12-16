"""Preview player glb with extra haircuts in it: python3 -I export_wen_preview.py <hair/beard blend>... <out.glb>
Runs blender/export3d.py unchanged except that the Hair_* / Beard_* objects of the given blends join the parts (so they get the hat keys,
scalp patches and the welding hood key like every other cut)."""
import bpy, sys, os
HBS, OUT = sys.argv[1:-1], sys.argv[-1]
B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
s = open(os.path.join(B, 'export3d.py')).read()
def rep(a, b):
    global s
    assert s.count(a) == 1, a; s = s.replace(a, b)
rep('OUT = sys.argv[1]', 'OUT = sys.argv[-1]')
s = s.replace('os.path.dirname(os.path.abspath(__file__))', repr(B))
rep('# Heavy body for NPCs (13 Dec 2026, Manny)', '''PVO = []
for hb in %r:
    with bpy.data.libraries.load(hb, link=False) as (src, dstW):
        dstW.objects = [n for n in src.objects if n.startswith(("Hair_", "Beard_"))]
    PVO += dstW.objects
for o in PVO:
    bpy.context.scene.collection.objects.link(o); o.parent = RIG; o.matrix_parent_inverse.identity()
    for md in o.modifiers:
        if md.type == "ARMATURE": md.object = RIG
    for i, m in enumerate(o.data.materials):
        if m and "." in m.name and m.name.split(".")[0] in bpy.data.materials: o.data.materials[i] = bpy.data.materials[m.name.split(".")[0]]
    PARTS.append(o)
# Heavy body for NPCs (13 Dec 2026, Manny)''' % HBS)
exec(compile(s, 'export3d(preview)', 'exec'))
