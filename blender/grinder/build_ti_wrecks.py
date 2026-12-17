"""A new kind of wreck for titanium scrap (Salvage 40, angle grinder), PREVIEW (17 Dec 2026; Cam: "A new kind of wreck though not
an existing one. And it should be by the scav camp so it's really far", then "Make the source of titanium a truck instead of a car"
(an aircraft pair was dropped)). Both are freight trucks that were hauling titanium stock (heat-tinted tube and plate).
Designed by Claude, no reference, no company names, logos or plates. Flat matte colours; the titanium uses the scrap's sheen.
  flatbed  a flatbed straight truck lying on its side, its load of titanium tube spilled across the ground, one front wheel off
  boxtruck a box truck upright on flat tyres, cab burnt out, the rear roll door up, crates of titanium inside and one fallen out
Frame: X = length (nose +X), Z up, ground at z = 0, metres. Two sizes each (hi, lo).
Usage: blender -b --factory-startup --python blender/run_bpy.py -- build_ti_wrecks.py <out dir>   -> tool_<name>_<hi|lo>.glb"""
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix
OUT = sys.argv[-1]; os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, '..', 'tools', 'build_tools.py'), encoding='utf-8').read()
exec(src[src.index('COL = {'):src.index('def shovel')])            # COL, mat, B, RX, RY
g = open(os.path.join(HERE, 'build_grinder.py'), encoding='utf-8').read()
exec(g[g.index('def tint_image'):g.index('def ti_scrap')])          # tint_image(): the titanium scrap's heat-tint texture
COL.update({'pk': '#5a3230', 'cab': '#5e6a5c', 'cab2': '#7a6a58', 'burnt': '#2a2826', 'rust': '#6a4a34', 'glass': '#243038', 'tire': '#1c1c1c',
            'chassis': '#2e3034', 'bed': '#5a4e44', 'box': '#a8a49a', 'crate': '#8a7454', 'titint': '#8a929a'})
_m = mat
def mat(n):   # world props: fully matte
    m = _m(n); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1.0; return m
RZ = lambda a: Matrix.Rotation(a, 3, 'Z')

class P(B):
    def __init__(s): super().__init__(); s.uv = s.bm.loops.layers.uv.verify()
    def mark(s): s.bm.verts.ensure_lookup_table(); return len(s.bm.verts)
    def xf(s, since, M, pivot=(0, 0, 0)):
        s.bm.verts.ensure_lookup_table(); pv = Vector(pivot)
        for v in s.bm.verts[since:]: v.co = pv + M @ (v.co - pv)
    def move(s, since, d):
        s.bm.verts.ensure_lookup_table()
        for v in s.bm.verts[since:]: v.co += Vector(d)
    def bx(s, x0, x1, y0, y1, z0, z1, m): s.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), m)
    def wheel(s, x, y, r=.5, w=.3, n=10): s.tube([(x, y - w / 2, r), (x, y + w / 2, r)], r, n, 'tire', flat=Vector((1, 0, 0)))
    def ti(s, a, c, r, n=6):
        """a titanium tube from a to c with the sheen texture laid along it"""
        s.bm.faces.ensure_lookup_table(); f0 = len(s.bm.faces); a, c = Vector(a), Vector(c); d = c - a
        s.tube([a, c], r, n, 'titint', smooth=True)
        s.bm.faces.ensure_lookup_table(); ax = d.normalized(); X = ax.orthogonal().normalized(); Y = ax.cross(X)
        for f in s.bm.faces[f0:]:
            us = []
            for l in f.loops:
                q = l.vert.co - a; us.append((math.atan2(q.dot(Y), q.dot(X)) / (2 * math.pi)) % 1)
            if max(us) - min(us) > .5: us = [u + 1 if u < .5 else u for u in us]
            for l, u in zip(f.loops, us): l[s.uv].uv = (u, max(0, min(1, (l.vert.co - a).dot(ax) / d.length)))
    def tiplate(s, c, sz, m=None):
        s.bm.faces.ensure_lookup_table(); f0 = len(s.bm.faces); s.box(c, sz, 'titint')
        s.bm.faces.ensure_lookup_table()
        for f in s.bm.faces[f0:]:
            for l in f.loops: l[s.uv].uv = (.5, .1 + .45 * max(0, min(1, (l.vert.co.x - c[0]) / sz[0] + .5)))   # a sheet shows only part of the band

def cab(b, hi, burnt=False):
    p = 'burnt' if burnt else 'cab'
    b.bx(-4.6, 3.7, -.5, .5, .45, .8, 'chassis')                                   # frame rails
    b.bx(2.7, 3.7, -1.0, 1.0, .85, 1.65, p)                                        # hood
    b.bx(1.2, 2.7, -1.15, 1.15, .85, 2.75, p)                                      # cab
    b.bx(2.66, 2.72, -1.0, 1.0, 1.85, 2.55, 'glass' if not burnt else 'burnt')     # windshield (burnt: just the hole)
    if hi:
        for sy in (1, -1): b.bx(1.5, 2.4, sy * 1.14, sy * 1.16, 1.85, 2.5, 'glass')  # side windows
        b.bx(3.68, 3.85, -1.15, 1.15, .55, .8, 'chassis')                          # bumper
        b.bx(3.7, 3.72, -.7, .7, 1.05, 1.5, 'chassis')                             # grille
    for sy in (1, -1): b.bx(2.55, 3.1, sy * 1.0, sy * 1.15, .9, 1.25, p)           # fenders

def flatbed(hi):
    b = P(); n = 10 if hi else 7
    cab(b, hi)
    b.bx(-4.8, 1.05, -1.2, 1.2, .82, 1.0, 'bed')                                   # deck
    if hi:   # stake posts and a broken side rail
        for x in (-4.6, -3.2, -1.8, -.4, .85):
            for sy in (1, -1): b.bx(x - .05, x + .05, sy * 1.15, sy * 1.22, 1.0, 1.7, 'chassis')
        b.bx(-4.7, .9, 1.15, 1.22, 1.6, 1.68, 'rust')
    b.bx(.98, 1.08, -1.2, 1.2, 1.0, 2.3, 'chassis')                                # headache rack
    for x in (3.0,) + ((-2.6, -3.7) if hi else (-3.15,)):
        for sy in (1, -1):
            if x == 3.0 and sy < 0: continue                                       # one front wheel torn off
            b.wheel(x, sy * .95, .5, .3, n)
    # onto its right side (roll about X), then a slight yaw
    b.xf(0, RX(-math.pi / 2)); b.bm.verts.ensure_lookup_table(); mz = min(v.co.z for v in b.bm.verts); b.move(0, (0, 0, -mz))
    # the load, spilled out from the deck across the ground (+Y side is now up, the deck faces -Y)
    k = 7 if hi else 4
    import random; R = random.Random(4)
    for i in range(k):
        x0 = -4.4 + i * (5.0 / k); y = -1.6 - R.random() * 1.6; a = R.uniform(-.5, .5); L = R.uniform(2.6, 3.8)
        c = Vector((x0 + 1.4, y, .09)); d = Vector((math.cos(a), math.sin(a), 0)) * L / 2
        b.ti(c - d, c + d, .09, 6 if hi else 5)
    b.tiplate((-1.0, -1.35, .55), (2.2, .9, .05)); b.xf(b.mark() - 8, RX(.9), (-1.0, -1.35, .55))  # a sheet propped on the deck
    return b

def boxtruck(hi):
    b = P(); n = 10 if hi else 7
    cab(b, hi, burnt=True)
    # the box, sunk a little on flat tyres; rear roll door up
    b.bx(-4.9, 1.05, -1.25, 1.25, .95, 1.05, 'bed')
    b.bx(-4.9, 1.05, 1.2, 1.25, 1.05, 3.4, 'box'); b.bx(-4.9, 1.05, -1.25, -1.2, 1.05, 3.4, 'box')    # sides
    b.bx(-4.9, 1.05, -1.25, 1.25, 3.35, 3.4, 'box'); b.bx(.95, 1.05, -1.25, 1.25, 1.05, 3.4, 'box')   # roof, front
    if hi:
        b.bx(-4.95, -4.9, -1.25, 1.25, 3.0, 3.4, 'rust')                               # the door rolled up
        b.bx(-2.0, -1.0, 1.25, 1.27, 1.6, 3.2, 'burnt')                                # scorch up one side
    for x in (3.0,) + ((-2.8, -3.9) if hi else (-3.35,)):
        for sy in (1, -1): b.wheel(x, sy * .95, .5, .3, n)
    b.move(0, (0, 0, -.18))                                                            # flat tyres
    # crates of titanium inside, one fallen out the back and split open
    for x in ((-4.1, -2.9, -1.7) if hi else (-3.5,)):
        b.bx(x - .5, x + .5, -.9, .3, .87, 1.6, 'crate')
        b.ti((x - .6, .55, 1.0), (x + .6, .55, 1.0), .08, 6 if hi else 5)
    k = b.mark(); b.bx(-6.4, -5.4, -.4, .6, 0, .7, 'crate'); b.xf(k, RZ(.4), (-5.9, .1, 0))
    for j in range(3 if hi else 2):
        b.ti((-6.6, -.7 + j * .3, .08), (-5.0 + j * .2, -1.4 + j * .5, .08), .08, 6 if hi else 5)
    b.tiplate((-6.8, .9, .03), (1.6, .9, .04))
    return b

def pickup_body(b, hi, paint, n, side):
    """a big crew-cab pickup with a long bed, badly wrecked (Cam: "more rusty and destroyed"): hood torn up and bent back,
    engine bay open, windshield gone, roof caved in on one side, a bed side bent out, bumper hanging, a wheel gone, panels dented.
    side: 1 = A (upright), -1 = B (the side it lies on).  Frame: nose +X, ground z = 0."""
    b.bx(-3.0, 3.0, -.45, .45, .42, .62, 'chassis')                                  # frame
    b.bx(1.55, 3.0, -.98, .98, .78, 1.12, paint)                                     # nose and fenders (low, the hood is off)
    b.bx(1.75, 2.85, -.7, .7, 1.12, 1.3, 'burnt')                                    # engine, burnt out
    k = b.mark(); b.bx(1.6, 2.9, -.95, .95, 1.36, 1.41, paint)                       # hood: torn up at the front and bent back
    b.xf(k, RY(.55) @ RX(.12 * side), (1.6, 0, 1.38))
    b.bx(-.55, 1.6, -1.0, 1.0, .78, 1.42, paint)                                     # cab lower
    k = b.mark(); b.bx(-.45, 1.2, -.92, .92, 1.42, 1.95, paint)                      # cab upper / roof, caved in on one side
    b.bm.verts.ensure_lookup_table()
    for v in b.bm.verts[k:]:
        if v.co.z > 1.9 and v.co.y * side > 0: v.co.z -= .22; v.co.y -= .06 * side
    b.bx(1.18, 1.22, -.88, -.3, 1.46, 1.6, 'glass')                                  # what's left of the windshield
    b.bx(-.47, -.43, -.8, .8, 1.5, 1.88, 'burnt')                                    # rear window, empty and black
    b.bx(-.35, 1.12, -side * .91, -side * .93, 1.48, 1.7, 'glass')                   # one side window left, half
    for sy in (1, -1):
        k = b.mark(); b.bx(-2.95, -.6, sy * .93, sy * 1.0, .82, 1.45, paint)         # bed sides
        if sy == side: b.xf(k, RX(-.35 * sy), (0, sy * 1.0, .82))                    # one pushed out
    b.bx(-2.95, -.6, -.95, .95, .78, .84, 'bed')                                     # bed floor
    b.bx(-.62, -.56, -.95, .95, .84, 1.45, paint)                                    # bed front wall
    k = b.mark(); b.bx(2.98, 3.08, -1.0, 1.0, .55, .8, 'chassis'); b.xf(k, RX(.35), (3.03, -side * 1.0, .68))   # bumper hanging
    if hi:
        b.bx(-3.08, -3.0, -1.0, 1.0, .55, .72, 'chassis')                            # rear bumper
        for sy in (1, -1):
            for x0, x1 in ((1.9, 2.75), (-2.35, -1.45)): b.bx(x0, x1, sy * .99, sy * 1.06, .78, .98, 'chassis')   # fender flares
    for x in (2.3, -1.9):
        for sy in (1, -1):
            if x == 2.3 and sy == -side: continue                                    # this wheel is gone
            b.wheel(x, sy * .86, .42, .3, n)
    b.bx(2.1, 2.5, -side * .7, -side * .62, .3, .7, 'chassis')                       # bare hub where it was

def dent(b, since, amt, seed):
    """push every panel vertex a few cm about, so nothing is straight any more (titanium and tyres stay round)"""
    import random; R = random.Random(seed); b.bm.verts.ensure_lookup_table()
    for v in b.bm.verts[since:]:
        mats = {b.mats[f[b.ml]] for f in v.link_faces}
        if mats & {'titint', 'tire'}: continue
        v.co += Vector((R.uniform(-amt, amt), R.uniform(-amt, amt), R.uniform(-amt, amt) * .6))

def pickup(hi, rolled):
    b = P(); n = 10 if hi else 7; side = -1 if rolled else 1
    paint = 'cab2' if rolled else 'pk'
    pickup_body(b, hi, paint, n, side)
    if not rolled:
        k = b.mark(); b.bx(-3.5, -2.95, -.95, .95, .80, .86, paint); b.xf(k, RX(.15), (-2.95, -.95, .8))   # tailgate down, one hinge gone
    dent(b, 0, .035, 3 if rolled else 2)
    import random; R = random.Random(9)
    k = 5 if hi else 3                                                                # titanium tube, running out over the tailgate
    for i in range(k):
        y = -.7 + i * (1.4 / (k - 1)); z = .92 + (i % 2) * .1
        b.ti((-3.9 - R.random() * .3, y, z), (-.75, y + R.uniform(-.05, .05), z + .05), .07, 6 if hi else 5)
    if hi: b.tiplate((-1.9, 0, 1.12), (2.0, 1.2, .04))
    if rolled:
        b.xf(0, RX(math.pi / 2)); b.xf(0, RZ(.25))                                      # onto its side, turned
        b.bm.verts.ensure_lookup_table(); mz = min(v.co.z for v in b.bm.verts); b.move(0, (0, 0, -mz))
        for j in range(3 if hi else 2):                                                 # load slid out across the ground
            y = -1.6 - j * .35; b.ti((-4.8 + j * .3, y, .07), (-1.6 + j * .2, y - .5 + j * .15, .07), .07, 6 if hi else 5)
    else:
        b.xf(0, RX(-.05), (0, -1, 0)); b.move(0, (0, 0, -.12))                           # down on the missing wheel's side, flat tyres
        if hi:
            k2 = b.mark(); b.bx(.15, 1.15, .99, 1.04, .85, 1.85, paint); b.xf(k2, RZ(.9), (1.15, 1.0, 0))   # driver's door open
    return b

def rust_image(name, base, seed, amount):
    """paint with heavy rust: blotches that join up, more toward the bottom, darker streaks running down"""
    import numpy as np
    W = 128; r = np.random.default_rng(seed)
    def vn(G, s):
        g = np.random.default_rng(s).random((G, G)); y, x = np.mgrid[0:W, 0:W] / W * G
        ix, iy = x.astype(int), y.astype(int); fx, fy = x - ix, y - iy; fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        a = g[iy % G, ix % G] * (1 - fx) + g[iy % G, (ix + 1) % G] * fx; c = g[(iy + 1) % G, ix % G] * (1 - fx) + g[(iy + 1) % G, (ix + 1) % G] * fx
        return a * (1 - fy) + c * fy
    hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) / 255
    n = vn(4, seed) * .55 + vn(12, seed + 1) * .3 + r.random((W, W)) * .15
    low = np.linspace(0, 1, W)[:, None] * np.ones((1, W))                         # row 0 = v 0 = low on the panel
    t = np.clip((n - (1 - amount) + .25 * (1 - low)) * 3.0, 0, 1)
    streak = np.repeat(np.random.default_rng(seed + 2).random((1, W)), W, 0) * .1
    rust = hx('#9a5630') * (1 - n[..., None] * .5) + hx('#6a3a22') * (n[..., None] * .5)
    img = hx(base) * (1 - t[..., None]) + rust * t[..., None]
    img = img * (1 - streak[..., None] * (t[..., None] * .5 + .2))
    px = np.ones((W, W, 4)); px[..., :3] = np.clip(img, 0, 1) ** 2.2
    im = bpy.data.images.new(name, W, W); im.pixels = px.ravel(); im.pack(); return im

RUST = {'tool_pk': ('#7e4238', .6), 'tool_cab2': ('#9a9284', .6), 'tool_bed': ('#4a4038', .75), 'tool_chassis': ('#2e3034', .55)}
def finish(b, name):
    o = b.done(name)
    m = bpy.data.materials.new('ti_tint_w'); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    tx = m.node_tree.nodes.new('ShaderNodeTexImage'); tx.image = TINT; m.node_tree.links.new(tx.outputs['Color'], bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value = .38; bs.inputs['Metallic'].default_value = 0
    for i, mm in enumerate(o.data.materials):
        if mm and mm.name.startswith('tool_titint'): o.data.materials[i] = m
    rm = {}
    me = o.data; uvl = me.uv_layers.active or me.uv_layers.new(name='UVMap')
    for i, mm in enumerate(me.materials):
        key = mm.name.split('.')[0] if mm else ''
        if key in RUST:
            base, amt = RUST[key]
            m2 = bpy.data.materials.new(key + '_rust'); m2.use_nodes = True; b2 = m2.node_tree.nodes['Principled BSDF']
            t2 = m2.node_tree.nodes.new('ShaderNodeTexImage'); t2.image = rust_image(key + '_rust', base, len(rm) * 7 + 1, amt)
            m2.node_tree.links.new(t2.outputs['Color'], b2.inputs['Base Color']); b2.inputs['Roughness'].default_value = 1; b2.inputs['Metallic'].default_value = 0
            me.materials[i] = m2; rm[i] = 1
    for p in me.polygons:
        if p.material_index not in rm: continue
        nn = p.normal; ax = max(range(3), key=lambda a: abs(nn[a]))
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            u, v = [(co.y, co.z), (co.x, co.z), (co.x, co.y)][ax]; uvl.data[li].uv = (u * .7, v * .7)
    return o

TINT = tint_image()
ITEMS = {'pickup': lambda hi: pickup(hi, False), 'pickup_side': lambda hi: pickup(hi, True)}   # flatbed and boxtruck kept for later (Cam: 'i just meant a big pickup truck')
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for name, fn in ITEMS.items():
    for lev in ('hi', 'lo'):
        o = finish(fn(lev == 'hi'), 'Wreck_%s_%s' % (name, lev)); o.data.name = o.name
        for q in bpy.data.objects: q.select_set(q is o)
        bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'tool_%s_%s.glb' % (name, lev)), use_selection=True, export_yup=True, export_apply=True)
        xs = [v.co.x for v in o.data.vertices]; ys = [v.co.y for v in o.data.vertices]
        print('WRECK', name, lev, len(o.data.polygons), 'tris', round(max(xs) - min(xs), 1), 'x', round(max(ys) - min(ys), 1), 'm')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'Marlowe titanium wrecks preview.blend'))




