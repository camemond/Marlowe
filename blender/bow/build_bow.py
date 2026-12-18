"""Compound bow (level-40 Marksmanship weapon) and goose-feather arrows, PREVIEW (17 Dec 2026, Cam: "compound bow").
Designed by Claude, no reference, no brand marks. Frame like blender/tools/build_tools.py: the grip's middle at the origin, the bow
upright along +Z, the front of the bow toward -X, the string toward +X (the archer), the bow's side along Y.
A modern compound: a riser that sweeps forward above and below the grip, split limbs out to the axles, a cam at each end, the
string and two cables (pulled aside by a cable guard), an arrow rest, a pin sight. About 80 cm axle to axle, 16 cm brace height.
  A black hunting bow: black riser and limbs, steel cams, short stabilizer.
  B coyote: tan riser (as the coyote jacket) and dark brown limbs, black cams, a three-arrow quiver clipped to the side.
  C workshop-built: a riser cut from grey steel plate with rust at the edges and a taped grip, olive fibreglass limbs, bare
    steel cams; no sight, a bolted-on rest (fits a weapon you make yourself at the bench).
Arrows: black carbon shaft 72 cm, steel field point, orange nock, three goose feathers (two grey, the cock feather white).
Two sizes each (hi, lo).  Usage: blender -b --factory-startup --python blender/run_bpy.py -- blender/bow/build_bow.py <out dir>"""
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix
OUT = sys.argv[-1]; os.makedirs(OUT, exist_ok=True)
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools', 'build_tools.py'), encoding='utf-8').read()
exec(src[src.index('COL = {'):src.index('def shovel')])            # COL, mat, B (mesh builder), RX, RY
COL.update({'bk': '#1d1e20', 'bk2': '#2c2e31', 'cam': '#8a9098', 'string': '#2a2622', 'tan': '#8a6c4c', 'brn': '#4f3b29',
            'plate': '#5d6268', 'rust': '#7a4a2e', 'tape': '#202022', 'olive': '#3d4632', 'carbon': '#19191b', 'point': '#a0a6ac',
            'nock': '#d8661e', 'goose': '#8c8a84', 'goose_w': '#ddd8cc', 'quiv': '#2a2b2d'})
def C(z):   # riser centre line (x) and width along x, by height (symmetric about the grip)
    z = abs(z); P = [(0, -.016, .042), (.06, -.026, .036), (.15, -.050, .026), (.23, -.036, .026), (.30, -.006, .030)]
    for (z0, c0, w0), (z1, c1, w1) in zip(P, P[1:]):
        if z <= z1: t = (z - z0) / (z1 - z0); return c0 + (c1 - c0) * t, w0 + (w1 - w0) * t
    return P[-1][1], P[-1][2]
ZS_HI = [-.30, -.26, -.2, -.15, -.1, -.06, -.03, 0, .03, .06, .1, .15, .2, .26, .30]
ZS_LO = [-.30, -.2, -.12, -.05, 0, .05, .12, .2, .30]
AX, AZ = .108, .392          # axle (x, |z|)
def riser(b, hi, m, th=.024, mgrip=None, rustm=None):
    zs = ZS_HI if hi else ZS_LO
    front = [(C(z)[0] - C(z)[1] / 2, z) for z in zs]; back = [(C(z)[0] + C(z)[1] / 2, z) for z in reversed(zs)]
    b.plate(front + back, th, m)
    if mgrip:   # grip wrap, a little proud of the riser
        g = [(C(z)[0] - C(z)[1] / 2 - .003, z) for z in (-.055, 0, .055)] + [(C(z)[0] + C(z)[1] / 2 + .003, z) for z in (.055, 0, -.055)]
        b.plate(g, th + .008, mgrip)
    if rustm:   # rust along the front edge, a thin skin standing just off each face
        for z0, z1 in ((.12, .27), (-.27, -.12)):
            zz = [z0 + (z1 - z0) * i / 3 for i in range(4)]
            poly = [(C(z)[0] - C(z)[1] / 2 - .0005, z) for z in zz] + [(C(z)[0] - C(z)[1] / 2 + .009, z) for z in reversed(zz)]
            b.plate(poly, th + .002, rustm)
    for s in (1, -1):   # limb pockets
        c, w = C(.30); b.box((c, 0, s * .305), (w + .006, th + .008, .03), m)
def limbs(b, hi, m, split=True):
    for s in (1, -1):
        c, _ = C(.30); p0 = Vector((c - .004, 0, s * .29)); p1 = Vector((AX, 0, s * AZ))
        mid = p0.lerp(p1, .5) + Vector((-.012, 0, s * .012))
        for y in ((-.012, .012) if split else (0,)):
            off = Vector((0, y, 0)); w = .011 if split else .026   # limbs a real compound's size: wide, a centimetre thick at the pocket
            b.tube([p0 + off, mid + off, p1 + off], [(w, .011), (w * .9, .009), (w * .75, .007)], 4, m, flat=Vector((0, 1, 0)), smooth=False, roll=math.pi / 4)
def cams(b, hi, m, maxle):
    n = 12 if hi else 8
    for s in (1, -1):
        c = Vector((AX, 0, s * AZ))
        b.tube([c + Vector((0, -.0075, 0)), c + Vector((0, .0075, 0))], [(.034, .03)] * 2, n, m, flat=Vector((1, 0, 0)))
        b.tube([c + Vector((0, -.016, 0)), c + Vector((0, .016, 0))], .004, 4, maxle)
def strings(b, hi, m):
    top = Vector((AX + .033, 0, AZ)); bot = Vector((AX + .033, 0, -AZ))
    b.tube([top, bot], .0016, 3, m, smooth=False)
    if hi:
        b.tube([top + Vector((0, 0, -.06)), top + Vector((0, 0, -.06)) + Vector((-.006, 0, 0))], .004, 3, m)   # peep / serving
    for y in (-.004, .004):   # cables, pulled aside by the cable guard
        b.tube([Vector((AX - .02, y, AZ - .02)), Vector((.075, .026 + y, .02)), Vector((AX - .02, y, -AZ + .02))], .0013, 3, m, smooth=False)
def cable_guard(b, m):
    c, w = C(.04); b.tube([Vector((c + w / 2, 0, .04)), Vector((.08, .026, .04))], .004, 4, m)
def rest(b, m):
    c, w = C(.065); b.box((c + w / 2 + .006, -.004, .068), (.016, .008, .012), m)
def sight(b, hi, m):
    c, w = C(.12); x0 = c - w / 2
    b.box((x0 - .025, -.022, .12), (.05, .008, .014), m)              # bracket
    ring = [Vector((x0 - .055, -.022 + .024 * math.sin(a), .12 + .024 * math.cos(a))) for a in [2 * math.pi * k / (8 if hi else 6) for k in range((8 if hi else 6) + 1)]]
    b.tube(ring, .0035, 4, m, caps=(0, 0))
    if hi:
        for dz in (.006, -.002, -.010): b.tube([Vector((x0 - .055, -.040, .12 + dz)), Vector((x0 - .055, -.024, .12 + dz))], .0012, 3, 'nock')
def stabilizer(b, hi, m, L=.16):
    c, w = C(.07); x0 = c - w / 2
    b.tube([Vector((x0, 0, -.07)), Vector((x0 - L, 0, -.07))], .008, 8 if hi else 6, m)
    b.tube([Vector((x0 - L, 0, -.07)), Vector((x0 - L - .035, 0, -.07))], .013, 8 if hi else 6, m)
def arrow(b, hi, base=Vector((0, 0, 0)), d=Vector((0, 0, 1)), L=.72, up=Vector((1, 0, 0))):
    """arrow from the nock (base) along d; feathers near the nock"""
    d = d.normalized(); side = d.cross(up).normalized(); up = side.cross(d).normalized()
    p = lambda t: base + d * t
    b.tube([p(.012), p(L - .02)], .0035, 4 if hi else 3, 'carbon', smooth=False)
    b.tube([p(L - .02), p(L - .003)], [.0045, .0035], 4 if hi else 3, 'point', caps=(1, 1), smooth=False)
    b.tube([p(0), p(.012)], .0042, 4 if hi else 3, 'nock', smooth=False)
    for k in range(3):   # goose feathers: a long low swept shape, the cock feather white
        a = 2 * math.pi * k / 3; o = up * math.cos(a) + side * math.sin(a)
        mtl = 'goose_w' if k == 0 else 'goose'
        q = [p(.03) + o * .0035, p(.135) + o * .0035, p(.120) + o * .016, p(.05) + o * .012] if hi else \
            [p(.03) + o * .0035, p(.13) + o * .0035, p(.08) + o * .015]
        b.face([b.bm.verts.new(v) for v in q], mtl)
def bow(key, hi):
    b = B()
    if key == 'a':
        riser(b, hi, 'bk', mgrip='bk2'); limbs(b, hi, 'bk', split=hi); cams(b, hi, 'cam', 'cam'); strings(b, hi, 'string')
        cable_guard(b, 'bk'); rest(b, 'cam'); sight(b, hi, 'bk2'); stabilizer(b, hi, 'bk')
    if key == 'b':
        riser(b, hi, 'tan', mgrip='brn'); limbs(b, hi, 'brn', split=hi); cams(b, hi, 'bk', 'cam'); strings(b, hi, 'string')
        cable_guard(b, 'bk'); rest(b, 'cam'); sight(b, hi, 'bk')
        c, w = C(-.1)   # quiver on the side: a hood at the top, a gripper bar low, three arrows heads-down
        b.box((c, .04, .20), (.05, .028, .05), 'quiv'); b.box((c, .04, -.14), (.05, .02, .012), 'quiv')
        b.box((c, .02, .0), (.012, .016, .38), 'quiv')
        for i, dx in enumerate((-.014, 0, .014)) if hi else enumerate((0,)):
            arrow(b, hi, Vector((c + dx, .045, -.42)), Vector((0, 0, 1)), .70, Vector((1, 0, 0)))
    if key == 'c':
        riser(b, hi, 'plate', th=.02, mgrip='tape', rustm='rust' if hi else None); limbs(b, hi, 'olive', split=False)
        cams(b, hi, 'cam', 'cam'); strings(b, hi, 'string'); cable_guard(b, 'plate')
        c, w = C(.065); b.box((c + w / 2 + .008, 0, .066), (.02, .012, .008), 'cam')   # bolted-on shelf rest
        if hi:
            for z in (.1, -.1, .2, -.2): b.tube([Vector((C(z)[0], -.013, z)), Vector((C(z)[0], .013, z))], .004, 6, 'cam')   # bolt heads
    o = b.done('Bow_' + key)
    if key == 'c' and not hi: painted_plate(o)
    return o
def painted_plate(o, W=128, H=512):
    """C pick (Cam: "c fewer tris, but just paint on the copper color and the rivets in 2d"): the riser plate gets a texture
    mapped flat across its side (x, z): grey steel, copper-coloured rust along the front edge above and below the grip, rivets."""
    import numpy as np
    X0, X1, Z0, Z1 = -.075, .02, -.32, .32
    me = o.data; uv = me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv = ((co.x - X0) / (X1 - X0), (co.z - Z0) / (Z1 - Z0))
    rng = np.random.default_rng(3); xs = X0 + (np.arange(W) + .5) / W * (X1 - X0); zs = Z0 + (np.arange(H) + .5) / H * (Z1 - Z0)
    XX, ZZ = np.meshgrid(xs, zs)
    img = np.ones((H, W, 3)) * np.array([.37, .385, .41]) * (1 + rng.normal(0, .03, (H, W)))[..., None]
    front = np.array([[C(z)[0] - C(z)[1] / 2 for z in zs]]).T
    d = XX - front                                             # distance in from the front edge
    band = (np.abs(ZZ) > .11) & (np.abs(ZZ) < .28)
    wob = .006 + .004 * np.sin(ZZ * 90) + .003 * rng.random((H, W))
    rust = band & (d < wob)
    img[rust] = np.array([.48, .28, .16]) * (1 + rng.normal(0, .08, rust.sum()))[:, None]
    near = band & (d >= wob) & (d < wob + .004)
    img[near] = img[near] * .6 + np.array([.42, .27, .17]) * .4
    for z in (.1, -.1, .2, -.2):                                # rivets: a dark ring and a lit dome
        cx = C(z)[0]; r = np.hypot(XX - cx, ZZ - z)
        img[r < .0055] = [.18, .19, .2]; img[r < .0042] = [.6, .62, .65]; img[(r < .002) & (XX < cx) & (ZZ > z)] = [.8, .82, .85]
    im = bpy.data.images.new('bow_plate', W, H); px = np.concatenate([np.clip(img, 0, 1), np.ones((H, W, 1))], 2)
    im.pixels.foreach_set(px.ravel().astype(np.float32)); im.pack()
    m = bpy.data.materials.new('bow_plate'); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; t.interpolation = 'Closest'
    m.node_tree.links.new(t.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .6; m.use_backface_culling = False
    for i, ms in enumerate(me.materials):
        if ms and ms.name == 'tool_plate': me.materials[i] = m
def arrows(hi):
    b = B(); arrow(b, hi); return b.done('Arrow_goose')
for key in ('a', 'b', 'c', 'arrow'):
    for lev in ('hi', 'lo'):
        for o in list(bpy.data.objects): bpy.data.objects.remove(o)
        o = arrows(lev == 'hi') if key == 'arrow' else bow(key, lev == 'hi')
        print('TRIS', key, lev, len(o.data.polygons))
        for x in bpy.data.objects: x.select_set(x is o)
        bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'tool_%s_%s.glb' % ('bow_' + key if key != 'arrow' else 'arrow', lev)), use_selection=True, export_yup=True, export_apply=True)
