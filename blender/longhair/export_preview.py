"""Preview player glb with the long hair cuts in it: python3 -I export_preview.py <long hair blend> <out.glb>
Runs blender/export3d.py unchanged except: the Hair_* objects of the long hair blend join the story parts; a haircut that already
carries a hat's shape key keeps it (the game's cut rule is skipped for it) and its scalp patch comes from its gone_<hat> list;
long hair also gets a patch for the visor. When Cam approves cuts, these same changes go into export3d.py."""
import bpy, sys, os, json
LONG, OUT = sys.argv[-2:]
here = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(here)
s = open(os.path.join(B, 'export3d.py')).read()
def rep(a, b):
    global s
    assert s.count(a) == 1, a; s = s.replace(a, b)
rep('OUT = sys.argv[1]', 'OUT = sys.argv[-1]')
rep('M = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models")', 'M = os.path.join(os.path.dirname(%r), "models")' % B)
rep('exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "thrift_hats", "cap_hair.py")).read())', 'exec(open(os.path.join(%r, "thrift_hats", "cap_hair.py")).read())' % B)
rep('# Heavy body for NPCs (13 Dec 2026, Manny)', '''# long hair (15 Dec 2026): Hair_* from the long hair blend, already carrying Fit_<top>, Vest, Carrier and Hat_<hat> keys
with bpy.data.libraries.load(%r, link=False) as (src, dstL):
    dstL.objects = [n for n in src.objects if n.startswith("Hair_")]
for o in dstL.objects:
    bpy.context.scene.collection.objects.link(o); o.parent = RIG; o.matrix_parent_inverse.identity()
    for md in o.modifiers:
        if md.type == "ARMATURE": md.object = RIG
    for i, m in enumerate(o.data.materials):
        if m and "." in m.name and m.name.split(".")[0] in bpy.data.materials: o.data.materials[i] = bpy.data.materials[m.name.split(".")[0]]
    PARTS.append(o)
def gone_points(o, key):
    if ("gone_" + key) in o.keys(): return [o.data.vertices[i].co.copy() for i in json.loads(o["gone_" + key])]
    return removed_points(o, key)
# Heavy body for NPCs (13 Dec 2026, Manny)''' % LONG)
rep('        cut_key(o, T, THD, h.name)\n', '        if not (o.data.shape_keys and h.name in o.data.shape_keys.key_blocks): cut_key(o, T, THD, h.name)\n')
rep('sp = scalp_patch(_hd, removed_points(o, h.name), THD, "Scalp_" + h.name[4:] + "_" + o.name[5:])', 'sp = scalp_patch(_hd, gone_points(o, h.name), THD, "Scalp_" + h.name[4:] + "_" + o.name[5:])')
rep('BODY = [bpy.data.objects[n] for n in ("Hands", "Top_hoodie", "Shoes")]', '''for o in [o for o in PARTS if o.name.startswith("Hair_") and "gone_Hat_visor" in o.keys()]:  # the visor has no crown, but its band presses long hair flat
    sp = scalp_patch(_hd, gone_points(o, "Hat_visor"), THD, "Scalp_visor_" + o.name[5:])
    if sp:
        sp.parent = RIG; sp.modifiers.new("Armature", "ARMATURE").object = RIG
        if "hair" in bpy.data.materials: sp.data.materials[0] = bpy.data.materials["hair"]
        PARTS.append(sp)
BODY = [bpy.data.objects[n] for n in ("Hands", "Top_hoodie", "Shoes")]''')
exec(compile(s, 'export3d(preview)', 'exec'))
