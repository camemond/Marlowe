"""Job items for the 3D game (17 Dec 2026; designed by Claude from the 2D icons and item texts, no reference, no brand marks).
The things the jobs have you take, work on and hand in: in 2D they are only inventory icons. Rigid props, flat materials,
no textures. Each stands on the ground: origin at the middle of its underside, +Z up, its length along X. Two sizes each.
fish (kitchen), bottle and can (Kwik returns), scrap (Manny's scrap), radio / lamp / toaster (Manny's repairs),
clothes (Ida's mending, folded), body (the morgue: shrouded), urn (the crematorium).
Usage: python3 -I build_carries.py <out dir>   -> carry_<name>_<hi|lo>.glb and Marlowe job items preview.blend"""
import os, sys, math
_t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools', 'build_tools.py'), encoding='utf-8').read()
exec(_t[_t.index('import bpy'):_t.index('def shovel(hi):')])
COL.update({'fish': '#8c99a2', 'fish_dk': '#4f5a63', 'fish_belly': '#d5d8d6', 'glass': '#3f7a4a', 'can': '#b8322a', 'rust': '#7a4a2e', 'copper': '#b0683a',
            'radio': '#5a4632', 'radio_dk': '#2c2622', 'cream': '#d9d0b8', 'lamp': '#2f5a4a', 'chrome': '#c2c6ca', 'cloth_a': '#4a6a92', 'cloth_b': '#8a3a36',
            'cloth_c': '#c9c2ae', 'shroud': '#e4e1d8', 'shroud_dk': '#b9b5aa', 'urn': '#3d4650', 'card': '#efe9d6', 'dial': '#d8b24a'})
X = Vector((1, 0, 0)); Y = Vector((0, 1, 0)); Z = Vector((0, 0, 1))
def fish(hi):
    b = B(); n = 8 if hi else 5; h = .042
    xs = [-.15, -.12, -.06, .02, .08, .115] if hi else [-.15, -.09, .02, .115]
    rr = [(.004, .010), (.016, .030), (.022, .042), (.019, .036), (.010, .018), (.005, .010)] if hi else [(.004, .010), (.020, .038), (.019, .036), (.005, .010)]
    b.tube([(x, 0, h) for x in xs], rr, n, 'fish', flat=Y)
    b.plate([(.105, h), (.155, h + .040), (.143, h), (.155, h - .040)], .003, 'fish_dk')                    # tail
    if hi:
        b.plate([(-.06, h + .040), (-.01, h + .062), (.04, h + .036)], .003, 'fish_dk')                      # back fin
        b.plate([(-.07, h - .040), (-.045, h - .058), (-.03, h - .038)], .003, 'fish_dk')
        for sy in (-1, 1): b.box((-.118, sy * .0165, h + .006), (.007, .003, .007), 'fish_dk')              # eyes
    else:                                                                                                   # 17 Dec 2026, Cam: "paint eyes on it 2d": a flat dark patch each side
        for sy in (-1, 1):
            q = [b.bm.verts.new((x, sy * y, h + z)) for x, y, z in ((-.126, .0105, .001), (-.112, .0150, .001), (-.112, .0150, .015), (-.126, .0105, .015))]
            b.face(q if sy < 0 else q[::-1], 'fish_dk')
    return b.done('Carry_fish')
def bottle(hi):
    b = B(); n = 10 if hi else 6
    zs = [0, .135, .165, .215, .24] if hi else [0, .14, .175, .24]; rr = [.031, .031, .016, .0135, .0135] if hi else [.031, .031, .0135, .0135]
    b.tube([(0, 0, z) for z in zs], rr, n, 'glass')
    if hi: b.tube([(0, 0, .232), (0, 0, .243)], .0155, n, 'glass')
    return b.done('Carry_bottle')
def can(hi):
    b = B(); n = 10 if hi else 6
    b.tube([(0, 0, .004), (0, 0, .116)], .033, n, 'can', caps=(0, 0))
    b.tube([(0, 0, 0), (0, 0, .004)], [.029, .033], n, 'chrome', caps=(1, 0)); b.tube([(0, 0, .116), (0, 0, .122)], [.033, .028], n, 'chrome', caps=(0, 1))
    return b.done('Carry_can')
def scrap(hi):
    b = B()
    b.box((0, .0, .012), (.28, .19, .006), 'rust', RY(math.radians(4)))                                       # bent sheet lying flat
    b.box((.09, .02, .055), (.11, .15, .005), 'rust', RY(math.radians(-52)))                                 # its turned-up end
    b.tube([(-.13, -.05, .035), (.02, -.07, .04), (.08, -.02, .10)] if hi else [(-.13, -.05, .035), (.05, -.06, .06)], .017, 8 if hi else 5, 'steel_dk')   # pipe
    b.tube([(-.10, .05, .018), (-.10, .05, .05)], .045, 10 if hi else 6, 'iron')                             # gear blank
    b.tube([(-.02, .06, .02), (.10, .09, .03)], .008, 5 if hi else 3, 'copper')                              # copper offcut
    if hi:
        b.box((-.03, -.01, .03), (.07, .05, .03), 'steel', RY(math.radians(12)) @ RX(math.radians(20)))
        b.tube([(-.10, .05, .05), (-.10, .05, .062)], .014, 6, 'steel')
    return b.done('Carry_scrap')
def radio(hi):
    b = B(); W, D, H = .26, .085, .15
    b.box((0, 0, H / 2), (W, D, H), 'radio')
    b.box((-.05, -D / 2 - .001, H / 2 - .005), (.125, .004, .10), 'radio_dk')                                # speaker cloth
    b.box((.075, -D / 2 - .001, .105), (.085, .004, .040), 'cream')                                          # tuning window
    for x in (.05, .10): b.tube([(x, -D / 2, .045), (x, -D / 2 - .012, .045)], .013, 8 if hi else 5, 'dial', caps=(0, 1), flat=X)
    if hi:
        b.tube([(-.09, 0, H), (-.09, 0, H + .028), (.09, 0, H + .028), (.09, 0, H)], .005, 4, 'radio_dk', smooth=False)   # carry handle
        b.tube([(.11, .03, H), (.16, .03, H + .20)], .0025, 3, 'chrome')                                     # bent aerial
        for z in (.045, .065, .085, .105, .125): b.box((-.05, -D / 2 - .004, z - .005), (.115, .002, .004), 'radio')
    return b.done('Carry_radio')
def lamp(hi):
    b = B(); n = 10 if hi else 6
    b.tube([(0, 0, 0), (0, 0, .018), (0, 0, .026)], [.075, .075, .02], n, 'lamp')                             # weighted base
    b.tube([(0, 0, .02), (0, 0, .20), (.05, 0, .30), (.11, 0, .33)] if hi else [(0, 0, .02), (0, 0, .22), (.11, 0, .33)], .007, 6 if hi else 4, 'chrome', flat=Y)
    b.tube([(.10, 0, .335), (.165, 0, .285)], [.025, .075], n, 'lamp', caps=(1, 0), flat=Y)                   # shade, open below
    if hi: b.tube([(.13, 0, .31), (.15, 0, .295)], .022, 6, 'cream', flat=Y)                                 # bulb
    return b.done('Carry_lamp')
def toaster(hi):
    b = B(); W, D, H = .27, .16, .17
    if hi:
        prof = [(-D / 2, .012), (-D / 2, H - .03), (-D / 2 + .03, H), (D / 2 - .03, H), (D / 2, H - .03), (D / 2, .012)]
        a = [b.bm.verts.new((-W / 2, y, z)) for y, z in prof]; c = [b.bm.verts.new((W / 2, y, z)) for y, z in prof]
        for k in range(len(prof) - 1): b.face([a[k], a[k + 1], c[k + 1], c[k]], 'chrome', k in (1, 3))
        b.face(a[::-1], 'chrome'); b.face(c, 'chrome'); b.face([a[0], c[0], c[-1], a[-1]], 'chrome')
    else: b.box((0, 0, H / 2 + .006), (W, D, H - .012), 'chrome')
    b.box((0, 0, .006), (W + .006, D + .006, .012), 'grip')                                                  # base
    for y in (-.03, .03): b.box((0, y, H + .0005), (.19, .022, .002), 'grip')                                # two slots
    b.box((W / 2 + .008, 0, .11), (.016, .035, .012), 'grip')                                                # lever
    if hi: b.tube([(W / 2, .05, .04), (W / 2 + .010, .05, .04)], .013, 7, 'grip', caps=(0, 1), flat=Y)
    return b.done('Carry_toaster')
def clothes(hi):
    b = B()
    for i, (c, w, d, t, ox, oy, a) in enumerate([('cloth_a', .34, .26, .035, 0, 0, 0), ('cloth_c', .31, .25, .03, .01, -.005, 4), ('cloth_b', .32, .24, .035, -.008, .006, -3)]):
        z = sum(q for q in (.035, .03, .035)[:i]) + t / 2; R = Matrix.Rotation(math.radians(a), 3, 'Z')
        if hi:                                                                                              # a soft folded edge: the front is rounded
            prof = [(-d / 2, -t / 2), (-d / 2 - .012, 0), (-d / 2, t / 2), (d / 2, t / 2), (d / 2, -t / 2)]
            A = [b.bm.verts.new(R @ Vector((-w / 2 + ox, y + oy, 0)) + Vector((0, 0, z + q))) for y, q in prof]; C = [b.bm.verts.new(R @ Vector((w / 2 + ox, y + oy, 0)) + Vector((0, 0, z + q))) for y, q in prof]
            for k in range(5): b.face([A[k], A[(k + 1) % 5], C[(k + 1) % 5], C[k]], c, k < 2)
            b.face(A[::-1], c); b.face(C, c)
        else: b.box((ox, oy, z), (w, d, t), c, R)
    return b.done('Carry_clothes')
def body(hi):
    b = B(); n = 8 if hi else 5
    # head at -X, feet at +X; the sheet drawn tight: head, shoulders, chest, hips, knees, ankles, feet standing up
    S = [(-.88, .03, .06, .08), (-.84, .085, .085, .10), (-.74, .095, .10, .11), (-.66, .10, .075, .10), (-.58, .23, .10, .11), (-.36, .21, .115, .12), (-.10, .19, .10, .105),
         (.22, .15, .08, .085), (.52, .11, .06, .065), (.74, .10, .06, .08), (.82, .09, .095, .10), (.87, .05, .07, .08)]
    if not hi: S = [S[i] for i in (0, 2, 3, 4, 6, 8, 10, 11)]
    b.tube([(x, 0, zc) for x, ry, rz, zc in S], [(rz, ry) for x, ry, rz, zc in S], n, 'shroud', flat=Z, roll=math.pi / n)
    if hi:
        for x, ry, rz, zc in ((-.66, .105, .08, .10), (-.10, .195, .105, .105), (.52, .115, .065, .065)):   # ties round the sheet
            b.tube([(x - .012, 0, zc), (x + .012, 0, zc)], [(rz + .004, ry + .004)] * 2, n, 'shroud_dk', caps=(0, 0), flat=Z, roll=math.pi / n)
    return b.done('Carry_body')
def urn(hi):
    b = B(); n = 10 if hi else 6
    zs = [0, .012, .06, .13, .175, .19] if hi else [0, .05, .13, .19]; rr = [.045, .052, .075, .078, .055, .05] if hi else [.048, .075, .078, .05]
    b.tube([(0, 0, z) for z in zs], rr, n, 'urn')
    b.tube([(0, 0, .19), (0, 0, .20), (0, 0, .215)] if hi else [(0, 0, .19), (0, 0, .212)], [.056, .056, .03] if hi else [.056, .03], n, 'brass')        # lid
    b.tube([(0, 0, .212), (0, 0, .235)], [.012, .016], 6 if hi else 4, 'brass')                              # knob
    b.box((0, -.02, .217), (.06, .035, .002), 'card', RX(math.radians(-25)))                                 # the card on the lid
    return b.done('Carry_urn')
ITEMS = {'fish': fish, 'bottle': bottle, 'can': can, 'scrap': scrap, 'radio': radio, 'lamp': lamp, 'toaster': toaster, 'clothes': clothes, 'body': body, 'urn': urn}
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for name, fn in ITEMS.items():
    for lev in ('hi', 'lo'):
        o = fn(lev == 'hi'); o.name = 'Carry_%s_%s' % (name, lev); o.data.name = o.name
        for q in bpy.data.objects: q.select_set(q is o)
        bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'carry_%s_%s.glb' % (name, lev)), use_selection=True, export_yup=True, export_apply=True)
        cs = [v.co for v in o.data.vertices]
        print('CARRY', name, lev, len(o.data.polygons), 'tris', round(max(max(c[i] for c in cs) - min(c[i] for c in cs) for i in range(3)) * 100), 'cm')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'Marlowe job items preview.blend'))
