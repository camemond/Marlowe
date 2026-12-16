"""Preview player glb with extra tops in it: python3 -I export_top_preview.py <top blend>... <out.glb>
Runs blender/export3d.py unchanged except that the Top_* objects of the given blends join the parts (before the Female key is made,
so they get it like every other top). env PREFIX (default Top_) picks other objects, e.g. PREFIX=Boots_ for shoes; several with commas (PREFIX=Chain_neck,Shades)."""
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
        dstW.objects = [n for n in src.objects if n.startswith(tuple(%r.split(',')))]
    PVO += dstW.objects
for o in PVO:
    bpy.context.scene.collection.objects.link(o); o.parent = RIG; o.matrix_parent_inverse.identity()
    for md in o.modifiers:
        if md.type == "ARMATURE": md.object = RIG
    PARTS.append(o)
# Heavy body for NPCs (13 Dec 2026, Manny)''' % (HBS, os.environ.get('PREFIX', 'Top_')))
exec(compile(s, 'export3d(preview)', 'exec'))
