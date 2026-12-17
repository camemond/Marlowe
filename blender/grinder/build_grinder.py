"""Angle grinder (Salvage 40 tool, cuts titanium) and titanium scrap, PREVIEW (17 Dec 2026, Cam: "Wrecks past the fence with a
new angle grinder"). Designed by Claude, no reference, no brand marks or brand colours.
Same frame as blender/tools/build_tools.py: the grip's middle at the origin, the length along +Z (working end up), flat face -Y.
  grinder_corded    4.5-inch grinder: motor body (rubber grip band), gear head, 115 mm disc on a spindle along -X, half guard,
                    side handle, cord stub with a strain relief
  grinder_cordless  same front, a battery pack on the tail instead of the cord
  ti_scrap          a cut length of bent titanium exhaust pipe with a flange, heat-tinted like the armor
Two sizes each (hi, lo).  Usage: blender -b --factory-startup --python blender/run_bpy.py -- build_grinder.py <out dir>"""
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix
OUT = sys.argv[-1]; os.makedirs(OUT, exist_ok=True)
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools', 'build_tools.py'), encoding='utf-8').read()
exec(src[src.index('COL = {'):src.index('def shovel')])            # COL, mat, B (mesh builder), RX, RY
COL.update({'body': '#4a4e54', 'head': '#8c9096', 'disc': '#5e5650', 'hub': '#b8bcc0', 'guard': '#9aa0a6', 'batt': '#2e3034',
            'ti': '#7d8894', 'ti_heat': '#6a6a9a', 'ti_gold': '#a8966a'})

def disc_yz(b, cx, cy, cz, r, th, n, m, a0=0, a1=2 * math.pi, center=True):
    """flat disc (or sector a0..a1) in the YZ plane at x = cx, thickness th along X"""
    full = abs(a1 - a0 - 2 * math.pi) < 1e-6; k = n if full else n + 1
    ring = lambda x: [b.bm.verts.new((x, cy + r * math.cos(a0 + (a1 - a0) * i / n), cz + r * math.sin(a0 + (a1 - a0) * i / n))) for i in range(k)]
    A, Bv = ring(cx - th / 2), ring(cx + th / 2)
    if not full:
        A.append(b.bm.verts.new((cx - th / 2, cy, cz))); Bv.append(b.bm.verts.new((cx + th / 2, cy, cz))); k += 1
    b.face(A, m); b.face(Bv[::-1], m)
    for i in range(k): b.face([A[i], Bv[i], Bv[(i + 1) % k], A[(i + 1) % k]], m)

def grinder(hi, cordless):
    b = B(); n = 10 if hi else 8
    # motor body along Z: tail .. head
    b.tube([(0, 0, -.15), (0, 0, -.13), (0, 0, .055)] if hi else [(0, 0, -.15), (0, 0, .055)],
           [(.021, .020), (.029, .027), (.029, .027)] if hi else [(.022, .021), (.029, .027)], n, 'body')
    if hi: b.tube([(0, 0, -.06), (0, 0, .02)], [(.0305, .0285)] * 2, n, 'grip', caps=(0, 0))          # rubber grip band
    # gear head: a squat block at the front, the spindle out of its -X face
    b.box((-.004, 0, .085), (.052, .048, .058), 'head')
    if hi: b.tube([(-.030, 0, .10), (-.040, 0, .10)], .009, 6, 'hub', flat=Vector((0, 0, 1)))   # spindle nut
    # 115 mm disc and the half guard toward the body
    disc_yz(b, -.042, 0, .10, .057, .003, 16 if hi else 10, 'disc')
    disc_yz(b, -.036, 0, .10, .062, .002, 8 if hi else 5, 'guard', a0=math.pi * .95, a1=math.pi * 2.05)
    if hi:   # guard lip over the disc's back half
        pts = [(-.040, .062 * math.cos(a), .10 + .062 * math.sin(a)) for a in [math.pi * (.95 + 1.1 * i / 8) for i in range(9)]]
        b.tube(pts, [(.0045, .0012)] * len(pts), 4, 'guard', flat=Vector((1, 0, 0)), smooth=False)
    # side handle out of the gear head (+Y)
    b.tube([(0, .024, .085), (0, .05, .085), (0, .115, .085)] if hi else [(0, .024, .085), (0, .115, .085)],
           [.007, .012, .011] if hi else [.008, .011], 6, 'grip')
    if cordless:
        b.box((.012, 0, -.175), (.078, .058, .06), 'batt')
        if hi: b.box((.012, 0, -.150), (.06, .05, .012), 'body')
    else:
        b.tube([(0, 0, -.15), (0, 0, -.18)], [.009, .005], 6, 'grip')                         # strain relief
        b.tube([(0, 0, -.18), (.01, 0, -.22), (.03, 0, -.25)] if hi else [(0, 0, -.18), (.03, 0, -.25)], .0042, 5, 'grip')
    return b.done('Tool_grinder_' + ('cordless' if cordless else 'corded'))

def tint_image():
    """brushed titanium with a smooth heat-tint gradient along the pipe (v): bare, straw, gold, bronze, purple, deep blue,
    light blue, bare again; the band edges wobble a little round the pipe (u), as real weld heat does (Cam: "blue and gold sheen")"""
    import numpy as np
    W, H = 64, 256
    stops = [(0, '#8a929a'), (.18, '#8a929a'), (.28, '#c8b070'), (.36, '#c89a48'), (.44, '#9a6a50'), (.52, '#7a4a88'),
             (.60, '#3a4aa0'), (.70, '#4a78b8'), (.80, '#8aa8c0'), (.90, '#8a929a'), (1, '#8a929a')]
    hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) / 255
    u = np.arange(W) / W; v = np.arange(H) / H
    wob = .03 * np.sin(u * 2 * np.pi) + .015 * np.sin(u * 6 * np.pi + 1)
    vv = np.clip(v[:, None] + wob[None, :], 0, 1)
    img = np.zeros((H, W, 3))
    for (a, ca), (b2, cb) in zip(stops, stops[1:]):
        m = (vv >= a) & (vv <= b2); f = ((vv - a) / max(b2 - a, 1e-6))[m][:, None]; f = f * f * (3 - 2 * f)
        img[m] = hx(ca) * (1 - f) + hx(cb) * f
    streak = (np.random.default_rng(5).random(W) - .5) * .08
    img = np.clip(img * (1 + streak[None, :, None]), 0, 1)
    px = np.ones((H, W, 4)); px[..., :3] = img ** 2.2
    im = bpy.data.images.new('ti_tint', W, H); im.pixels = px.ravel(); im.pack(); return im

def ti_scrap(hi):
    b = B(); n = 10 if hi else 6
    pts = [(0, 0, -.09), (0, 0, -.02), (.012, 0, .035), (.04, 0, .075), (.075, 0, .095)] if hi else [(0, 0, -.09), (0, 0, -.02), (.035, 0, .07), (.075, 0, .095)]
    if hi:   # more rings where the colours change, so the gradient reads smoothly
        pts = [(0, 0, -.09), (0, 0, -.06), (0, 0, -.035), (0, 0, -.01), (.006, 0, .02), (.016, 0, .042), (.04, 0, .075), (.075, 0, .095)]
    b.tube(pts, .021, n, 'ti')
    b.tube([(0, 0, -.098), (0, 0, -.09)], .033, n, 'ti')                  # flange at the cut end
    o = b.done('Tool_ti_scrap')
    # one textured material; UV: u round the pipe, v along it (bottom of the flange 0 .. open end 1)
    m = bpy.data.materials.new('ti_tint'); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    tx = m.node_tree.nodes.new('ShaderNodeTexImage'); tx.image = tint_image(); m.node_tree.links.new(tx.outputs['Color'], bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value = .38; bs.inputs['Metallic'].default_value = 0
    o.data.materials.clear(); o.data.materials.append(m)
    me = o.data; uv = me.uv_layers.new(name='UVMap')
    L = [Vector(p) for p in pts]; seg = [0.0]
    for a, c in zip(L, L[1:]): seg.append(seg[-1] + (c - a).length)
    tot = seg[-1]
    def along(co):
        best = None
        for k in range(len(L) - 1):
            d = L[k + 1] - L[k]; t = max(0, min(1, (co - L[k]).dot(d) / d.length_squared)); q = L[k] + d * t; e = (co - q).length
            if best is None or e < best[0]: best = (e, (seg[k] + t * d.length) / tot, q)
        return best[1], best[2]
    for p in me.polygons:
        us = []
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co; vv, q = along(co); r = co - q
            us.append((math.atan2(r.y, r.x) / (2 * math.pi)) % 1)
        if max(us) - min(us) > .5: us = [x + 1 if x < .5 else x for x in us]
        for li, uu in zip(p.loop_indices, us):
            co = me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv = (uu, along(co)[0])
    return o
ITEMS = {'grinder_corded': lambda hi: grinder(hi, False), 'grinder_cordless': lambda hi: grinder(hi, True), 'ti_scrap': ti_scrap}
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for name, fn in ITEMS.items():
    for lev in ('hi', 'lo'):
        o = fn(lev == 'hi'); o.name = 'Tool_%s_%s' % (name, lev); o.data.name = o.name
        for q in bpy.data.objects: q.select_set(q is o)
        bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'tool_%s_%s.glb' % (name, lev)), use_selection=True, export_yup=True, export_apply=True)
        zs = [v.co.z for v in o.data.vertices]
        print('TOOL', name, lev, len(o.data.polygons), 'tris', round((max(zs) - min(zs)) * 100), 'cm')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'Marlowe grinder preview.blend'))


