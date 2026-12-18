"""Coyote brush pants (level-40 Marksmanship legs, 17 Dec 2026; preview): the padded pants' build (build_padp.py: the base jeans,
relaxed straight leg, REL env) with the canvas and leather texture from tex_brush.py. Generated from build_padp.py; same usage and env."""
"""Padded pants (mlg_pad, 14 Dec 2026, Marksmanship 30 legs; preview). Cam: "Use our jeans ... as the template", no more than 800 tris.
The approved thrift Bottom_jeans (512 tris) as it is, as Pants_padded with one baked material `mpad` (tex_padp.py, quilting painted).
TRIS below 512 gives a lower-tri version: Collapse decimate (X symmetry), weights copied back from the jeans (nearest face), UVs kept.
Relaxed straight leg (Cam): see REL below.
Usage: python3 -I build_padp.py <models dir> <texture.png> <out.blend>   env TRIS (512|384)"""
import bpy, sys, os
MD, TEX, OUT = sys.argv[-3:]
TRIS = int(os.environ.get('TRIS', 512))
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend')
RIG = bpy.data.objects['Marlowe_rig']; sc = bpy.context.scene
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name not in ('Hands', 'Shoes'): bpy.data.objects.remove(o)
def jeans():
    with bpy.data.libraries.load(MD + '/Marlowe player thrift pants.blend', link=False) as (s, d): d.objects = ['Bottom_jeans']
    o = d.objects[0]; sc.collection.objects.link(o); return o
ob = jeans(); ob.name = 'Pants_brush'; ob.data.name = 'Pants_brush'; ob.parent = RIG; ob.matrix_parent_inverse.identity()
for m in ob.modifiers:
    if m.type == 'ARMATURE': m.object = RIG
# relaxed straight leg (Cam: "Give the pants a straight leg relaxed fit", then "even looser and more straight. They kinda taper at
# the knee"): each leg ring is scaled about its own centre, REL (18%) wider, and every ring below ZS (upper thigh, z .65) takes that
# ring's width and depth, so the leg runs straight from the thigh to the hem;
# fades back to the jeans' own shape between z .70 and .84 so the seat and waist (under every top) don't change
REL = float(os.environ.get('REL', 1.18)); ZS = float(os.environ.get('ZS', .65))  # rings below ZS all take the ZS ring's size
if REL != 1:
    import statistics as _st
    vs = ob.data.vertices
    def ring(sg, z0, z1): return [v.co for v in vs if v.co.x * sg > .002 and z0 <= v.co.z <= z1]
    for sg in (1, -1):
        K = {}
        for zk in (.30, .43, .50, .57, .65, .76):
            R = ring(sg, zk - .02, zk + .02)
            K[zk] = (sum(c.x for c in R) / len(R), sum(c.y for c in R) / len(R), max(c.x for c in R) - min(c.x for c in R), max(c.y for c in R) - min(c.y for c in R))
        H = ring(sg, 0, .16); K[.10] = (sum(c.x for c in H) / len(H), sum(c.y for c in H) / len(H), max(c.x for c in H) - min(c.x for c in H), max(c.y for c in H) - min(c.y for c in H))
        ks = sorted(K)
        def at(z):
            if z <= ks[0]: return K[ks[0]]
            if z >= ks[-1]: return K[ks[-1]]
            for a, b in zip(ks, ks[1:]):
                if a <= z <= b:
                    t = (z - a) / (b - a); return tuple(p * (1 - t) + q * t for p, q in zip(K[a], K[b]))
        kn = K[ZS]
        for v in vs:
            if v.co.x * sg <= .002 or v.co.z > .84: continue
            cx, cy, wx, wy = at(v.co.z)
            fx = fy = REL
            if v.co.z < ZS: fx, fy = REL * kn[2] / wx, REL * kn[3] / wy
            f = 1. if v.co.z <= .70 else 1 - (v.co.z - .70) / .14
            fx, fy = 1 + (fx - 1) * f, 1 + (fy - 1) * f
            v.co.x = cx + (v.co.x - cx) * fx; v.co.y = cy + (v.co.y - cy) * fy
tris = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
if TRIS < tris(ob):
    bpy.context.view_layer.objects.active = ob
    dm = ob.modifiers.new('dec', 'DECIMATE'); dm.decimate_type = 'COLLAPSE'; dm.ratio = TRIS / tris(ob); dm.use_symmetry = True; dm.symmetry_axis = 'X'
    while ob.modifiers[0].name != 'dec': bpy.ops.object.modifier_move_up(modifier='dec')
    bpy.ops.object.modifier_apply(modifier='dec')
    src = jeans()
    for m in list(src.modifiers): src.modifiers.remove(m)
    for g in list(ob.vertex_groups): ob.vertex_groups.remove(g)
    for g in src.vertex_groups: ob.vertex_groups.new(name=g.name)
    dt = ob.modifiers.new('dt', 'DATA_TRANSFER'); dt.object = src; dt.use_vert_data = True
    dt.data_types_verts = {'VGROUP_WEIGHTS'}; dt.vert_mapping = 'POLYINTERP_NEAREST'; dt.layers_vgroup_select_src = 'ALL'; dt.layers_vgroup_select_dst = 'NAME'
    while ob.modifiers[0].name != 'dt': bpy.ops.object.modifier_move_up(modifier='dt')
    bpy.ops.object.modifier_apply(modifier='dt'); bpy.data.objects.remove(src)
    gi = {g.index: g for g in ob.vertex_groups}
    for v in ob.data.vertices:
        gs = sorted(v.groups, key=lambda g: -g.weight)
        for g in gs[4:]: gi[g.group].remove([v.index])
        t = sum(g.weight for g in gs[:4])
        if t > 0:
            for g in gs[:4]: gi[g.group].add([v.index], g.weight / t, 'REPLACE')
for o in list(bpy.data.objects):
    if o.type == 'ARMATURE' and o is not RIG: bpy.data.objects.remove(o)
m = bpy.data.materials.new('mbrush'); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
im = bpy.data.images.load(TEX); im.pack(); t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im
m.node_tree.links.new(t.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .85
ob.data.materials.clear(); ob.data.materials.append(m)
for p in ob.data.polygons: p.material_index = 0
print('PADP tris', tris(ob))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
