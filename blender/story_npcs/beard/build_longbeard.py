"""Long beard (16 Dec 2026, for Lenny and the 2D 'longb' option; designed by Claude from the 2D long beard).
python3 -I build_longbeard.py <models dir> <out blend>
Beard_long / Beard_longB / Beard_longC = the approved Beard_full (B, C: decimated) + a hanging part below the chin:
a closed lens (front and back sheet sharing their side and tip edge) NC columns x NR rows. The back sheet lies GAP off
the outermost thing behind it (neck, chest, the top's collar), draped (never tucks back in faster than TUCK); the front
sheet is a natural hang from the chin, pushed forward where the back is. Basis = bare neck/long sleeve; shape key
Fit_<top> per thrift top. Weights: head at the chin easing to CH chest at the tip, so it lies on the chest in a nod."""
import bpy, sys, math, bmesh, os
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
MOD, OUT = sys.argv[-2:]
bpy.ops.wm.open_mainfile(filepath=os.path.join(MOD, 'Marlowe player story parts.blend'))
D = bpy.data.objects; BF = D['Beard_full']; HEAD = D['Head']
TOPS = sorted(o.name[4:] for o in D if o.name.startswith('Top_'))
ZT, ZC, ZB = 1.548, 1.525, float(os.environ.get('ZB', 1.395)); GAP = .006; TUCK = math.tan(math.radians(20)); CH = .6
def bvh(objs):
    vs = []; fs = []
    for o in objs:
        n = len(vs); vs += [v.co.copy() for v in o.data.vertices]; fs += [tuple(n + i for i in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(vs, fs)
SOL = {t: bvh([HEAD, D['Face'], D['Top_' + t]]) for t in TOPS}
def ss(a, b, x): t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def wx(z):
    s = max(0, min(1, (ZC - z) / (ZC - ZB))); top = .022 + .050 * math.sqrt(max(0, 1 - s ** 2.0)); return top + .012 * ss(ZC - .01, ZT, z)
BFB = bvh([BF])
def low(x):   # where the full beard's lower edge is at this x: (z, front y) of the lowest point a ray from the front meets
    x = abs(x)
    while x > 0:
        for k in range(60):
            z = 1.518 + k * .002; h = BFB.ray_cast(V((x, -.4, z)), V((0, 1, 0)), .6)
            if h[0] is not None: return z, h[0].y
        x -= .004
    return ZC, -.141
def fnat(u, z):   # natural front: inside the full beard above its lower edge, below it a hang that carries the jaw line's own profile down
    x = u * wx(z); zl, yl = low(u * wx(ZC))
    if z >= zl:
        h = BFB.ray_cast(V((x, -.4, z)), V((0, 1, 0)), .6)
        return (h[0].y if h[0] is not None else yl) + .005
    return yl + .005 * ss(zl, zl - .01, z) - .005 + .005 + (zl - z) * .09 - .008 * ss(zl, zl - .02, z)
def sheets(t, NC, NR):
    b = SOL[t]; F = {}; B = {}; TM = {}
    zs = [ZT + (ZB - ZT) * (j / (NR - 1)) ** .9 for j in range(NR)]
    for i in range(NC):
        u = -1 + 2 * i / (NC - 1); prev = None
        for j, z in enumerate(zs):
            s = max(0, min(1, (ZC - z) / (ZC - ZB))); x = u * wx(z)
            edge = 1 - u ** 4
            tn = (.075 - .045 * s) * edge + .004; tm = (.016 - .007 * s) * edge + .004
            f0 = fnat(u, z); bk = f0 + tn
            h = b.ray_cast(V((x, -.4, z)), V((0, 1, 0)), .6)
            if h[0] is not None: bk = min(bk, h[0].y - GAP)
            if prev is not None: bk = min(bk, prev[0] + TUCK * (prev[1] - z))
            prev = (bk, z); B[i, j] = V((x, bk, z)); F[i, j] = V((x, min(f0, bk - tm), z)); TM[i, j] = tm
    # the front never steps back in sharply either
    for i in range(NC):
        for j in range(1, NR):
            F[i, j].y = min(F[i, j].y, F[i, j - 1].y + TUCK * (zs[j - 1] - zs[j]))
    for it in range(3):   # smooth the front (the jaw line's cast is bumpy), never back into the back sheet
        N = {}
        for i in range(NC):
            for j in range(1, NR):
                nb = [F[a, c].y for a, c in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)) if (a, c) in F]
                N[i, j] = .5 * F[i, j].y + .5 * sum(nb) / len(nb)
        for (i, j), y in N.items(): F[i, j].y = min(y, B[i, j].y - TM[i, j])
    return F, B, zs
def build(name, NC, NR, ratio):
    # full beard part (decimated copy for the lower versions)
    src = BF.copy(); src.data = BF.data.copy(); bpy.context.collection.objects.link(src)
    if ratio < 1:
        m = src.modifiers.new('d', 'DECIMATE'); m.ratio = ratio; m.use_symmetry = True; m.symmetry_axis = 'X'
        for mm in list(src.modifiers):
            if mm.type == 'ARMATURE': src.modifiers.remove(mm)
        bpy.context.view_layer.objects.active = src; src.select_set(True); bpy.ops.object.modifier_apply(modifier='d'); src.select_set(False)
    me0 = src.data; n0 = len(me0.vertices)
    V0 = [v.co.copy() for v in me0.vertices]; F0 = [tuple(p.vertices) for p in me0.polygons]
    W0 = [{src.vertex_groups[g.group].name: g.weight for g in v.groups if g.weight > 0} for v in me0.vertices]
    idx = {}; hv = {}
    def vid(side, i, j):
        k = ('E', i, j) if (i in (0, NC - 1) or j == NR - 1) else (side, i, j)
        if k not in idx: idx[k] = n0 + len(idx)
        return idx[k]
    faces = []
    for i in range(NC - 1):
        for j in range(NR - 1):
            a, b_, c, d = [vid('F', i, j), vid('F', i + 1, j), vid('F', i + 1, j + 1), vid('F', i, j + 1)]
            q = [x for k, x in enumerate([a, b_, c, d]) if x not in [a, b_, c, d][:k]]
            if len(q) >= 3: faces.append(tuple(q))
            a, b_, c, d = [vid('B', i, j), vid('B', i, j + 1), vid('B', i + 1, j + 1), vid('B', i + 1, j)]
            q = [x for k, x in enumerate([a, b_, c, d]) if x not in [a, b_, c, d][:k]]
            if len(q) >= 3: faces.append(tuple(q))
    def coords(t):
        F, B, zs = sheets(t, NC, NR); co = [None] * len(idx)
        for (side, i, j), n in idx.items():
            co[n - n0] = ((F[i, j] + B[i, j]) / 2 if j == NR - 1 else B[i, j] + V((0, -.002, 0))) if side == 'E' else (F if side == 'F' else B)[i, j]
        return co, zs
    base, zs = coords('longsleeve')
    me = bpy.data.meshes.new(name); me.from_pydata(V0 + base, [], F0 + faces); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    me.materials.append(BF.data.materials[0])
    for p in me.polygons: p.use_smooth = True
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if all(v.index >= n0 for v in f.verts)]); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    for g in ('head', 'neck', 'chest'): o.vertex_groups.new(name=g)
    for n, w in enumerate(W0):
        for g, x in w.items():
            if g not in o.vertex_groups: o.vertex_groups.new(name=g)
            o.vertex_groups[g].add([n], x, 'REPLACE')
    for (side, i, j), n in idx.items():
        z = base[n - n0].z; c = CH * ss(1.515, ZB + .01, z)
        o.vertex_groups['head'].add([n], 1 - c, 'REPLACE')
        if c > 0: o.vertex_groups['chest'].add([n], c, 'REPLACE')
    o.shape_key_add(name='Basis')
    for t in TOPS:
        k = o.shape_key_add(name='Fit_' + t); co, _ = coords(t)
        for n, p in enumerate(co): k.data[n0 + n].co = p
    o.parent = BF.parent; m = o.modifiers.new('Armature', 'ARMATURE'); m.object = BF.parent
    bpy.data.objects.remove(src)
    me.calc_loop_triangles(); print(name, 'tris', len(me.loop_triangles), 'hang', len(me.loop_triangles) - sum(len(f) - 2 for f in F0) if ratio == 1 else '')
    return o
keep = [build('Beard_long', 9, 8, 1), build('Beard_longB', 7, 6, float(os.environ.get('RB', .42))), build('Beard_longC', 5, 5, float(os.environ.get('RC', .2)))]
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o not in keep: bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
