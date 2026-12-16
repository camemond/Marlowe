"""Preview player glb with extra hats in it: python3 -I export_cook_preview.py <hat blend>... <out.glb>
Runs blender/export3d.py unchanged except that every Hat_* object of the given blends joins the crowned hats (so every
haircut gets its key and scalp patch for it, by the game's own rule)."""
import bpy, sys, os
HBS, OUT = sys.argv[1:-1], sys.argv[-1]
B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
s = open(os.path.join(B, 'export3d.py')).read()
def rep(a, b):
    global s
    assert s.count(a) == 1, a; s = s.replace(a, b)
rep('OUT = sys.argv[1]', 'OUT = sys.argv[-1]')
s = s.replace('os.path.dirname(os.path.abspath(__file__))', repr(B))
rep('for h in list(dsth.objects) + list(dstb.objects) + list(dstk.objects) + list(dstm.objects) + list(dstc.objects) + list(dstbk.objects):', '''PVH = []
for hb in %r:
    with bpy.data.libraries.load(hb, link=False) as (src, dstW):
        dstW.objects = [n for n in src.objects if n.startswith("Hat_")]
    PVH += dstW.objects
for h in list(dsth.objects) + list(dstb.objects) + list(dstk.objects) + list(dstm.objects) + list(dstc.objects) + list(dstbk.objects) + PVH:''' % HBS)
exec(compile(s, 'export3d(preview)', 'exec'))
