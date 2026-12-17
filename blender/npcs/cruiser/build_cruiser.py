"""The Marlowe PD cruiser for the 3D game (17 Dec 2026, Cam: the police cruiser after the pigeons; designed by Claude from the
2D cruiser, no reference, no real department's markings). A black-and-white patrol sedan: black body, white doors, hood top,
trunk top and roof, dark glass, a red and blue light bar, pale headlights, red tail lights, a gold door shield.
Size: 3.6 m long, 1.6 m wide (17 Dec 2026, smaller cars so the streets and stalls fit; it was 4.6 x 1.8 m), wheels inside the body
(the first build matched the game's own small cars, 2.4 m; the body is modelled at that size and stretched by SC, the wheels are added after at their real size).
Faces +X, +Z up, stands on z 0, origin under its middle. Rigid; flat materials `cop_*` (the page flashes cop_red / cop_blue).
Three sizes (hi, mid, lo).   Usage: python3 -I build_cruiser.py <out dir>  -> cruiser_<hi|mid|lo>.glb, Marlowe cruiser preview.blend"""
import os, sys, math
_t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools', 'build_tools.py'), encoding='utf-8').read()
exec(_t[_t.index('import bpy'):_t.index('def shovel(hi):')].replace("bpy.data.materials.get('tool_' + n)", "bpy.data.materials.get('cop_' + n)").replace("bpy.data.materials.new('tool_' + n)", "bpy.data.materials.new('cop_' + n)"))
COL.update({'black': '#1c1d22', 'white': '#e8e6e0', 'glass': '#2e3a44', 'red': '#c8282a', 'blue': '#2a50c8', 'bar': '#2a2b31', 'tire': '#151515', 'hub': '#9a978e',
            'lamp': '#fff4c8', 'tail': '#8a2a22', 'gold': '#c9a23a', 'bumper': '#3a3d42', 'under': '#0e0e10'})
Y = Vector((0, 1, 0)); X = Vector((1, 0, 0))
HW, CW = .575, .49          # half widths: body, cabin (before SC)
SC = (1.50, 1.39, 1.15); WR = .30       # stretch of the body along the car, across it and up; wheel radius (17 Dec 2026, Cam: smaller cars: 3.6 x 1.6 m)
def cruiser(lev):
    b = B(); hi = lev == 'hi'; lo = lev == 'lo'
    # lower body (side profile, extruded across the car)
    if lo: prof = [(-1.2, .22), (1.2, .22), (1.2, .56), (.45, .66), (-.80, .66), (-1.2, .62)]
    else: prof = [(-1.2, .24), (-1.14, .20), (1.14, .20), (1.2, .26), (1.2, .52), (1.13, .60), (.45, .66), (-.80, .66), (-1.17, .64), (-1.2, .58)]
    b.plate(prof, HW * 2, 'black')
    # white hood top and trunk top (thin skins just proud of the body), white doors
    def skin(pts, w, m, lift=.004):
        a = [b.bm.verts.new((x, -w, z + lift)) for x, z in pts]; c = [b.bm.verts.new((x, w, z + lift)) for x, z in pts]
        for k in range(len(pts) - 1): b.face([a[k], c[k], c[k + 1], a[k + 1]], m)
    skin([(1.13, .60), (.45, .66)] if not lo else [(1.2, .56), (.45, .66)], HW - .03, 'white'); skin([(-.80, .66), (-1.17, .64)] if not lo else [(-.80, .66), (-1.2, .62)], HW - .03, 'white')
    for sy in (-1, 1): b.box((-.11, sy * (HW + .003), .45), (1.02, .006, .34), 'white')                 # the two doors each side read as one white panel
    # cabin: glass with a white roof
    gl = [(.45, .66), (.20, 1.02), (-.55, 1.02), (-.80, .66)]
    b.plate(gl, CW * 2, 'glass')
    b.box((-.175, 0, 1.035), (.77, CW * 2 + .02, .035), 'white')                                           # roof
    if not lo:
        for x in (-.20,): b.box((x, 0, .84), (.05, CW * 2 + .012, .36), 'white')                           # door pillar
        for sx, z0 in ((.325, .66),): pass
    # light bar: red on his left (+Y is the car's left), blue on his right
    b.box((-.15, 0, 1.065), (.16, .62, .025), 'bar')
    b.box((-.15, .17, 1.105), (.13, .26, .06), 'red'); b.box((-.15, -.17, 1.105), (.13, .26, .06), 'blue')
    if not lo: b.box((-.15, 0, 1.105), (.11, .07, .05), 'lamp')
    # lights and bumpers
    for sy in (-1, 1):
        b.box((1.203, sy * .40, .47), (.012, .22, .08), 'lamp'); b.box((-1.203, sy * .42, .50), (.012, .20, .07), 'tail')
    b.box((1.215, 0, .30), (.05, HW * 2 + .02, .09), 'bumper'); b.box((-1.215, 0, .30), (.05, HW * 2 + .02, .09), 'bumper')
    if not lo: b.box((1.205, 0, .44), (.012, .36, .10), 'bar')                                             # grille
    if lev != 'lo':
        for sy in (-1, 1): b.box((.02, sy * (HW + .008), .47), (.11, .008, .13), 'gold')                   # door shield
    if hi:
        for sy in (-1, 1):
            b.box((.40, sy * (HW + .05), .70), (.06, .09, .05), 'black')                                   # mirrors
            b.tube([(1.24, sy * .20, .22), (1.30, sy * .20, .30), (1.30, sy * .20, .58)], .014, 4, 'bumper')   # push bar uprights
        b.tube([(1.30, -.22, .50), (1.30, .22, .50)], .014, 4, 'bumper'); b.tube([(1.30, -.22, .36), (1.30, .22, .36)], .014, 4, 'bumper')
        b.tube([(.42, HW - .02, .70), (.44, HW + .04, .76)], [.012, .03], 6, 'lamp', flat=X)               # driver's spotlight
        b.tube([(-.70, .25, .66), (-.78, .25, 1.15)], .004, 3, 'bar')                                      # aerial
    for v in b.bm.verts: v.co = Vector((v.co.x * SC[0], v.co.y * SC[1], v.co.z * SC[2]))
    # wheels, real size (added after the stretch so they stay round)
    n = {'hi': 12, 'mid': 8, 'lo': 6}[lev]; yo = HW * SC[1]
    for sx in (-.74 * SC[0], .74 * SC[0]):
        for sy in (-1, 1):
            b.tube([(sx, sy * (yo - .27), WR), (sx, sy * (yo - .028), WR)], WR, n, 'tire', flat=X)
            if not lo: b.tube([(sx, sy * (yo - .028), WR), (sx, sy * (yo - .012), WR)], WR * .55, n if hi else 6, 'hub', caps=(0, 1), flat=X)
    return b.done('Cruiser')
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for lev in ('hi', 'mid', 'lo'):
    o = cruiser(lev); o.name = 'Cruiser_' + lev; o.data.name = o.name
    for q in bpy.data.objects: q.select_set(q is o)
    bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'cruiser_%s.glb' % lev), use_selection=True, export_yup=True, export_apply=True)
    print('CRUISER', lev, len(o.data.polygons), 'tris')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'Marlowe cruiser preview.blend'))
