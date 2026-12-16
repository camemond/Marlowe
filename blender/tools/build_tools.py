"""Hand tools for the 3D game, batch 1 (16 Dec 2026; designed by Claude from the 2D icons and item texts, no reference, no brand marks).
Rigid props, plain flat materials, no textures. Each is built in its own frame: the grip's middle at the origin, the tool's
length along +Z (the working end up), its flat face toward -Y. Two sizes each (hi, lo).
shovel (Walt's old shovel), hammer (claw hammer), pliers, crowbar (red, as the 2D icon), hacksaw, knife (pocket knife, open), pan (frying pan).
Usage: python3 -I build_tools.py <out dir>   -> tool_<name>_<hi|lo>.glb and Marlowe tools preview.blend"""
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix
OUT = sys.argv[-1]; os.makedirs(OUT, exist_ok=True)
COL = {'wood': '#a8855a', 'wood_dk': '#6a4a2e', 'steel': '#9aa0a6', 'steel_dk': '#5a5f66', 'iron': '#3a3d42', 'red': '#b8322a', 'grip': '#2a2a2c', 'pale': '#d8c9a8', 'blade': '#d0d4d8', 'pan': '#4a4c52', 'brass': '#b8902e'}
def hexc(h): h = h.lstrip('#'); return [pow(int(h[i:i + 2], 16) / 255, 2.2) for i in (0, 2, 4)] + [1]
def mat(n):
    m = bpy.data.materials.get('tool_' + n)
    if not m:
        m = bpy.data.materials.new('tool_' + n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = hexc(COL[n]); b.inputs['Roughness'].default_value = .55 if n in ('steel', 'blade', 'steel_dk', 'iron', 'brass') else .85
        b.inputs['Metallic'].default_value = 0; m.use_backface_culling = False
    return m
class B:
    def __init__(s): s.bm = bmesh.new(); s.mats = []; s.ml = s.bm.faces.layers.int.new('m')
    def mi(s, n):
        if n not in s.mats: s.mats.append(n)
        return s.mats.index(n)
    def face(s, vs, m, smooth=False):
        try: f = s.bm.faces.new(vs)
        except ValueError: return
        f[s.ml] = s.mi(m); f.smooth = smooth
    def tube(s, pts, rad, n, m, caps=(1, 1), flat=None, smooth=True, roll=0):
        """n-gon swept along pts; rad a number, list, or list of (rx, ry); flat = fixed side axis"""
        pts = [Vector(p) for p in pts]; rings = []; prevx = None
        for i, p in enumerate(pts):
            t = ((pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])).normalized()
            x = (flat or Vector((1, 0, 0))); x = (x - t * x.dot(t))
            if x.length < 1e-4: x = Vector((0, 1, 0)) - t * t.y
            x.normalize()
            if prevx and x.dot(prevx) < 0: x = -x
            prevx = x; y = t.cross(x); r = rad[i] if isinstance(rad, (list, tuple)) else rad; rx, ry = r if isinstance(r, tuple) else (r, r)
            rings.append([s.bm.verts.new(p + x * (math.cos(roll + 2 * math.pi * k / n) * rx) + y * (math.sin(roll + 2 * math.pi * k / n) * ry)) for k in range(n)])
        for a, b in zip(rings, rings[1:]):
            for k in range(n): s.face([a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]], m, smooth)
        if caps[0]: s.face(rings[0][::-1], m)
        if caps[1]: s.face(rings[-1], m)
    def box(s, c, sz, m, R=None):
        c = Vector(c); R = R or Matrix.Identity(3); v = [s.bm.verts.new(c + R @ Vector((sx * sz[0] / 2, sy * sz[1] / 2, sz_ * sz[2] / 2))) for sx in (-1, 1) for sy in (-1, 1) for sz_ in (-1, 1)]
        for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)): s.face([v[i] for i in q], m)
    def plate(s, poly, th, m, y0=0.0):
        """polygon in the XZ plane (list of (x, z)), thickness th along Y"""
        a = [s.bm.verts.new((x, y0 - th / 2, z)) for x, z in poly]; b = [s.bm.verts.new((x, y0 + th / 2, z)) for x, z in poly]; n = len(poly)
        s.face(a, m); s.face(b[::-1], m)
        for k in range(n): s.face([a[k], b[k], b[(k + 1) % n], a[(k + 1) % n]], m)
    def done(s, name):
        bmesh.ops.triangulate(s.bm, faces=s.bm.faces[:]); bmesh.ops.recalc_face_normals(s.bm, faces=s.bm.faces[:])
        me = bpy.data.meshes.new(name); fm = [f[s.ml] for f in s.bm.faces]; s.bm.to_mesh(me); s.bm.free()
        for n in s.mats: me.materials.append(mat(n))
        for p, i in zip(me.polygons, fm): p.material_index = i
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
RX = lambda a: Matrix.Rotation(a, 3, 'X'); RY = lambda a: Matrix.Rotation(a, 3, 'Y')
def shovel(hi):
    b = B(); n = 8 if hi else 5
    b.tube([(0, 0, -.42), (0, 0, .05), (0, 0, .34)] if hi else [(0, 0, -.42), (0, 0, .34)], .017, n, 'pale')           # worn shaft
    b.tube([(0, 0, .30), (0, 0, .42)], [.021, (.026, .016)], n, 'iron', caps=(1, 0))                                     # socket
    # blade: dished, pointed, facing -Y
    W = [.0, .085, .095, .090, .0] ; Z = [.40, .43, .52, .62, .70]
    cols = 5 if hi else 3; rows = [0, 1, 2, 3, 4] if hi else [0, 1, 3, 4]
    grid = []
    for r in rows:
        row = []
        for c in range(cols):
            u = c / (cols - 1) * 2 - 1; w = W[r] if r else .028
            row.append(b.bm.verts.new((u * w, -.004 + .022 * (u * u - 1) * (1 if 0 < r < 4 else .3) + .012 * (Z[r] - .40), Z[r] + (.0 if r < 4 else -.035 * u * u))))
        grid.append(row)
    for a, c in zip(grid, grid[1:]):
        for k in range(cols - 1): b.face([a[k], a[k + 1], c[k + 1], c[k]], 'steel_dk', True)
    return b.done('Tool_shovel')
def hammer(hi):
    b = B(); n = 8 if hi else 4
    b.tube([(0, 0, -.11), (0, 0, .0), (0, 0, .175)] if hi else [(0, 0, -.11), (0, 0, .175)], [(.014, .011), (.012, .009), (.011, .008)] if hi else [(.014, .011), (.011, .008)], n, 'wood', roll=math.pi / n)
    b.box((0, 0, .185), (.026, .024, .034), 'steel_dk')                               # eye
    b.tube([(.013, 0, .185), (.045, 0, .185)], [.012, .014], 8 if hi else 5, 'steel', caps=(0, 1), flat=Vector((0, 1, 0)))   # striking face
    for sy in (-1, 1) if hi else (0,):                                                # claw
        pts = [(-.013, sy * .006, .190), (-.038, sy * .007, .186), (-.058, sy * .009, .168)]
        b.tube(pts, [(.005 if hi else .011, .009), (.004 if hi else .010, .007), (.002 if hi else .008, .003)], 4, 'steel', flat=Vector((0, 1, 0)), smooth=False)
    return b.done('Tool_hammer')
def pliers(hi):
    b = B(); n = 6 if hi else 4
    for sx in (-1, 1):
        b.tube([(sx * .022, 0, -.075), (sx * .016, 0, -.01), (sx * .004, 0, .04)], [.0065, .006, .005], n, 'red', caps=(1, 0))      # dipped handles
        b.tube([(sx * .004, 0, .04), (-sx * .004, 0, .062)], [.005, .0055], n, 'steel_dk', caps=(0, 0))
        b.plate([(-sx * .001, .058), (-sx * .011, .062), (-sx * .009, .085), (-sx * .003, .112), (-sx * .0005, .112)], .009 if hi else .008, 'steel_dk')   # jaw
    if hi: b.tube([(0, -.007, .055), (0, .007, .055)], .006, 8, 'steel', flat=Vector((1, 0, 0)))                                     # pivot
    return b.done('Tool_pliers')
def crowbar(hi):
    b = B(); n = 6 if hi else 4
    pts = [(0, 0, -.30), (0, 0, .20)] + ([(.004, 0, .245), (.020, 0, .278), (.045, 0, .290), (.068, 0, .278)] if hi else [(.012, 0, .262), (.045, 0, .290), (.068, 0, .278)])
    b.tube(pts, [.0095] * (len(pts) - 1) + [(.004, .011)], n, 'red', flat=Vector((0, 1, 0)), smooth=False, roll=math.pi / n)
    b.tube([(0, 0, -.30), (-.006, 0, -.345), (-.010, 0, -.37)] if hi else [(0, 0, -.30), (-.010, 0, -.37)], [.0095, (.006, .012), (.0015, .014)] if hi else [.0095, (.0015, .014)], n, 'steel', caps=(0, 1), flat=Vector((0, 1, 0)), smooth=False, roll=math.pi / n)   # chisel end, bare steel
    return b.done('Tool_crowbar')
def hacksaw(hi):
    b = B()
    fr = [(-.02, 0, .0), (-.02, 0, .10)] + ([(-.015, 0, .115), (0, 0, .12)] if hi else [(-.005, 0, .12)]) + [(.26, 0, .12)] + ([(.275, 0, .115)] if hi else []) + [(.28, 0, .10), (.28, 0, .015)]
    fr = [(x - .02, y, z - .01) for x, y, z in fr]
    b.tube(fr, [(.005, .0035)] * len(fr), 4, 'steel_dk', flat=Vector((0, 1, 0)), smooth=False, roll=math.pi / 4)                    # frame
    b.box((.11, 0, .008), (.30, .0012, .013), 'blade')                                                                   # blade
    b.plate([(-.058, -.035), (-.028, -.040), (-.022, .022), (-.030, .050), (-.058, .046)] if hi else [(-.058, -.035), (-.026, -.040), (-.026, .048), (-.058, .046)], .022, 'grip')   # closed pistol grip
    if hi: b.tube([(.262, -.006, .008), (.262, .006, .008)], .006, 6, 'brass', flat=Vector((1, 0, 0)))                  # tension nut
    return b.done('Tool_hacksaw')
def knife(hi):
    b = B()
    b.plate([(-.010, -.05), (.009, -.05), (.011, -.02), (.010, .045), (-.009, .045), (-.011, .0)] if hi else [(-.010, -.05), (.010, -.05), (.010, .045), (-.010, .045)], .012, 'wood_dk')   # handle scales
    if hi:
        for z in (-.035, .03): b.tube([(0, -.0065, z), (0, .0065, z)], .003, 5, 'brass', flat=Vector((1, 0, 0)))
    b.plate([(-.008, .045), (.008, .045), (.009, .085), (.004, .112), (-.003, .122), (-.008, .10)] if hi else [(-.008, .045), (.008, .045), (.008, .09), (-.003, .122), (-.008, .10)], .0022, 'blade')
    return b.done('Tool_knife')
def pan(hi):
    b = B(); n = 14 if hi else 8; R0, R1 = .105, .125; C = Vector((0, 0, .245))
    ring = lambda r, y: [b.bm.verts.new(C + Vector((math.cos(2 * math.pi * k / n) * r, y, math.sin(2 * math.pi * k / n) * r))) for k in range(n)]
    base, rim = ring(R0, 0), ring(R1, -.040)
    b.face(base, 'pan')
    for k in range(n): b.face([base[k], base[(k + 1) % n], rim[(k + 1) % n], rim[k]], 'pan', True)
    b.tube([(0, -.030, .125), (0, -.040, .04), (0, -.040, -.07)] if hi else [(0, -.030, .125), (0, -.040, -.07)], [(.010, .005), (.011, .007), (.013, .008)] if hi else [(.010, .005), (.013, .008)], 6 if hi else 4, 'grip', roll=math.pi / (6 if hi else 4))
    return b.done('Tool_pan')
TOOLS = {'shovel': shovel, 'hammer': hammer, 'pliers': pliers, 'crowbar': crowbar, 'hacksaw': hacksaw, 'knife': knife, 'pan': pan}
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for name, fn in TOOLS.items():
    for lev in ('hi', 'lo'):
        o = fn(lev == 'hi'); o.name = 'Tool_%s_%s' % (name, lev); o.data.name = o.name
        for q in bpy.data.objects: q.select_set(q is o)
        bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'tool_%s_%s.glb' % (name, lev)), use_selection=True, export_yup=True, export_apply=True)
        zs = [v.co.z for v in o.data.vertices]
        print('TOOL', name, lev, len(o.data.polygons), 'tris', round((max(zs) - min(zs)) * 100), 'cm')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'Marlowe tools preview.blend'))
