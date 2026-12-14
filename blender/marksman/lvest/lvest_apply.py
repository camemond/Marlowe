# Leather vest (Marksmanship 20 `vest`, 14 Dec 2026) on the base vest: cylindrical UVs round the body (u = angle, front centre 0.5; v = height),
# the body faces take the stitched leather texture (tex_lvest.py), the binding a dark brown leather. Shape unchanged.
# python3 -I lvest_apply.py <base vest blend> <texture png> <out blend>
import bpy, sys, math
from mathutils import Vector as V
IN, TEX, OUT = sys.argv[-3:]
bpy.ops.wm.open_mainfile(filepath=IN)
ob = bpy.data.objects['Vest_base']; me = ob.data
basis = me.shape_keys.key_blocks['Basis'].data if me.shape_keys else me.vertices
uv = me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')
Z0, Z1, YC = .95, 1.55, .003
for p in me.polygons:
    cx = sum(basis[i].co.x for i in p.vertices) / len(p.vertices)
    for li in p.loop_indices:
        c = basis[me.loops[li].vertex_index].co
        a = math.atan2(c.x, -(c.y - YC))
        if cx < 0 and a > math.pi / 2: a -= 2 * math.pi
        if cx > 0 and a < -math.pi / 2: a += 2 * math.pi
        uv.data[li].uv = (.5 + a / (2 * math.pi), (c.z - Z0) / (Z1 - Z0))
img = bpy.data.images.load(TEX); img.pack()
m = me.materials[0]; m.name = 'lvest_leather'
nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = img
nt.links.new(t.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .6
m2 = me.materials[1]; m2.name = 'lvest_edge'; m2.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.05, .03, .015, 1)
m2.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .6
bpy.ops.wm.save_as_mainfile(filepath=OUT); print('tris', sum(len(p.vertices) - 2 for p in me.polygons))
