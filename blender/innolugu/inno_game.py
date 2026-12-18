"""Innolugu's own pieces for the game (18 Dec 2026, all picked by Cam): hair C (Hair_innoC, 303 tris), tie A lo (9), pocket square A lo (2),
and the sunglasses folded for the floor (Shades_floor, 114). Read from models/preview/innolugu/suit.blend and written as plain meshes in
the rig's rest space (the page hangs hair on the head bone, tie and square on the chest bone, using the body's bind matrices) to
3d-test/innolugu/inno.glb. The floor glasses are centred on x/z with their lowest point at 0.
python3 -I inno_game.py <suit.blend> <out glb>"""
import bpy, sys
B, OUT = sys.argv[-2:]
bpy.ops.wm.open_mainfile(filepath=B)
keep = {'Hair_innoC': 'Inno_hair', 'TieA_lo': 'Inno_tie', 'SqA_lo': 'Inno_square', 'Shades_floor': 'Inno_floor_shades'}
out = []
for src, name in keep.items():
    o = bpy.data.objects[src]; c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c)
    mw = o.matrix_world.copy(); c.parent = None; c.matrix_world = mw
    for md in list(c.modifiers): c.modifiers.remove(md)
    for g in list(c.vertex_groups): c.vertex_groups.remove(g)
    c.data.transform(c.matrix_world); c.matrix_world.identity(); c.name = name
    if name == 'Inno_floor_shades':
        vs = c.data.vertices; cx = sum(v.co.x for v in vs) / len(vs); cy = sum(v.co.y for v in vs) / len(vs); mz = min(v.co.z for v in vs)
        for v in vs: v.co.x -= cx; v.co.y -= cy; v.co.z -= mz
    out.append(c)
bpy.ops.object.select_all(action='DESELECT')
for c in out: c.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT, use_selection=True, export_yup=True, export_animations=False, export_skins=False)
for c in out: print(c.name, sum(len(p.vertices) - 2 for p in c.data.polygons), 'tris', [m.name for m in c.data.materials])
