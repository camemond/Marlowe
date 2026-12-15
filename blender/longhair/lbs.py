"""Shared by the long hair checks: every game mesh as arrays (all.pkl), every animation frame's bone poses (poses.npz),
linear blend skinning in numpy. WORK = folder that holds all.pkl and poses.npz."""
import os, pickle, numpy as np
WORK = os.environ.get('HAIRWORK', '/home/claude/work/hair')
A = pickle.load(open(os.path.join(WORK, 'all.pkl'), 'rb')); OB = A['obj']; BN = A['bones']
_p = np.load(os.path.join(WORK, 'poses.npz')); PM = _p['M']; LAB = [str(x) for x in _p['lab']]; assert [str(x) for x in _p['bones']] == BN
FR = {l: i for i, l in enumerate(LAB)}
def rest(o, keys=()):
    """rest positions with shape keys added (names that the mesh doesn't have are skipped)"""
    v = o['V'].astype(np.float64).copy()
    for k in keys:
        if k and k in o['K']: v += o['K'][k] - o['V']
    return v
def skin(o, v, fi):
    M = PM[fi]; W = o['W']; nz = np.nonzero(W.any(0))[0]
    out = np.zeros_like(v)
    for b in nz:
        w = W[:, b:b + 1]; out += w * (v @ M[b][:3, :3].T + M[b][:3, 3])
    return out
def posed(name, fi, keys=(), o=None):
    o = o or OB[name]; return skin(o, rest(o, keys), fi)
TOPS = dict(longsleeve=['Top_longsleeve'], tee=['Top_tee'], plain=['Top_plain'], collared=['Top_collared'], flannel=['Top_flannel'], track=['Top_track'], hooded=['Top_hooded'],
            bomber=['Top_bomber'], leather=['Top_leather'], varsity=['Top_varsity'], puffer=['Top_puffer'], denim=['Top_denim'], hawaii=['Top_hawaii'])
