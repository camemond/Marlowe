"""Preview glb of Innolugu's hair on his stand-in body (rest pose): python3 -I export_hair_view.py <blend> <out.glb>"""
import bpy, sys
B, O = sys.argv[-2:]
bpy.ops.wm.open_mainfile(filepath=B)
COL = {'skin': '#4a2e1e', 'shirt': '#9a9ca6', 'shirt_button': '#e0e0e0', 'jeans': '#8e909a', 'jeans_seam': '#7e808a', 'eye': '#f0f0f0',
       'brow': '#1a1210', 'lip': '#3a2018', 'eye_black': '#101010'}
h2 = lambda h: tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5))
for m in bpy.data.materials:
    if m.name in COL:
        m.use_nodes = True; b = m.node_tree.nodes.get('Principled BSDF')
        for l in list(m.node_tree.links):
            if l.to_node == b and l.to_socket.name == 'Base Color': m.node_tree.links.remove(l)
        b.inputs['Base Color'].default_value = h2(COL[m.name]) + (1,); b.inputs['Roughness'].default_value = 1; b.inputs['Metallic'].default_value = 0
ob = bpy.data.objects
for o in ob:
    if o.type == 'MESH':
        for k in (o.data.shape_keys.key_blocks if o.data.shape_keys else []):
            if k.name == 'Blink': k.value = 0
bpy.ops.object.select_all(action='DESELECT')
for o in ob:
    if o.type == 'MESH' or o.type == 'ARMATURE': o.select_set(True)
bpy.ops.export_scene.gltf(filepath=O, use_selection=True, export_animations=False, export_morph=False, export_apply=False)
