"""Titanium machete, second round: five new designs from scratch (17 Dec 2026, Cam: "it jsut doesnt look real, do 5 brand new
ones from scratch"). Designed by Claude, no reference, no brand marks.
What is new against round 1, to look like real blades:
  - a real grind: flat spine, flat sides down to a grind line, a wider bevel, then a narrow polished edge bevel
    (7-vertex cross-section), distal taper, an unsharpened ricasso by the guard
  - each blade texture is 128 x 512 and built like real metal: bead-blasted/brushed grain along the blade, the bevel brushed
    on the diagonal and brighter than the flats, a bright polished edge, fine scratches, worn spine; the titanium oxide colour
    is a see-through layer over that metal, in the real heat order (straw, gold, bronze, purple, blue, light blue), never a paint
  - handles in modern materials (moulded polymer, linen micarta slabs with pins, cord over a full tang)
  1 field    46 cm Latin-style blade, upswept point; moulded black polymer grip with a finger lip and a flared butt
             finish: anodised light blue, worn back to grey at the edge, the spine and the point
  2 chopper  36 cm convex blade with its weight forward; black micarta slabs, two pins
             finish: flamed from the spine (a torch run along the back): light blue at the spine through blue, purple and
             gold to bare titanium at the bevel
  3 panga    45 cm, straight spine, the belly widening to the point; olive polymer grip
             finish: bare bead-blasted titanium with a light-blue fade toward the point
  4 golok    30 cm short heavy blade with a slight drop; coyote micarta slabs, three pins
             finish: heat-coloured by the guard (welded-on guard): bands from gold through blue into light blue up the blade
  5 bush     40 cm drop-point blade with a finger guard; full tang wrapped in black cord
             finish: stonewashed titanium with a light-blue tint in the tumble marks
Two sizes each (hi, lo). Frame as blender/tools/build_tools.py: grip middle at the origin, blade up +Z, flat facing -Y,
edge toward -X.  Usage: blender -b --factory-startup --python blender/run_bpy.py -- blender/machete/build_machete2.py <out dir>"""
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector, Matrix
OUT = sys.argv[-1]; os.makedirs(OUT, exist_ok=True)
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools', 'build_tools.py'), encoding='utf-8').read()
exec(src[src.index('COL = {'):src.index('def shovel')])            # COL, mat, B (mesh builder), RX, RY
COL.update({'poly': '#1d1e20', 'poly_od': '#3e4433', 'micarta': '#26272a', 'micarta_cy': '#7a6448', 'pin': '#9a9c9c',
            'cord': '#1f2022', 'tang': '#7f878e', 'blade_ti': '#8a929a'})
W, H = 128, 512
RNG = np.random.default_rng(40)
hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) / 255

# ---------------------------------------------------------------- blade mesh
def blade(b, st, th, uvs, z0, grind=.45, bev=.86, ric=.035):
    """st: stations (z, x_spine, x_edge) grip -> point; the last is the point. Cross-section of 7 verts:
    spine(-y), grind line(-y), bevel(-y), edge, bevel(+y), grind line(+y), spine(+y).
    u: spine 0, grind line `grind`, edge bevel `bev`, edge 1. v: grip 0 .. point 1."""
    zt = st[-1][0]; rings = []
    for z, xs, xe in st[:-1]:
        f = (z - z0) / (zt - z0); t = th * (1 - .6 * f)
        w = xe - xs; xg = xs + w * grind; xb = xs + w * bev
        tg = t * .78; tb = t * .22                          # thickness at the grind line and at the edge bevel
        if z - z0 < ric: xb, tb = xs + w * .97, t * .35       # ricasso: no sharp edge by the guard
        ring = [((xs, -t / 2), 0), ((xg, -tg / 2), grind), ((xb, -tb / 2), bev), ((xe, 0), 1),
                ((xb, tb / 2), bev), ((xg, tg / 2), grind), ((xs, t / 2), 0)]
        rs = []
        for (x, y), u in ring:
            co = (x, y, z); rs.append(b.bm.verts.new(co)); uvs[tuple(round(c, 6) + 0.0 for c in co)] = (u, f)
        rings.append(rs)
    tip = b.bm.verts.new((st[-1][1], 0, zt)); uvs[(round(st[-1][1], 6) + 0.0, 0.0, round(zt, 6) + 0.0)] = (.6, 1)
    n = 7
    for a, c in zip(rings, rings[1:]):
        for k in range(n): b.face([a[k], a[(k + 1) % n], c[(k + 1) % n], c[k]], 'blade_ti')
    for k in range(n): b.face([rings[-1][k], rings[-1][(k + 1) % n], tip], 'blade_ti')
    b.face(rings[0][::-1], 'blade_ti')

def stations(prof, n):
    zs = [p[0] for p in prof]; out = []
    for i in range(n):
        z = zs[0] + (zs[-1] - zs[0]) * (i / (n - 1)) ** .85
        for a, c in zip(prof, prof[1:]):
            if a[0] <= z <= c[0] + 1e-9:
                t = (z - a[0]) / max(c[0] - a[0], 1e-9); out.append((z, a[1] + (c[1] - a[1]) * t, a[2] + (c[2] - a[2]) * t)); break
    out[-1] = prof[-1]; return out

def pick(prof, hi, keep):
    return stations(prof, 10) if hi else [prof[i] for i in keep]

# ---------------------------------------------------------------- blade textures
def noise(gw, gh, seed):
    r = np.random.default_rng(seed); g = r.random((gh + 1, gw + 1)); y = np.linspace(0, gh, H); x = np.linspace(0, gw, W)
    y0 = np.floor(y).astype(int).clip(0, gh - 1); x0 = np.floor(x).astype(int).clip(0, gw - 1); fy = (y - y0)[:, None]; fx = (x - x0)[None, :]
    fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
    a = g[y0][:, x0]; b2 = g[y0][:, x0 + 1]; c = g[y0 + 1][:, x0]; d = g[y0 + 1][:, x0 + 1]
    return (a * (1 - fx) + b2 * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy
U = np.linspace(0, 1, W)[None, :]; V = np.linspace(0, 1, H)[:, None]
def sstep(a, b2, x): t = np.clip((x - a) / (b2 - a), 0, 1); return t * t * (3 - 2 * t)

def metal(base='#959ca3', blast=False, grind=.45, bev=.86, seed=1):
    """bare titanium: grain along the blade on the flats, diagonal on the bevel, a polished edge, scratches, a worn spine"""
    r = np.random.default_rng(seed)
    col = np.ones((H, W, 3)) * hx(base)
    grain = (r.random(W) - .5) * (.03 if blast else .08)              # streaks along v
    speck = (r.random((H, W)) - .5) * (.09 if blast else .03)           # bead-blast speckle
    diag = np.zeros((H, W)); idx = (np.arange(H)[:, None] + np.arange(W)[None, :] * 3) % 97
    diag = (np.random.default_rng(seed + 1).random(97)[idx] - .5) * .07  # bevel brushed on the diagonal
    inbev = sstep(grind - .02, grind + .02, U)
    lum = 1 + grain[None, :] * (1 - inbev) + diag * inbev + speck + .06 * inbev     # the bevel a touch brighter
    # fine scratches: a few thin lines across the blade at random angles
    for _ in range(40):
        v0 = r.random(); a = (r.random() - .5) * .6; ww = r.random() * .5 + .2; u0 = r.random() * (1 - ww)
        uu = np.linspace(u0, u0 + ww, 60); vv = v0 + (uu - u0) * a * .12
        iu = (uu * (W - 1)).astype(int); iv = (np.clip(vv, 0, 1) * (H - 1)).astype(int); lum[iv, iu] += .07 * (r.random() + .3)
    col *= lum[..., None]
    e = sstep(bev - .01, bev + .03, U)[..., None]                       # polished edge bevel
    col = col * (1 - e) + (hx('#cfd4d8') * (1 + speck[..., None] * .3)) * e
    sp = (1 - sstep(.0, .06, U))[..., None]; col = col * (1 - .1 * sp)  # the spine a little darker
    return np.clip(col, 0, 1)

OXIDE = [(0, '#959ca3'), (.12, '#d4c28c'), (.24, '#c99c52'), (.36, '#a2683e'), (.48, '#6a4c90'), (.60, '#3c56a8'),
         (.74, '#6c9cd2'), (.88, '#8cbad8'), (1, '#9ac4d4')]
def oxide(level):
    """level 0 (bare) .. 1 (light blue/teal): the colour titanium turns as its oxide thickens"""
    c = np.zeros(level.shape + (3,))
    for (a, ca), (b2, cb) in zip(OXIDE, OXIDE[1:]):
        m = (level >= a) & (level <= b2); f = ((level - a) / (b2 - a))[m][:, None]; c[m] = hx(ca) * (1 - f) + hx(cb) * f
    return c
def tint(met, level, alpha):
    """the oxide is a see-through film: it colours the metal and keeps its grain and scratches"""
    lum = (met.mean(-1, keepdims=True) / hx('#959ca3').mean())
    a = (alpha * sstep(0, .12, level))[..., None]
    return np.clip(met * (1 - a) + oxide(level) * lum * a, 0, 1)
def keep_edge(img, met, bev):
    e = sstep(bev - .01, bev + .03, U)[..., None]; return img * (1 - e) + met * e

def F_anodised(grind, bev):
    met = metal('#959ca3', blast=True, grind=grind, bev=bev, seed=3)
    wear = np.maximum(sstep(.0, .05, .05 - U), sstep(.93, 1, V)) * (noise(14, 50, 9) > .35)   # worn at the spine and point
    lev = np.ones((H, W)) * .86 * (1 - wear)
    return keep_edge(tint(met, lev, .7), met, bev)
def F_flamed(grind, bev):
    met = metal('#9aa1a8', grind=grind, bev=bev, seed=4)
    wob = (noise(3, 12, 11) - .5) * .18
    lev = np.clip(1.02 - (U + wob) / (grind + .12), 0, 1) ** .8                  # hottest at the spine
    return keep_edge(tint(met, lev, .62), met, bev)
def F_fade(grind, bev):
    met = metal('#9299a0', blast=True, grind=grind, bev=bev, seed=5)
    wob = (noise(4, 8, 12) - .5) * .12
    lev = np.clip((V - .45 + wob) / .45, 0, 1) * .9                              # light blue toward the point
    lev = np.where(lev < .6, lev * .55, lev)                                     # skip most of the warm colours: blue soon after bare
    return keep_edge(tint(met, lev, .6), met, bev)
def F_guard(grind, bev):
    met = metal('#959ca3', grind=grind, bev=bev, seed=6)
    wob = (noise(5, 6, 13) - .5) * .06
    lev = np.clip(.42 + (V + wob) * 1.4, 0, .9)                                  # gold by the guard, light blue up the blade
    return keep_edge(tint(met, lev, .6), met, bev)
def F_stonewash(grind, bev):
    met = metal('#8f969d', blast=True, grind=grind, bev=bev, seed=7)
    r = np.random.default_rng(14); marks = np.zeros((H, W))
    for _ in range(260):                                                         # tumble marks: short soft dabs
        cu, cv = r.random(), r.random(); ru, rv = r.random() * .05 + .02, r.random() * .012 + .006
        d = ((U - cu) / ru) ** 2 + ((V - cv) / rv) ** 2; marks = np.maximum(marks, np.exp(-d * 2) * (r.random() * .5 + .5))
    met = met * (1 - .12 * marks[..., None])
    lev = .8 * (.55 + .45 * marks)
    return keep_edge(tint(met, lev, .45), met, bev)

def image(name, px):
    a = np.ones((H, W, 4)); a[..., :3] = px          # byte image: sRGB values as given
    im = bpy.data.images.new(name, W, H); im.pixels = a.ravel(); im.pack(); return im

def finish(b, uvs, name, fin, grind, bev):
    o = b.done(name); me = o.data
    uv = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        for li in p.loop_indices:
            co = tuple(round(c, 6) + 0.0 for c in me.vertices[me.loops[li].vertex_index].co); uv.data[li].uv = uvs.get(co, (.02, .02))
    mn = 'ti_' + name.split('_')[1]; m = bpy.data.materials.get(mn)
    if not m:
        m = bpy.data.materials.new(mn); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
        tx = m.node_tree.nodes.new('ShaderNodeTexImage'); tx.image = image(mn, fin(grind, bev)); tx.interpolation = 'Linear'
        m.node_tree.links.new(tx.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .42; bs.inputs['Metallic'].default_value = 0
    for i, s in enumerate(me.materials):
        if s and s.name == 'tool_blade_ti': me.materials[i] = m
    return o

# ---------------------------------------------------------------- handles
def pins(b, zs, x, m='pin'):
    for z in zs:
        for sy in (-1, 1): b.tube([(x, sy * .0115, z), (x, sy * .0135, z)], .0035, 6, m, flat=Vector((1, 0, 0)))

def grip_moulded(b, hi, m, z0, lip=True):
    n = 8 if hi else 6
    pts = [(-.010, 0, -.075), (-.010, 0, -.066), (-.010, 0, -.035), (-.010, 0, .0), (-.010, 0, .035), (-.010, 0, .06), (-.010, 0, z0)] if hi else \
          [(-.010, 0, -.075), (-.010, 0, -.01), (-.010, 0, z0)]
    rad = [(.024, .016), (.020, .0145), (.0165, .0130), (.0175, .0135), (.0165, .0130), (.0172, .0134), (.018, .0135)] if hi else \
          [(.023, .016), (.017, .0132), (.018, .0135)]
    b.tube(pts, rad, n, m)
    if lip: b.box((-.030, 0, z0 - .004), (.018 if hi else .016, .02, .008), m)     # finger lip under the edge

def grip_slabs(b, hi, m, z0, npins):
    poly = [(.014, -.074), (.016, -.03), (.015, .02), (.016, z0), (-.034, z0), (-.031, .045), (-.025, .02), (-.031, -.01),
            (-.032, -.05), (-.040, -.07), (-.030, -.078)] if hi else [(.014, -.074), (.016, z0), (-.034, z0), (-.027, .02), (-.036, -.074)]
    b.plate(poly, .022, m)
    b.plate([(x, z) for x, z in poly], .006, 'tang')                                  # tang between the slabs, shows round the edge
    if hi: pins(b, [(-.06 + .12 * k / max(1, npins - 1)) for k in range(npins)], -.009)

def grip_cord(b, hi, z0):
    b.plate([(.012, -.080), (.012, z0), (-.032, z0), (-.032, -.080)], .005, 'tang')
    if hi:
        for k in range(10):
            z = -.072 + k * .0135
            b.tube([(-.010, 0, z), (-.010, 0, z + .011)], [(.0215, .0085)] * 2, 6, 'cord')
        b.box((-.010, 0, -.084), (.026, .006, .012), 'tang')                         # lanyard end of the tang
    else:
        b.tube([(-.010, 0, -.074), (-.010, 0, .062)], [(.021, .0085)] * 2, 6, 'cord')
    b.box((-.036, 0, z0 - .003), (.016, .016, .006), 'tang')                          # finger guard

# ---------------------------------------------------------------- the five
Z0 = .075
def m1_field(hi):
    b = B(); uvs = {}; L = Z0 + .46
    prof = [(Z0, .012, -.028), (Z0 + .04, .012, -.032), (Z0 + .18, .012, -.037), (Z0 + .32, .011, -.042), (Z0 + .40, .009, -.043),
            (L - .03, .011, -.024), (L, .014, .014)]
    blade(b, pick(prof, hi, [0, 2, 4, 5, 6]), .0042, uvs, Z0, grind=.40)
    grip_moulded(b, hi, 'poly', Z0)
    return finish(b, uvs, 'Machete_1field', F_anodised, .40, .86)
def m2_chopper(hi):
    b = B(); uvs = {}; L = Z0 + .36
    prof = [(Z0, .012, -.026), (Z0 + .03, .012, -.028), (Z0 + .12, .012, -.040), (Z0 + .24, .010, -.054), (Z0 + .31, .006, -.054),
            (L - .02, .000, -.036), (L, -.010, -.010)]
    blade(b, pick(prof, hi, [0, 2, 3, 5, 6]), .0055, uvs, Z0, grind=.30, bev=.84)
    grip_slabs(b, hi, 'micarta', Z0, 2)
    return finish(b, uvs, 'Machete_2chopper', F_flamed, .30, .84)
def m3_panga(hi):
    b = B(); uvs = {}; L = Z0 + .45
    prof = [(Z0, .012, -.026), (Z0 + .04, .012, -.030), (Z0 + .20, .012, -.040), (Z0 + .34, .012, -.056), (Z0 + .41, .012, -.058),
            (L - .015, .012, -.030), (L, .012, .012)]
    blade(b, pick(prof, hi, [0, 2, 4, 5, 6]), .0040, uvs, Z0, grind=.42)
    grip_moulded(b, hi, 'poly_od', Z0, lip=False)
    return finish(b, uvs, 'Machete_3panga', F_fade, .42, .86)
def m4_golok(hi):
    b = B(); uvs = {}; L = Z0 + .30
    prof = [(Z0, .013, -.030), (Z0 + .03, .013, -.033), (Z0 + .12, .012, -.040), (Z0 + .21, .009, -.044), (Z0 + .26, .004, -.042),
            (L - .015, -.008, -.030), (L, -.022, -.022)]
    blade(b, pick(prof, hi, [0, 2, 4, 5, 6]), .0065, uvs, Z0, grind=.35, bev=.85)
    grip_slabs(b, hi, 'micarta_cy', Z0, 3)
    b.box((-.008, 0, Z0 + .002), (.058, .018, .006), 'tang')                            # the welded guard
    return finish(b, uvs, 'Machete_4golok', F_guard, .35, .85)
def m5_bush(hi):
    b = B(); uvs = {}; L = Z0 + .40
    prof = [(Z0, .013, -.030), (Z0 + .04, .013, -.032), (Z0 + .20, .013, -.038), (Z0 + .30, .013, -.040), (Z0 + .35, .010, -.039),
            (L - .03, .002, -.030), (L, -.014, -.014)]
    blade(b, pick(prof, hi, [0, 2, 4, 5, 6]), .0048, uvs, Z0, grind=.38)
    grip_cord(b, hi, Z0)
    return finish(b, uvs, 'Machete_5bush', F_stonewash, .38, .86)

ITEMS = {'m1_field': m1_field, 'm2_chopper': m2_chopper, 'm3_panga': m3_panga, 'm4_golok': m4_golok, 'm5_bush': m5_bush}
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for name, fn in ITEMS.items():
    for lev in ('hi', 'lo'):
        o = fn(lev == 'hi'); o.name = 'Tool_%s_%s' % (name, lev); o.data.name = o.name
        for q in bpy.data.objects: q.select_set(q is o)
        bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'tool_%s_%s.glb' % (name, lev)), use_selection=True, export_yup=True, export_apply=True)
        zs = [v.co.z for v in o.data.vertices]
        print('TOOL', name, lev, len(o.data.polygons), 'tris', round((max(zs) - min(zs)) * 100), 'cm')
for im in bpy.data.images:
    if im.name.startswith('ti_'): im.filepath_raw = os.path.join(OUT, im.name + '.png'); im.file_format = 'PNG'; im.save()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'Marlowe machete round 2.blend'))
