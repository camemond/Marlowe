"""Titanium machete: five attempts at the heat treat on Cam's shape (17 Dec 2026, Cam: "not shapes, 5 attempts at gettign heat
treating right" / "the shape is fine but the heat treating doesnt look real enough"). Shape: machete_pick from build_machete.py
(C's clip-point blade, A's black rubber grip, 70 tris). Designed by Claude, no reference.
Every attempt starts from the same bare metal (blender/machete/build_machete2.py helpers): grain along the blade on the flats,
the bevel brushed on the diagonal and a touch brighter, fine scratches, a polished edge. The oxide is a see-through film over that
metal in titanium's real order as it gets hotter (straw, gold, bronze, purple, deep blue, light blue, pale teal); a real
heat-coloured blade is never one flat colour: the colour follows where the heat was.
  h1 spine flame   a torch run along the back: light blue at the spine, blue, purple and gold toward the edge, bare bevel
  h2 furnace       the whole blade evenly heat-coloured light blue in a furnace, slight unevenness, then the edge ground bare
  h3 torch blooms  bare brushed titanium with a few torch blooms: each a soft centre of light blue ringed by blue, purple, gold
                   and straw fading out into the bare metal
  h4 from the grip light blue on most of the blade, running down through blue and purple to a gold and bronze band by the grip
  h5 swept flame   the torch swept back and forth: wavy diagonal bands of light blue and blue with thin purple and gold seams
Usage: blender -b --factory-startup --python blender/run_bpy.py -- blender/machete/build_machete3.py <out dir>"""
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector, Matrix
OUT = sys.argv[-1]; os.makedirs(OUT, exist_ok=True)
D = os.path.dirname(os.path.abspath(__file__))
r1 = open(os.path.join(D, 'build_machete.py'), encoding='utf-8').read()
exec(r1[r1.index('import bpy'):r1.index('def tint_image')].replace("OUT = sys.argv[-1]; os.makedirs(OUT, exist_ok=True)", ""))   # B, COL, Z0, blade()
exec(r1[r1.index('def stations('):r1.index('def machete_a(')])
r2 = open(os.path.join(D, 'build_machete2.py'), encoding='utf-8').read()
exec(r2[r2.index('W, H = 128, 512'):r2.index('# ---------------------------------------------------------------- blade mesh')])
exec(r2[r2.index('# ---------------------------------------------------------------- blade textures'):r2.index('def F_anodised')])
exec(r2[r2.index('def image('):r2.index('def finish(')])
G, BV = .78, .93          # this blade's cross-section: grind line (start of the V bevel) at u .78; a thin polished edge from .93

def ring_level(d):
    """distance from a heat centre (0 hot .. 1 cold) -> oxide level: the full sequence out to bare"""
    return np.clip(1 - d, 0, 1) ** 1.15

def h1():
    met = metal('#9aa1a8', grind=G, bev=BV, seed=4)
    wob = (noise(3, 14, 11) - .5) * .14 + (noise(10, 40, 21) - .5) * .04
    lev = np.clip(1.0 - (U + wob) / .72, 0, 1) ** .75
    return keep_edge(tint(met, lev, .62), met, BV)
def h2():
    met = metal('#959ca3', grind=G, bev=BV, seed=3)
    lev = .84 + (noise(3, 10, 31) - .5) * .12 + (noise(12, 40, 32) - .5) * .03
    lev = lev - .1 * sstep(.5, .78, U)                                       # a little less colour toward the bevel
    return keep_edge(tint(met, np.clip(lev, 0, 1), .62), met, BV)
def h3():
    met = metal('#9aa1a8', grind=G, bev=BV, seed=5)
    lev = np.zeros((H, W))
    for cv, cu, rad in [(.18, .35, .10), (.52, .55, .13), (.80, .30, .09), (.66, .15, .06)]:   # rad: in blade lengths (40 cm)
        wob = (noise(5, 16, int(cv * 100)) - .5) * .3
        d = np.sqrt(((U - cu) * 4.4) ** 2 + ((V - cv) * 40) ** 2) / (rad * 40) + wob * .3   # in cm: the blade is 4.4 wide, 40 long
        lev = np.maximum(lev, ring_level(d))
    return keep_edge(tint(met, lev, .65), met, BV)
def h4():
    met = metal('#959ca3', grind=G, bev=BV, seed=6)
    wob = (noise(6, 6, 13) - .5) * .07 + (U - .5) * .05
    lev = np.clip(.30 + (V + wob) * 2.1, 0, .88)                              # straw/gold by the grip, light blue by a third of the way
    return keep_edge(tint(met, lev, .62), met, BV)
def h5():
    met = metal('#9aa1a8', grind=G, bev=BV, seed=8)
    ph = V * 9 + U * 1.6 + (noise(3, 10, 41) - .5) * 1.4                     # wavy diagonal sweeps
    band = (np.sin(ph * np.pi) * .5 + .5)
    lev = .62 + .30 * band - .22 * np.exp(-((band - .08) / .06) ** 2)        # light blue/blue, a thin warmer seam at each trough
    return keep_edge(tint(met, np.clip(lev, 0, 1), .62), met, BV)

def build(key, fin):
    b = B(); uvs = {}
    L = Z0 + .40
    prof = [(Z0, .013, -.030), (Z0 + .04, .013, -.034), (Z0 + .25, .013, -.040), (Z0 + .32, .013, -.041), (L - .05, .013, -.040),
            (L - .045, .006, -.040), (L, -.034, -.034)]
    blade(b, [prof[0], prof[2], prof[4], prof[5], prof[6]], .005, uvs)
    b.tube([(-.009, 0, -.068), (-.009, 0, .0), (-.009, 0, .072)], [(.021, .015), (.0155, .0125), (.017, .013)], 6, 'rubber')
    name = 'Machete_' + key
    o = b.done(name); me = o.data; uv = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        for li in p.loop_indices:
            co = tuple(round(c, 6) + 0.0 for c in me.vertices[me.loops[li].vertex_index].co); uv.data[li].uv = uvs.get(co, (.02, .02))
    m = bpy.data.materials.new('ti_' + key); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    tx = m.node_tree.nodes.new('ShaderNodeTexImage'); tx.image = image('ti_' + key, fin())
    m.node_tree.links.new(tx.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .42; bs.inputs['Metallic'].default_value = 0
    for i, s in enumerate(me.materials):
        if s and s.name == 'tool_blade_ti': me.materials[i] = m
    return o

ITEMS = {'h1_spine': h1, 'h2_furnace': h2, 'h3_blooms': h3, 'h4_grip': h4, 'h5_swept': h5}
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for key, fin in ITEMS.items():
    o = build(key, fin); o.name = o.data.name = 'Tool_%s_lo' % key
    for q in bpy.data.objects: q.select_set(q is o)
    bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'tool_%s_lo.glb' % key), use_selection=True, export_yup=True, export_apply=True)
    print('TOOL', key, len(o.data.polygons), 'tris')
for im in bpy.data.images:
    if im.name.startswith('ti_'): im.filepath_raw = os.path.join(OUT, im.name + '.png'); im.file_format = 'PNG'; im.save()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'Marlowe machete heat treats.blend'))
