"""Preview player glb with the female body keys: python3 -I export_female_preview.py <out.glb>
export3d.py unchanged, plus shape keys Female (strength .7) and FemaleB (1.0) on Head, Hands, the gloves and every Top_* / Bottom_* / Pants_*."""
import bpy, sys, os
OUT = sys.argv[-1]
B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
s = open(os.path.join(B, 'export3d.py')).read()
def rep(a, b):
    global s
    assert s.count(a) == 1, a; s = s.replace(a, b)
rep('OUT = sys.argv[1]', 'OUT = sys.argv[-1]')
s = s.replace('os.path.dirname(os.path.abspath(__file__))', repr(B))
rep('BODY = [bpy.data.objects[n]', '''exec(open(os.path.join(%r, "story_npcs", "female", "female_field.py")).read())
for o in [o for o in bpy.data.objects if o.type == "MESH" and (o.name in ("Head", "Hands") or o.name.startswith(("Top_", "Bottom_", "Pants_", "Gloves_"))) and o.name != "Top_hoodie"]:
    if not o.data.shape_keys: o.shape_key_add(name="Basis")
    bs = o.data.shape_keys.key_blocks[0]; mw = o.matrix_world; mi = mw.inverted()
    for nm, st in (("Female", .7), ("FemaleB", 1.)):
        kb = o.shape_key_add(name=nm, from_mix=False)
        for v, d in zip(bs.data, kb.data): d.co = mi @ female(mw @ v.co, st)
    print("female keys", o.name)
BODY = [bpy.data.objects[n]''' % os.path.join(B))
exec(compile(s, 'export3d(preview)', 'exec'))
