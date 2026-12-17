"""Marlowe - level-40 titanium armor, PREVIEW (17 Dec 2026, Cam: tier 40 is titanium for melee).

Same shapes as the brass set (plate carrier with its Fit_<top> keys, leg guards); the helmet is the plated sport helmet
with every plate (crown, cheeks, brow, cage) PLUS the tinted visor that moto_helmet.py kept "for later armor tiers".
Three finishes, all non-metallic like the rest of the player (flat look):
  A  brushed titanium: blue-grey with fine brushed streaks
  B  heat-tinted: brushed titanium with straw / purple / blue heat colours low on the plates and at the edges
  C  anodised blue: deep blue plates, bare titanium on rivets and edges
Helmet versions: H1 visor + cage (every plate), H2 visor without the cage, H3 = H1 decimated (lower triangles).
Objects: Ti<A|B|C>_plate_carrier, Ti<A|B|C>_leg_guards, Ti<A|B|C>_helmet_<1|2|3>.

Usage: blender -b --factory-startup --python blender/run_bpy.py -- blender/titanium/ti_build.py "<brass set.blend>" <out.blend>
"""
import bpy, sys, os, math, random
import numpy as np
SRC, OUT = sys.argv[1], sys.argv[2]
bpy.ops.wm.open_mainfile(filepath=SRC)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import moto_helmet as mh

def lin(c): return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
def hexrgb(h): h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)

W = 256
rnd = np.random.default_rng(40)
def vnoise(G, seed):
    r = np.random.default_rng(seed).random((G, G))
    y, x = np.mgrid[0:W, 0:W] / W * G
    ix, iy = x.astype(int), y.astype(int); fx, fy = x - ix, y - iy
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a = r[iy % G, ix % G] * (1 - fx) + r[iy % G, (ix + 1) % G] * fx
    b = r[(iy + 1) % G, ix % G] * (1 - fx) + r[(iy + 1) % G, (ix + 1) % G] * fx
    return a * (1 - fy) + b * fy
STREAK = np.repeat(np.random.default_rng(7).random((W, 1)), W, 1)      # brushed lines run along u
STREAK = (STREAK - .5) * .10 + (vnoise(32, 3) - .5) * .05

def tex(name, base, heat=False):
    b = hexrgb(base) / 255
    img = np.ones((W, W, 4)); img[..., :3] = b * (1 + STREAK[..., None])
    if heat:   # heat colours: patches, more of them low on the piece (row 0 of the array = v 0 = low)
        # the look Cam picked (B), with its darker blues swapped for lighter ones (Cam: "just change the original darker blue for lighter")
        n = vnoise(3, 11) * .85 + vnoise(8, 12) * .15
        low = 1 - np.linspace(0, 1, W)[:, None]
        t = np.clip((n - .5 + .4 * low ** 2) * 2.4, 0, 1)             # 0 bare .. 1 blue
        ramp = np.array([hexrgb(c) / 255 for c in ('#7d8894', '#a8966a', '#7e6a88', '#6a90bc', '#86aed0')])
        k = t * (len(ramp) - 1); i = np.clip(k.astype(int), 0, len(ramp) - 2); f = (k - i)[..., None]
        heatc = ramp[i] * (1 - f) + ramp[i + 1] * f
        m = np.clip(t * 3, 0, 1)[..., None] * .85
        img[..., :3] = img[..., :3] * (1 - m) + heatc * (1 + STREAK[..., None] * .6) * m
    img[..., :3] = np.clip(img[..., :3], 0, 1) ** 2.2                    # Blender float images are linear
    im = bpy.data.images.new(name, W, W); im.pixels = img.ravel(); im.pack(); return im

def mat(name, hexcol, rough, image=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    rgb = [lin(c / 255) for c in hexrgb(hexcol)]
    bsdf.inputs['Base Color'].default_value = (*rgb, 1); bsdf.inputs['Roughness'].default_value = rough; bsdf.inputs['Metallic'].default_value = 0
    if image:
        t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = image
        m.node_tree.links.new(t.outputs['Color'], bsdf.inputs['Base Color'])
    m.diffuse_color = (*rgb, 1); return m

FIN = {
    'A': {'brass': ('#7d8894', .45, 'brush'), 'brass_shadow': ('#5c6670', .5, 'brush'), 'brass_hi': ('#b8c2cc', .35, None)},
    'B': {'brass': ('#7d8894', .45, 'heat'), 'brass_shadow': ('#5c6670', .5, 'heat'), 'brass_hi': ('#c2b07a', .35, None)},
    'C': {'brass': ('#3e5f8e', .35, 'brush'), 'brass_shadow': ('#2b4466', .4, 'brush'), 'brass_hi': ('#aab6c2', .3, None)},
}

def box_uv(ob, scale=1.6):
    me = ob.data; uv = me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        n = p.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            u, v = [(co.y, co.z), (co.x, co.z), (co.x, co.y)][ax]
            uv.data[li].uv = (u * scale, (v - .9) * scale)

def tris(ob):
    ob.data.calc_loop_triangles(); return len(ob.data.loop_triangles)

made = []
def finish(ob, mats):
    for i, m in enumerate(ob.data.materials):
        if m and m.name.split('.')[0] in mats: ob.data.materials[i] = mats[m.name.split('.')[0]]
    box_uv(ob); ob.hide_render = False; made.append(ob.name); print(f'{ob.name:28s} {tris(ob):4d} tris')

for k, spec in FIN.items():
    mats = {}
    for slot, (hexc, rough, t) in spec.items():
        im = tex(f'ti{k}_{slot}', hexc, heat=(t == 'heat')) if t else None
        mats[slot] = mat(f'ti{k}_{slot.replace("brass_", "").replace("brass", "base")}', hexc, rough, im)
    for src, suf in (('Brass_plate_carrier', 'plate_carrier'), ('Brass_leg_guards', 'leg_guards')):
        s = bpy.data.objects[src]; ob = s.copy(); ob.data = s.data.copy(); ob.name = ob.data.name = f'Ti{k}_{suf}'
        bpy.context.scene.collection.objects.link(ob); finish(ob, mats)
    for v, parts in ((1, ('crown', 'cheeks', 'brow', 'cage')), (2, ('crown', 'cheeks', 'brow'))):
        ob = mh.build_brass_helmet(f'Ti{k}_helmet_{v}', parts, visor=True); finish(ob, mats)
    # H3: H1 with fewer triangles
    s = bpy.data.objects[f'Ti{k}_helmet_1']; ob = s.copy(); ob.data = s.data.copy(); ob.name = ob.data.name = f'Ti{k}_helmet_3'
    bpy.context.scene.collection.objects.link(ob)
    d = ob.modifiers.new('dec', 'DECIMATE'); d.ratio = .62; d.use_symmetry = True; d.symmetry_axis = 'X'
    bpy.context.view_layer.objects.active = ob
    with bpy.context.temp_override(object=ob, active_object=ob):
        bpy.ops.object.modifier_move_to_index(modifier='dec', index=0); bpy.ops.object.modifier_apply(modifier='dec')
    made.append(ob.name); print(f'{ob.name:28s} {tris(ob):4d} tris')
for o in bpy.data.objects:
    if o.name.startswith('Ti') and o.type == 'MESH': o['item'] = 'Titanium preview'
print('MADE', made)
bpy.ops.wm.save_as_mainfile(filepath=OUT)





