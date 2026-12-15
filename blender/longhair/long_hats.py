"""Long hair under hats: python3 -I long_hats.py <hair.pkl>   adds shape keys Hat_snap / Hat_beanie / Hat_bucket / Hat_mail / Hat_visor.
Cam's rule (13 Dec): a hat removes hair only where it touches. Step 1 is the game's own rule (blender/thrift_hats/cap_hair.py cut_key):
a hair point whose line from the middle of the head passes through the hat and sticks out past it is pulled in to just inside
the hat (never deeper than 4 mm under the scalp). Step 2 (long hair is thick, so step 1 alone leaves faces crossing the hat's rim):
while any hair face still cuts the hat (bill and brim included), its points are drawn 3 mm closer to the scalp; repeat until none do.
Step 3: every animation frame, with the hair's Fit_ key for a few tops, hat against hair; hits are drawn in the same way, as deep as
22 mm under the scalp (the head's skin bends with the neck right up to the crown and the hair follows the skin, but hats are rigid on
the head bone, so in big head turns a hat's rim slides over the hair next to it).
'gone' (saved per key) lists the points that ended under the scalp: export makes the hair-coloured scalp patch from those."""
import bpy, sys, os, pickle, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import lbs
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
HP = [a for a in sys.argv[1:] if a.endswith('.pkl')][0]
H = pickle.load(open(HP, 'rb')); OB = lbs.OB; CC = V((0, 0, 1.66))
HT = np.array([(f[0], f[k], f[k + 1]) for f in H['F'] for k in range(1, len(f) - 1)], np.int32)
HV = OB['Head']; THD = BVHTree.FromPolygons([V(p) for p in HV['V'].tolist()], HV['T'].tolist())
def hat_tree(o, bill):
    v = o['V']; t = o['T']
    if bill:
        c = v[t].mean(1); keep = ~((-c[:, 1] > .06) & (c[:, 2] < 1.676 - .22 * c[:, 1] + .006)); t = t[keep]
    return BVHTree.FromPolygons([V(p) for p in v.tolist()], t.tolist())
def scalp_r(d):
    h = THD.ray_cast(CC + d * .4, -d, .5); return (h[0] - CC).length if h[0] else None
def allposed(W, v, frs):
    out = np.zeros((len(frs), len(v), 3)); M = lbs.PM[frs]
    for b in np.nonzero(W.any(0))[0]:
        out += W[None, :, b:b + 1] * (np.einsum('nj,fij->fni', v, M[:, b, :3, :3]) + M[:, b, None, :3, 3])
    return out
H['gone'] = {}; rep = []
STEP = int(os.environ.get('STEP', 2)); FRS = list(range(0, len(lbs.LAB), STEP))
for hat, bill in (('Hat_snap', True), ('Hat_beanie', False), ('Hat_bucket', False), ('Hat_mail', True), ('Hat_visor', True)):
    o = OB[hat]; THAT = hat_tree(o, bill); FULL = BVHTree.FromPolygons([V(p) for p in o['V'].tolist()], o['T'].tolist())
    P = H['V'].astype(np.float64).copy(); n1 = 0
    for i, p in enumerate(P.tolist()):
        p = V(p); d = p - CC; r = d.length
        if r < 1e-6: continue
        d /= r; hh = THAT.ray_cast(CC, d, 1.0)
        if not hh[0]: continue
        lim = (hh[0] - CC).length - .005; sr = scalp_r(d)
        if sr: lim = max(lim, sr - .004)
        if r > lim: P[i] = CC + d * lim; n1 += 1
    def draw(idx, deep=.004):
        m = 0
        for i in idx:
            p = V(P[i].tolist()); d = p - CC; r = d.length; d /= r; sr = scalp_r(d)
            if p.z < 1.50 or sr is None: continue
            nr = max(r - .003, sr - deep)
            if nr < r - 1e-6: P[i] = CC + d * nr; m += 1
        return m
    for it in range(40):  # rest pose: no hair face may cut the hat
        pr = BVHTree.FromPolygons(P.tolist(), HT.tolist()).overlap(FULL)
        if not pr: break
        if not draw({int(i) for a, _ in pr for i in HT[a]}): break
    rest_left = len(pr)
    # every frame: the hat is on the head bone, the hair's lower part is not
    left = 0
    for top in ('longsleeve', 'hooded', 'puffer', 'leather'):
        fk = 'Fit_' + top; base = (H['K'][fk] - H['V']) if fk in H['K'] else 0.
        hatp = allposed(o['W'], o['V'].astype(np.float64), FRS)
        for it in range(12):
            hp = allposed(H['W'], P + base, FRS); hv = set(); nf = 0
            for q in range(len(FRS)):
                pr = BVHTree.FromPolygons(hp[q].tolist(), HT.tolist()).overlap(BVHTree.FromPolygons(hatp[q].tolist(), o['T'].tolist()))
                if pr: nf += 1; hv |= {int(i) for a, _ in pr for i in HT[a]}
            if not nf or not draw(hv, .022): break
        left += nf
    H['K'][hat] = P.astype(np.float32)
    gone = []
    for i, p in enumerate(P.tolist()):
        if np.abs(P[i] - H['V'][i]).max() < 1e-5: continue
        p = V(p); d = (p - CC); r = d.length; sr = scalp_r(d / r)
        if sr and r < sr + .002: gone.append(i)
    H['gone'][hat] = gone
    rep.append('%s pulled %d (cut rule %d, under the scalp %d) rest clips %d, frame clips %d' % (hat, int((np.abs(P - H['V']).max(1) > 1e-5).sum()), n1, len(gone), rest_left, left))
pickle.dump(H, open(HP, 'wb'))
print('LONG HATS', H['name'], H.get('level')); print('\n'.join('  ' + r for r in rep))
