# Base vest template (14 Dec 2026, Cam: "make a base vest ... a base template to work from. Test it over top of all our base
# shirts", "test it with all thrift store clothing", "Don't test with heavy body type"). Regular body only.
# A plain sleeveless vest: closed front below a V neck, armholes, shoulder straps, straight hem, turned-in binding on every edge.
# Built as a structured quad grid (left half mirrored at x=0), each point cast out from the skeleton onto the outermost cloth
# of a top, GAP off it. Basis = fitted over the fitted long sleeve; shape key Fit_<top> for every regular-body top.
# Usage: python3 -I build_vest.py <models dir> <out.blend>
import bpy, sys, math, os
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
MD, OUT = sys.argv[-2:]
GAP = float(os.environ.get('GAP', .006)); LIP = .009; SMOOTH = int(os.environ.get('SMOOTH', 3))
TOPS = ['longsleeve', 'plain', 'tee', 'collared', 'flannel', 'track', 'hooded', 'bomber', 'leather', 'varsity', 'puffer', 'denim']
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player story parts.blend')
sc = bpy.context.scene; RIG = bpy.data.objects['Marlowe_rig']
RIG.animation_data_create(); RIG.animation_data.action = None
for pb in RIG.pose.bones: pb.matrix_basis.identity()
bpy.context.view_layer.update()
def bvh(o):
    dg = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg); me = oe.to_mesh()
    vs = [o.matrix_world @ v.co for v in me.vertices]; fs = [tuple(p.vertices) for p in me.polygons]; oe.to_mesh_clear()
    return BVHTree.FromPolygons(vs, fs)
# keep shape keys at 0 (Top_hawaii's Heavy etc.)
B = {t: bvh(bpy.data.objects['Top_' + t]) for t in TOPS}
# the same tops without their sleeves (faces mostly on the arm bones, out past the torso): the body of the vest fits to these,
# so a ray from the spine can't land on a puffy sleeve hanging by the armpit (Cam: the wings); the straps fit to the whole top
def bvh_nosleeve(o):
    gname = {g.index: g.name for g in o.vertex_groups}
    def armw(v):
        tot = sum(g.weight for g in v.groups) or 1
        return sum(g.weight for g in v.groups if gname[g.group].startswith(('upper_arm', 'forearm', 'hand'))) / tot
    AW = [armw(v) for v in o.data.vertices]; vs = [o.matrix_world @ v.co for v in o.data.vertices]
    fs = [tuple(p.vertices) for p in o.data.polygons if not (sum(AW[i] for i in p.vertices) / len(p.vertices) > .5 and abs(sum(vs[i].x for i in p.vertices) / len(p.vertices)) > .19) and not is_collar(o, p)]
    return BVHTree.FromPolygons(vs, fs)
def neckw(o):
    gn = {g.index: g.name for g in o.vertex_groups}
    return [sum(g.weight for g in v.groups if gn[g.group] == 'neck') for v in o.data.vertices]
NW = {}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hood_faces.py')).read())
HF = {}
def is_collar(o, p):
    # collars and lapels are the cloth on the neck bone, plus the hoodie's hood lying on the upper back
    # (Cam: cut the vest where it meets the collar or the hoodie collar)
    if o.name not in NW: NW[o.name] = neckw(o); HF[o.name] = hood_faces(o)
    return max(NW[o.name][i] for i in p.vertices) > .1 or p.index in HF[o.name]
def bvh_full_nocollar(o):
    vs = [o.matrix_world @ v.co for v in o.data.vertices]
    return BVHTree.FromPolygons(vs, [tuple(p.vertices) for p in o.data.polygons if not is_collar(o, p)])
def bvh_collar(o):
    vs = [o.matrix_world @ v.co for v in o.data.vertices]; fs = [tuple(p.vertices) for p in o.data.polygons if is_collar(o, p)]
    return BVHTree.FromPolygons(vs, fs) if fs else None
BN_ = {t: bvh_nosleeve(bpy.data.objects['Top_' + t]) for t in TOPS}
B = {t: bvh_full_nocollar(bpy.data.objects['Top_' + t]) for t in TOPS}
BC = {t: bvh_collar(bpy.data.objects['Top_' + t]) for t in TOPS}
HOODB = BC.get('hooded')
YC = .003
# ---------- topology (left half, +x side; front is -y) ----------
# three detail levels (Cam: "show me a couple options with lower triangles too"); K = points across each upper panel and strap
LEVEL = os.environ.get('LEVEL', 'hi')
if LEVEL == 'hi':
    PHI = [0, 18, 36, 54, 70, 90, 110, 126, 144, 162, 180]; ZT = [.985, 1.04, 1.095, 1.145, 1.19, 1.225]; K = 5
    ZF = [1.285, 1.34, 1.39]; FN = [8, 16, 24]; FA = [62, 57, 54]
    ZB = [1.285, 1.34, 1.39, 1.42]; BA = [118, 123, 126, 128]; BN = [180, 180, 180, 158]; SR = [.25, .5, .75]
elif LEVEL == 'mid':
    # armhole tops pulled in so the straps end before the shoulder point (Cam: wide shoulders on the leather/denim vest)
    PHI = [0, 24, 48, 70, 90, 110, 132, 156, 180]; ZT = [.985, 1.065, 1.145, 1.225]; K = 4
    ZF = [1.285, 1.34, 1.39]; FN = [8, 16, 24]; FA = [62, 54, 47]
    ZB = [1.285, 1.34, 1.39, 1.42]; BA = [118, 126, 132, 136]; BN = [180, 180, 180, 158]; SR = [.33, .67]
else:
    PHI = [0, 35, 70, 90, 110, 145, 180]; ZT = [.985, 1.105, 1.225]; K = 3
    ZF = [1.31, 1.39]; FN = [12, 24]; FA = [58, 47]   # narrow like mid (Cam: wide shoulders)
    ZB = [1.31, 1.39, 1.42]; BA = [122, 132, 136]; BN = [180, 180, 158]; SR = [.33, .67]
NT = len(ZT) - 1; NF = len(ZF); NB_ = len(ZB); NS = len(SR) + 1; KK = K - 1; IB = len(PHI) - K
def ell(phi, z):
    a, b = .205, .118; r = math.radians(phi)
    return V((a * math.sin(r), YC - b * math.cos(r), z))
G = {}; O = {}
for i, z in enumerate(ZT):
    for j, p in enumerate(PHI): G[('t', i, j)] = ell(p, z); O[('t', i, j)] = V((0, YC, z))
def fkey(r, k): return ('t', NT, k) if r == 0 else ('f', r, k)
def bkey(r, k): return ('t', NT, IB + k) if r == 0 else ('b', r, k)
for r, z in enumerate(ZF, 1):
    for k in range(K):
        p = FN[r-1] + (FA[r-1] - FN[r-1]) * k / KK; G[('f', r, k)] = ell(p, z); O[('f', r, k)] = V((0, YC, z))
for r, z in enumerate(ZB, 1):
    for k in range(K):
        p = BA[r-1] + (BN[r-1] - BA[r-1]) * k / KK; G[('b', r, k)] = ell(p, z); O[('b', r, k)] = V((0, YC, z))
def skey(m, k):
    if m == 0: return fkey(NF, k)
    if m == NS: return bkey(NB_, KK - k)
    return ('s', m, k)
for m, s in enumerate(SR, 1):
    for k in range(K):
        a = G[skey(0, k)]; b = G[skey(NS, k)]; g = a.lerp(b, s)
        g.z += (.075 - .02 * k / KK) * math.sin(math.pi * s)   # up over the shoulder, higher by the neck
        G[('s', m, k)] = g; O[('s', m, k)] = V((g.x, .01, 1.33))
QUADS = []  # (a,b,c,d) keys, counter-clockwise seen from outside
for i in range(NT):
    for j in range(len(PHI) - 1): QUADS.append((('t', i, j), ('t', i, j+1), ('t', i+1, j+1), ('t', i+1, j)))
for r in range(NF):
    for k in range(KK): QUADS.append((fkey(r, k), fkey(r, k+1), fkey(r+1, k+1), fkey(r+1, k)))
for r in range(NB_):
    for k in range(KK): QUADS.append((bkey(r, k), bkey(r, k+1), bkey(r+1, k+1), bkey(r+1, k)))
for m in range(NS):
    for k in range(KK): QUADS.append((skey(m, k), skey(m, k+1), skey(m+1, k+1), skey(m+1, k)))
KEYS = sorted({k for q in QUADS for k in q}, key=str)
# ---------- cast every point onto a top ----------
def outer(bv, o, d, lim):
    t = 0; last = None
    for _ in range(12):
        h = bv.ray_cast(o + d * (t + 1e-4), d, lim - t)
        if h[0] is None: break
        t = t + 1e-4 + h[3]; last = t
    return last
def outer_near(bv, o, d, lim, step=.025):
    # the torso's own outer surface: the first cloth hit, then only layers lying right on it (jacket over undershirt,
    # quilting), never a sleeve hanging further out by the armpit (Cam: the wings)
    t = 0; last = None
    for _ in range(12):
        h = bv.ray_cast(o + d * (t + 1e-4), d, (lim - t) if last is None else min(lim - t, step))
        if h[0] is None: break
        t = t + 1e-4 + h[3]; last = t
    return last
NB = {k: set() for k in KEYS}
for q in QUADS:
    for a in range(4): NB[q[a]].add(q[(a+1) % 4]); NB[q[a]].add(q[(a-1) % 4])
def fit(t):
    D = {}
    for k in KEYS:
        o = O[k]; d = (G[k] - o); L = d.length; d.normalize()
        h = outer_near(BN_[t], o, d, L * 1.35 + .02)
        if h is None and k[0] == 's': h = outer_near(B[t], o, d, L * 1.35 + .02)
        D[k] = (h if h is not None else L) + GAP
    raw = dict(D)
    for _ in range(SMOOTH):   # even out lumps (zips, pockets, seams) but never sink below the cloth
        D = {k: max(raw[k], .5 * D[k] + .5 * sum(D[n] for n in NB[k]) / len(NB[k])) for k in KEYS}
    return {k: O[k] + (G[k] - O[k]).normalized() * D[k] for k in KEYS}
P = {t: fit(t) for t in TOPS}
CLR = CLR0 = float(os.environ.get('CLR', .012))
def rows_inner():
    # (inner edge key, row of keys from the inner edge to the outer edge)
    R = []
    for r in range(1, NF + 1): R.append([fkey(r, k) for k in range(K)])
    for m in range(1, NS): R.append([skey(m, k) for k in range(K)])
    for r in range(1, NB_ + 1):
        row = [bkey(r, k) for k in range(K)][::-1]
        if abs(G[row[0]].x) > 1e-4: R.append(row)          # back neck edge (not the centre seam)
    return R
def blocked(bc, p, o):
    if bc is None: return False
    if bc is HOODB:
        # the hood lies over this point (a ray from the skeleton out through it meets the hood), or comes within CLR of it
        d = p - o; L = d.length; d.normalize(); h = bc.ray_cast(o, d, L + .06)
        if h[0] is not None and h[3] > L - .03: return True
    q = bc.find_nearest(p, CLR)
    if q[0] is not None: return True
    d = (p - o); L = d.length; d.normalize()
    h = bc.ray_cast(p, d, .03)                       # collar lying just outside this point
    return h[0] is not None
def cut(t):
    global CLR
    CLR = float(os.environ.get('CLRH', CLR0)) if t == 'hooded' else CLR0
    Q = P[t]; bc = BC[t]
    if bc is None: return 0
    n = 0
    for row in rows_inner():
        pts = [Q[k].copy() for k in row]; o0 = O[row[0]]
        if not blocked(bc, pts[0], o0): continue
        # slide the inner edge out along the row (polyline through the row's fitted points), the rest spread evenly behind it
        seg = [(pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)]; tot = sum(seg)
        def at(f):
            d = f * tot
            for i, L in enumerate(seg):
                if d <= L or i == len(seg) - 1: return pts[i].lerp(pts[i + 1], min(1, d / L if L else 0))
                d -= L
        f = 0
        while f < float(os.environ.get('FMAX', .6)) and blocked(bc, at(f), o0): f += .04
        for i, k in enumerate(row):
            Q[k] = at(f + (1 - f) * i / (len(row) - 1)); n += 1
    # back centre seam under a hood or tall collar: drop it down the seam
    col = [bkey(r, KK) for r in range(NB_, -1, -1)]
    if abs(G[col[0]].x) < 1e-4:
        for j in range(len(col) - 1):
            k = col[j]
            if not blocked(bc, Q[k], O[k]): break
            a_, b_ = Q[k].copy(), Q[col[j + 1]]; f = 0
            while f < .9 and blocked(bc, a_.lerp(b_, f), O[k]): f += .05
            Q[k] = a_.lerp(b_, f); n += 1
    return n
print('collar cut', {t: cut(t) for t in TOPS})
# ---------- mesh: mirror at x=0, binding lip on every open edge ----------
def mirror(keys_pos):
    pass
vid = {}; verts = []
for k in KEYS:
    vid[(k, 1)] = len(verts); verts.append(k)
EPS = 1e-4
on_mid = {k for k in KEYS if abs(G[k].x) < EPS}
for k in KEYS:
    vid[(k, -1)] = vid[(k, 1)] if k in on_mid else None
for k in KEYS:
    if vid[(k, -1)] is None: vid[(k, -1)] = len(verts); verts.append(k)
faces = []
for q in QUADS:
    faces.append([vid[(k, 1)] for k in q]); faces.append([vid[(k, -1)] for k in reversed(q)])
SIDE = [1 if i < len(KEYS) else -1 for i in range(len(verts))]
def pos(t, i):
    p = P[t][verts[i]].copy(); p.x *= SIDE[i]; return p
def org(i):
    p = O[verts[i]].copy(); p.x *= SIDE[i]; return p
from collections import Counter
ec = Counter()
for f in faces:
    for a in range(len(f)): ec[tuple(sorted((f[a], f[(a+1) % len(f)])))] += 1
bedges = []  # keep the face's winding so the lip faces the same way
for f in faces:
    for a in range(len(f)):
        e = (f[a], f[(a+1) % len(f)])
        if ec[tuple(sorted(e))] == 1: bedges.append(e)
bverts = sorted({v for e in bedges for v in e})
NV = len(verts); lip = {v: NV + n for n, v in enumerate(bverts)}
nbody = len(faces)
for a, b in bedges: faces.append([b, a, lip[a], lip[b]])
def allpos(t):
    out = [pos(t, i) for i in range(NV)]
    for v in bverts:
        p = out[v]; o = org(v); out.append(p + (o - p).normalized() * LIP)
    return out
me = bpy.data.meshes.new('Vest_base'); me.from_pydata([tuple(p) for p in allpos('longsleeve')], [], faces); me.update()
ob = bpy.data.objects.new('Vest_base', me); sc.collection.objects.link(ob)
for name, col in (('vest', (0.36, 0.29, 0.20, 1)), ('vest_trim', (0.17, 0.13, 0.09, 1))):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True
    bsdf = m.node_tree.nodes.get('Principled BSDF'); bsdf.inputs['Base Color'].default_value = col; bsdf.inputs['Roughness'].default_value = 1
    m.use_backface_culling = False; me.materials.append(m)
for n, p in enumerate(me.polygons): p.material_index = 0 if n < nbody else 1
for p in me.polygons: p.use_smooth = True
# lip vertices flagged (clip fix leaves them to follow their edge)
at = me.attributes.new('lip', 'INT', 'POINT')
for v in range(len(me.vertices)): at.data[v].value = 1 if v >= NV else 0
ob.shape_key_add(name='Basis')
for t in TOPS:
    kb = ob.shape_key_add(name='Fit_' + t, from_mix=False)
    for d, p in zip(kb.data, allpos(t)): d.co = p
# weights from the fitted long sleeve. The vest's sides must move exactly like the shirt's sides (which follow the arm and
# shoulder 30-50% down to z 1.18, Cam: clipping / wings): transfer from a copy of the shirt with its sleeves cut off, so the
# armhole corners can't pick up a sleeve's full arm weight; the straps over the shoulders take theirs from the whole shirt.
src = bpy.data.objects['Top_longsleeve']
ob.parent = RIG
for g in src.vertex_groups: ob.vertex_groups.new(name=g.name)
def transfer(source):
    dt = ob.modifiers.new('dt', 'DATA_TRANSFER'); dt.object = source; dt.use_vert_data = True
    dt.data_types_verts = {'VGROUP_WEIGHTS'}; dt.vert_mapping = 'POLYINTERP_NEAREST'
    dt.layers_vgroup_select_src = 'ALL'; dt.layers_vgroup_select_dst = 'NAME'
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.modifier_apply(modifier='dt')
    return {v.index: {ob.vertex_groups[g.group].name: g.weight for g in v.groups} for v in me.vertices}
WFULL = transfer(src)
tor = src.copy(); tor.data = src.data.copy(); sc.collection.objects.link(tor)
import bmesh
gname = {g.index: g.name for g in tor.vertex_groups}
def armw(v):
    tot = sum(g.weight for g in v.groups) or 1
    return sum(g.weight for g in v.groups if gname[g.group].startswith(('upper_arm', 'forearm', 'hand'))) / tot
AW = [armw(v) for v in tor.data.vertices]
bm = bmesh.new(); bm.from_mesh(tor.data); bm.faces.ensure_lookup_table()
dead = [f for f in bm.faces if sum(AW[v.index] for v in f.verts) / len(f.verts) > .5 and abs(f.calc_center_median().x) > .19]
bmesh.ops.delete(bm, geom=dead, context='FACES'); bm.to_mesh(tor.data); bm.free()
for v in me.vertices:
    for g in list(v.groups): ob.vertex_groups[g.group].remove([v.index])
WTOR = transfer(tor)
bpy.data.objects.remove(tor)
src_of = {NV + n: v for n, v in enumerate(bverts)}   # a lip point takes its edge point's weights
def base(i): return src_of.get(i, i)
for v in me.vertices:
    for g in list(v.groups): ob.vertex_groups[g.group].remove([v.index])
    i = base(v.index); W = WFULL[i] if verts[i][0] == 's' else WTOR[i]
    for n, w in W.items():
        if w > 0: ob.vertex_groups[n].add([v.index], w, 'REPLACE')
gi = {g.index: g for g in ob.vertex_groups}
for v in me.vertices:
    gs = sorted(v.groups, key=lambda g: -g.weight)
    for g in gs[4:]: gi[g.group].remove([v.index])
    tot = sum(g.weight for g in gs[:4])
    for g in gs[:4]:
        if tot > 0: gi[g.group].add([v.index], g.weight / tot, 'REPLACE')
am = ob.modifiers.new('Armature', 'ARMATURE'); am.object = RIG
me.calc_loop_triangles(); print('VEST tris', len(me.loop_triangles), 'verts', len(me.vertices))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('saved', OUT)
