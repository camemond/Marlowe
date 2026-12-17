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

def ti_scrap(hi):
    b = B(); n = 8 if hi else 6
    pts = [(0, 0, -.09), (0, 0, -.02), (.012, 0, .035), (.04, 0, .075), (.075, 0, .095)] if hi else [(0, 0, -.09), (0, 0, -.02), (.035, 0, .07), (.075, 0, .095)]
    mats = ['ti'] * len(pts)
    b.tube(pts, .021, n, 'ti')
    # heat tint band at the bend (a slightly larger sleeve), and the flange at the cut end
    b.tube([(0, 0, -.025), (.006, 0, .012)] if hi else [(0, 0, -.025), (.006, 0, .012)], .0215, n, 'ti_heat', caps=(0, 0))
    if hi: b.tube([(0, 0, -.04), (0, 0, -.025)], .0218, n, 'ti_gold', caps=(0, 0))
    b.tube([(0, 0, -.098), (0, 0, -.09)], .033, n, 'ti')
    return b.done('Tool_ti_scrap')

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

