# Leather vest texture (Marksmanship 20 body `vest`, 14 Dec 2026; designed by Claude, no reference; 2D colour #6a4a2a, item text
# "A stitched leather vest"). Same layout as the worn leather vest: 1024 x 512, u = angle round the body (front centre at the
# middle, the character's left to the right, back centre at both ends), v = height z .95 (bottom) .. 1.55 (top); the base vest's
# V neck bottoms out at z 1.225 front centre, straps at phi +-60..77, armholes round phi +-90, back neck at z 1.39.
# A well-kept, sturdier vest than the worn one: smooth oiled leather, chest yoke and side panels with double topstitching,
# a stitched placket down the front with four brass snaps, two slanted welt pockets, back yoke, centre back seam and two cinch tabs.
# python3 -I tex_lvest.py <out.png>
import sys, math
import numpy as np, cv2
OUT = sys.argv[1]; W, H = 1024, 512
Z0, Z1 = .95, 1.55
def row(z): return int(round((Z1 - z) / (Z1 - Z0) * H))
def col(phi): return int(round((.5 + phi / 360) * W)) % W
def noise(scale, seed):
    r = np.random.default_rng(seed); s = max(2, int(W / scale)), max(2, int(H / scale))
    n = cv2.resize(r.random((s[1], s[0])).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    return (n - n.mean()) / (n.std() + 1e-6)
def hexc(h): return np.array([int(h[i:i + 2], 16) for i in (5, 3, 1)], np.float32)  # BGR
BASE = hexc('#6a4a2a')
img = np.empty((H, W, 3), np.float32); img[:] = BASE
peb = np.random.default_rng(3).random((H, W)).astype(np.float32); peb = cv2.GaussianBlur(peb, (0, 0), .7)
img *= (1 + .025 * noise(4, 1) + .05 * noise(40, 2) + (peb - .5) * .06)[..., None]
def tone_poly(pts, f):
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.array(pts, np.int32)], 1); m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.2)
    img[:] = img * (1 + (f - 1) * m[..., None])
def seam(pts, w=2):
    p = np.array(pts, np.int32); cv2.polylines(img, [p], False, (BASE * .45).tolist(), w, cv2.LINE_AA)
def stitch(pts, off=0, gap=(5, 3)):
    # dashed thread line, offset sideways by `off` pixels
    col_ = (110, 160, 190)  # BGR waxed tan thread
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0) or 1; nx, ny = -(y1 - y0) / L * off, (x1 - x0) / L * off
        n = max(1, int(L / sum(gap)))
        for i in range(n):
            t0, t1 = i / n, (i + gap[0] / sum(gap)) / n
            cv2.line(img, (int(x0 + (x1 - x0) * t0 + nx), int(y0 + (y1 - y0) * t0 + ny)), (int(x0 + (x1 - x0) * t1 + nx), int(y0 + (y1 - y0) * t1 + ny)), col_, 1, cv2.LINE_AA)
def dseam(pts):  # seam with double topstitching on one side
    seam(pts); stitch(pts, 4); stitch(pts, 8)
def P(phi, z): return (col(phi), row(z))
# side panels (a shade darker), seams at phi +-95
for s in (1, -1):
    a0, a1 = sorted((95 * s, 135 * s))
    tone_poly([P(a0, .95), P(a1, .95), P(a1, 1.25), P(a0, 1.25)], .9)
    dseam([P(95 * s, .96), P(95 * s, 1.24)])
# chest yoke: from the strap down to the V edge, front panels
for s in (1, -1):
    dseam([P(12 * s, 1.215), P(40 * s, 1.285), P(70 * s, 1.31), P(92 * s, 1.30)])
# placket down the centre front with four brass snaps
tone_poly([P(-2.5, .95), P(5, .95), P(5, 1.225), P(-2.5, 1.225)], 1.06)
seam([P(5, .96), P(5, 1.22)]); stitch([P(5, .96), P(5, 1.22)], -4); stitch([P(-2.5, .96), P(-2.5, 1.22)], 3)
for z in (1.19, 1.13, 1.07, 1.01):
    x, y = P(1, z); cv2.circle(img, (x, y), 6, (40, 120, 175), -1, cv2.LINE_AA); cv2.circle(img, (x, y), 6, (20, 60, 90), 1, cv2.LINE_AA)
    cv2.circle(img, (x - 1, y - 1), 2, (140, 210, 235), -1, cv2.LINE_AA)
# slanted welt pockets
for s in (1, -1):
    p0, p1 = P(28 * s, 1.045), P(52 * s, 1.09)
    cv2.line(img, p0, p1, (BASE * .35).tolist(), 3, cv2.LINE_AA)
    q0, q1 = (p0[0], p0[1] - 6), (p1[0], p1[1] - 6); cv2.line(img, q0, q1, (BASE * 1.12).tolist(), 5, cv2.LINE_AA)
    stitch([(p0[0], p0[1] - 10), (p1[0], p1[1] - 10)]); stitch([(p0[0], p0[1] + 3), (p1[0], p1[1] + 3)])
# hem stitching all round
stitch([(0, row(.998)), (W - 1, row(.998))]); stitch([(0, row(1.006)), (W - 1, row(1.006))])
# back: yoke and centre seam (back centre is at both ends of the image), two cinch tabs with buckles
for a0, a1 in ((135, 180), (-180, -135)):
    dseam([P(a0, 1.33), P(a1, 1.33)])
for x in (2, W - 3):
    cv2.line(img, (x, row(.96)), (x, row(1.32)), (BASE * .45).tolist(), 2, cv2.LINE_AA)
for s in (1, -1):
    a = 157 * s; x0, x1 = sorted((col(a - 9 * s), col(a + 9 * s))); y0, y1 = row(1.075), row(1.045)
    cv2.rectangle(img, (x0, y0), (x1, y1), (BASE * .8).tolist(), -1, cv2.LINE_AA); cv2.rectangle(img, (x0, y0), (x1, y1), (BASE * .45).tolist(), 1, cv2.LINE_AA)
    bx = col(a - 2 * s); cv2.rectangle(img, (bx - 6, y0 - 3), (bx + 6, y1 + 3), (60, 140, 185), 2, cv2.LINE_AA)
# a little wear: lighter rub on the front panels and across the shoulders
for (phi, z, r) in ((30, 1.12, 40), (-30, 1.12, 40), (68, 1.42, 30), (-68, 1.42, 30)):
    m = np.zeros((H, W), np.float32); cv2.circle(m, P(phi, z), r, 1, -1); m = cv2.GaussianBlur(m, (0, 0), r * .5)
    img *= (1 + .07 * m)[..., None]
cv2.imwrite(OUT, np.clip(img, 0, 255).astype(np.uint8)); print('saved')
