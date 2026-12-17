"""Small 3D models for the inventory items that had none, so their icons can be drawn from 3D like the rest (17 Dec 2026,
Cam: "Model the rest first"). Only used to draw icons (style C), never shown in the 3D world, so they stay simple.
All designed by Claude from the items' names, examine texts and old 2D icons; no other reference.
Each item is one object named by its item id. Batch 1: fish and food. Batch 2: scrap and materials.
Run: python3 -I make_items.py <out.glb>"""
import os, sys, math
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'turtle3d', 'make_snapper.py')).read()
exec(src[:src.index("SHELL = mat(")].replace("os.makedirs(OUT, exist_ok=True)", ""))   # helpers: mat, clear, obj, sphere, tube, tris
import bpy, bmesh
from mathutils import Vector
OUT = sys.argv[-1] if sys.argv[-1].endswith('.glb') else '/tmp/items.glb'

def amat(name, hexc, alpha):
    m = mat(name, hexc); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Alpha'].default_value = alpha
    m.blend_method = 'BLEND' if hasattr(m, 'blend_method') else None
    return m
def shade(hexc, k):   # k<1 darker, >1 lighter
    h = hexc.lstrip('#'); c = [int(h[i:i+2], 16) for i in (0, 2, 4)]
    return '#%02x%02x%02x' % tuple(max(0, min(255, int(v * k if k < 1 else v + (255 - v) * (k - 1)))) for v in c)
def mix(a, b, t):
    A = [int(a.lstrip('#')[i:i+2], 16) for i in (0, 2, 4)]; B = [int(b.lstrip('#')[i:i+2], 16) for i in (0, 2, 4)]
    return '#%02x%02x%02x' % tuple(int(x + (y - x) * t) for x, y in zip(A, B))
def box(bm, c, s):
    g = bmesh.ops.create_cube(bm, size=1)
    for v in g['verts']: v.co = Vector((c[0] + v.co.x * s[0], c[1] + v.co.y * s[1], c[2] + v.co.z * s[2]))
    return g['verts']
def prism(bm, pts, z0, z1):
    """a flat shape (x,y points, counter-clockwise) given thickness from z0 to z1"""
    lo = [bm.verts.new((x, y, z0)) for x, y in pts]; hi = [bm.verts.new((x, y, z1)) for x, y in pts]; n = len(pts)
    bm.faces.new(list(reversed(lo))); bm.faces.new(hi)
    for i in range(n): bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
def sweep(bm, path, rad, seg=6):
    """a tube along a list of points (closed ends); rad: number or list per point"""
    rings = []
    for i, p in enumerate(path):
        p = Vector(p); d = (Vector(path[min(i + 1, len(path) - 1)]) - Vector(path[max(i - 1, 0)])).normalized()
        a = d.orthogonal().normalized(); b = d.cross(a).normalized(); r = rad[i] if isinstance(rad, (list, tuple)) else rad
        rings.append([bm.verts.new(p + (a * math.cos(2 * math.pi * k / seg) + b * math.sin(2 * math.pi * k / seg)) * r) for k in range(seg)])
    for i in range(len(rings) - 1):
        for k in range(seg): bm.faces.new((rings[i][k], rings[i][(k + 1) % seg], rings[i + 1][(k + 1) % seg], rings[i + 1][k]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])

ITEMS = {}
def item(k):
    def deco(fn): ITEMS[k] = fn; return fn
    return deco

# ---------------------------------------------------------------- fish (length along X, head at -X, seen from -Y)
def fish(k, L, H, T, col, cooked=False, burnt=False, bars=False, whisk=False, deep=False):
    body_c, back_c, belly_c, fin_c = col
    if cooked: body_c, back_c, belly_c, fin_c = mix(body_c, '#9a5a2a', .7), mix(back_c, '#6a3a18', .7), mix(belly_c, '#c8925a', .6), mix(fin_c, '#7a4a22', .7)
    if burnt: body_c, back_c, belly_c, fin_c = '#2c241e', '#1c1612', '#3a2e24', '#1a1410'
    B, BK, BE, FN = mat(k + '_body', body_c), mat(k + '_back', back_c), mat(k + '_belly', belly_c), mat(k + '_fin', fin_c)
    MK = mat(k + '_mark', '#2f3a1e' if bars else ('#3a2414' if cooked else '#0c0a08'))
    def body(bm):
        def warp(v):
            x, y, z = v.co; t = x / (L / 2)
            if t > 0: f = 1 - .62 * t ** 1.4; y *= f; z *= f
            else: z *= 1 - .18 * (-t) ** 3
            v.co = Vector((x, y, z))
        sphere(bm, (0, 0, 0), (L / 2, T / 2, H / 2), 14, 8, None, warp)
    def is_back(f): return f.calc_center_median().z > H * .16
    def is_belly(f): return f.calc_center_median().z < -H * .18
    def is_mark(f):
        c = f.calc_center_median()
        if bars: return c.z > -H * .12 and any(abs(c.x - L * b) < L * .035 for b in (-.18, -.04, .1, .24))
        if cooked or burnt: return c.y < 0 and any(abs((c.x + c.z * .6) - L * b) < L * .025 for b in (-.2, -.02, .16))
        return False
    parts = [(body, B, BK, is_back), (lambda bm: None, BE)]
    def body2(bm): pass
    def tail(bm):
        x0 = L / 2 * .92; a = bm.verts.new((x0, 0, H * .06)); b = bm.verts.new((x0, 0, -H * .06))
        t1 = bm.verts.new((x0 + L * .2, 0, H * .36)); t2 = bm.verts.new((x0 + L * .2, 0, -H * .36)); n = bm.verts.new((x0 + L * .14, 0, 0))
        bm.faces.new((b, a, t1, n)); bm.faces.new((b, n, t2))
    def fins(bm):
        p = [bm.verts.new(v) for v in ((-L * .12, 0, H * .44), (L * .2, 0, H * .38), (L * .06, 0, H * .62 if not deep else H * .7))]; bm.faces.new(p)
        p = [bm.verts.new(v) for v in ((L * .05, 0, -H * .4), (L * .22, 0, -H * .3), (L * .16, 0, -H * .5))]; bm.faces.new(p)
        for sy in (-1, 1):
            p = [bm.verts.new(v) for v in ((-L * .22, sy * T * .5, -H * .05), (-L * .08, sy * T * .62, -H * .12), (-L * .12, sy * T * .58, -H * .22))]; bm.faces.new(p)
    def eyes(bm):
        for sy in (-1, 1): sphere(bm, (-L * .36, sy * T * .36, H * .1), (H * .07, H * .03, H * .07), 8, 4)
    def mark(bm): pass
    obj_parts = [(body, B, BK, is_back), (tail, FN), (fins, FN)]
    if not burnt: obj_parts.append((eyes, mat('fish_eye', '#0c0a08')))
    if whisk:
        def wh(bm):
            for sy in (-1, 1):
                for dz, ln in ((.0, .8), (-.12, .55)):
                    s = Vector((-L * .48, sy * T * .2, H * dz)); sweep(bm, [s, s + Vector((-L * .08, sy * T * .5, -H * .25 * ln)), s + Vector((-L * .05, sy * T * .9, -H * .6 * ln))], .0025, 4)
        obj_parts.append((wh, mat(k + '_whisk', shade(back_c, .7))))
    o = obj(k, (0, 0, 0), obj_parts)
    # paint belly and marks by face position (second pass)
    me = o.data; mats = list(me.materials)
    for m in (BE, MK):
        if m not in mats: me.materials.append(m); mats.append(m)
    bm = bmesh.new(); bm.from_mesh(me)
    for f in bm.faces:
        if mats[f.material_index] in (B, BK):
            if is_mark(f): f.material_index = mats.index(MK)
            elif is_belly(f): f.material_index = mats.index(BE)
    bm.to_mesh(me); bm.free()
    return o

FISH = {   # body, back, belly, fins
 'sunfish': ((.16, .095, .03), ('#c9a23a', '#6f8a3a', '#e8c86a', '#8a8a3a'), {}),
 'bluegill': ((.18, .095, .03), ('#6a7f96', '#3e4f63', '#d8a85a', '#4a5a6e'), {}),
 'perch': ((.22, .075, .035), ('#a8b04a', '#3f5a2a', '#e6e0c4', '#c87a3a'), {'bars': True}),
 'carp': ((.4, .15, .07), ('#a8823a', '#6a4a1e', '#e0c890', '#8a5a2a'), {'deep': True}),
 'catfish': ((.45, .1, .08), ('#7a7a72', '#4a4a44', '#d8d4c8', '#5a5a52'), {'whisk': True}),
}
for k, (dims, col, kw) in FISH.items():
    ITEMS[k] = (lambda k=k, dims=dims, col=col, kw=kw: fish(k, *dims, col, **kw))
    ITEMS['c_' + k] = (lambda k=k, dims=dims, col=col, kw=kw: fish('c_' + k, *dims, col, cooked=True, **{a: b for a, b in kw.items() if a != 'bars'}))
ITEMS['burnt'] = lambda: fish('burnt', .16, .095, .03, FISH['sunfish'][1], burnt=True)

def eel(k, cooked=False):
    body_c, belly_c = ('#3e4a3a', '#8a8a5a') if not cooked else ('#7a4a22', '#b07a42')
    path = [(-.3 + .6 * i / 24, 0, .05 * math.sin(i / 24 * math.pi * 2.2)) for i in range(25)]
    rad = [.022 * (min(1, (i + 2) / 5)) * (1 - .75 * (i / 24) ** 2) for i in range(25)]
    def b(bm): sweep(bm, path, rad, 8)
    def eyes(bm):
        for sy in (-1, 1): sphere(bm, (-.29, sy * .012, path[0][2] + .006), (.004, .002, .004), 6, 3)
    def fin(bm):
        pts = [bm.verts.new((path[i][0], 0, path[i][2] + rad[i] + .008)) for i in range(6, 24)] + [bm.verts.new((path[i][0], 0, path[i][2] + rad[i] * .6)) for i in range(23, 5, -1)]
        for i in range(17): bm.faces.new((pts[i], pts[i + 1], pts[34 - i], pts[35 - i]))
    parts = [(b, mat(k + '_body', body_c), mat(k + '_belly', belly_c), lambda f: f.normal.z < -.3), (fin, mat(k + '_fin', shade(body_c, .8)))]
    if not cooked: parts.append((eyes, mat('fish_eye', '#0c0a08')))
    return obj(k, (0, 0, 0), parts)
ITEMS['eel'] = lambda: eel('eel'); ITEMS['c_eel'] = lambda: eel('c_eel', True)

# ---------------------------------------------------------------- food
@item('bread')
def _():
    CR, IN = mat('bread_crust', '#a86c2e'), mat('bread_in', '#e6cc96')
    def fn(bm):
        for (cx, cy, rz, ln) in ((-.03, 0, .5, .09), (.02, .02, -.3, .08), (.0, -.03, .1, .07)):
            vs = box(bm, (0, 0, 0), (ln, .018, .014))
            for v in vs:
                x, y, z = v.co; z += 2.2 * x * x; ca, sa = math.cos(rz), math.sin(rz)
                v.co = Vector((cx + x * ca - y * sa, cy + x * sa + y * ca, z))
    return obj('bread', (0, 0, 0), [(fn, CR, IN, lambda f: f.normal.z > .7)])

def wedge(bm, s, z0, layers):
    """a sandwich triangle: list of (thickness) layers stacked from z0; returns top z"""
    pts = [(-s / 2, -s / 2), (s / 2, -s / 2), (-s / 2, s / 2)]; z = z0; out = []
    for th, inset in layers:
        p = [(x * (1 - inset), y * (1 - inset)) for x, y in pts]; prism(bm, p, z, z + th); out.append((z, z + th)); z += th
    return z
@item('sandwich')
def _():
    BR, CR, HAM, CH, WR = mat('sw_bread', '#efe2c4'), mat('sw_crust', '#c49a5a'), mat('sw_ham', '#d68a8a'), mat('sw_cheese', '#e8c64a'), amat('sw_wrap', '#e8eef2', .35)
    s = .12
    o = obj('sandwich', (0, 0, 0), [(lambda bm: wedge(bm, s, 0, [(.014, 0)]), BR, CR, lambda f: abs(f.normal.z) < .5),
        (lambda bm: wedge(bm, s, .014, [(.006, -.05)]), HAM), (lambda bm: wedge(bm, s, .02, [(.004, -.08)]), CH),
        (lambda bm: wedge(bm, s, .024, [(.014, 0)]), BR)])
    return o
@item('ksandwich')
def _():
    BR, CR, HAM, CH, WR, ST = mat('sw_bread', '#efe2c4'), mat('sw_crust', '#c49a5a'), mat('sw_ham', '#d68a8a'), mat('sw_cheese', '#e8c64a'), amat('sw_pack', '#e8eef2', .14), mat('sw_sticker', '#f4f0e4')
    s = .12
    def half(bm, flip):
        z = 0
        for th, inset in ((.014, 0), (.006, -.05), (.004, -.08), (.014, 0)):
            p = [(-s / 2, -s / 2), (s / 2, -s / 2), (-s / 2, s / 2)] if not flip else [(s / 2, s / 2), (-s / 2, s / 2), (s / 2, -s / 2)]
            g = .006 if flip else -.006
            prism(bm, [(x * (1 - inset) + g, y * (1 - inset) + g) for x, y in p], z, z + th); z += th
    def pack(bm): prism(bm, [(-s * .56, -s * .56), (s * .56, -s * .56), (s * .56, s * .56), (-s * .56, s * .56)], -.004, .088)
    def sticker(bm): box(bm, (-s * .22, -s * .22, .0392), (.04, .025, .002))
    o = obj('ksandwich', (0, 0, 0), [(lambda bm: (half(bm, False), half(bm, True)), BR, CR, lambda f: abs(f.normal.z) < .5), (sticker, ST)])
    o.rotation_euler = (0, 0, math.radians(10)); return o
@item('energy')
def _():
    CAN, BAND, TOP = mat('en_can', '#1e2a22'), mat('en_band', '#6ac04a'), mat('en_top', '#b8bcc0')
    def fn(bm): sweep(bm, [(0, 0, z) for z in (0, .02, .06, .1, .14, .16)], .027, 16)
    def top(bm): tube(bm, (0, 0, .16), (0, 0, .166), .027, .022, 16); box(bm, (0, -.008, .167), (.012, .016, .002))
    def band(f): c = f.calc_center_median(); return .06 < c.z < .1 and abs(f.normal.z) < .5
    return obj('energy', (0, 0, 0), [(fn, CAN, BAND, band), (top, TOP)])
@item('ice')
def _():
    BAG, ICE, TIE = amat('ice_bag', '#dceaf2', .45), mat('ice_cube', '#bfe0ec'), mat('ice_tie', '#e8f0f4')
    def bag(bm):
        def warp(v):
            x, y, z = v.co; t = (z + .07) / .14; f = 1 - .55 * max(0, t - .55) ** 1.2 * 2
            v.co = Vector((x * f, y * f, z))
        sphere(bm, (0, 0, .07), (.08, .055, .075), 14, 8, None, warp)
    def cubes(bm):
        for (x, y, z) in ((-.03, 0, .03), (.02, .01, .03), (0, -.01, .06), (.035, -.005, .07), (-.025, .01, .075), (.0, .015, .1)):
            vs = box(bm, (x, y, z), (.032, .032, .028))
            for v in vs: v.co = Vector((x + (v.co.x - x) * .9 + (v.co.y - y) * .3, y + (v.co.y - y) * .9 - (v.co.x - x) * .3, v.co.z))
    def tie(bm): tube(bm, (0, 0, .145), (0, 0, .175), .012, .02, 8)
    return obj('ice', (0, 0, 0), [(bag, BAG), (cubes, ICE), (tie, TIE)])
@item('worms')
def _():
    TUB, DIRT, WORM = mat('w_tub', '#d8d0c0'), mat('w_dirt', '#4a3424'), mat('w_worm', '#c87a7a')
    def tub(bm): tube(bm, (0, 0, 0), (0, 0, .06), .045, .055, 16, cap=True)
    def dirt(bm): tube(bm, (0, 0, .055), (0, 0, .062), .052, .052, 16)
    def worms(bm):
        for a0, r in ((0, .03), (2.2, .025), (4.1, .02)):
            sweep(bm, [(math.cos(a0 + t) * r, math.sin(a0 + t) * r, .066 + .006 * math.sin(t * 4)) for t in [i * .35 for i in range(8)]], .0045, 5)
    o = obj('worms', (0, 0, 0), [(tub, TUB), (dirt, DIRT), (worms, WORM)]); return o

# ---------------------------------------------------------------- batch 2: scrap and materials
import random
def jit(vs, a, seed):
    r = random.Random(seed)
    for v in vs: v.co += Vector((r.uniform(-a, a), r.uniform(-a, a), r.uniform(-a, a)))
def sheet(bm, w, d, th, nx=4, ny=3, bend=0, crumple=0, seed=1):
    """a thin sheet split into a grid (so it can bend or crumple)"""
    vs = {}
    for i in range(nx + 1):
        for j in range(ny + 1):
            x = -w / 2 + w * i / nx; y = -d / 2 + d * j / ny; z = bend * x * x
            vs[i, j, 0] = bm.verts.new((x, y, z)); vs[i, j, 1] = bm.verts.new((x, y, z + th))
    for i in range(nx):
        for j in range(ny):
            bm.faces.new((vs[i, j, 1], vs[i + 1, j, 1], vs[i + 1, j + 1, 1], vs[i, j + 1, 1]))
            bm.faces.new((vs[i, j + 1, 0], vs[i + 1, j + 1, 0], vs[i + 1, j, 0], vs[i, j, 0]))
    for i in range(nx):
        for k in ((i, 0, i + 1, 0), (i + 1, ny, i, ny)):
            a, b = (k[0], k[1]), (k[2], k[3]); bm.faces.new((vs[a + (0,)], vs[b + (0,)], vs[b + (1,)], vs[a + (1,)]))
    for j in range(ny):
        for k in ((0, j + 1, 0, j), (nx, j, nx, j + 1)):
            a, b = (k[0], k[1]), (k[2], k[3]); bm.faces.new((vs[a + (0,)], vs[b + (0,)], vs[b + (1,)], vs[a + (1,)]))
    if crumple:
        r = random.Random(seed)
        for i in range(nx + 1):
            for j in range(ny + 1):
                dz = r.uniform(-crumple, crumple); dx = r.uniform(-crumple, crumple) * .5
                for t in (0, 1): vs[i, j, t].co += Vector((dx, 0, dz))
    return list(vs.values())
def blob(bm, c, r, seed, a=.25, seg=10, ring=6):
    vs = sphere(bm, c, r, seg, ring); rr = random.Random(seed)
    for v in vs:
        d = v.co - Vector(c); v.co = Vector(c) + d * (1 + rr.uniform(-a, a))
    return vs
def helix(n, r, pitch, turns, z0=0):
    return [(r * math.cos(2 * math.pi * turns * i / n), r * math.sin(2 * math.pi * turns * i / n), z0 + pitch * turns * i / n) for i in range(n + 1)]

@item('rag')
def _():
    def fn(bm): vs = sheet(bm, .16, .12, .004, 6, 5, crumple=.02, seed=3)
    o = obj('rag', (0, 0, 0), [(fn, mat('rag', '#857a68'), mat('rag_dirt', '#5e5446'), lambda f: (int(f.calc_center_median().x * 60) + int(f.calc_center_median().y * 50)) % 3 == 0)]); return o
@item('cardboard')
def _():
    def fn(bm):
        vs = sheet(bm, .2, .14, .004, 4, 2, seed=2)
        for v in vs:
            if v.co.x > .05: v.co.z += (v.co.x - .05) * .5
    def tape(bm): box(bm, (-.02, 0, .0045), (.03, .14, .001))
    return obj('cardboard', (0, 0, 0), [(fn, mat('card', '#b08a5a'), mat('card_edge', '#8a6a42'), lambda f: abs(f.normal.z) < .5), (tape, mat('card_tape', '#cdb88e'))])
@item('string')
def _():
    def fn(bm): sweep(bm, [(.04 * math.cos(t) + .01 * t, .03 * math.sin(t), .002 * t) for t in [i * .25 for i in range(40)]], .0025, 5)
    return obj('string', (0, 0, 0), [(fn, mat('string', '#d8ccaa'))])
@item('wood')
def _():
    def fn(bm):
        vs = sheet(bm, .26, .07, .018, 6, 1)
        r = random.Random(4)
        for v in vs:
            if v.co.x > .11: v.co.x += r.uniform(-.02, .025); v.co.y += r.uniform(-.006, .006)
    def nail(bm): tube(bm, (-.09, 0, .018), (-.09, 0, .021), .005, .005, 8)
    return obj('wood', (0, 0, 0), [(fn, mat('wood', '#9a7a52'), mat('wood_end', '#c4a478'), lambda f: abs(f.normal.x) > .5), (nail, mat('nail', '#3a3632'))])
@item('cloth')
def _():
    def fn(bm):
        sheet(bm, .14, .12, .006, 3, 3)
        vs = sheet(bm, .14, .12, .006, 3, 3)
        for v in vs: v.co = Vector((v.co.x + .015, v.co.y - .012, v.co.z + .007))
    return obj('cloth', (0, 0, 0), [(fn, mat('cloth', '#5f6f8e'))])
@item('lscrap')
def _():
    def fn(bm):
        for (x, y, rz, sd) in ((-.03, .01, .3, 1), (.03, -.01, -.5, 2), (.0, .03, 1.2, 3)):
            pts = []; r = random.Random(sd)
            for k in range(7):
                a = 2 * math.pi * k / 7; rr = .035 * r.uniform(.6, 1.1)
                pts.append((x + rr * math.cos(a + rz) * 1.4, y + rr * math.sin(a + rz)))
            prism(bm, pts, sd * .004, sd * .004 + .004)
    return obj('lscrap', (0, 0, 0), [(fn, mat('leather_s', '#6a4a30'), mat('leather_s2', '#7e5a3a'), lambda f: f.calc_center_median().z > .009)])
@item('wire')
def _():
    def fn(bm):
        r = random.Random(5); p = Vector((0, 0, 0)); pts = []
        for i in range(60):
            a = i * .45; pts.append((.045 * math.cos(a) + r.uniform(-.008, .008), .035 * math.sin(a * 1.3) + r.uniform(-.008, .008), .012 * math.sin(a * .7)))
        sweep(bm, pts, .0025, 5)
    def ends(bm):
        sweep(bm, [(.05, .0, .0), (.07, .01, .0)], .0012, 4)
    return obj('wire', (0, 0, 0), [(fn, mat('wire', '#2a2a2a')), (ends, mat('copper', '#c8743a'))])
@item('elec')
def _():
    def board(bm):
        vs = sheet(bm, .14, .1, .003, 2, 2)
        for v in vs:
            if v.co.x > .05 and v.co.y > .03: v.co.x -= .025
    def chips(bm):
        for (x, y, sx, sy) in ((-.03, .01, .03, .02), (.02, -.02, .02, .02), (.03, .025, .015, .01)): box(bm, (x, y, .006), (sx, sy, .006))
    def caps(bm):
        for (x, y) in ((-.05, -.03), (-.04, -.03), (.0, .03)): tube(bm, (x, y, .003), (x, y, .02), .005, .005, 8)
    return obj('elec', (0, 0, 0), [(board, mat('pcb', '#3f8a4a')), (chips, mat('chip', '#262626')), (caps, mat('cap', '#3a64b8'))])
@item('rubber')
def _():
    def fn(bm):
        pts = [(-.08 + .16 * i / 20, .025 * math.sin(i / 20 * math.pi * 2), 0) for i in range(21)]
        for i in range(20):
            a, b = Vector(pts[i]), Vector(pts[i + 1])
        vs = sheet(bm, .16, .022, .004, 16, 1)
        for v in vs: v.co.y += .025 * math.sin((v.co.x + .08) / .16 * math.pi * 2)
    return obj('rubber', (0, 0, 0), [(fn, mat('rubber', '#2a2826'))])
@item('canvas')
def _():
    def fn(bm):
        vs = sheet(bm, .16, .12, .008, 4, 3)
        vs2 = sheet(bm, .16, .12, .008, 4, 3)
        for v in vs2: v.co = Vector((v.co.x, v.co.y + .008, v.co.z + .009))
        vs3 = sheet(bm, .16, .12, .008, 4, 3)
        for v in vs3: v.co = Vector((v.co.x - .006, v.co.y - .004, v.co.z + .018))
    return obj('canvas', (0, 0, 0), [(fn, mat('canvas', '#b8a882'), mat('canvas_e', '#9a8c6a'), lambda f: abs(f.normal.z) < .5)])
@item('rope')
def _():
    def fn(bm):
        pts = []
        for i in range(90):
            a = i / 90 * 2 * math.pi * 3.2; r = .05 - .0016 * (i / 90) * 3.2 * 3
            pts.append((r * math.cos(a), r * math.sin(a), .005 * math.sin(a * 2) + .012 * (i // 30)))
        sweep(bm, pts, .007, 6)
    return obj('rope', (0, 0, 0), [(fn, mat('rope', '#b89a62'))])
@item('leather')
def _():
    def fn(bm):
        vs = sheet(bm, .2, .14, .005, 6, 4, crumple=.004, seed=7)
        for v in vs:
            x, y = v.co.x, v.co.y; k = 1 - .25 * abs(math.sin(math.atan2(y, x) * 2))
            v.co.x *= k; v.co.y *= k; v.co.z += 1.2 * x * x
    return obj('leather', (0, 0, 0), [(fn, mat('leather', '#7a4e2e'))])
def metal_sheet(k, col, w, d, cr, seed):
    def fn(bm):
        vs = sheet(bm, w, d, .003, 5, 4, bend=1.5, crumple=cr, seed=seed)
    return obj(k, (0, 0, 0), [(fn, mat(k, col), mat(k + '_e', shade(col, .7)), lambda f: abs(f.normal.z) < .5)])
ITEMS['tin'] = lambda: metal_sheet('tin', '#aeb2b6', .16, .1, .008, 11)
ITEMS['alum'] = lambda: metal_sheet('alum', '#c8ccd2', .14, .12, .02, 12)
@item('steel')
def _():
    def fn(bm):
        prism(bm, [(-.012, -.012), (.012, -.012), (.012, -.008), (-.008, -.008), (-.008, .012), (-.012, .012)], -.12, .12)
    o = obj('steel', (0, 0, 0), [(fn, mat('steel', '#7a8088'), mat('steel_e', '#5e646c'), lambda f: abs(f.normal.z) > .5)]); o.rotation_euler = (0, math.radians(90), 0); return o
@item('copper')
def _():
    def fn(bm):
        for k in range(3):
            pts = [(.04 * math.cos(t) + k * .006, .03 * math.sin(t), .004 * k) for t in [i * .3 for i in range(22)]]
            sweep(bm, pts, .0022, 5)
    return obj('copper', (0, 0, 0), [(fn, mat('copper', '#c8743a'))])
@item('iron')
def _():
    def fn(bm):
        tube(bm, (0, 0, 0), (0, 0, .1), .022, .022, 10, cap=True)
        tube(bm, (0, 0, .1), (0, 0, .112), .038, .038, 10)
        blob(bm, (.0, .0, .0), (.024, .024, .01), 9, .3, 8, 4)
    o = obj('iron', (0, 0, 0), [(fn, mat('iron', '#8a4a2a'), mat('iron_r', '#6a3a22'), lambda f: f.calc_center_median().z < .04)]); o.rotation_euler = (0, math.radians(70), 0); return o
@item('brass')
def _():
    def fn(bm):
        sweep(bm, [(0, 0, 0), (0, 0, .04), (.006, 0, .056), (.02, 0, .062), (.05, 0, .062)], .012, 10)
        prism(bm, [(.028 * math.cos(a * math.pi / 3), .028 * math.sin(a * math.pi / 3)) for a in range(6)], -.012, .004)
    return obj('brass', (0, 0, 0), [(fn, mat('brass', '#c8a040'))])
@item('plock')
def _():
    def fn(bm):
        prism(bm, [(-.06, -.02), (.02, -.02), (.02, .02), (-.06, .02)], 0, .003)
        prism(bm, [(.024, -.012), (.06, -.012), (.06, .012), (.024, .012)], 0, .003)
        tube(bm, (.022, -.02, .003), (.022, .02, .003), .004, .004, 8)
    def loop(bm): sweep(bm, [(-.02 + .012 * math.cos(t), .0, .003 + .016 * abs(math.sin(t))) for t in [i * math.pi / 8 for i in range(9)]], .003, 6)
    def holes(bm):
        for x in (-.05, -.035): tube(bm, (x, 0, .003), (x, 0, .0034), .003, .003, 8)
    return obj('plock', (0, 0, 0), [(fn, mat('latch', '#a8acb0')), (loop, mat('latch_l', '#8a8e92')), (holes, mat('latch_h', '#3a3a3a'))])
@item('hooks')
def _():
    def fn(bm):
        for i, (x, y, a) in enumerate(((-.025, 0, .2), (0, .01, -.1), (.025, -.005, .3))):
            pts = [(0, 0, .05), (0, 0, .015)] + [(.009 * (1 - math.cos(t)), 0, .009 * -math.sin(t) + .015 * 0) for t in [j * .45 for j in range(1, 8)]]
            pts = [(x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a), pz) for px, py, pz in pts]
            sweep(bm, pts, .0012, 4)
            tube(bm, (x, y, .05), (x, y, .053), .003, .003, 6)
    return obj('hooks', (0, 0, 0), [(fn, mat('hook', '#b8bcc0'))])
@item('coil')
def _():
    def fn(bm): sweep(bm, helix(120, .022, .004, 10), .0028, 5)
    o = obj('coil', (0, 0, 0), [(fn, mat('copper', '#c8743a'))]); o.rotation_euler = (math.radians(90), 0, 0); return o
@item('needle')
def _():
    def fn(bm): sweep(bm, [(-.05, 0, 0), (-.04, 0, 0), (.04, 0, 0), (.05, 0, 0)], [.0002, .0012, .0012, .0012], 6)
    def eye(bm): sweep(bm, [(.05 + .004 * math.cos(t), .0, .0025 * math.sin(t)) for t in [i * math.pi / 6 for i in range(13)]], .0007, 4)
    return obj('needle', (0, 0, 0), [(fn, mat('needle', '#c8ccd0')), (eye, mat('needle', '#c8ccd0'))])
@item('thread')
def _():
    def sp(bm): tube(bm, (0, 0, 0), (0, 0, .006), .018, .018, 12); tube(bm, (0, 0, .044), (0, 0, .05), .018, .018, 12); tube(bm, (0, 0, .006), (0, 0, .044), .007, .007, 8)
    def th(bm): tube(bm, (0, 0, .007), (0, 0, .043), .015, .015, 12)
    o = obj('thread', (0, 0, 0), [(sp, mat('spool', '#c9a06a')), (th, mat('thread', '#b8322a'))]); return o
@item('bucket')
def _():
    def fn(bm): tube(bm, (0, 0, 0), (0, 0, .13), .055, .07, 16, cap=False); tube(bm, (0, 0, 0), (0, 0, .002), .055, .055, 16)
    def rim(bm): sweep(bm, [(.071 * math.cos(t), .071 * math.sin(t), .13) for t in [i * math.pi / 10 for i in range(21)]], .003, 5)
    def handle(bm): sweep(bm, [(.07 * math.cos(t), 0, .12 + .07 * math.sin(t)) for t in [i * math.pi / 10 for i in range(11)]], .0025, 5)
    return obj('bucket', (0, 0, 0), [(fn, mat('bucket', '#8f969a')), (rim, mat('bucket_r', '#6f767a')), (handle, mat('bucket_h', '#5a5f62'))])
@item('handline')
def _():
    def frame(bm):
        prism(bm, [(-.06, -.04), (.06, -.04), (.06, -.025), (.03, -.025), (.03, .025), (.06, .025), (.06, .04), (-.06, .04), (-.06, .025), (-.03, .025), (-.03, -.025), (-.06, -.025)], 0, .008)
    def line(bm):
        for k in range(5): box(bm, (0, -.018 + k * .009, .004), (.064, .007, .012))
    def hook(bm):
        pts = [(.06, .04, .004), (.075, .05, .004), (.085, .065, .004)] + [(.085 + .006 * (1 - math.cos(t)), .065 - .006 * math.sin(t), .004) for t in [j * .5 for j in range(1, 7)]]
        sweep(bm, pts, .0009, 4)
    return obj('handline', (0, 0, 0), [(frame, mat('hl_wood', '#8a5a32')), (line, mat('hl_line', '#e8e2d0')), (hook, mat('hook', '#b8bcc0'))])

if __name__ == '__main__':
    clear(); x = 0
    for k, fn in ITEMS.items():
        o = fn(); o.location.x += x; x += 1
    print('items', len(ITEMS), 'tris', tris(list(bpy.data.objects)))
    bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_apply=True)
    print('wrote', OUT)
