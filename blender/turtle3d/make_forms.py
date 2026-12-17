"""The pet turtle's other nine forms in 3D (17 Dec 2026, Cam: "Design the other forms"). Each is the approved Canal Snapper
body (B: stands up; closed shell and belly; lip round the shell) in the form's own colours from its 2D drawing (PETF in
index.html), with the piece that makes it that form. Designed by Claude from the game's 2D drawings, no other reference.
Two sizes each: mid (as the approved snapper) and low. Same parts and pivots as the snapper (Body, Head, Arm_L/R, Leg_L/R, Tail).
Run: python3 -I make_forms.py <out_dir>"""
import os, sys
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'make_snapper.py')).read()
exec(src[:src.index("SHELL = mat(")])   # the snapper's helpers: mat, clear, obj, sphere, tube, tris
import bpy, bmesh, math, json, random
from mathutils import Vector

def emis(name, hexc, strength):
    m = mat(name, hexc); b = m.node_tree.nodes['Principled BSDF']
    h = hexc.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    lin = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]
    b.inputs['Emission Color'].default_value = (*lin, 1); b.inputs['Emission Strength'].default_value = strength
    return m

def two_sided(m): m.use_backface_culling = False; return m

BC = (0, 0, .2)
def turtle(q, F):
    root = bpy.data.objects.new('Snapper', None); bpy.context.collection.objects.link(root)
    S, R = q['s'], q['r']; C = F['c']
    rx, ryb, ryf, rz = F.get('body', (.12, .085, .07, .14))
    SH, BE, RI, SK, BK = mat(F['k'] + '_shell', C['shell']), mat(F['k'] + '_belly', C['belly']), mat(F['k'] + '_rim', C['rim']), mat(F['k'] + '_skin', C['skin']), mat(F['k'] + '_beak', C.get('beak', '#3b3526'))
    EY = mat('eye', '#16120e')
    def body(bm):
        def warp(v):
            x, y, z = v.co
            if y > .005:
                if F.get('keels'): y += .011 * math.exp(-(x / .02) ** 2) * (y / ryb) + .006 * (math.exp(-((x - .05) / .018) ** 2) + math.exp(-((x + .05) / .018) ** 2)) * (y / ryb)
            else: y *= ryf / ryb
            v.co = Vector((x, y, z))
        sphere(bm, BC, (rx, ryb, rz), S, R, None, warp)
    def is_belly(f): return f.calc_center_median().y < BC[1] - .012
    def lip(bm):
        n = q['lip'] * (2 if F.get('crimp') else 1); cr = F.get('crimp', 0); th = F.get('lipT', 1)
        rings = []
        for k in range(n):
            t = 2 * math.pi * k / n; cx, cz = math.cos(t), math.sin(t); o = 1.15 + (cr if k % 2 else -cr * .3)
            pts = [bm.verts.new((rx * rad * cx, ((y + .024) * th - .024 if th > 1 else y * th), BC[2] + rz * rad * cz)) for (rad, y) in ((.96, .012), (o, -.002), (o - .01, -.016), (.96, -.024))]
            rings.append(pts)
        for k in range(n):
            r0, r1 = rings[k], rings[(k + 1) % n]
            for j in range(3): bm.faces.new((r0[j], r1[j], r1[j + 1], r0[j + 1]))
    parts = [(body, SH, BE, is_belly), (lip, RI)] + [(fn, m) for fn, m in F.get('body_x', lambda q: [])(q)]
    obj('Body', BC, parts, root)
    hp = (0, -.005, .33)
    def head(bm):
        tube(bm, (0, 0, .315), (0, -.005, .36), .04, .036, q['t'], cap=False)
        sphere(bm, (0, -.02, .395), (.058, .06, .05), q['hs'], q['hr'])
    def snout(bm):   # a short blunt beak (the snapper's is hooked)
        tube(bm, (0, -.068, .388), (0, -.086, .382), .022, .012, q['t'])
    def eyes(bm):
        for sx in (-1, 1): sphere(bm, (sx * .03, -.068, .41), (.009, .009, .009), 6, 4)
    hparts = [(head, SK), (eyes, EY)]
    if not F.get('noSnout'): hparts.append((snout, BK))
    hparts += [(fn, m) for fn, m in F.get('head_x', lambda q: [])(q)]
    obj('Head', hp, hparts, root)
    for nm, sx in (('Arm_L', -1), ('Arm_R', 1)):
        a = (sx * (rx - .015), -.01, .27)
        def arm(bm, a=a, sx=sx):
            tube(bm, a, (sx * (rx + .02), -.03, .19), .024, .018, q['t'])
            sphere(bm, (sx * (rx + .023), -.035, .175), (.022, .022, .02), q['t'] + 1, 3)
        obj(nm, a, [(arm, SK)], root)
    for nm, sx in (('Leg_L', -1), ('Leg_R', 1)):
        a = (sx * .06, -.01, .08)
        def leg(bm, a=a, sx=sx):
            tube(bm, a, (sx * .07, -.015, .02), .03, .026, q['t'])
            sphere(bm, (sx * .072, -.035, .013), (.034, .045, .013), q['t'] + 1, 3)
        obj(nm, a, [(leg, SK)], root)
    tp = (0, .06, .085)
    if F.get('fin'):   # a flat paddle of a tail
        FN = mat(F['k'] + '_fin', F['fin'])
        def tail(bm): tube(bm, tp, (0, .1, .06), .02, .016, q['t']); sphere(bm, (0, .14, .05), (.055, .05, .009), q['t'] + 3, 3)
        obj('Tail', tp, [(tail, FN)], root)
    else:
        def tail(bm): tube(bm, tp, (0, .17, .02), .022, .003, q['t'])
        obj('Tail', tp, [(tail, SK)], root)
    return root

def crimp_disc(bm, c, r, h, n):
    """a bottle cap: a short tube whose edge is crimped (every other point pushed out)"""
    top, bot = [], []
    for k in range(n):
        t = 2 * math.pi * k / n; rr = r * (1.1 if k % 2 else 1)
        top.append(bm.verts.new((c[0] + rr * math.cos(t), c[1] + rr * math.sin(t), c[2] + h)))
        bot.append(bm.verts.new((c[0] + rr * math.cos(t), c[1] + rr * math.sin(t), c[2])))
    for k in range(n):
        bm.faces.new((bot[k], bot[(k + 1) % n], top[(k + 1) % n], top[k]))
    bm.faces.new(top)

def box(bm, c, s):
    g = bmesh.ops.create_cube(bm, size=1)
    for v in g['verts']: v.co = Vector((c[0] + v.co.x * s[0], c[1] + v.co.y * s[1], c[2] + v.co.z * s[2]))

def on_back(px, pz, rx=.12, ryb=.085, rz=.14):
    return ryb * math.sqrt(max(0, 1 - (px / rx) ** 2 - (pz / rz) ** 2))

FORMS = []
# 1 Capshell: a rusted bottle cap for a shell (crimped edge) and a smaller one worn as a hat
FORMS.append(dict(k='capshell', name='Capshell', c=dict(skin='#3f7472', shell='#9c5228', belly='#d6cfb2', rim='#7a3a1a'), crimp=.06,
  head_x=lambda q: [(lambda bm: crimp_disc(bm, (0, -.02, .438), .036, .012, q['cap']), mat('capshell_cap', '#a85a2c'))]))
# 2 Puddler: rounder, slate shell, a fin of a tail
FORMS.append(dict(k='puddler', name='Puddler', body=(.13, .09, .075, .13), c=dict(skin='#4f80aa', shell='#56606e', belly='#c2d2da', rim='#46505c'), fin='#6a9cc8'))
# 3 Hoodlum (Cam, 17 Dec: "borrow the hood from the scrap npc for hoodlum"): the hood is copied from the game's NPC hoodies
# (npc_hoods.json, cut by extract_npc_hoods.py from 3d-test/enemies): 'up' = the street punk's Hood_up (A, on the Head, so it
# turns with it), 'down' = the rail yard scrapper's hood lying on his back (B, on the Body behind the neck).
HOODS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'npc_hoods.json')))
def npc_hood(key, q, src, dst, s, inner):
    H = HOODS[key + ('_low' if q['s'] >= 12 else '_lowest')] if key + '_lowest' in HOODS else HOODS[key + ('' if q['s'] >= 12 else '_low')]
    def fn_for(mi_keep):
        def fn(bm):
            vs = [bm.verts.new((dst[0] + (v[0] - src[0]) * s[0], dst[1] + (v[1] - src[1]) * s[1], dst[2] + (v[2] - src[2]) * s[2])) for v in H['v']]
            for f in H['f']:
                if (f[3] if len(H['m']) > 1 else 0) in mi_keep:
                    try: bm.faces.new([vs[i] for i in f[:3]])
                    except ValueError: pass
            for v in [v for v in vs if not v.link_faces]: bm.verts.remove(v)
        return fn
    if len(H['m']) > 1 and inner:
        return [(fn_for({0}), two_sided(mat('hoodlum_hood', '#36364a'))), (fn_for({1}), two_sided(mat('hoodlum_hood_in', '#1e1e28')))]
    return [(fn_for({0, 1}), two_sided(mat('hoodlum_hood', '#36364a')))]
HOOD_C = dict(skin='#6f8e60', shell='#36364a', belly='#585868', rim='#2a2a3a')
FORMS.append(dict(k='hoodlum', name='Hoodlum', c=HOOD_C,
  head_x=lambda q: npc_hood('up', q, (0, -.01, 1.67), (0, -.026, .392), (.56, .56, .56), True)))
# (the scrapper's lying hood was tried as option B on 17 Dec: on the shell it read as a ragged lump, so it was left out)
# 4 Glassback: chunks of tumbled sea glass set in the shell, a glass bead on the belly
def glass(q):
    random.seed(7); cols = ['#8acfc0', '#b6e4d6', '#6fb8a8']; out = []
    spots = [(0, .05), (-.05, .0), (.05, .0), (0, -.05), (-.04, .08), (.04, .08), (-.045, -.08), (.045, -.08)][:q['glass']]
    for i, (px, pz) in enumerate(spots):
        def fn(bm, px=px, pz=pz):
            g = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1)
            s = .024 + random.random() * .008
            for v in g['verts']: v.co = Vector((px + v.co.x * s, on_back(px, pz) - .004 + v.co.y * s * .55, BC[2] + pz + v.co.z * s * 1.15))
        out.append((fn, mat('glass_%d' % (i % 3), cols[i % 3])))
    out.append((lambda bm: sphere(bm, (0, -.072, .2), (.018, .01, .018), 8, 4), mat('glass_0', cols[0])))
    return out
FORMS.append(dict(k='glassback', name='Glassback', c=dict(skin='#cdbd96', shell='#5f9e92', belly='#ebe0c4', rim='#4e8a80'), body_x=glass))
# 5 Treadle: a scrap of old tire round its middle, tread on the outside
FORMS.append(dict(k='treadle', name='Treadle', c=dict(skin='#9f9768', shell='#2c2c30', belly='#c4bc9c', rim='#26262a'), crimp=.05, lipT=2.2))
# 6 Lanternback: a little lit window on its belly (it glows), orange rim
def lantern(q):
    def frame(bm): box(bm, (0, -.07, .205), (.064, .012, .074))
    def win(bm):
        for (x, z) in ((-.015, .222), (.015, .222), (-.015, .188), (.015, .188)): box(bm, (x, -.077, z), (.024, .004, .028))
    return [(frame, mat('lantern_frame', '#6e4618')), (win, emis('lantern_glow', '#ffe9a0', 4))]
FORMS.append(dict(k='lanternback', name='Lanternback', c=dict(skin='#466456', shell='#36503f', belly='#3e5a48', rim='#c8822e'), body_x=lantern))
# 7 Flapjack: a soft, flat shell with orange spots, a snorkel nose
def spots(q):
    def fn(bm):
        for (px, pz) in [(-.04, .05), (.05, .03), (0, -.02), (-.05, -.06), (.04, -.07), (.0, .09)][:q['spots']]:
            sphere(bm, (px, on_back(px, pz, .13, .06, .13) - .002, BC[2] + pz), (.014, .006, .014), 6, 3, lambda co: co.y >= 0)
    return [(fn, mat('flapjack_spot', '#cc7a36'))]
def snorkel(q):
    return [(lambda bm: tube(bm, (0, -.066, .392), (0, -.122, .404), .015, .009, q['t']), mat('flapjack_skin', '#c2a476'))]
FORMS.append(dict(k='flapjack', name='Flapjack', body=(.13, .06, .06, .13), c=dict(skin='#c2a476', shell='#a2855a', belly='#e4d4ae', rim='#957a50'), lipT=.6,
  body_x=spots, head_x=snorkel, noSnout=True))
# 8 Gilly: blue, frilled gills either side of the head, a fin of a tail
def gills(q):
    def fn(bm):
        for sx in (-1, 1):
            for k, (dz, ang) in enumerate(((.02, .5), (.0, .1), (-.02, -.3))[:q['gill']]):
                a = Vector((sx * .048, -.0, .405 + dz)); b = a + Vector((sx * .045 * math.cos(ang), .01, .045 * math.sin(ang) + .01))
                vs = tube(bm, a, b, .011, .002, 4)
                for v in vs: v.co.y = a.y + (v.co.y - a.y) * .35   # flat fronds
    return [(fn, mat('gilly_gill', '#d47f9c'))]
FORMS.append(dict(k='gilly', name='Gilly', c=dict(skin='#5c93c4', shell='#2c5482', belly='#e2dac2', rim='#24486e'), fin='#6aa2d4', head_x=gills))
# 9 Hardhat: a yellow hard hat on its head, a yellow shell, a safety sign on its belly
def hat(q):
    def fn(bm):
        sphere(bm, (0, -.02, .425), (.064, .066, .05), q['hs'] + 2, q['hr'], lambda co: co.z >= 0)
        crimp_disc(bm, (0, -.026, .424), .074, .005, q['cap'] // 2 * 2 if False else 12)
        tube(bm, (0, .03, .46), (0, -.07, .462), .006, .006, 4)
    return [(fn, mat('hardhat_hat', '#e6b922'))]
def sign(q):
    return [(lambda bm: box(bm, (0, -.071, .215), (.07, .006, .036)), mat('hardhat_sign', '#efebdf')),
            (lambda bm: box(bm, (0, -.075, .215), (.056, .004, .022)), mat('hardhat_red', '#b8352a'))]
FORMS.append(dict(k='hardhat', name='Hardhat', c=dict(skin='#829456', shell='#d9ad26', belly='#d6cfb0', rim='#b88a14'), head_x=hat, body_x=sign))

Q = {'mid': dict(lip=16, s=12, r=6, hs=8, hr=6, t=6, cap=16, glass=8, spots=6, gill=3),
     'low': dict(lip=12, s=9, r=4, hs=6, hr=4, t=4, cap=12, glass=5, spots=4, gill=2)}
OUT = sys.argv[-1] if len(sys.argv) > 1 and not sys.argv[-1].endswith('.py') else '/tmp'
os.makedirs(OUT, exist_ok=True); res = {}
for F in FORMS:
    for lv, q in Q.items():
        clear(); turtle(q, F); n = tris(list(bpy.data.objects))
        bpy.ops.object.select_all(action='DESELECT')
        for o in bpy.data.objects: o.select_set(True)
        p = os.path.join(OUT, f"form_{F['k']}_{lv}.glb")
        bpy.ops.export_scene.gltf(filepath=p, export_format='GLB', use_selection=True, export_apply=True)
        res[f"{F['k']}_{lv}"] = n; print('wrote', p, n, 'tris')
json.dump(res, open(os.path.join(OUT, 'forms_tris.json'), 'w'))
