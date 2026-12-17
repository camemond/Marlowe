"""Draw the 3D map wider than the game's rules grid (17 Dec 2026, Cam: wider Main Street and north-south street, a 2-tile lane
beside the Kwik Stop). Spec in widen.json. widen(m, spec) returns a new map.json-style dict: extra copies of a road row/column are
added at each cut line, and everything on the far side moves outward as a whole. Nothing may cross a cut line except the brick park
gate, which moves as one piece by half the cut (so it stays centred on the wider street) with a fence tile added at each end.
check(m0, m1, spec) proves nothing was lost or resized and every game tile is still in place. Used by build.py."""
import copy
FENCE = {'ifence', 'fence', 'cfence'}

def off(v, cuts):                 # tile coordinate -> 3D tile coordinate
    d = 0
    for L, n, s in cuts:
        if s < 0 and v < L: d -= n
        if s > 0 and v >= L: d += n
    return v + d

def src(V, cuts, lo, hi):         # 3D tile -> game tile it shows (copies show the tile before their line)
    for v in range(lo, hi):
        if off(v, cuts) == V: return v
    for L, n, s in cuts:
        a = off(L - 1, cuts)
        if (s < 0 and a < V < a + n + 1) or (s > 0 and a < V <= a + n): return L - 1
    return None

def eoff(e, cuts, mid):           # edge coordinate: moves with the tile its segment's middle is on
    return e + off(int(mid // 1), cuts) - int(mid // 1)

def widen(m0, spec):
    C, R = [tuple(c) for c in spec['cols']], [tuple(c) for c in spec['rows']]
    m = copy.deepcopy(m0); x0, y0 = m0['x0'], m0['y0']; T, B = m0['tiles'], m0['blk']; H, W = len(T), len(T[0])
    nx0, ny0 = off(x0, C), off(y0, R); NW, NH = off(x0 + W - 1, C) - nx0 + 1, off(y0 + H - 1, R) - ny0 + 1
    sx = {X: src(X, C, x0, x0 + W) for X in range(nx0, nx0 + NW)}; sy = {Y: src(Y, R, y0, y0 + H) for Y in range(ny0, ny0 + NH)}
    dupx = {X for X in sx if off(sx[X], C) != X}; dupy = {Y for Y in sy if off(sy[Y], R) != Y}
    cell = set()
    for p in m0['props']:
        if p['t'] in FENCE or p['t'] == 'gate': continue
        for yy in range(int(p['y1']), int(p['y2']) + 1):
            for xx in range(int(p['x1']), int(p['x2']) + 1): cell.add((xx, yy))
    tiles, blk = [], []
    for Y in range(ny0, ny0 + NH):
        tr, br = [], ''
        for X in range(nx0, nx0 + NW):
            x, y = sx[X], sy[Y]; b = B[y - y0][x - x0]
            if (X in dupx or Y in dupy) and b == '#' and (x, y) in cell: b = '.'
            tr.append(T[y - y0][x - x0]); br += b
        tiles.append(tr); blk.append(br)
    m.update(tiles=tiles, x0=nx0, y0=ny0, w=NW, h=NH)
    blk = [list(r) for r in blk]; new = []; moved = []
    def crosses(a, b, cuts): return [c for c in cuts if a < c[0] <= b]
    for p in m['props']:
        cx, cy = crosses(p['x1'], p['x2'], C), crosses(p['y1'], p['y2'], R)
        if cx or cy:
            assert p['t'] == 'gate' and not cy and len(cx) == 1, ('crosses a cut', p)
            L, n, s = cx[0]; d = off(p['x1'], C) - p['x1'] + (n // 2 if s < 0 else -(n // 2))   # keep it centred on the wider street
            p['x1'] += d; p['x2'] += d; p['y1'] = off(p['y1'], R); p['y2'] = p['y1']; moved.append(p)
            for fx in (p['x1'] - 1, p['x2'] + 1):
                new.append({'t': 'ifence', 'x1': fx, 'y1': p['y1'], 'x2': fx, 'y2': p['y1'], 'name': 'Iron fence', 'ex': 'An iron fence.'})
            continue
        if p['t'] in FENCE:
            for L, n, s in C:
                if p['x1'] == L - 1 and any(q['t'] in FENCE and q['x1'] == L and q['y1'] == p['y1'] for q in m0['props']):
                    a = off(L - 1, C)
                    for k in range(1, n + 1): q = dict(p); q['x1'] = q['x2'] = a + k; q['y1'] = q['y2'] = off(p['y1'], R); new.append(q)
            for L, n, s in R:
                if p['y1'] == L - 1 and any(q['t'] in FENCE and q['y1'] == L and q['x1'] == p['x1'] for q in m0['props']):
                    a = off(L - 1, R)
                    for k in range(1, n + 1): q = dict(p); q['y1'] = q['y2'] = a + k; q['x1'] = q['x2'] = off(p['x1'], C); new.append(q)
        dx = off(int(p['x1'] // 1), C) - int(p['x1'] // 1); dy = off(int(p['y1'] // 1), R) - int(p['y1'] // 1)
        p['x1'] += dx; p['x2'] += dx; p['y1'] += dy; p['y2'] += dy
        if 'segs' in p: p['segs'] = [[a + dx, b + dy, c + dx, d + dy] for a, b, c, d in p['segs']]
    m['props'] += new
    for b in m['blds']:
        assert not crosses(b['x1'], b['x2'], C) and not crosses(b['y1'], b['y2'], R), b['name']
        dx = off(b['x1'], C) - b['x1']; dy = off(b['y1'], R) - b['y1']
        for k in ('x1', 'x2'): b[k] += dx
        for k in ('y1', 'y2'): b[k] += dy
        if b.get('doorTile'): b['doorTile'] = [b['doorTile'][0] + dx, b['doorTile'][1] + dy]
    for w in m['walls'] + m['rails']:
        a, b, c, d = w['seg']; assert not [k for k in C if min(a, c) < k[0] < max(a, c)] and not [k for k in R if min(b, d) < k[0] < max(b, d)], w
        mx, my = (a + c) / 2, (b + d) / 2
        if a == c: mx -= .5 if off(int(a) - 1, C) - (int(a) - 1) != off(int(a), C) - int(a) and False else 0
        dx = off(int(mx // 1), C) - int(mx // 1); dy = off(int(my // 1), R) - int(my // 1); w['seg'] = [a + dx, b + dy, c + dx, d + dy]
    for d in m['doors']:
        d['x'] = d['x'] + off(int(d['x'] // 1), C) - int(d['x'] // 1); d['y'] = d['y'] + off(int(d['y'] // 1), R) - int(d['y'] // 1)
    for g in moved:
        for xx in (g['x1'], g['x2'], g['x1'] - 1, g['x2'] + 1): blk[g['y1'] - ny0][xx - nx0] = '#'
    m['blk'] = [''.join(r) for r in blk]
    return m, len(new)

def check(m0, m, spec):
    C, R = [tuple(c) for c in spec['cols']], [tuple(c) for c in spec['rows']]
    x0, y0 = m0['x0'], m0['y0']; T = m0['tiles']
    for y in range(len(T)):
        for x in range(len(T[0])):
            assert m['tiles'][off(y + y0, R) - m['y0']][off(x + x0, C) - m['x0']] == T[y][x], ('tile moved', x + x0, y + y0)
    n0 = len(m0['props'])
    for k in ('blds', 'walls', 'rails', 'doors'): assert len(m[k]) == len(m0[k]), k
    for a, b in zip(m0['props'], m['props'][:n0]):
        assert a['t'] == b['t'] and (a['x2'] - a['x1'], a['y2'] - a['y1']) == (b['x2'] - b['x1'], b['y2'] - b['y1']), (a, b)
        for s, s2 in zip(a.get('segs', []), b.get('segs', [])): assert (s[2] - s[0], s[3] - s[1]) == (s2[2] - s2[0], s2[3] - s2[1])
    for a, b in zip(m0['blds'], m['blds']): assert a['name'] == b['name'] and (a['x2'] - a['x1'], a['y2'] - a['y1']) == (b['x2'] - b['x1'], b['y2'] - b['y1'])
    for a, b in zip(m0['walls'] + m0['rails'], m['walls'] + m['rails']):
        s, s2 = a['seg'], b['seg']; assert (s[2] - s[0], s[3] - s[1]) == (s2[2] - s2[0], s2[3] - s2[1])
    return n0, len(m['props']) - n0

if __name__ == '__main__':
    import json, os, sys
    here = os.path.dirname(os.path.abspath(__file__))
    m0 = json.load(open(os.path.join(here, 'map.json'))); spec = json.load(open(os.path.join(here, 'widen.json')))
    m, nn = widen(m0, spec); print('widen: %d props kept, %d fence tiles added; checked' % check(m0, m, spec))
    if len(sys.argv) > 1: json.dump(m, open(sys.argv[1], 'w'))
