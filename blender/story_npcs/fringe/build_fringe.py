"""Fringes (bangs) on the shoulder-length cut (16 Dec 2026, Cam: "It's like you can't give them bangs", "build the fringe styles on June").
Designed by Claude, no reference. The approved Hair_shoulder (274 tris) is kept as it is, with all its keys; a fringe is added to it:
columns across the forehead that start on the hair's own surface behind the hairline, lift over the hairline and hang in front of
the forehead, with a turned-in edge at the bottom. Three styles:
  A straight across (ends on the brows)
  B side-swept (parted on his left, sweeping down across to his right temple)
  C curtain (middle part, opening to each side and running down into the side hair)
each at three sizes (columns x rows): 1 = 13 x 6, 2 = 9 x 5, 3 = 7 x 5. Objects Hair_fr<A|B|C><1|2|3>.
Keys: the fringe does not move in the Fit_/Vest/Carrier keys; in every Hat_ key it folds away to nothing on the hair under the hat
(each point goes to the nearest old hair point's place in that key), so hats hide it.
Usage: python3 -I build_fringe.py <models dir> <out.blend>   env CUTS (shoulder,pony,swept; default shoulder), LEVS (default 123)
Other cuts are named Hair_<cut>fr<A|B|C><level>."""
import bpy, bmesh, sys, math, os
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
MD, OUT = sys.argv[-2:]
AX = (0, -.008); AMAX = 54
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player long hair.blend')
RIG = bpy.data.objects['Marlowe_rig']; CUTS = os.environ.get('CUTS', 'shoulder').split(','); LEVS = os.environ.get('LEVS', '123')
SRCS = {c: bpy.data.objects['Hair_' + c] for c in CUTS}
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o not in SRCS.values(): bpy.data.objects.remove(o)
with bpy.data.libraries.load(MD + '/Marlowe player story parts.blend', link=False) as (s, d): d.objects = ['Head', 'Face']
hb = bmesh.new()
for ob in d.objects:
    t = bmesh.new(); t.from_mesh(ob.data); me_t = bpy.data.meshes.new('t'); t.to_mesh(me_t); hb.from_mesh(me_t); t.free()
HEAD = BVHTree.FromBMesh(hb)
for ob in d.objects: bpy.data.objects.remove(ob)
for a in list(bpy.data.objects):
    if a.type == 'ARMATURE' and a is not RIG: bpy.data.objects.remove(a)
def dirv(a): return Vector((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
def rad(t, a, z):
    d = dirv(a); o = Vector((AX[0], AX[1], z)); h = t.ray_cast(o + d * .3, -d, .3)
    return (h[0] - o).length if h[0] else 0.
def headr(a, z): return max(rad(HEAD, a, z + dz) for dz in (-.008, -.004, 0, .004, .008))
def pt(a, z, r): return Vector((AX[0], AX[1], z)) + dirv(a) * r
STY = {  # where each column ends (height by angle; the brows are at about z 1.69, the eyes 1.655) and how far it sweeps sideways (degrees)
    'A': (lambda a: float(np.interp(abs(a), [0, 40, 54], [1.684, 1.684, 1.660])), lambda a: 0.),
    'B': (lambda a: float(np.interp(a, [-54, -20, 10, 34, 44, 54], [1.652, 1.674, 1.692, 1.706, 1.714, 1.716])), lambda a: -12.),
    'C': (lambda a: float(np.interp(abs(a), [0, 6, 25, 40, 54], [1.720, 1.710, 1.672, 1.645, 1.620])), lambda a: math.copysign(8., a) if a else 0.),
}
LEV = {'1': (13, 3), '2': (9, 2), '3': (7, 2)}
def build(cut, sty, lev):
    zend, sweep = STY[sty]; NC, NH = LEV[lev]; SRC = SRCS[cut]
    sb = bmesh.new(); sb.from_mesh(SRC.data); SHELL = BVHTree.FromBMesh(sb)
    ob = SRC.copy(); ob.data = SRC.data.copy(); ob.name = ob.data.name = 'Hair_' + ('' if cut == 'shoulder' else cut) + 'fr' + sty + lev
    bpy.context.scene.collection.objects.link(ob)
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table()
    old = list(bm.verts); dl = bm.verts.layers.deform.verify(); SK = {k: bm.verts.layers.shape[k] for k in bm.verts.layers.shape.keys()}
    front = [v for v in old if v.co.z > 1.70]
    cols = []
    for j in range(NC):
        a0 = -AMAX + 2 * AMAX * j / (NC - 1); ze = zend(a0); sw = sweep(a0)
        zs = [1.746, 1.726] + [1.710 + (ze - 1.710) * k / (NH - 1) for k in range(NH)]
        zs = [max(z, ze) for z in zs]
        col = []
        for k, z in enumerate(zs):
            t = k / (len(zs) - 1); a = a0 + sw * t * t
            sh = rad(SHELL, a, z); hd = headr(a, z)
            if k == 0: r = (sh or hd + .006) + .0015
            elif k == 1: r = max(sh + .004 if sh else 0, hd + .010)
            else:
                r = hd + .014 - .003 * t
                if abs(a) > 38 and sh: r = max(r, sh + .0025)
            col.append((a, z, r))
        a, z, r = col[-1]; col.append((a, z + .004, max(r - .006, headr(a, z) + .002)))  # turned-in edge
        cols.append(col)
    grid = []
    for col in cols:
        vs = []
        for a, z, r in col:
            p = pt(a, z, r); v = bm.verts.new(p); nb = min(front, key=lambda q: (q.co - p).length_squared)
            for g, w in nb[dl].items(): v[dl][g] = w
            for kn, lay in SK.items(): v[lay] = nb[lay] if kn.startswith('Hat_') else p
            vs.append(v)
        grid.append(vs)
    for ca, cb in zip(grid, grid[1:]):
        for k in range(len(ca) - 1):
            f = bm.faces.new((ca[k], cb[k], cb[k + 1], ca[k + 1])); f.material_index = 0; f.smooth = True; f.normal_update()
            c = f.calc_center_median(); out = Vector((c.x - AX[0], c.y - AX[1], 0))
            if (f.normal.dot(out) < 0) != (k == len(ca) - 2): f.normal_flip()
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(ob.data); bm.free()
    print('FRINGE', ob.name, 'tris', sum(len(p.vertices) - 2 for p in ob.data.polygons), 'added', (NC - 1) * (NH + 2) * 2)
for c_ in CUTS:
    for s_ in 'ABC':
        for l_ in LEVS: build(c_, s_, l_)
for o in SRCS.values(): bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
