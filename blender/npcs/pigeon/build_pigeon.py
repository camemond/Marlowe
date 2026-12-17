"""Town square pigeons for the 3D game (17 Dec 2026, Cam: "Pigeons next"; designed by Claude from the 2D pigeon, no reference).
A rock pigeon, 30 cm long: grey body, darker head, a green neck patch, two dark bars and a dark tip on each wing, dark tail
band, red feet, a painted eye. No skeleton: the body is one rigid piece and each wing is its own object hinged at the
shoulder (origin there, spread flat out to the side), the legs one object hinged at the hips, so the page can fold, flap and bob them itself.
Faces +X, +Z up, stands on z 0. Three sizes (hi, mid, lo).
Usage: python3 -I build_pigeon.py <out dir>   -> pigeon_<hi|mid|lo>.glb and Marlowe pigeon preview.blend"""
import os, sys, math
_t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools', 'build_tools.py'), encoding='utf-8').read()
exec(_t[_t.index('import bpy'):_t.index('def shovel(hi):')])
COL.update({'pg_body': '#8e959c', 'pg_head': '#5d646c', 'pg_neck': '#3f6b58', 'pg_bar': '#2f3338', 'pg_wing': '#a3a9ae', 'pg_beak': '#3a3a3c', 'pg_cere': '#e6e2d8', 'pg_foot': '#b8483a', 'pg_eye': '#d8742a'})
X = Vector((1, 0, 0)); Y = Vector((0, 1, 0)); Z = Vector((0, 0, 1))
SH = Vector((.030, .034, .118))          # left shoulder
def body(lev):
    b = B(); n = {'hi': 8, 'mid': 6, 'lo': 5}[lev]; hi = lev == 'hi'
    # body: tail root -> rump -> belly -> chest (radii: side, height)
    pts = [(-.095, 0, .082), (-.055, 0, .088), (.0, 0, .092), (.045, 0, .100), (.068, 0, .112)]; rr = [(.012, .014), (.034, .034), (.043, .042), (.036, .038), (.020, .024)]
    if lev == 'lo': pts = [pts[i] for i in (0, 2, 3, 4)]; rr = [rr[i] for i in (0, 2, 3, 4)]
    b.tube(pts, rr, n, 'pg_body', flat=Y, roll=math.pi / n)
    # neck and head
    npts = [(.055, 0, .112), (.072, 0, .140), (.084, 0, .163), (.092, 0, .178)]; nr = [.024, .017, .019, .010]
    if lev == 'lo': npts = [npts[0], npts[2], npts[3]]; nr = [.024, .019, .010]
    k = 1 if lev != 'lo' else 1
    b.tube(npts[:k + 1], nr[:k + 1], n, 'pg_neck', caps=(1, 0), flat=Y, roll=math.pi / n)       # green neck
    b.tube(npts[k:], nr[k:], n, 'pg_head', caps=(0, 1), flat=Y, roll=math.pi / n)
    b.tube([(.098, 0, .166), (.126, 0, .158)], [.0065, .002], 4 if lev != 'hi' else 5, 'pg_beak', flat=Y)                       # beak
    if hi: b.box((.101, 0, .1715), (.010, .009, .005), 'pg_cere')
    for sy in (-1, 1):                                                                           # painted eye
        q = [b.bm.verts.new((x, sy * .0185, z)) for x, z in ((.084, .163), (.093, .163), (.093, .171), (.084, .171))]
        b.face(q if sy < 0 else q[::-1], 'pg_eye')
    # tail: a flat fan with a dark band at the end
    for (x0, w0, z0), (x1, w1, z1), m in (((-.085, .018, .086), (-.140, .030, .074), 'pg_body'), ((-.140, .030, .074), (-.172, .034, .067), 'pg_bar')):
        q = [b.bm.verts.new(p) for p in ((x0, -w0, z0), (x0, w0, z0), (x1, w1, z1), (x1, -w1, z1))]; b.face(q, m)
    return b.done('Pigeon_body')
HIP = Vector((.005, 0, .058))
def legs(lev):
    """their own object hinged at the hips (origin there), so they stay down when the body tips to peck"""
    b = B()
    for sy in (-1, 1):
        b.tube([(0, sy * .020, 0), (.003, sy * .021, -.054)], .0035, 3 if lev != 'hi' else 4, 'pg_foot', caps=(0, 0))
        q = [b.bm.verts.new(p) for p in ((-.015, sy * .021, -.056), (.015, sy * .008, -.056), (.031, sy * .021, -.056), (.015, sy * .034, -.056))]
        b.face(q if sy > 0 else q[::-1], 'pg_foot')
    o = b.done('Pigeon_legs'); o.location = HIP; return o
def wing(lev, sy):
    """spread flat to the side from the shoulder (object origin): span along sy*Y, chord along X"""
    b = B(); S = [(0, .050, -.060), (.07, .060, -.075), (.15, .050, -.085), (.215, .020, -.080), (.262, -.020, -.062)]      # span, leading x, trailing x
    if lev == 'lo': S = [S[0], S[2], S[4]]
    if lev == 'mid': S = [S[0], S[1], S[3], S[4]]
    rows = []
    for s, xl, xt in S:
        cut = [xl, xl - (xl - xt) * .45, xl - (xl - xt) * .62, xl - (xl - xt) * .80, xt] if lev != 'lo' else [xl, xl - (xl - xt) * .55, xl - (xl - xt) * .78, xt]
        rows.append([b.bm.verts.new((x, sy * s, .006 * math.sin(math.pi * (x - xt) / max(1e-6, xl - xt)) - .012 * (s / .262) ** 2)) for x in cut])
    mats = ['pg_wing', 'pg_bar', 'pg_wing', 'pg_bar'] if lev != 'lo' else ['pg_wing', 'pg_bar', 'pg_wing']
    for i, (a, c) in enumerate(zip(rows, rows[1:])):
        for k in range(len(a) - 1):
            m = 'pg_bar' if i == len(rows) - 2 and lev != 'lo' and k >= 2 else mats[k]
            q = [a[k], a[k + 1], c[k + 1], c[k]]; b.face(q if sy > 0 else q[::-1], m)
    o = b.done('Pigeon_wing' + ('L' if sy > 0 else 'R')); o.location = Vector((SH.x, sy * SH.y, SH.z)); return o
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
OUT_ALL = []
for lev in ('hi', 'mid', 'lo'):
    obs = [body(lev), wing(lev, 1), wing(lev, -1), legs(lev)]
    for o in obs: o.name = '%s_%s' % (o.name, lev); o.data.name = o.name
    obs[1].parent = obs[2].parent = obs[3].parent = obs[0]
    for q in bpy.data.objects: q.select_set(q in obs)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'pigeon_%s.glb' % lev), use_selection=True, export_yup=True)
    print('PIGEON', lev, sum(len(o.data.polygons) for o in obs), 'tris (body', len(obs[0].data.polygons), ', wing', len(obs[1].data.polygons), 'each, legs', len(obs[3].data.polygons), ')')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'Marlowe pigeon preview.blend'))
