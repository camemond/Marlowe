"""Canal Snapper (the pet turtle's first form) in 3D: preview versions for Cam (17 Dec 2026, "Start the turtle pet").
Designed by Claude from the game's 2D drawing (PETF[0]: mossy shell, hooked beak); no other reference.
A: a real snapping turtle on four legs.  B: stands up like the 2D drawing, in realistic matte colours.
Each in three sizes (hi / mid / low triangles). Parts are separate objects with their pivots at the joints so the
page can move them without a skeleton: Body, Head, Leg_FL/FR/BL/BR (A) or Arm_L/R + Leg_L/R (B), Tail.
Head toward Blender -Y = three.js +Z.  Run: python3 -I make_snapper.py <out_dir>"""
import bpy, bmesh, math, sys, os, random
from mathutils import Vector, Matrix
OUT = sys.argv[-1] if len(sys.argv) > 1 and not sys.argv[-1].endswith('.py') else '/tmp'
os.makedirs(OUT, exist_ok=True)

def mat(name, hexc):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    h = hexc.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    lin = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]
    b.inputs['Base Color'].default_value = (*lin, 1); b.inputs['Roughness'].default_value = 1; b.inputs['Metallic'].default_value = 0
    return m

def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for me in list(bpy.data.meshes): bpy.data.meshes.remove(me)

def obj(name, pivot, parts, parent=None):
    """parts: list of (bmesh builder fn(bm) -> list of new faces, material). Coordinates in world; stored relative to pivot."""
    me = bpy.data.meshes.new(name); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    bm = bmesh.new(); mats = []
    for part in parts:
        fn, m = part[:2]; m2, pick = (part[2], part[3]) if len(part) > 2 else (None, None)
        for x in (m, m2):
            if x and x not in mats: mats.append(x)
        mi = mats.index(m); before = set(bm.faces)
        fn(bm)
        for f in bm.faces:
            if f not in before: f.material_index = mats.index(m2) if pick and pick(f) else mi; f.smooth = True
    for v in bm.verts: v.co -= Vector(pivot)
    bm.normal_update(); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    o.location = pivot
    if parent: o.parent = parent; o.location = Vector(pivot) - parent.matrix_world.translation
    return o

def sphere(bm, c, r, seg, ring, keep=None, warp=None):
    g = bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=1)
    vs = g['verts']
    for v in vs: v.co = Vector((v.co.x * r[0], v.co.y * r[1], v.co.z * r[2]))
    if keep:
        bmesh.ops.delete(bm, geom=[v for v in vs if not keep(v.co)], context='VERTS'); vs = [v for v in vs if v.is_valid]
    if warp:
        for v in vs: warp(v)
    for v in vs: v.co += Vector(c)
    return vs

def tube(bm, a, b, ra, rb, seg, cap=True):
    a, b = Vector(a), Vector(b); d = b - a; L = d.length
    g = bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=False, segments=seg, radius1=ra, radius2=rb, depth=L)
    q = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation((a + b) / 2) @ q, verts=g['verts'])
    return g['verts']

def tris(objs):
    n = 0
    for o in objs:
        if o.type == 'MESH':
            for p in o.data.polygons: n += len(p.vertices) - 2
    return n

SHELL = mat('shell', '#4b4734'); MOSS = mat('moss', '#5e6b36'); SKIN = mat('skin', '#5b5a3c'); BELLY = mat('belly', '#b39c6c')
BEAK = mat('beak', '#3b3526'); RIM = mat('rim', '#5e5840'); EYE = mat('eye', '#16120e'); CLAW = mat('claw', '#2a241a')

def snapper_A(q):
    """q: detail level dict"""
    root = bpy.data.objects.new('Snapper', None); bpy.context.collection.objects.link(root)
    S = q['s']; R = q['r']; random.seed(4)
    sz = (.15, .18, .075); z0 = .085
    def shell_top(bm):
        def keep(co): return co.z >= -1e-4
        def warp(v):
            x, y, z = v.co
            if z > .005:   # three keels down the back, the middle one highest
                z += .013 * math.exp(-(x / .022) ** 2) * (z / sz[2]) + .007 * (math.exp(-((x - .06) / .02) ** 2) + math.exp(-((x + .06) / .02) ** 2)) * (z / sz[2])
            if z < .004 and y > .08:   # saw-toothed back edge
                ang = math.atan2(y, x); k = math.sin(ang * 9)
                x *= 1 + .06 * max(0, k); y *= 1 + .06 * max(0, k); z -= .008 * max(0, k)
            v.co = Vector((x, y, z))
        sphere(bm, (0, 0, z0), sz, S, R, keep, warp)
    def moss(bm):   # moss patches: a few thin caps sitting on the shell
        for (px, py, s) in q['moss']:
            nz = sz[2] * math.sqrt(max(0, 1 - (px / sz[0]) ** 2 - (py / sz[1]) ** 2))
            sphere(bm, (px, py, z0 + nz - .006), (s, s * 1.3, .012), 6, 3, lambda co: co.z >= 0)
    def plastron(bm):
        sphere(bm, (0, -.005, z0 - .002), (.105, .14, .016), max(6, S - 6), 3, lambda co: co.z <= 1e-4)
    body = obj('Body', (0, 0, z0), [(shell_top, SHELL), (moss, MOSS), (plastron, BELLY)], root)
    # head and neck (pivot at the neck root)
    hp = (0, -.16, .095)
    def head(bm):
        tube(bm, (0, -.14, .09), (0, -.205, .1), .034, .03, q['t'], cap=False)
        sphere(bm, (0, -.235, .105), (.044, .058, .036), q['hs'], q['hr'])
    def beak(bm):   # hooked upper beak
        vs = tube(bm, (0, -.272, .103), (0, -.302, .088), .02, .002, q['t'])
        for v in vs:
            if v.co.z < .09 and v.co.y < -.29: v.co.z -= .006
    def eyes(bm):
        for sx in (-1, 1): sphere(bm, (sx * .028, -.258, .118), (.008, .008, .008), 6, 4)
    obj('Head', hp, [(head, SKIN), (beak, BEAK), (eyes, EYE)], root)
    # legs: pivot at the shoulder/hip, out and down to a broad foot
    for nm, sx, sy in (('Leg_FL', -1, -1), ('Leg_FR', 1, -1), ('Leg_BL', -1, 1), ('Leg_BR', 1, 1)):
        # sprawled like a real snapper: out to the elbow/knee at shell height, then down to a broad foot
        a = (sx * .1, sy * .1, .085); e = (sx * .175, sy * .12, .07); f = (sx * .19, sy * .135 + (-.012 if sy < 0 else .012), .014)
        def leg(bm, a=a, e=e, f=f):
            tube(bm, a, e, .032, .027, q['t'])
            tube(bm, (e[0] - sx * .004, e[1], e[2] + .004), (f[0], f[1], f[2] + .01), .027, .021, q['t'])
            sphere(bm, f, (.03, .034, .014), q['t'] + 1, 3)
        parts = [(leg, SKIN)]
        if q['claws']:
            def claws(bm, f=f, sx=sx, sy=sy):
                for k in (-1, 0, 1):
                    c = Vector(f) + Vector((k * .015 + sx * .01, sy * -.03 if sy < 0 else .0, -.004))
                    c = Vector((f[0] + k * .016, f[1] - .03, f[2] - .006)) if sy < 0 else Vector((f[0] + k * .016 + sx * .012, f[1] + .02, f[2] - .006))
                    tube(bm, c, c + Vector((0, -.018 if sy < 0 else .012, -.004)), .004, .001, 3)
            parts.append((claws, CLAW))
        obj(nm, a, parts, root)
    # tail: long, with a saw ridge on top
    tp = (0, .16, .08)
    def tail(bm):
        tube(bm, tp, (0, .36, .025), .028, .004, q['t'])
    parts = [(tail, SKIN)]
    if q['ridge']:
        def ridge(bm):
            for k in range(q['ridge']):
                f = (k + .5) / q['ridge']; c = Vector(tp).lerp(Vector((0, .36, .025)), f * .85)
                tube(bm, c + Vector((0, 0, .02 * (1 - f) + .003)), c + Vector((0, .004, .034 * (1 - f) + .008)), .007 * (1 - f) + .002, .0005, 3)
        parts.append((ridge, SKIN))
    obj('Tail', tp, parts, root)
    return root

def snapper_B(q):
    """Upright, like the 2D drawing: shell as the back and belly, head on top, arms, short legs."""
    root = bpy.data.objects.new('Snapper', None); bpy.context.collection.objects.link(root)
    S = q['s']; R = q['r']
    bc = (0, 0, .2)
    # one closed egg, so the shell and the belly meet with no gap (Cam: "where his shell meets his belly doesnt connect"):
    # the back is the shell with its keels, the front is flattened into the belly; a shell lip wraps just past the side seam
    def body(bm):
        def warp(v):
            x, y, z = v.co
            if y > .005: y += .011 * math.exp(-(x / .02) ** 2) * (y / .085) + .006 * (math.exp(-((x - .05) / .018) ** 2) + math.exp(-((x + .05) / .018) ** 2)) * (y / .085)
            else: y *= .07 / .085
            v.co = Vector((x, y, z))
        sphere(bm, bc, (.12, .085, .14), S, R, None, warp)
    # the lip (Cam: "put a lip around the shell where it meets the belly like a real turtle shell"): the shell's edge
    # sticks out a little all the way round the seam and overhangs the belly, a thin flat band
    def lip(bm):
        n, A, B = q['lip'], .12, .14
        rings = []
        for k in range(n):
            t = 2 * math.pi * k / n; cx, cz = math.cos(t), math.sin(t)
            pts = []
            for (rad, y) in ((.96, .012), (1.15, -.002), (1.14, -.016), (.96, -.024)):   # inside top, outer top, outer under, inside under
                pts.append(bm.verts.new((bc[0] + A * rad * cx, bc[1] + y, bc[2] + B * rad * cz)))
            rings.append(pts)
        for k in range(n):
            r0, r1 = rings[k], rings[(k + 1) % n]
            for j in range(3):
                bm.faces.new((r0[j], r1[j], r1[j + 1], r0[j + 1]))
    def is_belly(f):
        c = f.calc_center_median(); return c.y < bc[1] - .012
    def moss(bm):
        for (px, pz, s) in q['mossB']:
            ny = .085 * math.sqrt(max(0, 1 - (px / .12) ** 2 - (pz / .14) ** 2))
            sphere(bm, (px, ny - .005, bc[2] + pz), (s, .012, s * 1.3), 6, 3, lambda co: co.y >= 0)
    obj('Body', bc, [(body, SHELL, BELLY, is_belly), (lip, RIM), (moss, MOSS)], root)
    hp = (0, -.005, .33)
    def head(bm):
        tube(bm, (0, 0, .315), (0, -.005, .36), .04, .036, q['t'], cap=False)
        sphere(bm, (0, -.02, .395), (.058, .06, .05), q['hs'], q['hr'])
    def beak(bm):
        vs = tube(bm, (0, -.07, .39), (0, -.1, .375), .022, .002, q['t'])
        for v in vs:
            if v.co.y < -.09: v.co.z -= .005
    def eyes(bm):
        for sx in (-1, 1): sphere(bm, (sx * .03, -.068, .41), (.009, .009, .009), 6, 4)
    obj('Head', hp, [(head, SKIN), (beak, BEAK), (eyes, EYE)], root)
    for nm, sx in (('Arm_L', -1), ('Arm_R', 1)):
        a = (sx * .105, -.01, .27)
        def arm(bm, a=a, sx=sx):
            tube(bm, a, (sx * .14, -.03, .19), .024, .018, q['t'])
            sphere(bm, (sx * .143, -.035, .175), (.022, .022, .02), q['t'] + 1, 3)
        obj(nm, a, [(arm, SKIN)], root)
    for nm, sx in (('Leg_L', -1), ('Leg_R', 1)):
        a = (sx * .06, -.01, .08)
        def leg(bm, a=a, sx=sx):
            tube(bm, a, (sx * .07, -.015, .02), .03, .026, q['t'])
            sphere(bm, (sx * .072, -.035, .013), (.034, .045, .013), q['t'] + 1, 3)
        obj(nm, a, [(leg, SKIN)], root)
    tp = (0, .06, .085)
    def tail(bm): tube(bm, tp, (0, .17, .02), .022, .003, q['t'])
    obj('Tail', tp, [(tail, SKIN)], root)
    return root

MOSS_HI = [(.03, -.04, .028), (-.05, .05, .024), (.06, .07, .02), (-.02, .11, .018)]
Q = {'hi': dict(lip=20, s=16, r=8, hs=10, hr=7, t=7, claws=True, ridge=5, moss=MOSS_HI, mossB=[(.03, .02, .028), (-.05, -.04, .024), (.04, -.07, .02)]),
     'mid': dict(lip=16, s=12, r=6, hs=8, hr=6, t=6, claws=False, ridge=3, moss=MOSS_HI[:2], mossB=[(.03, .02, .028), (-.05, -.04, .024)]),
     'low': dict(lip=12, s=9, r=4, hs=6, hr=4, t=4, claws=False, ridge=0, moss=MOSS_HI[:1], mossB=[(.03, .02, .028)])}
res = {}
for opt, fn in (('A', snapper_A), ('B', snapper_B)):
    for lv, q in Q.items():
        clear(); root = fn(q)
        n = tris([o for o in bpy.data.objects])
        bpy.ops.object.select_all(action='DESELECT')
        for o in bpy.data.objects: o.select_set(True)
        p = os.path.join(OUT, f'snapper_{opt}_{lv}.glb')
        bpy.ops.export_scene.gltf(filepath=p, export_format='GLB', use_selection=True, export_apply=True)
        res[f'{opt}_{lv}'] = n; print('wrote', p, n, 'tris')
import json; open(os.path.join(OUT, 'tris.json'), 'w').write(json.dumps(res))
