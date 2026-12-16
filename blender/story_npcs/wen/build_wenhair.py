"""Mr. Wen's haircut (16 Dec 2026, designed by Claude from his 2D portrait: grey hair receded high off the forehead with deep
temple corners and a small peak in the middle, lying flat and thin on top, fuller at the sides and back, short sideburns).
python3 -I build_wenhair.py <models dir> <out blend>
Makes Hair_wen (hi), Hair_wenB (mid), Hair_wenC (lo) on the approved Head: one surface cast onto the scalp from the head centre
(columns round the head, rings from the crown to the hairline) plus a turned-in rim lying on the skin. Head bone, material hair."""
import bpy, bmesh, sys, os, math, numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
M, OUT = sys.argv[-2:]
E = lambda k, d: float(os.environ.get(k, d))
bpy.ops.wm.open_mainfile(filepath=os.path.join(M, 'Marlowe player story parts.blend'))
hd = bpy.data.objects['Head']; hm = hd.data; RIG = bpy.data.objects['Marlowe_rig']
bvh = BVHTree.FromPolygons([v.co.copy() for v in hm.vertices], [tuple(p.vertices) for p in hm.polygons])
C = V((0, .005, 1.64))
def dirv(a, p):
    t, f = math.radians(a), math.radians(p); return V((math.sin(f) * math.sin(t), -math.sin(f) * math.cos(t), math.cos(f)))
def hit(a, p):
    d = dirv(a, p); h = bvh.ray_cast(C + d * .4, -d, .6); return h[0], h[1], d
def polar_for_z(a, zt, lo=5, hi=165):
    for _ in range(30):
        m = (lo + hi) / 2; l = hit(a, m)[0]
        if l is None or l.z < zt: hi = m
        else: lo = m
    return (lo + hi) / 2
sm = lambda x: (lambda y: y * y * (3 - 2 * y))(min(1., max(0., x)))
# sides and back: the approved haircuts' line (short sideburn, round the ear, tapered nape), from blender/story/hair.py
REFA = [56, 60, 63, 66, 68, 69.5, 72, 74.4]; REFZ = [1.695, 1.683, 1.672, 1.66, 1.651, 1.646, 1.645, 1.646]
EARLINE = lambda a: 1.615 + (1.674 - 1.615) * math.sqrt(max(0., 1 - ((a - 96) / 22.5) ** 2))
NAPEA = [117, 125, 140, 155, 168, 180]; NAPEZ = [EARLINE(117), 1.612, 1.588, 1.572, 1.563, 1.56]
def side_z(a):
    if a <= 74.4: return float(np.interp(a, REFA, REFZ))
    if a <= 117: return (max(EARLINE(a), 1.646) if a <= 96 else EARLINE(a)) + E('EARUP', .004)
    return float(np.interp(a, NAPEA, NAPEZ))
# front: receded. Polar angle of the hairline from the crown (0 = top of the head): a small peak in the middle, deep corners
FA = [0, 12, 24, 36, 44, 50, 56]; FP = [E('PK', 40), 38, 31, E('TC', 26), 28, 38, None]
def edge_polar(a):
    if a >= 56: return polar_for_z(a, side_z(a))
    p = list(FP); p[-1] = polar_for_z(56, side_z(56)); return float(np.interp(a, FA, p))
def thick(a, p, u):
    side = sm((p - 35) / 30)                       # fuller below the crown
    back = sm((a - 60) / 50)
    t = E('TOP', .0045) + (E('SIDE', .0105) - E('TOP', .0045)) * side * (.55 + .45 * back)
    t *= .35 + .65 * sm((1 - u) / E('EDGE', .3))   # thins out to the hairline
    if a < 56: t *= .8 + .2 * sm((1 - u) / .5)     # flat, thin front
    return max(.0022, t)
def build(name, NA, NR):
    bm = bmesh.new()
    # columns: closer together at the front, where the hairline has its shape; mirrored
    half = [180 * (i / (NA // 2)) ** E('WARP', 1.25) for i in range(NA // 2 + 1)]
    AZ = half + [360 - a for a in half[-2:0:-1]]
    fold = lambda a: 360 - a if a > 180 else a
    l0, n0, d0 = hit(0, 0); pole = bm.verts.new(l0 + d0 * thick(90, 0, 0))
    cols, rim = [], []
    PE = [edge_polar(fold(a)) for a in AZ]; DP = max(PE) / NR   # rings at the same angle from the crown in every column, so neighbours line up
    for a, pe in zip(AZ, PE):
        f = fold(a); col = []
        for j in range(1, NR + 1):
            p = min(j * DP, pe); u = p / pe; l, n, d = hit(a, p)
            col.append(bm.verts.new(l + d / max(d.dot(n), .5) * thick(f, p, u)))
        l, n, d = hit(a, pe + 1.2); rim.append(bm.verts.new(l + d * .0006)); cols.append(col)
    n = len(AZ)
    for i in range(n):
        k = (i + 1) % n
        bm.faces.new([pole, cols[i][0], cols[k][0]])
        for j in range(NR - 1): bm.faces.new([cols[i][j], cols[i][j + 1], cols[k][j + 1], cols[k][j]])
        bm.faces.new([cols[i][-1], rim[i], rim[k], cols[k][-1]])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    # flat faces between the points cut under the round scalp: lift the corners of any face whose middle or edge middles
    # are less than CLR above the skin
    rimset = set(v for v in bm.verts if any((v.co - r.co).length < 1e-6 for r in rim)) if False else set(rim) & set(bm.verts)
    def depth(q):
        d = (q - C).normalized(); h = bvh.ray_cast(C + d * .4, -d, .6)
        return (None, d) if h[0] is None else ((q - C).length - (h[0] - C).length, d)
    for it in range(40):
        moved = 0; mv = {}
        for fc in bm.faces:
            vs = [v for v in fc.verts]; free = [v for v in vs if v.is_valid and v not in rimset]
            if len(free) < len(vs): continue
            pts = [sum((v.co for v in vs), V()) / len(vs)] + [(vs[i].co + vs[(i + 1) % len(vs)].co) / 2 for i in range(len(vs))]
            need = 0.
            for q in pts:
                dp, d = depth(q)
                if dp is not None: need = max(need, E('CLR', .0025) - dp)
            if need > 1e-5:
                moved += 1
                for v in free: mv[v] = max(mv.get(v, 0.), need)
        for v, nd in mv.items(): v.co += (v.co - C).normalized() * nd * .7   # each point once a pass (the crown point is in many faces)
        if not moved: break
    print(name, 'lift passes', it + 1)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    mat = bpy.data.materials.get('hair') or bpy.data.materials.new('hair'); me.materials.append(mat)
    g = o.vertex_groups.new(name='head'); g.add(range(len(me.vertices)), 1., 'REPLACE')
    o.parent = RIG; o.modifiers.new('Armature', 'ARMATURE').object = RIG
    print(name, 'tris', sum(len(p.vertices) - 2 for p in me.polygons), 'verts', len(me.vertices))
    return o
keep = [build('Hair_wen', 40, 10), build('Hair_wenB', 30, 8), build('Hair_wenC', 22, 6)]
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o not in keep: bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
