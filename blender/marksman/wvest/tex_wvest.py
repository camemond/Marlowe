# Worn leather vest textures (designed by Claude, no reference). 1024 x 512, u = angle round the body (front centre
# at the middle, the character's left to the right, back centre at both ends), v = height z 0.95 (bottom) .. 1.55 (top).
# About 1 mm a pixel. Two designs: A patchwork of leather scraps, B one worn hide.
# python3 -I tex_wvest.py <out dir>
import sys, os, math
import numpy as np, cv2
OUT = sys.argv[1]; W, H = 1024, 512
rng = np.random.default_rng(7)
Z0, Z1 = .95, 1.55
def row(z): return int(round((Z1 - z) / (Z1 - Z0) * H))
def col(phi_deg):  # phi 0 = front centre, + to the character's left
    return int(round((.5 + phi_deg / 360) * W)) % W
def noise(scale, seed):
    r = np.random.default_rng(seed); s = max(2, int(W / scale)), max(2, int(H / scale))
    n = r.random((s[1], s[0])).astype(np.float32)
    n = cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC)
    return (n - n.mean()) / (n.std() + 1e-6)
def grain():
    g = .5 * noise(3, 1) + .3 * noise(9, 2) + .2 * noise(30, 3)
    pebble = rng.random((H, W)).astype(np.float32); pebble = cv2.GaussianBlur(pebble, (0, 0), .8)
    return g * .035 + (pebble - .5) * .09
def tone(img, mask, f):
    img[mask] = np.clip(img[mask] * f, 0, 255)
def hexc(h): return np.array([int(h[i:i + 2], 16) for i in (5, 3, 1)], np.float32)  # BGR
BASE = hexc('#5a3e24')
def leather(base=BASE, mottle=.10):
    img = np.empty((H, W, 3), np.float32); img[:] = base
    m = 1 + grain() + mottle * (.6 * noise(60, 11) + .4 * noise(20, 12)) / 2
    img *= m[..., None]
    zz = np.linspace(Z1, Z0, H)[:, None]
    hem = np.clip((1.02 - zz) / .07, 0, 1) * .18; img *= (1 - hem)[..., None]   # grime toward the hem
    return img
def scuffs(img, n, seed, light=1.35, area=None):
    r = np.random.default_rng(seed); lay = np.zeros((H, W), np.float32)
    for _ in range(n):
        if area: x = int(r.uniform(*area[0]) * W); y = int(r.uniform(*area[1]) * H)
        else: x, y = int(r.random() * W), int(r.random() * H)
        L = r.uniform(6, 26); a = r.uniform(-.6, .6) + (math.pi / 2 if r.random() < .3 else 0)
        cv2.line(lay, (x, y), (int(x + L * math.cos(a)), int(y + L * math.sin(a))), float(r.uniform(.4, 1)), int(r.integers(1, 3)), cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay, (0, 0), .9)
    img *= (1 + (light - 1) * np.clip(lay, 0, 1))[..., None]
def wearpatch(img, cx, cy, rx, ry, k=1.22, seed=0):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 + .35 * noise(25, seed) * .5
    m = np.clip(1.2 - d, 0, 1) ** 1.5
    img *= (1 + (k - 1) * m)[..., None]
def cracks(img, n, seed, area):
    r = np.random.default_rng(seed); lay = np.zeros((H, W), np.float32)
    for _ in range(n):
        x = r.uniform(*area[0]) * W; y = r.uniform(*area[1]) * H; a = r.uniform(0, math.pi)
        for _ in range(int(r.integers(5, 14))):
            a += r.normal(0, .5); L = r.uniform(2, 6)
            nx, ny = x + L * math.cos(a), y + L * math.sin(a)
            cv2.line(lay, (int(x), int(y)), (int(nx), int(ny)), 1., 1, cv2.LINE_AA); x, y = nx, ny
    hi = cv2.GaussianBlur(lay, (0, 0), 1.2)
    img *= (1 + .18 * np.clip(hi - lay, 0, 1))[..., None]; img *= (1 - .55 * lay)[..., None]
THREAD = hexc('#b89a6a')
def stitch_line(img, pts, gap=7, dash=4, off=0, col=THREAD, w=1):
    # dashes along a polyline, 'off' px to one side
    pts = np.array(pts, np.float32); acc = 0
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        d = math.hypot(x1 - x0, y1 - y0)
        if d == 0: continue
        tx, ty = (x1 - x0) / d, (y1 - y0) / d; nx, ny = -ty * off, tx * off; s = 0
        while s < d:
            if (acc + s) % gap < 1e-6 or True:
                a = (x0 + tx * s + nx, y0 + ty * s + ny); b = (x0 + tx * min(d, s + dash) + nx, y0 + ty * min(d, s + dash) + ny)
                cv2.line(img, (int(a[0]), int(a[1])), (int(b[0]), int(b[1])), (col * .55).tolist(), w + 1, cv2.LINE_AA)
                cv2.line(img, (int(a[0]), int(a[1]) - 0), (int(b[0]), int(b[1])), col.tolist(), w, cv2.LINE_AA)
            s += gap
        acc += d
def seam(img, pts, both=True):
    p = np.array(pts, np.int32)
    cv2.polylines(img, [p], False, (BASE * .45).tolist(), 2, cv2.LINE_AA)
    cv2.polylines(img, [p + np.array([0, 1])], False, (BASE * 1.25).tolist(), 1, cv2.LINE_AA)
    stitch_line(img, pts, off=4)
    if both: stitch_line(img, pts, off=-4)
def wavy(x0, y0, x1, y1, amp=6, seed=0, n=8):
    r = np.random.default_rng(seed); out = []
    for i in range(n + 1):
        t = i / n; out.append((x0 + (x1 - x0) * t + (r.normal(0, amp) if 0 < i < n else 0), y0 + (y1 - y0) * t + (r.normal(0, amp) if 0 < i < n else 0)))
    return out
def snap(img, x, y):
    cv2.circle(img, (x, y), 7, (40, 52, 64), -1, cv2.LINE_AA); cv2.circle(img, (x, y), 6, (60, 120, 160), -1, cv2.LINE_AA)
    cv2.circle(img, (x - 1, y - 1), 3, (130, 190, 220), -1, cv2.LINE_AA); cv2.circle(img, (x, y), 6, (40, 70, 95), 1, cv2.LINE_AA)
def side_seams(img):
    for ph in (90, -90):
        x = col(ph); seam(img, [(x, row(1.23)), (x, row(.955))])
FRONT = [(col(0), row(z)) for z in (1.22, .955)]
# ---------------- A: patchwork of scraps ----------------
def design_A():
    img = leather(mottle=.05)
    # panels: each side cut into scraps of slightly different hides (tones), seams between them
    rr = np.random.default_rng(21)
    seeds = []
    for side in (1, -1):
        for ph, z in [(25, 1.12), (55, 1.02), (60, 1.22), (110, 1.06), (125, 1.25), (150, 1.12), (170, 1.36), (40, 1.40), (90, 1.20)]:
            seeds.append((col(side * ph + rr.normal(0, 4)), row(z + rr.normal(0, .02))))
    seeds = np.array(seeds, np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    warp = noise(40, 31) * 9
    best = np.full((H, W), 1e9, np.float32); lab = np.zeros((H, W), np.int32)
    for i, (sx, sy) in enumerate(seeds):
        dx = np.abs(xx - sx); dx = np.minimum(dx, W - dx)
        d = np.hypot(dx, (yy - sy) * 1.15) + warp
        m = d < best; best[m] = d[m]; lab[m] = i
    tones = rr.uniform(.82, 1.16, len(seeds)); hues = rr.uniform(-.05, .05, len(seeds))
    t = tones[lab]; img *= t[..., None]; img[..., 2] *= (1 + hues[lab]); img[..., 0] *= (1 - hues[lab])
    # each scrap has its own grain direction and wear
    for i in range(len(seeds)):
        if rr.random() < .5: tone(img, lab == i, rr.uniform(.92, 1.06))
    # seams: boundaries of the labels
    edge = np.zeros((H, W), np.uint8)
    edge[:, 1:][lab[:, 1:] != lab[:, :-1]] = 1; edge[1:, :][lab[1:, :] != lab[:-1, :]] = 1
    edge = cv2.dilate(edge, np.ones((2, 2), np.uint8))
    dist = cv2.distanceTransform(1 - edge, cv2.DIST_L2, 3)
    img *= (1 - .5 * (edge > 0))[..., None]
    img *= (1 + .18 * ((dist > 1) & (dist < 3)))[..., None]       # raised lip beside the seam
    # stitches: dashes along the band 4 px off each seam
    band = (dist > 3.5) & (dist < 5.2)
    dash = (np.sin((xx + yy * .7) * .9) > .2)
    st = band & dash
    img[st] = THREAD * rr.uniform(.85, 1.0)
    scuffs(img, 140, 4, 1.16); cracks(img, 14, 5, ((0, 1), (.55, .95)))
    wearpatch(img, col(40), row(1.40), 40, 30, 1.18, 41); wearpatch(img, col(-40), row(1.40), 40, 30, 1.18, 42)
    side_seams(img)
    # front: closed with three rawhide ties
    x = col(0); cv2.line(img, (x, row(1.30)), (x, row(.955)), (BASE * .35).tolist(), 3, cv2.LINE_AA)
    for z in (1.20, 1.11, 1.02):
        y = row(z)
        for dx in (-7, 7): cv2.circle(img, (x + dx, y), 2, (18, 22, 28), -1, cv2.LINE_AA)
        cv2.ellipse(img, (x, y - 1), (9, 3), 0, 0, 360, (120, 160, 190), 2, cv2.LINE_AA)
        cv2.line(img, (x + 2, y), (x + 6, y + 14), (110, 150, 180), 2, cv2.LINE_AA); cv2.line(img, (x - 2, y), (x - 7, y + 13), (110, 150, 180), 2, cv2.LINE_AA)
    return img
# ---------------- B: one worn hide ----------------
def design_B():
    img = leather(base=BASE * 1.04, mottle=.16)
    # faded shoulders and back where the sun and straps rub
    for ph, z, rx, ry, k in [(45, 1.42, 45, 40, 1.28), (-45, 1.42, 45, 40, 1.28), (140, 1.36, 60, 50, 1.20), (-140, 1.36, 60, 50, 1.20),
                             (180, 1.20, 70, 60, 1.12), (20, 1.0, 50, 25, 1.15), (-20, 1.0, 50, 25, 1.15)]:
        wearpatch(img, col(ph), row(z), rx, ry, k, int(abs(ph) + z * 10))
    scuffs(img, 260, 8, 1.2)
    cracks(img, 40, 9, ((0, 1), (.3, .95)))
    # a torn corner sewn back with big X stitches (back, his right)
    cx, cy = col(-150), row(1.10)
    tear = [(cx - 30, cy - 18), (cx - 8, cy - 4), (cx + 6, cy + 2), (cx + 30, cy + 16)]
    cv2.polylines(img, [np.array(tear, np.int32)], False, (BASE * .3).tolist(), 2, cv2.LINE_AA)
    for i in range(6):
        t = (i + .5) / 6; px = int(tear[0][0] + (tear[-1][0] - tear[0][0]) * t); py = int(tear[0][1] + (tear[-1][1] - tear[0][1]) * t)
        cv2.line(img, (px - 5, py - 6), (px + 5, py + 6), THREAD.tolist(), 2, cv2.LINE_AA); cv2.line(img, (px + 5, py - 6), (px - 5, py + 6), THREAD.tolist(), 2, cv2.LINE_AA)
    # a square patch stitched over a hole (front, his left, low)
    px, py = col(35), row(1.06)
    pt = leather(base=BASE * .78, mottle=.05)[py - 22:py + 22, px - 26:px + 26]
    img[py - 22:py + 22, px - 26:px + 26] = pt
    cv2.rectangle(img, (px - 26, py - 22), (px + 26, py + 22), (BASE * .35).tolist(), 2, cv2.LINE_AA)
    stitch_line(img, [(px - 26, py - 22), (px + 26, py - 22), (px + 26, py + 22), (px - 26, py + 22), (px - 26, py - 22)], off=-4)
    side_seams(img)
    # shoulder seam on each strap and centre back seam
    seam(img, [(0, row(1.50)), (0, row(.955))], both=False); seam(img, [(W - 1, row(1.50)), (W - 1, row(.955))], both=False)
    # front: overlap edge with three brass snaps, one missing (just its hole)
    x = col(0); cv2.line(img, (x, row(1.30)), (x, row(.955)), (BASE * .35).tolist(), 3, cv2.LINE_AA)
    stitch_line(img, [(x + 9, row(1.28)), (x + 9, row(.96))])
    for k, z in enumerate((1.20, 1.11, 1.02)):
        if k == 1: cv2.circle(img, (x - 8, row(z)), 3, (14, 16, 20), -1, cv2.LINE_AA)
        else: snap(img, x - 8, row(z))
    return img
os.makedirs(OUT, exist_ok=True)
for nm, f in (('A', design_A), ('B', design_B)):
    im = np.clip(f(), 0, 255).astype(np.uint8); cv2.imwrite(os.path.join(OUT, 'wvest_%s.png' % nm), im)
print('ok')
