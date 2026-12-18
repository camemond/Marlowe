"""Titanium machete, sharpened edge (17 Dec 2026, Cam: "grind down the blade as if it was sharpened and the heat treat was removed
from just the sharp part"). Same shape and plate carrier finish as build_machete4.py; the edge bevel (from the grind line at 78%
of the width to the edge, both sides, and the point) gets its own material 'ti_ground': bare ground titanium, light grey, with
fine grinding scratches running across the bevel at a slant. The bevel faces get their own UVs (u: 0 at the grind line .. 1 at
the edge, v: grip .. point) so the texture knows where the grind line is.
  A  crisp: bare metal right up to the grind line.
  B  heat fade: the heat colours show in a thin band where the grinding stopped (blue -> purple -> straw -> bare), as when an edge
     is ground after heat treating and the last of the oxide feathers out.
No new triangles. Usage: blender -b --factory-startup --python blender/run_bpy.py -- blender/machete/build_machete5.py <ti.blend> <out dir>"""
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector, Matrix
TI, OUT = sys.argv[-2:]; os.makedirs(OUT, exist_ok=True)
D = os.path.dirname(os.path.abspath(__file__))
r1 = open(os.path.join(D, 'build_machete.py'), encoding='utf-8').read()
exec(r1[r1.index('import bpy'):r1.index('def tint_image')].replace("OUT = sys.argv[-1]; os.makedirs(OUT, exist_ok=True)", ""))
exec(r1[r1.index('def stations('):r1.index('def machete_a(')])
tb = open(os.path.join(D, '..', 'titanium', 'ti_build.py'), encoding='utf-8').read()
exec(tb[tb.index('def box_uv('):tb.index('def tris(')])
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
with bpy.data.libraries.load(TI, link=False) as (s, d): d.materials = ['tiB_base']
TIM = d.materials[0]
SHARP = .78
def ground_tex(name, fade):
    W, H = 64, 512; rng = np.random.default_rng(7)
    u = (np.arange(W) + .5) / W; v = (np.arange(H) + .5) / H; U, V = np.meshgrid(u, v)
    base = np.array([.70, .71, .72])                                   # bare ground titanium (sRGB)
    # grinding scratches: fine streaks across the bevel at a slant, plus a little mottling
    s = np.zeros((H, W))
    for _ in range(260):
        v0 = rng.random(); a = .35 + rng.random() * .15; w = rng.random() * .5 + .5; amp = (rng.random() - .5) * .16
        d = np.abs(((V - v0 - (U - .5) * a * W / H * 4) * H + H / 2) % H - H / 2)
        s += amp * np.exp(-(d / w) ** 2)
    mott = np.repeat(np.repeat(rng.random((H // 32, W // 8)), 32, 0), 8, 1); mott = (mott - .5) * .05
    img = base[None, None, :] + (s + mott)[:, :, None]
    img += (U[:, :, None] - .5) * .06                                  # a touch brighter toward the edge (the finest grit)
    if fade:   # thin band of the heat colours where the grinding stopped: blue -> purple -> straw -> bare (u 0 .. .48, about half the bevel)
        stops = [(0, (.45, .63, .80)), (.12, (.52, .44, .72)), (.24, (.74, .56, .36)), (.36, (.80, .70, .48)), (.48, base)]
        col = np.zeros((W, 3))
        for i, x in enumerate(u):
            for (x0, c0), (x1, c1) in zip(stops, stops[1:]):
                if x0 <= x <= x1 or (x > stops[-1][0] and (x0, c0) == stops[-2]):
                    t = min(1, (x - x0) / (x1 - x0)); col[i] = np.array(c0) * (1 - t) + np.array(c1) * t; break
        wav = .03 * np.sin(V * 40 + rng.random() * 6)                  # the band's edge wanders a little
        tt = np.clip((U + wav) / .48, 0, 1)[:, :, None]
        ci = np.clip(((U + wav) * W).astype(int), 0, W - 1)
        img = col[ci] * (1 - tt) + img * tt + (s + mott)[:, :, None] * tt * 0 + (s * .5)[:, :, None] * (1 - tt)
    img = np.clip(img, 0, 1)
    im = bpy.data.images.new(name, W, H); im.pixels[:] = np.concatenate([img[::1], np.ones((H, W, 1))], 2).ravel().astype(np.float32)
    im.pack(); return im
def ground_mat(name, fade):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = ground_tex(name + '_tex', fade); t.interpolation = 'Linear'
    nt.links.new(t.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Metallic'].default_value = 0; bs.inputs['Roughness'].default_value = .38
    return m
GM = {'groundA': ground_mat('ti_ground', False), 'groundB': ground_mat('ti_ground_fade', True)}
def build(key, hi):
    b = B(); uvs = {}
    L = Z0 + .40
    prof = [(Z0, .013, -.030), (Z0 + .04, .013, -.034), (Z0 + .25, .013, -.040), (Z0 + .32, .013, -.041), (L - .05, .013, -.040),
            (L - .045, .006, -.040), (L, -.034, -.034)]
    blade(b, stations(prof, 9) if hi else [prof[0], prof[2], prof[4], prof[5], prof[6]], .005, uvs)
    n = 8 if hi else 6
    b.tube([(-.009, 0, -.068), (-.009, 0, -.06), (-.009, 0, -.02), (-.009, 0, .03), (-.009, 0, .062), (-.009, 0, .072)] if hi else
           [(-.009, 0, -.068), (-.009, 0, .0), (-.009, 0, .072)],
           [(.021, .015), (.017, .013), (.0155, .0125), (.0165, .013), (.016, .0125), (.017, .013)] if hi else [(.021, .015), (.0155, .0125), (.017, .013)], n, 'rubber')
    lev = 'hi' if hi else 'lo'; o = b.done('Tool_%s_%s' % (key, lev)); me = o.data
    bi = None
    for i, s in enumerate(me.materials):
        if s and s.name == 'tool_blade_ti': me.materials[i] = TIM; bi = i
    box_uv(o)
    if key == 'carrier': return o, lev
    me.materials.append(GM[key]); gi = len(me.materials) - 1
    tipz = max(v.co.z for v in me.vertices); uvl = me.uv_layers['UVMap']; ng = 0
    for p in me.polygons:
        if p.material_index != bi or abs(p.normal.z) > .9: continue
        vs = [me.vertices[k].co for k in p.vertices]
        if not any(abs(c.y) < 1e-6 and c.z < tipz - 1e-6 for c in vs): continue
        p.material_index = gi; ng += 1
        for li in p.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co; uu, vv = uvs[tuple(round(x, 6) for x in c)]
            uvl.data[li].uv = ((uu - SHARP) / (1 - SHARP) if uu >= SHARP - 1e-6 else .5, vv)
    print('ground faces', key, lev, ng)
    return o, lev
for key in ('carrier', 'groundA', 'groundB'):
    for hi in (False, True):
        o, lev = build(key, hi)
        for q in bpy.data.objects: q.select_set(q is o)
        bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'tool_%s_%s.glb' % (key, lev)), use_selection=True, export_yup=True, export_apply=True)
        print('TOOL', key, lev, len(o.data.polygons), 'tris')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'Marlowe machete ground edge.blend'))
