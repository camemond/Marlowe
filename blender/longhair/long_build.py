"""Marlowe long hair (15 Dec 2026, Cam: "create 5 different long hair models, be sure they work with hats and do not clip",
"triangle goal of about 800"). Builds one long cut as arrays: python3 -I long_build.py <all.pkl> <style> <level> <out.pkl>

all.pkl = every game mesh in the rest pose (dump_all.py: the export3d.py scene dumped as arrays).
Styles: shoulder (shoulder length, middle part, over the ears), swept (long, combed back behind the ears, down the back),
pony (pulled back into a low ponytail), bun (pulled back into a low bun), dreads (locs from the crown, to the shoulders).
Levels a / b / c: about 800 triangles and two lower versions.

How a cut is made: columns round the head (azimuth 0 = front, 90 = his left, 180 = back). Each column runs from the crown down
the scalp (a thin shell, thickness per style) to where the hair leaves the head, then hangs: the hang's inner side is the
outermost thing under it (head, ears, beards, the top with its collar or hood, both vests, the gaiter) plus a gap, draped
(hair falls straight, tucks in at most 24 degrees, tents over ledges). The same build is run once per top; each result is a
shape key Fit_<top> (basis = the plain long sleeve), plus Carrier (over a plate carrier's back plate).
Weights: head on the scalp, easing through neck onto the chest down the back; side hair stays on the head."""
import bpy, sys, pickle, math, numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
PKL, STY, LEV, OUT = sys.argv[-4:]
A = pickle.load(open(PKL, 'rb')); OB = A['obj']; BN = A['bones']
def tree(parts):
    vs = []; fs = []; n = 0
    for name, key in parts:
        if name not in OB: continue
        o = OB[name]; v = o['K'].get(key, o['V']) if key else o['V']
        vs.append(v); fs.append(o['T'] + n); n += len(v)
    vs = np.concatenate(vs); fs = np.concatenate(fs)
    return BVHTree.FromPolygons([V(p) for p in vs.tolist()], fs.tolist())
HEAD = tree([('Head', None)])
SCALP = tree([('Head', None)] + [(b, None) for b in OB if b.startswith('Beard_')])  # the shell lies over the beards where they meet the sideburns
HEADSET = tree([('Head', None), ('Face', None)] + [(b, None) for b in OB if b.startswith('Beard_')])
TOPS = dict(longsleeve=['Top_longsleeve'], tee=['Top_tee'], plain=['Top_plain'], collared=['Top_collared', 'Top_canvas_jacket'], flannel=['Top_flannel'],
            track=['Top_track', 'Top_padded_jacket'], hooded=['Top_hooded'], bomber=['Top_bomber'], leather=['Top_leather'], varsity=['Top_varsity'],
            puffer=['Top_puffer'], denim=['Top_denim'], hawaii=['Top_hawaii'])
OVER = ['Neck_gaiter']; VESTS = ['Vest_leather', 'Vest_worn']
CARR = [n for n in OB if n.endswith('_plate_carrier')]
def clothset(top, gear=()):
    k = 'Fit_' + top
    return tree([(n, None) for n in TOPS[top]] + [(n, k) for n in OVER] + [(n, k) for n in gear])
C = V((0, .005, 1.64)); AX = (0., .005)
sm = lambda x: (lambda y: y * y * (3 - 2 * y))(min(1., max(0., x)))
fold = lambda a: (lambda b: 360 - b if b > 180 else b)(a % 360)
ip = lambda xs, ys: (lambda a: float(np.interp(a, xs, ys)))
def dirv(a, p):
    t, f = math.radians(a), math.radians(p); return V((math.sin(f) * math.sin(t), -math.sin(f) * math.cos(t), math.cos(f)))
def hit(a, p):
    d = dirv(a, p); h = SCALP.ray_cast(C + d * .4, -d, .6); return (h[0], h[1], d)
def polar_for_z(a, zt, lo=5, hi=150):
    for _ in range(30):
        m = (lo + hi) / 2; l = hit(a, m)[0]
        if l is None or l.z < zt: hi = m
        else: lo = m
    return (lo + hi) / 2
def cyl(a, r, z):
    t = math.radians(a); return V((AX[0] + r * math.sin(t), AX[1] - r * math.cos(t), z))
def rad(t, a, z, r0=.24):
    """outermost surface of a tree along the level line at azimuth a (0 when there is none)"""
    d = V((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0)); o = V((AX[0], AX[1], z)); h = t.ray_cast(o + d * r0, -d, r0)
    return (h[0] - o).length if h[0] else 0.
# the approved hairline (blender/story/hair.py HAIRLINE_REF with its defaults)
REFA = [0, 26, 34, 38, 42, 47, 52, 56, 60, 63, 66, 68, 69.5, 72, 74.4]; REFZ = [1.713, 1.712, 1.709, 1.711, 1.713, 1.711, 1.704, 1.695, 1.683, 1.672, 1.66, 1.651, 1.646, 1.645, 1.646]
def EARLINE(a):
    u = (a - 96) / 22.5; return 1.615 + (1.674 - 1.615) * math.sqrt(max(0., 1 - u * u))
def HAIRLINE(a):
    if a <= 74.4: return float(np.interp(a, REFA, REFZ))
    if a <= 117: return max(EARLINE(a), 1.646) if a <= 96 else EARLINE(a)
    return float(np.interp(a, [117, 125, 140, 155, 168, 180], [EARLINE(117), 1.612, 1.588, 1.572, 1.563, 1.56]))
GAP = .008; BASE = .0015; SLIN = .45; SLOUT = 1.2
def radm(t, a, z, da, r0=.24):
    return max(rad(t, a + q * da, z, r0) for q in (-1., -.5, 0., .5, 1.)) if da else rad(t, a, z, r0)
def drape(cs, a, ztop, zbot, r0=.24, start=None, da=0., hg=.004):
    """inner radius of hanging hair at azimuth a for heights ztop..zbot (every 4 mm): outside the head by 2 mm and the cloth by GAP,
    never turning in faster than SLIN or out faster than SLOUT"""
    zs = np.arange(ztop, zbot - .0041, -.004); req = []
    for z in zs:
        rh = radm(HEADSET, a, z, da, r0); rc = radm(cs, a, z, da, r0) if cs else 0.
        req.append(max(rh + hg if rh else 0., rc + GAP if rc else 0.))
    r = list(req)
    if start is not None: r[0] = max(r[0], start)
    for i in range(1, len(r)): r[i] = max(r[i], r[i - 1] - SLIN * .004)
    for i in range(len(r) - 2, -1, -1): r[i] = max(r[i], r[i + 1] - SLOUT * .004)
    return lambda z: float(np.interp(-z, -zs, r))
def fitrows(R, ztop, zs):
    """radii for rows at heights zs so that the straight lines between rows (from the top at ztop down) stay outside the draped curve R"""
    hs = [ztop] + list(zs); r = [R(z) for z in hs]
    for _ in range(8):
        for k in range(len(hs) - 1):
            worst = 0.
            for q in range(1, 8):
                t = q / 8; z = hs[k] + (hs[k + 1] - hs[k]) * t; worst = max(worst, R(z) - (r[k] + (r[k + 1] - r[k]) * t))
            if worst > 1e-4:
                if k > 0: r[k] += worst
                r[k + 1] += worst
    return r[1:]
def cloth_top(cs, a, r, z0=1.62):
    """height of the cloth straight below a point (0 if none)"""
    if not cs: return 0.
    p = cyl(a, r, z0); h = cs.ray_cast(p, V((0, 0, -1)), .4); return h[0].z if h[0] else 0.

# ---------------------------------------------------------------- styles
LV = 'abc'.index(LEV)
COLS_COVER = [[0, 12, 24, 34, 43, 52, 62, 74, 86, 98, 110, 122, 134, 146, 158, 169, 180], [0, 14, 27, 38, 48, 60, 75, 92, 110, 128, 146, 163, 180], [0, 16, 30, 42, 56, 75, 100, 125, 152, 180]][LV]
COLS_TUCK = [[0, 15, 28, 40, 50, 58, 66, 74.4, 85, 96, 107, 117, 124, 131, 139, 148, 158, 169, 180], [0, 20, 38, 52, 60, 74.4, 96, 117, 126, 137, 150, 165, 180], [0, 22, 42, 58, 74.4, 96, 117, 128, 142, 160, 180]][LV]
S = dict(name=STY, tie=None)
if STY in ('shoulder', 'dreads'):
    DR = STY == 'dreads'
    S['cols'] = COLS_COVER if not DR else [[0, 20, 40, 60, 80, 96, 112, 135, 158, 180], [0, 24, 48, 72, 96, 120, 150, 180], [0, 30, 56, 80, 104, 140, 180]][LV]
    S['rc'] = ([5, 5, 4] if not DR else [3, 3, 2])[LV]
    S['zexit'] = lambda a: HAIRLINE(a) if a <= 30 else float(np.interp(a, [30, 48, 60, 130, 180], [HAIRLINE(30), 1.700, 1.692, 1.688, 1.672]))
    S['ztip'] = (lambda a: None if a <= 30 else float(np.interp(a, [30, 38, 48, 60, 75, 128, 150, 180], [1.705, 1.655, 1.575, 1.512, 1.500, 1.495, 1.472, 1.462]))) if not DR else \
                (lambda a: None if a <= 30 else float(np.interp(a, [30, 40, 60, 180], [1.705, 1.64, 1.56, 1.54])))
    S['nh'] = lambda a: 0 if a <= 30 else ([5, 4, 3][LV] if not DR else [2, 2, 1][LV])
    S['zin'] = lambda a: float(np.interp(a, [40, 110, 150, 180], [1.640, 1.640, 1.605, 1.600]))
    if DR: S['T'] = lambda a, u, l: .006; S['th'] = lambda a, t: .006 * (1 - .5 * t)
    else:
        def T(a, u, l):
            t = .012 + .005 * sm(u / .7)
            g = math.exp(-(l.x / .011) ** 2) * sm((.035 - l.y) / .03)  # the middle part: a groove from the front back to the crown
            t *= 1 - .62 * g
            if a <= 30: t *= .55 + .45 * sm((1 - u) / .5)  # thinner where it meets the forehead
            return t
        S['T'] = T; S['th'] = lambda a, t: .017 * (1 - .45 * t * t)
    S['headw'] = lambda a: 0.  # (side hair once rode the head bone alone; it now follows the skin beside it like the rest)
elif STY in ('swept', 'pony', 'bun'):
    S['cols'] = COLS_TUCK; S['rc'] = [6, 5, 4][LV] if STY == 'swept' else [6, 5, 4][LV]
    HANG = STY == 'swept'
    S['zexit'] = lambda a: HAIRLINE(a) if (a < 122 or not HANG) else float(np.interp(a, [122, 137, 180], [HAIRLINE(122), 1.655, 1.655]))
    S['ztip'] = (lambda a: None if a < 122 else float(np.interp(a, [122, 128, 137, 146, 156, 168, 180], [1.60, 1.57, 1.49, 1.415, 1.365, 1.342, 1.335]))) if HANG else (lambda a: None)
    S['nh'] = (lambda a: 0 if a < 122 else [6, 5, 4][LV]) if HANG else (lambda a: 0)
    S['zin'] = lambda a: 1.60
    def T(a, u, l):
        if STY == 'swept':
            top = .0135; edge = float(np.interp(a, [0, 40, 52, 60, 120, 126, 137], [.019, .017, .009, .005, .005, .010, .014]))
            t = top + (edge - top) * sm((u - .45) / .55)
            if a < 50: t *= 1 + .18 * math.exp(-((u - .8) / .15) ** 2)  # lift just behind the front, where it rolls back off the forehead
            return t
        top = .0075; edge = float(np.interp(a, [0, 40, 52, 60, 180], [.010, .009, .006, .004, .004]))
        return top + (edge - top) * sm((u - .5) / .5)
    S['T'] = T; S['th'] = lambda a, t: .016 * (1 - .5 * t * t)
    S['headw'] = lambda a: 0.
else: raise SystemExit('style?')
FA = S['cols']; AZ = FA + [360 - f for f in reversed(FA[1:-1])]; NA = len(AZ); RC = S['rc']
DA = [min(12., max((AZ[(i + 1) % NA] - AZ[i]) % 360, (AZ[i] - AZ[i - 1]) % 360) * .5) for i in range(NA)]

# ---------------------------------------------------------------- build (run once per cloth set; same topology every time)
class B:
    def __init__(s): s.P = []; s.F = []; s.tag = []; s.mat = []
    def v(s, p, kind, a=0., hw=None): s.P.append(tuple(p)); s.tag.append((kind, a, -1. if hw is None else hw)); return len(s.P) - 1
    def f(s, ids, m=0):
        ids = [i for k, i in enumerate(ids) if i != ids[k - 1]]
        if len(set(ids)) >= 3: s.F.append(tuple(ids)); s.mat.append(m)
def zipper(b, ca, cb):
    """faces between two columns' profiles (lists of vertex ids from the scalp shell's edge round the tip and back up to the head)"""
    i = j = 0; na, nb = len(ca) - 1, len(cb) - 1
    while i < na or j < nb:
        if i < na and j < nb and na == nb: b.f([ca[i], ca[i + 1], cb[j + 1], cb[j]]); i += 1; j += 1; continue
        ta = (i + 1) / na if na and i < na else 9.; tb = (j + 1) / nb if nb and j < nb else 9.
        if ta <= tb: b.f([ca[i], ca[i + 1], cb[j]]); i += 1
        else: b.f([ca[i], cb[j + 1], cb[j]]); j += 1
def ring_tube(b, rings, kind, m=0, cap0=True, cap1=True, a=180.):
    """a tube through rings of points (each a list of positions, same count), closed with a point at each capped end"""
    ids = [[b.v(p, kind, a) for p in r] for r in rings]; n = len(rings[0])
    for k in range(len(ids) - 1):
        for i in range(n):
            j = (i + 1) % n; b.f([ids[k][i], ids[k][j], ids[k + 1][j], ids[k + 1][i]], m)
    for rg, on, flip in ((ids[0], cap0, True), (ids[-1], cap1, False)):
        if not on: continue
        c = b.v(tuple(np.mean([b.P[i] for i in rg], axis=0)), kind, a)
        for i in range(n):
            j = (i + 1) % n; b.f([c, rg[j], rg[i]] if flip else [c, rg[i], rg[j]], m)
    return ids
def build(cs, cst=None, css=None):
    css = css or cs  # css: the cloth side hair (not the back) drapes over: gear worn over the top only sets how high side tips sit
    cst = cst or cs  # cst: what side tips must stay above (the top with every vest and carrier strap on it, so tips never change with gear)
    """design: the basis build's per-column tip heights (topology and row counts come from the style, not from the cloth)"""
    b = B(); l0, n0, d0 = hit(0, 0)
    Tp = S['T'](0, 0, l0); pole = b.v(l0 + d0 * (BASE + Tp), 'cap', 0.)
    chains = []; tips = {}; cols = []
    for ci, a in enumerate(AZ):
        f = fold(a); ze = S['zexit'](f); pb = polar_for_z(a, ze); col = []
        for j in range(1, RC + 1):
            u = j / RC; l, n, d = hit(a, pb * u); off = d / max(d.dot(n), .45)
            col.append(b.v(l + off * (BASE + S['T'](f, u, l)), 'cap', a))
        cols.append(col)
        nh = S['nh'](f); zt = S['ztip'](f)
        le, ne, de = hit(a, pb)
        if nh == 0:  # the shell ends here: a turned edge down onto the scalp just past the hairline
            l2, n2, d2 = hit(a, pb + 2.0); chains.append([col[-1], b.v(l2 + d2 / max(d2.dot(n2), .45) * .0006, 'edge', a)]); continue
        hw = S['headw'](f); Te = S['T'](f, 1., le); rex = math.hypot(le.x - AX[0], le.y - AX[1])
        # the tip stays clear of the cloth below it (side hair over the shoulders)
        if cs and f < 140:
            R0 = drape(css, a, ze, zt, da=DA[ci])(zt); ct = max(cloth_top(cst, a + q, R0 + x) for x in (0., .009, .018) for q in (-DA[ci], 0., DA[ci])); zt = max(zt, ct + .016) if ct else zt
        R = drape(cs if f >= 140 else css, a, ze, zt - (.01 if f >= 140 else 0.), start=rex + .002, da=DA[ci], hg=.004 + .004 * (1 - hw))
        zin = S['zin'](f); zs = [ze + (zt - ze) * (k / nh) for k in range(1, nh + 1)]
        zd = [ze + (S['ztip'](f) - ze) * (k / nh) for k in range(1, nh + 1)]  # design heights decide which rows have an inner side
        outer = []; inner = []; rr = fitrows(R, ze, zs)
        for k, z in enumerate(zs[:-1]):
            t = (k + 1) / nh; outer.append(b.v(cyl(a, rr[k] + S['th'](f, t), z), 'out', a, hw))
            if zd[k] < zin: inner.append(b.v(cyl(a, rr[k], z), 'in', a, hw))
        tip = b.v(cyl(a, rr[-1] + .004, zs[-1]), 'tip', a, hw)
        zt2 = min(ze - .004, zin + .012); rh = rad(HEAD, a, zt2)
        end = b.v(cyl(a, (rh or rex) + .0008, zt2), 'edge', a)
        chains.append([col[-1]] + outer + [tip] + inner[::-1] + [end]); tips[ci] = zs[-1]
    for ci in range(NA):
        k = (ci + 1) % NA; b.f([pole, cols[ci][0], cols[k][0]])
        for j in range(RC - 1): b.f([cols[ci][j], cols[ci][j + 1], cols[k][j + 1], cols[k][j]])
        zipper(b, chains[ci], chains[k])
    if STY == 'pony':
        # tie at the back of the head, tail down the back: level slices, 8 round, wide and flat against the back
        za = 1.612; lt, nt, dt = hit(180, polar_for_z(180, za)); NS = [10, 8, 6][LV]
        rows = [(1.620, .016, .018), (1.590, .027, .032), (1.545, .033, .038), (1.49, .034, .038), (1.44, .031, .034), (1.40, .024, .027), (1.372, .014, .016)]
        if LV: rows = [rows[0], rows[1], rows[2], rows[4], rows[6]] if LV == 1 else [rows[0], rows[1], rows[3], rows[6]]
        Rs = {}
        def Rin(a, z):
            if a not in Rs: Rs[a] = drape(cs, a, 1.63, 1.33, da=5., hg=.006)
            return Rs[a](z)
        rings = []
        for z, w, th in rows:
            rg = []
            for i in range(NS):
                ph = 2 * math.pi * (i + .5) / NS; x = w * math.cos(ph); a = 180 - math.degrees(math.atan2(x, .115)); a = round(a, 3)
                rg.append(cyl(a, max(Rin(a, z), rad(HEAD, a, z) + .001) + .0005 + th * .5 * (1 + math.sin(ph)), z + .012 * math.sin(ph) * (z > 1.6)))
            rings.append(rg)
        ids = ring_tube(b, rings, 'tail', cap0=True, cap1=False)
        tp = b.v(cyl(180, Rin(180, 1.345) + .008, 1.345), 'tail', 180.)
        for i in range(NS): b.f([ids[-1][i], ids[-1][(i + 1) % NS], tp])
        # the tie: a dark band round the top of the tail
        tr = []
        for z, k in ((1.609, 1.2), (1.595, 1.15)):
            w, th = float(np.interp(z, [1.590, 1.620], [.027, .016])), float(np.interp(z, [1.590, 1.620], [.032, .018])); rg = []
            for i in range(NS):
                ph = 2 * math.pi * (i + .5) / NS; x = w * k * math.cos(ph); a = round(180 - math.degrees(math.atan2(x, .115)), 3)
                rg.append(cyl(a, max(Rin(a, z), rad(HEAD, a, z) + .001) + .0005 + th * .5 + th * .5 * k * math.sin(ph), z + .012 * math.sin(ph)))
            tr.append(rg)
        ring_tube(b, tr, 'tie', m=1, cap0=True, cap1=True)
    if STY == 'bun':
        zc = 1.624; lt, nt, dt = hit(180, polar_for_z(180, zc)); n = V((0, 1, 0)); cen = lt + n * .022
        rx, ry, rz = .037, .030, .029; NS, NR = [10, 8, 6][LV], [4, 3, 3][LV]; rings = []
        for k in range(1, NR + 1):
            th = math.pi * k / (NR + 1); rings.append([cen + V((rx * math.sin(th) * math.cos(2 * math.pi * i / NS), ry * math.cos(th) * -1 + 0, rz * math.sin(th) * math.sin(2 * math.pi * i / NS))) for i in range(NS)])
        # rings run from the head side (th small: y toward the head) to the far side
        rings = [[V((p.x, cen.y - (p.y - cen.y), p.z)) for p in rg] for rg in rings][::-1]
        ids = ring_tube(b, rings[::-1], 'bun', cap0=False, cap1=False)
        far = b.v(cen + n * ry, 'bun', 180.); near = b.v(cen - n * ry * .6, 'bun', 180.)
        for i in range(NS):
            j = (i + 1) % NS; b.f([far, ids[-1][i], ids[-1][j]]); b.f([near, ids[0][j], ids[0][i]])
        tr = [[cen - n * (ry * .62) + V((.022 * math.cos(2 * math.pi * i / NS), y, .019 * math.sin(2 * math.pi * i / NS))) for i in range(NS)] for y in (-.004, .006)]
        ring_tube(b, tr, 'tie', m=1, cap0=False, cap1=False)
        for i, (kd_, _a, _h) in enumerate(b.tag):  # nothing of the bun or its band goes under the scalp
            if kd_ in ('bun', 'tie'):
                p = V(b.P[i]); d = (p - C); r = d.length; d /= r; h = HEAD.ray_cast(C + d * .4, -d, .6)
                if h[0] and r < (h[0] - C).length + .004: b.P[i] = tuple(C + d * ((h[0] - C).length + .004))
    if STY == 'dreads':
        # crown cap (Cam, 15 Dec: "there's a hole in the top of his hair ... just put a flat circle over it"): a disc over the crown at the
        # height of the locs' roots, reaching out under the first ring of every loc, so no scalp shows between them
        NC = [16, 12, 10][LV]; rl0 = [.0165, .018, .020][LV]; off0 = BASE + .004 + rl0 * 1.08 + rl0 * .55
        l0, n0, d0 = hit(0, 0); ctr = b.v(l0 + d0 * off0, 'cap', 0.); rim = []
        for k in range(NC):
            a = 360 * k / NC; pb = polar_for_z(a, float(np.interp(fold(a), [0, 30, 60, 130, 180], [HAIRLINE(0) + .004, HAIRLINE(30) + .002, 1.692, 1.688, 1.672])))
            l, n, d = hit(a, pb * .40); rim.append(b.v(l + d / max(d.dot(n), .45) * off0, 'cap', a))
        for k in range(NC): b.f([ctr, rim[k], rim[(k + 1) % NC]])
        rng = np.random.default_rng(5); NL = [17, 15, 12][LV]; SD = 3; rl = [.0165, .018, .020][LV]
        Rs = {}
        for k in range(NL):
            a = (360 * (k + .5) / NL + float(rng.uniform(-4, 4))) % 360; f = fold(a); a = round(a, 3)
            ze = float(np.interp(f, [0, 30, 60, 130, 180], [HAIRLINE(0) + .004, HAIRLINE(30) + .002, 1.692, 1.688, 1.672])); pb = polar_for_z(a, ze)
            zt = float(np.interp(f, [0, 28, 45, 62, 120, 150, 180], [1.69, 1.675, 1.56, 1.505, 1.498, 1.46, 1.43])) + float(rng.uniform(-.012, .012))
            hw = S['headw'](f); path = []
            for u in ([.30, .66, 1.] if LV < 2 else [.36, .72, 1.]):  # three rings over the scalp, so the straight pieces between them clear the skull
                l, n, d = hit(a, pb * u); off = d / max(d.dot(n), .45); path.append((l + off * (BASE + .004 + rl * 1.08), 'cap', None))
            if f > 26:
                if cs and f < 140:
                    R0 = drape(css, a, ze, zt, da=5.)(zt); ct = max(cloth_top(cst, a + q, R0 + x) for x in (.004, .015, .03) for q in (-6., 0., 6.)); zt = max(zt, ct + .02) if ct else zt
                le = hit(a, pb)[0]; R = drape(cs if f >= 140 else css, a, ze, zt - (.01 if f >= 140 else 0.), start=math.hypot(le.x - AX[0], le.y - AX[1]) + .002, da=5.)
                nseg = [3, 2, 2][LV]
                for q in range(1, nseg + 1):
                    z = ze + (zt - ze) * q / nseg; path.append((cyl(a, R(z) + .006 + rl * (1.05 - .2 * q / nseg), z), 'loc', hw))
            else:  # short locs over the forehead: they end at the hairline
                l, n, d = hit(a, pb + 6); path.append((l + d / max(d.dot(n), .45) * (rl * 1.0), 'cap', None))
            rings = []; N = len(path); kinds = []
            for q, (p, kd, h_) in enumerate(path):
                tg = (path[min(q + 1, N - 1)][0] - path[max(q - 1, 0)][0]).normalized(); out = V((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
                e1 = tg.cross(out); e1 = e1.normalized() if e1.length > 1e-6 else V((1, 0, 0)); e2 = e1.cross(tg).normalized()
                r = rl * (1. if q < N - 1 else .72); rings.append([p + (e1 * math.cos(2 * math.pi * i / SD + .5) + e2 * math.sin(2 * math.pi * i / SD + .5)) * r for i in range(SD)]); kinds.append((kd, h_))
            i0 = len(b.P); ids = ring_tube(b, rings, 'loc', cap0=True, cap1=True, a=a)
            for q, rg in enumerate(ids):
                for i in rg: b.tag[i] = (kinds[q][0] if kinds[q][0] == 'cap' else 'loc', a, -1. if kinds[q][1] is None else kinds[q][1])
            b.tag[len(b.P) - 2] = ('cap', a, -1.); b.tag[len(b.P) - 1] = (kinds[-1][0] if kinds[-1][0] == 'cap' else 'loc', a, -1. if kinds[-1][1] is None else kinds[-1][1])
    return b

ALLG = VESTS + CARR
basis = build(clothset('longsleeve'), clothset('longsleeve', ALLG)); P0 = np.array(basis.P, np.float64); kinds = [t[0] for t in basis.tag]
# the shell must not cut the head or ears between its points: lift the shell points of any shell face that does (rest pose; both are on the head bone)
FT = [f for f in basis.F]; capv = np.array([k == 'cap' for k in kinds]); edge = np.array([k == 'edge' for k in kinds]); lift = np.zeros(len(P0))
HV = OB['Head']
HB = BVHTree.FromPolygons([V(p) for p in HV['V'].tolist()], HV['T'].tolist())
for it in range(10):
    P = P0 + lift[:, None] * np.array([(V(p) - C).normalized() for p in P0.tolist()])
    tris = [(f[0], f[k], f[k + 1]) for f in FT if not any(edge[i] for i in f) for k in range(1, len(f) - 1)]
    pr = BVHTree.FromPolygons(P.tolist(), tris).overlap(HB)
    hitv = {i for a, _ in pr for i in tris[a] if capv[i]}
    if not hitv: break
    for i in hitv: lift[i] += .0015
print('shell lift', int((lift > 0).sum()), 'points, most %.1f mm' % (lift.max() * 1000), 'passes', it)
def finish(b):
    P = np.array(b.P, np.float64); return P + lift[:, None] * np.array([(V(p) - C).normalized() for p in P0.tolist()])
P0 = finish(basis); keys = {}
RD = np.array([[p[0] - AX[0], p[1] - AX[1]] for p in P0.tolist()]); RD /= np.maximum(np.linalg.norm(RD, axis=1, keepdims=True), 1e-9)
GEAR = dict(Vest=VESTS, Carrier=CARR); gmax = {g: [np.zeros(len(P0)), np.zeros(len(P0))] for g in GEAR}
for top in TOPS:
    tipset = clothset(top, ALLG if top != 'hawaii' else ()); bt = build(clothset(top), tipset); assert bt.F == basis.F and len(bt.P) == len(basis.P), top
    Pt = finish(bt)
    if top != 'longsleeve' and np.abs(Pt - P0).max() > 2e-4: keys['Fit_' + top] = Pt.astype(np.float32)
    if top == 'hawaii': continue
    for g, names in GEAR.items():  # worn over the top: how much further out (and, for side tips, up) the hair has to sit; the most over all tops
        Pg = finish(build(clothset(top, names), tipset, clothset(top))); d = Pg - Pt
        gmax[g][0] = np.maximum(gmax[g][0], (d[:, :2] * RD).sum(1))
for g in GEAR:
    if gmax[g][0].max() > 5e-4 or gmax[g][1].max() > 5e-4:
        K = P0.copy(); K[:, :2] += RD * gmax[g][0][:, None]; K[:, 2] += gmax[g][1]; keys[g] = K.astype(np.float32)
# weights: the scalp shell on the head; hanging hair like the skin right under it (head, neck) easing onto the cloth of the back (chest)
from mathutils.kdtree import KDTree
W = np.zeros((len(P0), len(BN)), np.float32); hi = BN.index('head')
def kdof(o):
    kd = KDTree(len(o['V']))
    for i, p in enumerate(o['V'].tolist()): kd.insert(p, i)
    kd.balance(); return kd
LS = OB['Top_longsleeve']; kdc = kdof(LS); kdh = kdof(HV)
keepc = [BN.index(n) for n in ('chest', 'spine', 'neck')]; keeph = [BN.index(n) for n in ('head', 'neck', 'chest')]
def near_w(o, kd, p, keep):
    cw = np.zeros(len(BN), np.float32)
    for _, j, _d in kd.find_n(p, 3):
        for q in keep: cw[q] += o['W'][j, q]
    return cw / cw.sum() if cw.sum() > 1e-6 else None
HD = np.array([1. if q == hi else 0. for q in range(len(BN))], np.float32)
def skin_w(p, a=None, z=None):
    """weights of the head/neck skin right under a hair point (so the hair moves exactly as the skin it lies on)"""
    if a is not None:
        rh = rad(HEAD, a, z); p = cyl(a, rh, z) if rh else p
    w = near_w(HV, kdh, V(p), keeph); return HD if w is None else w
bunw = None
for i, (p, (kind, a, hw)) in enumerate(zip(P0.tolist(), basis.tag)):
    z = p[2]
    if kind in ('cap', 'edge', 'bun') or (kind == 'tie' and STY == 'bun') or (hw < 0 and kind not in ('tail', 'tie')):
        d = (V(p) - C).normalized(); h = HEAD.ray_cast(C + d * .4, -d, .6); W[i] = skin_w(h[0] if h[0] else p); continue
    if kind in ('tail', 'tie'): hw = 0.
    ws = skin_w(p, a, z); wc = near_w(LS, kdc, p, keepc)
    if wc is None: wc = np.zeros(len(BN), np.float32); wc[BN.index('chest')] = 1
    t = sm((z - 1.44) / .10)                      # skin-like from the base of the neck up, cloth-like on the back
    w = ws * t + wc * (1 - t)
    if hw > 0:                                    # side hair hangs from above the ear: it turns with the head
        we = skin_w(cyl(a, .09, 1.69)); w = w * (1 - hw) + we * hw
    W[i] = w
idx = np.argsort(-W, axis=1)[:, 4:]; np.put_along_axis(W, idx, 0, axis=1); W /= W.sum(1, keepdims=True)
tris = sum(len(f) - 2 for f in basis.F)
pickle.dump(dict(name='Hair_' + STY, V=P0.astype(np.float32), K=keys, F=basis.F, mat=basis.mat, W=W, tag=basis.tag, bones=BN, style=STY, level=LEV, tris=tris), open(OUT, 'wb'))
print('LONG', STY, LEV, 'verts', len(P0), 'tris', tris, 'keys', sorted(keys))
