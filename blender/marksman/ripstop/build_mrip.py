"""Ripstop utility pants (mlg_rip, 14 Dec 2026, Marksmanship 10 legs; preview). Cam: "Build them from the base jeans".
The approved thrift Bottom_jeans (512 tris) exactly as it is, no geometry change (like the canvas jacket); only the look changes:
object/mesh Pants_ripstop, one material `mrip` with the baked grey ripstop texture from tex_mrip.py (not tinted by the page).
Same shape as the jeans, so every jeans clip check (tops, leg guards) holds.
Usage: python3 -I build_mrip.py <models dir> <texture.png> <out.blend>"""
import bpy, sys
MD, TEX, OUT = sys.argv[-3:]
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend')
RIG = bpy.data.objects['Marlowe_rig']
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name not in ('Hands', 'Shoes'): bpy.data.objects.remove(o)
with bpy.data.libraries.load(MD + '/Marlowe player thrift pants.blend', link=False) as (s, d): d.objects = ['Bottom_jeans']
ob = d.objects[0]; bpy.context.scene.collection.objects.link(ob)
ob.name = 'Pants_ripstop'; ob.data.name = 'Pants_ripstop'; ob.parent = RIG; ob.matrix_parent_inverse.identity()
for m in ob.modifiers:
    if m.type == 'ARMATURE': m.object = RIG
for o in list(bpy.data.objects):
    if o.type == 'ARMATURE' and o is not RIG: bpy.data.objects.remove(o)
m = bpy.data.materials.new('mrip'); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
im = bpy.data.images.load(TEX); im.pack(); t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im
m.node_tree.links.new(t.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .85
ob.data.materials.clear(); ob.data.materials.append(m)
for p in ob.data.polygons: p.material_index = 0
print('RIP tris', sum(len(p.vertices) - 2 for p in ob.data.polygons), 'uv', [u.name for u in ob.data.uv_layers])
bpy.ops.wm.save_as_mainfile(filepath=OUT)
