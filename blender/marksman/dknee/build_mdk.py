"""Double-knee work pants (mlg_dk, 14 Dec 2026, Marksmanship 20 legs; preview). Cam: base jeans approach approved ("Each approach is good").
The approved thrift Bottom_jeans (512 tris) exactly as it is, no geometry change (like the canvas jacket); only the look changes:
object/mesh Pants_dk, one material `mdk` with the baked tan-brown canvas texture from tex_mdk.py (not tinted by the page).
Same shape as the jeans, so every jeans clip check (tops, leg guards) holds.
Usage: python3 -I build_mdk.py <models dir> <texture.png> <out.blend>"""
import bpy, sys
MD, TEX, OUT = sys.argv[-3:]
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend')
RIG = bpy.data.objects['Marlowe_rig']
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name not in ('Hands', 'Shoes'): bpy.data.objects.remove(o)
with bpy.data.libraries.load(MD + '/Marlowe player thrift pants.blend', link=False) as (s, d): d.objects = ['Bottom_jeans']
ob = d.objects[0]; bpy.context.scene.collection.objects.link(ob)
ob.name = 'Pants_dk'; ob.data.name = 'Pants_dk'; ob.parent = RIG; ob.matrix_parent_inverse.identity()
for m in ob.modifiers:
    if m.type == 'ARMATURE': m.object = RIG
for o in list(bpy.data.objects):
    if o.type == 'ARMATURE' and o is not RIG: bpy.data.objects.remove(o)
m = bpy.data.materials.new('mdk'); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
im = bpy.data.images.load(TEX); im.pack(); t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im
m.node_tree.links.new(t.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .85
ob.data.materials.clear(); ob.data.materials.append(m)
for p in ob.data.polygons: p.material_index = 0
print('DK tris', sum(len(p.vertices) - 2 for p in ob.data.polygons), 'uv', [u.name for u in ob.data.uv_layers])
bpy.ops.wm.save_as_mainfile(filepath=OUT)
