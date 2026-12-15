"""Long hair clip check: python3 -I clip_long.py <hair.pkl> [out.pkl]   (env FIX=1 pushes the hair out and saves; STEP=n every n-th frame;
ONLY=top,top; QUIET=1). Every frame of every action the game exports (poses.npz, with the page's arm set): the hair, with the worn
top's Fit_ key, against that top, the head and body, both vests, the gaiter, both jackets, the hands, the beards, and (with the
Carrier key added) every plate carrier. A clip = a hair triangle passing through another mesh's triangle. Hair-to-head contact
along the hair's own turned edge on the scalp is not counted."""
import bpy, sys, os, pickle, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import lbs
from mathutils.bvhtree import BVHTree
args = [a for a in sys.argv[1:] if a.endswith('.pkl')]; HP = args[0]; OUTP = args[1] if len(args) > 1 else HP
FIX = int(os.environ.get('FIX', 0)); STEP = int(os.environ.get('STEP', 1)); ONLY = [x for x in os.environ.get('ONLY', '').split(',') if x]; PUSH = float(os.environ.get('PUSH', .003))
H = pickle.load(open(HP, 'rb')); OB = lbs.OB; BN = lbs.BN
HT = np.array([(f[0], f[k], f[k + 1]) for f in H['F'] for k in range(1, len(f) - 1)], np.int32)
kinds = np.array([t[0] for t in H['tag']]); faz = np.array([t[1] for t in H['tag']])
movable = ~np.isin(kinds, ['cap', 'edge', 'bun', 'tie']); edgev = kinds == 'edge'
noedge = ~edgev[HT].any(1)
FRS = list(range(0, len(lbs.LAB), STEP))
def allposed(o, v, frs):
    """posed positions for a list of frames: (frames, verts, 3)"""
    W = o['W']; out = np.zeros((len(frs), len(v), 3)); M = lbs.PM[frs]
    for b in np.nonzero(W.any(0))[0]:
        out += W[None, :, b:b + 1] * (np.einsum('nj,fij->fni', v, M[:, b, :3, :3]) + M[:, b, None, :3, 3])
    return out
def hair_rest(keys):
    v = H['V'].astype(np.float64).copy()
    for k in keys:
        if k in H['K']: v += H['K'][k] - H['V']
    return v
def bv(v, t): return BVHTree.FromPolygons(v.tolist(), t.tolist())
def near(o, keys, frs, pad=.03):
    """the other mesh posed, cut down to the triangles that ever come near the hair's box"""
    v = lbs.rest(o, keys); return allposed(o, v, frs), np.asarray(o['T'])
def test(hkeys, others, frs, tris=HT, label=''):
    """others: list of (name, keys, hair triangles mask or None). Returns {name: (frames with clips, pairs, worst frame, hair verts hit)}"""
    hp = allposed(dict(W=H['W']), hair_rest(hkeys), frs); res = {}
    lo = hp.min(1) - .01; hi = hp.max(1) + .01; L = []
    for name, keys, mask in others:
        if name not in OB: continue
        o = OB[name]; op, ot = near(o, keys, frs); L.append([name, op, ot, tris if mask is None else tris[mask], mask is None, 0, 0, (0, ''), {}])
    for q, fi in enumerate(frs):
        hb = {}
        for e in L:
            name, op, ot, ht = e[:4]; p = op[q]; inb = ((p >= lo[q]) & (p <= hi[q])).all(1); tm = inb[ot].any(1)
            if not tm.any(): continue
            if e[4] not in hb: hb[e[4]] = bv(hp[q], ht)
            pr = hb[e[4]].overlap(bv(p, ot[tm]))
            if pr:
                e[5] += 1; e[6] += len(pr)
                if len(pr) > e[7][0]: e[7] = (len(pr), lbs.LAB[fi])
                for a, _b in pr:
                    for i in ht[a]: e[8][int(i)] = e[8].get(int(i), 0) + 1
    for e in L:
        if e[5]: res[e[0]] = (e[5], e[6], e[7], e[8])
    return res
def body_parts(top):
    fk = 'Fit_' + top; L = [('Head', [fk], noedge), ('Face', [], None), ('Hands', [], None)]
    L += [(n, [], None) for n in lbs.TOPS[top]]
    if top == 'collared': L.append(('Top_canvas_jacket', [], None))
    if top == 'track': L.append(('Top_padded_jacket', [], None))
    if top != 'hawaii': L.append(('Neck_gaiter', [fk], None))
    return L
CARR = []
for n in sorted(x for x in OB if x.endswith('_plate_carrier')):  # tiers with the same shape (same points, same keys) are tested once
    if not any(OB[n]['V'].shape == OB[m]['V'].shape and np.abs(OB[n]['V'] - OB[m]['V']).max() < 1e-6 and all(np.abs(OB[n]['K'][k] - OB[m]['K'][k]).max() < 1e-6 for k in OB[n]['K']) for m in CARR): CARR.append(n)
MOVED = {}; MAXP = float(os.environ.get('MAXP', .03))
NB = {}
for f in H['F']:
    for k, i in enumerate(f): NB.setdefault(i, set()).update((f[k - 1], f[(k + 1) % len(f)]))
def push(key, hv, up=False):
    """move the hit hair points 3 mm out from the neck axis in this key (basis when key is None), their neighbours half as far"""
    tgt = H['V'] if key is None else H['K'].setdefault(key, H['V'].copy()); n = 0; mv = MOVED.setdefault(key, np.zeros(len(H['V'])))
    amt = {}
    for i in hv:
        amt[i] = PUSH
        for j in NB.get(i, ()): amt[j] = max(amt.get(j, 0.), PUSH * .5)
    for i, am in amt.items():
        if not movable[i] or mv[i] > MAXP: continue
        p = tgt[i]; d = np.array([p[0], p[1] - .005]); L = np.linalg.norm(d)
        if L < 1e-6: continue
        side = abs(((faz[i] + 180) % 360) - 180) < 140 and H['V'][i][2] > 1.47   # hair beside the neck, over the shoulders
        mv[i] += am; n += 1
        if side and key in ('Vest', 'Carrier'): p[2] += am; continue   # over a strap it only gets shorter
        p[0] += d[0] / L * am; p[1] += d[1] / L * am
        if side and kinds[i] in ('tip', 'loc'): p[2] += am * .5
    return n
CC = np.array([0, .005, 1.64])
def lift_shell(hv):
    """shell points (and the bun) whose faces cut the head in some frame: 1.5 mm further off the scalp, in the basis and every key alike"""
    n = 0
    for i in hv:
        if kinds[i] not in ('cap', 'bun', 'tie') or SHELL[i] > .012: continue
        d = H['V'][i] - CC; d = d / np.linalg.norm(d) * .0015; SHELL[i] += .0015; H['V'][i] += d; n += 1
        for K in H['K'].values(): K[i] += d
    return n
SHELL = np.zeros(len(H['V']))
if __name__ == '__main__':
    tops = [t for t in lbs.TOPS if not ONLY or t in ONLY]; total = 0; moved = 0; rep = []
    for top in tops:
        fk = 'Fit_' + top; key = fk if top != 'longsleeve' else None
        r = test([fk], body_parts(top), FRS)
        for n, (nf, npair, w, hv) in r.items():
            total += nf; rep.append('%-11s %-20s frames %3d pairs %4d worst %s' % (top, n, nf, npair, w[1]))
            if FIX and n == 'Head' and top == tops[0]: moved += lift_shell(hv)
            if FIX and n not in ('Hands', 'Face'): moved += push(key, hv)
        if top != 'hawaii':
            for g, names in (('Vest', ['Vest_leather', 'Vest_worn']), ('Carrier', CARR)):
                r = test([fk, g], [(n, [fk], None) for n in names], FRS)
                for n, (nf, npair, w, hv) in r.items():
                    total += nf; rep.append('%-11s %-20s frames %3d pairs %4d worst %s' % (top, n, nf, npair, w[1]))
                    if FIX: moved += push(g, hv)
    # beards (every frame, basis fit)
    r = test([], [(b, [], noedge) for b in OB if b.startswith('Beard_')], FRS)
    for n, (nf, npair, w, hv) in r.items(): total += nf; rep.append('%-11s %-20s frames %3d pairs %4d worst %s' % ('-', n, nf, npair, w[1]))
    if not os.environ.get('QUIET'): print('\n'.join(rep))
    print('LONG CLIP', H['name'], H.get('level'), 'none' if not total else '%d frame-hits' % total, ('moved %d' % moved) if FIX else '')
    if FIX and moved:
        # keys are stored as full positions: keep a pushed basis point pushed in every key too
        pickle.dump(H, open(OUTP, 'wb'))
