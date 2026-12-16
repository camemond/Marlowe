"""Long beard, one seamless piece (16 Dec 2026, for Lenny and the 2D 'longb' option; designed by Claude from the 2D long beard).
python3 -I build_longbeard.py <models dir> <out blend>
Beard_long / Beard_longB / Beard_longC. One surface: NU columns round the face (angle a, +-84 deg). Each column runs down the
approved full beard's own outer surface from the cheek line to just above its lower edge (NJ rows, cast onto Beard_full's jaw
part), then carries straight on down as the hanging beard (NH rows): full length (tip ZB) in the middle, shorter toward the
ears (LEN), drawn in toward the middle. Behind the hanging rows a back sheet runs from the skin under the jaw to the same
end points. The approved moustache is kept on top (B, C: decimated). Shape key Fit_<top> per thrift top (basis = long sleeve):
the back sheet lies GAP off the outermost of neck / chest / collar, draped (TUCK), and the front is pushed out with it.
Weights: the full beard's own at the jaw, easing to CH chest at the tip. Vertex group lb_hang marks the hanging points."""
import bpy, sys, math, bmesh, os
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
MOD, OUT = sys.argv[-2:]
bpy.ops.wm.open_mainfile(filepath=os.path.join(MOD, 'Marlowe player story parts.blend'))
D = bpy.data.objects; BF = D['Beard_full']; HEAD = D['Head']; RIG = BF.parent
TOPS = sorted(o.name[4:] for o in D if o.name.startswith('Top_'))
ZB = float(os.environ.get('ZB', 1.395)); GAP = .006; TUCK = math.tan(math.radians(20)); CH = .6; AH = 64.; C = V((0, -.01, 1.585))
def ss(a, b, x): t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def ip(xs, ys):
    def f(a):
        for k in range(len(xs) - 1):
            if a <= xs[k + 1]: return ys[k] + (ys[k + 1] - ys[k]) * (a - xs[k]) / (xs[k + 1] - xs[k])
        return ys[-1]
    return f
JAW_TOP = ip([0, 10, 22, 35, 55, 70, 84], [1.561, 1.562, 1.574, 1.596, 1.606, 1.625, 1.66])   # facial_hair.py's lines
JAW_BOT = ip([0, 30, 55, 84], [1.524, 1.529, 1.537, 1.548])
# the full beard's loose parts: jaw shell (biggest) and moustache
bm = bmesh.new(); bm.from_mesh(BF.data); bm.verts.ensure_lookup_table(); seen = set(); parts = []
for v in bm.verts:
    if v.index in seen: continue
    st = [v]; comp = set()
    while st:
        w = st.pop()
        if w.index in seen: continue
        seen.add(w.index); comp.add(w.index); st += [e.other_vert(w) for e in w.link_edges]
    parts.append(comp)
parts.sort(key=len); JAWV = parts[-1]
PV = [v.co.copy() for v in bm.verts]
JB = BVHTree.FromPolygons(PV, [tuple(v.index for v in f.verts) for f in bm.faces if f.verts[0].index in JAWV])
MFACES = [tuple(v.index for v in f.verts) for f in bm.faces if f.verts[0].index not in JAWV]; bm.free()
def bvh(objs):
    vs = []; fs = []
    for o in objs:
        n = len(vs); vs += [v.co.copy() for v in o.data.vertices]; fs += [tuple(n + i for i in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(vs, fs)
HB = bvh([HEAD]); SOL = {t: bvh([HEAD, D['Face'], D['Top_' + t]]) for t in TOPS}
kd = KDTree(len(BF.data.vertices))
for v in BF.data.vertices: kd.insert(v.co, v.index)
kd.balance(); GN = {g.index: g.name for g in BF.vertex_groups}
def dirv(a, p): t, f = math.radians(a), math.radians(p); return V((math.sin(t) * math.cos(f), -math.cos(t) * math.cos(f), math.sin(f)))
def hit(b, a, p):
    d = dirv(a, p); h = b.ray_cast(C + d * .4, -d, .6); return h[0]
def phi_for(a, z):   # the elevation at which the head's surface is at height z, walking down
    p = 45.
    while p > -70:
        h = hit(HB, a, p)
        if h is not None and h.z <= z: return p
        p -= .5
    return p
def chin(x):   # the full beard's frontmost y at this x
    ys = [h[0].y for h in (JB.ray_cast(V((x, -.4, 1.52 + k * .004)), V((0, 1, 0)), .6) for k in range(22)) if h[0] is not None]
    return min(ys) if ys else 0
def column(a, NJ, NH):
    """front points of one column: NJ on the full beard, then NH hanging; plus the skin point under the jaw and the hang's length"""
    aa = abs(a); pt = phi_for(a, JAW_TOP(aa)); pb0 = phi_for(a, JAW_BOT(aa) + .006); ps = phi_for(a, JAW_BOT(aa) - .002)
    # the jaw rows stop on the full beard's widest line (furthest out from the head's axis), before it rolls under the jaw: the hang drops from there
    best = None; p = min(pt, phi_for(a, JAW_BOT(aa) + .030))
    while p >= pb0:
        h = hit(JB, a, p)
        if h is not None:
            r = math.hypot(h.x, h.y - C.y)
            if best is None or r >= best[0] - .0005: best = (max(r, best[0]) if best else r, p)
        p -= .5
    pb = best[1] if best else pb0   # the jaw rows stop on the chin's front, before the full beard tucks under the jaw
    J = []
    for j in range(NJ):
        p = pt + (pb - pt) * j / (NJ - 1); h = hit(JB, a, p)
        if h is None: h = hit(HB, a, p) + dirv(a, p) * .0012
        J.append(h)
    skin = hit(HB, a, ps) or J[-1]
    skin = V((J[-1].x, J[-1].y + min(max(skin.y - J[-1].y, .004), .005 + .043 * max(0, 1 - aa / 45)), J[-1].z - .004))   # the back sheet starts just behind the front, not at the throat (no fins)
    lf = max(0, 1 - (aa / AH) ** 2.5) if aa < AH else 0; L = (J[-1].z - ZB) * lf
    return J, skin, L
def hang(t, cols, NH):
    """front and back hanging points per column for one top"""
    b = SOL[t]; F = []; B = []; TM = []
    for a, J, skin, L in cols:
        f0 = J[-1]; fr = []; bk = []; tms = []; prev = None
        for k in range(1, NH + 1):
            s = k / NH; z = f0.z - L * s ** .95; x = f0.x * (1 - .36 * s ** 1.6)
            cen = max(0, 1 - abs(a) / AH)
            yf = f0.y + (min(f0.y, chin(x)) - f0.y) * ss(0, .3, s)   # flush with the full beard's chin: straight down from its frontmost line (Cam, 16 Dec)
            tn = max(.004, (skin.y - f0.y) + (.050 * cen + .008 - (skin.y - f0.y)) * ss(0, .3, s)) * (1 - .55 * s); tm = .003 + .013 * cen * (1 - .5 * s)
            yb = yf + tn
            h = b.ray_cast(V((x, -.4, z)), V((0, 1, 0)), .6)
            if h[0] is not None: yb = min(yb, h[0].y - GAP)
            if prev is not None: yb = min(yb, prev[0] + TUCK * (prev[1] - z))
            prev = (yb, z); yf = min(yf, yb - tm)
            if fr: yf = min(yf, fr[-1].y + TUCK * (fr[-1].z - z))
            fr.append(V((x, yf, z))); bk.append(V((x, yb, z))); tms.append(tm)
        F.append(fr); B.append(bk); TM.append(tms)
    for it in range(3):   # smooth the front across columns and rows, never back into the back sheet
        N = {}
        for i in range(len(F)):
            for k in range(NH):
                nb = [F[c][r].y for c, r in ((i - 1, k), (i + 1, k), (i, k - 1), (i, k + 1)) if 0 <= c < len(F) and 0 <= r < NH]
                if k == 0: nb.append(cols[i][1][-1].y)
                N[i, k] = .5 * F[i][k].y + .5 * sum(nb) / len(nb)
        for (i, k), y in N.items(): F[i][k].y = min(y, B[i][k].y - TM[i][k])
    return F, B
def build(name, NU, NJ, NH, mratio):
    cols = []
    for i in range(NU):
        a = -84 + 168 * i / (NU - 1); J, skin, L = column(a, NJ, NH); cols.append((a, J, skin, L))
    ids = {}; co = []; kind = []
    def add(key, p, kd_):
        if key not in ids: ids[key] = len(co); co.append(p.copy()); kind.append(kd_)
        return ids[key]
    F0, B0 = hang('longsleeve', cols, NH)
    def fid(i, r):   # front grid: rows 0..NJ-1 jaw, NJ..NJ+NH-1 hang (the last hang row is shared with the back sheet)
        a, J, skin, L = cols[i]
        if r < NJ: return add(('J', i, r), J[r], 'j')
        if L <= 1e-4: return add(('J', i, NJ - 1), J[-1], 'j')
        k = r - NJ
        if k == NH - 1: return add(('E', i), (F0[i][k] + B0[i][k]) / 2, ('e', i, k))
        return add(('F', i, k), F0[i][k], ('f', i, k))
    def bid(i, r):   # back sheet: row 0 the skin under the jaw, then NH hanging rows
        a, J, skin, L = cols[i]
        if L <= 1e-4: return add(('J', i, NJ - 1), J[-1], 'j')
        if r == 0: return add(('S', i), skin, 'j')
        k = r - 1
        if k == NH - 1: return add(('E', i), (F0[i][k] + B0[i][k]) / 2, ('e', i, k))
        return add(('B', i, k), B0[i][k], ('b', i, k))
    faces = []
    def quad(q):
        q = [x for n, x in enumerate(q) if x not in q[:n]]
        if len(q) >= 3: faces.append(tuple(q))
    for i in range(NU - 1):
        for r in range(NJ + NH - 1): quad([fid(i, r), fid(i + 1, r), fid(i + 1, r + 1), fid(i, r + 1)])
        for r in range(NH): quad([bid(i, r), bid(i, r + 1), bid(i + 1, r + 1), bid(i + 1, r)])
    n1 = len(co)
    # moustache (and whatever else is not the jaw shell), decimated for the lower versions
    src = BF.copy(); src.data = BF.data.copy(); bpy.context.collection.objects.link(src)
    b2 = bmesh.new(); b2.from_mesh(src.data); bmesh.ops.delete(b2, geom=[v for v in b2.verts if v.index in JAWV], context='VERTS'); b2.to_mesh(src.data); b2.free()
    for mm in list(src.modifiers): src.modifiers.remove(mm)
    if mratio < 1:
        m = src.modifiers.new('d', 'DECIMATE'); m.ratio = mratio; m.use_symmetry = True; m.symmetry_axis = 'X'
        bpy.context.view_layer.objects.active = src; src.select_set(True); bpy.ops.object.modifier_apply(modifier='d'); src.select_set(False)
    MV = [v.co.copy() for v in src.data.vertices]; MF = [tuple(n1 + i for i in p.vertices) for p in src.data.polygons]
    MW = [{src.vertex_groups[g.group].name: g.weight for g in v.groups if g.weight > 0} for v in src.data.vertices]
    bpy.data.objects.remove(src)
    me = bpy.data.meshes.new(name); me.from_pydata(co + MV, [], faces + MF); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); me.materials.append(BF.data.materials[0])
    for p in me.polygons: p.use_smooth = True
    b3 = bmesh.new(); b3.from_mesh(me); b3.verts.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(b3, faces=[f for f in b3.faces if f.verts[0].index < n1]); bmesh.ops.triangulate(b3, faces=b3.faces[:]); b3.to_mesh(me); b3.free()
    for g in list(GN.values()) + ['lb_hang']:
        if g not in o.vertex_groups: o.vertex_groups.new(name=g)
    def near_w(p):
        acc = {}; tw = 0
        for _, k, dd in kd.find_n(p, 3):
            w_ = 1 / (dd + 1e-3); tw += w_
            for g in BF.data.vertices[k].groups: acc[GN[g.group]] = acc.get(GN[g.group], 0) + w_ * g.weight
        return {g: w / tw for g, w in acc.items()}
    key_of = {v: k for k, v in ids.items()}
    for n in range(n1):
        k = key_of[n]; i = k[1]; w = near_w(cols[i][1][-1] if k[0] in ('F', 'B', 'E') else co[n])
        c = CH * ss(1.515, ZB + .01, co[n].z) if k[0] in ('F', 'B', 'E') else 0
        w = {g: x * (1 - c) for g, x in w.items()}
        if c > 0: w['chest'] = w.get('chest', 0) + c
        for g, x in w.items():
            if x > 1e-4: o.vertex_groups[g].add([n], x, 'REPLACE')
        if k[0] in ('F', 'B', 'E'): o.vertex_groups['lb_hang'].add([n], 1, 'REPLACE')
    for n, w in enumerate(MW):
        for g, x in w.items(): o.vertex_groups[g].add([n1 + n], x, 'REPLACE')
    o.shape_key_add(name='Basis')
    for t in TOPS:
        kb = o.shape_key_add(name='Fit_' + t); F, B = hang(t, cols, NH)
        for n in range(n1):
            kd_ = kind[n]
            if kd_ == 'j': continue
            _, i, k = kd_; kb.data[n].co = F[i][k] if kd_[0] == 'f' else B[i][k] if kd_[0] == 'b' else (F[i][k] + B[i][k]) / 2
    o.parent = RIG; o.modifiers.new('Armature', 'ARMATURE').object = RIG
    me.calc_loop_triangles(); print(name, 'tris', len(me.loop_triangles))
    return o
keep = [build('Beard_long', 23, 8, 7, 1), build('Beard_longB', 17, 6, 5, .6), build('Beard_longC', 11, 4, 4, .35)]
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o not in keep: bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
