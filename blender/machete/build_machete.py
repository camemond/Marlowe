"""Titanium machete (level-40 melee weapon) PREVIEW (17 Dec 2026, Cam: "can we do the machete"). Designed by Claude, no reference,
no brand marks. Same frame as blender/tools/build_tools.py: the grip's middle at the origin, the blade up along +Z, the flat of the
blade facing -Y, the cutting edge toward -X.
  A field   straight 45 cm blade, a slight belly and an upswept point; black rubber grip with a flared butt
  B bolo    38 cm blade that widens toward a heavy rounded belly near the tip; olive cord-wrapped grip
  C clip    40 cm straight blade with an angled clipped point and saw teeth on the spine by the grip; dark slab grip with a
            finger groove
The blade is heat-tinted titanium like the scrap Cam approved (bare by the grip, gold, bronze, purple, deep and light blue, bare at
the point) with a bare sharpened edge along the cutting side. Two sizes each (hi, lo).
Usage: blender -b --factory-startup --python blender/run_bpy.py -- blender/machete/build_machete.py <out dir>"""
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector, Matrix
OUT = sys.argv[-1]; os.makedirs(OUT, exist_ok=True)
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools', 'build_tools.py'), encoding='utf-8').read()
exec(src[src.index('COL = {'):src.index('def shovel')])            # COL, mat, B (mesh builder), RX, RY
COL.update({'rubber': '#232426', 'cord': '#4a5038', 'cord_dk': '#363b2a', 'slab': '#34332f', 'ti_bare': '#8a929a', 'blade_ti': '#8a929a'})
Z0 = .072   # where the blade leaves the grip

def blade(b, st, th, uvs, sharp=.78):
    """st: stations (z, x_spine, x_edge) from the grip to the point; the last one is the point (x_spine == x_edge).
    Cross-section: flat spine (thickness th), flats down to a grind line at `sharp` of the width, a V bevel to the edge.
    uvs[vert] = (u spine 0 .. edge 1, v grip 0 .. point 1)."""
    zt = st[-1][0]; rings = []
    for z, xs, xe in st[:-1]:
        t = th * (1 - .55 * (z - Z0) / (zt - Z0))            # distal taper
        xg = xs + (xe - xs) * sharp; v = (z - Z0) / (zt - Z0)
        ring = [((xs, -t / 2, z), 0), ((xg, -t / 2, z), sharp), ((xe, 0, z), 1), ((xg, t / 2, z), sharp), ((xs, t / 2, z), 0)]
        rs = []
        for co, u in ring:
            vv = b.bm.verts.new(co); uvs[tuple(round(c, 6) for c in co)] = (u, v); rs.append(vv)
        rings.append(rs)
    tip = b.bm.verts.new((st[-1][1], 0, zt)); uvs[(round(st[-1][1], 6), 0.0, round(zt, 6))] = (.5, 1)
    n = 5
    for a, c in zip(rings, rings[1:]):
        for k in range(n): b.face([a[k], a[(k + 1) % n], c[(k + 1) % n], c[k]], 'blade_ti')
    r = rings[-1]
    for k in range(n): b.face([r[k], r[(k + 1) % n], tip], 'blade_ti')
    b.face(rings[0][::-1], 'blade_ti')

def tint_image():
    """u across the blade (spine 0 .. edge 1), v along it (grip 0 .. point 1): the scrap's heat bands, a bare sharpened edge"""
    W, H = 64, 256
    stops = [(0, '#8a929a'), (.08, '#8a929a'), (.18, '#c8b070'), (.27, '#c89a48'), (.36, '#9a6a50'), (.45, '#7a4a88'),
             (.55, '#3a4aa0'), (.67, '#4a78b8'), (.80, '#8aa8c0'), (.92, '#8a929a'), (1, '#8a929a')]
    hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) / 255
    u = np.arange(W) / (W - 1); v = np.arange(H) / (H - 1)
    wob = .025 * np.sin(u * 5 + 1) + .012 * np.sin(u * 17)
    vv = np.clip(v[:, None] + wob[None, :], 0, 1); img = np.zeros((H, W, 3))
    for (a, ca), (b2, cb) in zip(stops, stops[1:]):
        m = (vv >= a) & (vv <= b2); f = ((vv - a) / max(b2 - a, 1e-6))[m][:, None]; f = f * f * (3 - 2 * f)
        img[m] = hx(ca) * (1 - f) + hx(cb) * f
    e = np.clip((u - .80) / .12, 0, 1); e = (e * e * (3 - 2 * e))[None, :, None]          # bare bright edge
    img = img * (1 - e) + hx('#c4c9ce') * e
    streak = (np.random.default_rng(7).random(H) - .5) * .06                              # brushed along the blade
    img = np.clip(img * (1 + streak[:, None, None]), 0, 1)
    px = np.ones((H, W, 4)); px[..., :3] = img ** 2.2
    im = bpy.data.images.new('machete_tint', W, H); im.pixels = px.ravel(); im.pack(); return im
TINT = None

def spots_image():
    """Cam's pick (17 Dec 2026), second go (Cam: "it looks too much like paint and not an actual heat treat. make the blue more
    see through"): brushed bare titanium underneath, a thin see-through light-blue oxide over it, and a few soft heat-treat
    spots where the oxide runs blue -> purple -> gold. The brushing shows through every colour; the sharpened edge is bare."""
    W, H = 64, 256; rng = np.random.default_rng(11)
    def noise(gw, gh, seed):
        r = np.random.default_rng(seed); g = r.random((gh + 1, gw + 1)); y = np.linspace(0, gh, H); x = np.linspace(0, gw, W)
        y0 = np.floor(y).astype(int).clip(0, gh - 1); x0 = np.floor(x).astype(int).clip(0, gw - 1); fy = (y - y0)[:, None]; fx = (x - x0)[None, :]
        fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
        a = g[y0][:, x0]; b2 = g[y0][:, x0 + 1]; c = g[y0 + 1][:, x0]; d = g[y0 + 1][:, x0 + 1]
        return (a * (1 - fx) + b2 * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy
    hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) / 255
    # brushed titanium: grey with fine streaks along the blade (rows of v share a value, a little noise across)
    row = (rng.random(W) - .5) * .10; fine = (rng.random((H, W)) - .5) * .035
    metal = np.ones((H, W, 3)) * hx('#9aa2aa'); metal *= (1 + row[None, :, None] + fine[..., None])
    # oxide colour: light blue everywhere, spots running deeper blue, purple, gold toward their hearts (soft, no hard rings)
    n = noise(3, 9, 8) * .75 + noise(6, 18, 4) * .25
    s = np.clip((n - .44) / .36, 0, 1); s = s * s * (3 - 2 * s)
    ramp = [(0, '#8ab4dc'), (.35, '#5a7ec8'), (.62, '#6a5aa0'), (.82, '#9a7a70'), (1, '#c8a860')]
    col = np.zeros((H, W, 3))
    for (a, ca), (b2, cb) in zip(ramp, ramp[1:]):
        m = (s >= a) & (s <= b2); f = ((s - a) / (b2 - a))[m][:, None]; col[m] = hx(ca) * (1 - f) + hx(cb) * f
    # see-through: the oxide only tints the metal (about 45%, a bit more in the spots); brightness keeps the brushing
    a = (.42 + .2 * s + .05 * noise(4, 14, 5))[..., None]
    lum = metal.mean(-1, keepdims=True) / hx('#9aa2aa').mean()
    img = metal * (1 - a) + col * lum * a
    u = np.arange(W) / (W - 1); e = np.clip((u - .80) / .12, 0, 1); e = (e * e * (3 - 2 * e))[None, :, None]
    img = img * (1 - e) + hx('#c4c9ce') * lum * e
    px = np.ones((H, W, 4)); px[..., :3] = np.clip(img, 0, 1)   # a byte image keeps sRGB values as given
    im = bpy.data.images.new('machete_spots', W, H); im.pixels = px.ravel(); im.pack(); return im

def finish(b, uvs, name, spots=False):
    o = b.done(name); me = o.data
    # done() renumbers the verts: rebuild the map by position (blade verts are all distinct)
    pos = uvs
    uv = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        for li in p.loop_indices:
            co = tuple(round(c, 6) + 0.0 for c in me.vertices[me.loops[li].vertex_index].co); uv.data[li].uv = pos.get(co, (0, 0))
    global TINT
    mn = 'ti_blade_spots' if spots else 'ti_blade'; m = bpy.data.materials.get(mn)
    if not m:
        m = bpy.data.materials.new(mn); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
        tx = m.node_tree.nodes.new('ShaderNodeTexImage')
        if spots: tx.image = spots_image()
        else: tx.image = TINT or tint_image(); TINT = tx.image
        m.node_tree.links.new(tx.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .38; bs.inputs['Metallic'].default_value = 0
    for i, s in enumerate(me.materials):
        if s and s.name == 'tool_blade_ti': me.materials[i] = m
    return o

def stations(prof, n):
    """resample a profile [(z, xs, xe)...] to n stations (keeping the first and the point)"""
    zs = [p[0] for p in prof]; out = []
    for i in range(n):
        z = zs[0] + (zs[-1] - zs[0]) * (i / (n - 1)) ** .9
        for a, c in zip(prof, prof[1:]):
            if a[0] <= z <= c[0] + 1e-9:
                t = (z - a[0]) / max(c[0] - a[0], 1e-9); out.append((z, a[1] + (c[1] - a[1]) * t, a[2] + (c[2] - a[2]) * t)); break
    out[-1] = prof[-1]; return out

def machete_a(hi):
    b = B(); uvs = {}
    L = Z0 + .45
    prof = [(Z0, .012, -.030), (Z0 + .03, .012, -.034), (Z0 + .20, .012, -.040), (Z0 + .34, .011, -.046), (Z0 + .40, .008, -.042),
            (L - .03, .010, -.020), (L, .013, .013)]
    blade(b, stations(prof, 9 if hi else 5) if hi else [prof[0], prof[2], prof[3], prof[5], prof[6]], .0045, uvs)
    n = 8 if hi else 6
    b.tube([(-.009, 0, -.068), (-.009, 0, -.06), (-.009, 0, -.02), (-.009, 0, .03), (-.009, 0, .062), (-.009, 0, .072)] if hi else
           [(-.009, 0, -.068), (-.009, 0, .0), (-.009, 0, .072)],
           [(.021, .015), (.017, .013), (.0155, .0125), (.0165, .013), (.016, .0125), (.017, .013)] if hi else [(.021, .015), (.0155, .0125), (.017, .013)], n, 'rubber')
    return finish(b, uvs, 'Machete_A')

def machete_b(hi):
    b = B(); uvs = {}
    L = Z0 + .38
    prof = [(Z0, .011, -.026), (Z0 + .06, .011, -.030), (Z0 + .18, .011, -.044), (Z0 + .27, .011, -.058), (Z0 + .33, .008, -.056),
            (L - .015, .002, -.034), (L, -.012, -.012)]
    blade(b, stations(prof, 9 if hi else 5) if hi else [prof[0], prof[2], prof[3], prof[5], prof[6]], .006, uvs)
    n = 8 if hi else 6
    if hi:   # cord wrap: rings of slightly fatter tube with dark gaps
        zs = [-.064 + k * .016 for k in range(9)]
        for k in range(len(zs) - 1):
            b.tube([(-.008, 0, zs[k] + .001), (-.008, 0, zs[k + 1] - .001)], [(.0165, .0135)] * 2, n, 'cord' if k % 2 == 0 else 'cord_dk', caps=(k == 0, k == len(zs) - 2))
        b.tube([(-.008, 0, -.078), (-.008, 0, -.066)], [(.019, .015), (.017, .0135)], n, 'slab')            # butt cap
    else:
        b.tube([(-.008, 0, -.074), (-.008, 0, .072)], [(.018, .0145), (.0165, .0135)], n, 'cord')
    return finish(b, uvs, 'Machete_B')

def machete_c(hi):
    b = B(); uvs = {}
    L = Z0 + .40
    prof = [(Z0, .013, -.030), (Z0 + .04, .013, -.034), (Z0 + .25, .013, -.040), (Z0 + .32, .013, -.041), (L - .05, .013, -.040),
            (L - .045, .006, -.040), (L, -.034, -.034)]
    blade(b, stations(prof, 9 if hi else 5) if hi else [prof[0], prof[2], prof[4], prof[5], prof[6]], .005, uvs)
    if hi:   # saw teeth on the spine by the grip: little wedges
        for k in range(7):
            z = Z0 + .025 + k * .018
            b.plate([(.013, z), (.022, z + .006), (.013, z + .012)], .004, 'blade_ti')
    # slab grip with a finger groove (a profile plate, rounded by an extra bevel ring in hi)
    poly = [(.012, -.070), (.016, -.04), (.014, .0), (.015, .04), (.016, .072), (-.032, .072), (-.030, .05), (-.022, .038), (-.030, .022),
            (-.030, -.035), (-.036, -.064), (-.026, -.072)] if hi else \
           [(.012, -.070), (.015, .072), (-.032, .072), (-.024, .038), (-.031, .02), (-.034, -.068)]
    b.plate(poly, .024, 'slab')
    return finish(b, uvs, 'Machete_C')

def machete_pick(hi):
    """Cam's pick (17 Dec 2026): "fewer triangles, C, but with As grip. i want just the light blue as the color with some heat
    treat spots". C's clip-point blade and A's black rubber grip, both at the fewer-triangle size (hi is the more-detail size
    of the same, for the lower/higher comparison)."""
    b = B(); uvs = {}
    L = Z0 + .40
    prof = [(Z0, .013, -.030), (Z0 + .04, .013, -.034), (Z0 + .25, .013, -.040), (Z0 + .32, .013, -.041), (L - .05, .013, -.040),
            (L - .045, .006, -.040), (L, -.034, -.034)]
    blade(b, stations(prof, 9) if hi else [prof[0], prof[2], prof[4], prof[5], prof[6]], .005, uvs)
    n = 8 if hi else 6
    b.tube([(-.009, 0, -.068), (-.009, 0, -.06), (-.009, 0, -.02), (-.009, 0, .03), (-.009, 0, .062), (-.009, 0, .072)] if hi else
           [(-.009, 0, -.068), (-.009, 0, .0), (-.009, 0, .072)],
           [(.021, .015), (.017, .013), (.0155, .0125), (.0165, .013), (.016, .0125), (.017, .013)] if hi else [(.021, .015), (.0155, .0125), (.017, .013)], n, 'rubber')
    return finish(b, uvs, 'Machete_pick', spots=True)

ITEMS = {'machete_a': machete_a, 'machete_b': machete_b, 'machete_c': machete_c, 'machete_pick': machete_pick}
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for name, fn in ITEMS.items():
    for lev in ('hi', 'lo'):
        o = fn(lev == 'hi'); o.name = 'Tool_%s_%s' % (name, lev); o.data.name = o.name
        for q in bpy.data.objects: q.select_set(q is o)
        bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'tool_%s_%s.glb' % (name, lev)), use_selection=True, export_yup=True, export_apply=True)
        zs = [v.co.z for v in o.data.vertices]
        print('TOOL', name, lev, len(o.data.polygons), 'tris', round((max(zs) - min(zs)) * 100), 'cm')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'Marlowe machete preview.blend'))
