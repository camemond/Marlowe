"""Coyote brush pants texture (level-40 Marksmanship legs, 17 Dec 2026; preview). Designed by Claude, no reference.
Goes with shooting jacket B (Cam's pick: two-tone, tawny #8a6c4c with dark brown #4f3b29). On the base jeans' UV layout
(legs v 0-.785, hem to crotch: u 0 inseam, .25 front, .5 outer side, .75 back; pelvis v .785-.99: u 0 front centre, .5 side,
1 back centre); both legs share it. Tawny waxed canvas body, coyote-leather brush facings (painted only):
  A front facing: dark leather over the front of each leg from mid-thigh to the hem.
  B two-tone like the jacket: dark leather all round below the knee, a dark front-thigh facing, zip cargo pocket.
  C knee and seat: dark leather knee pads and a seat panel, a leather band round the hem, perforated vents behind the knee.
Usage: python3 tex_brush.py out.png A|B|C"""
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
S = 1024; OUT, VAR = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else 'A').upper()
hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
BODY, DARK2 = hexc('#8a6c4c'), hexc('#4f3b29')
rng = np.random.default_rng(13)
yy, xx = np.mgrid[0:S, 0:S]
V = 1 - (yy + .5) / S; U = (xx + .5) / S
legs = V < .785
def blur_noise(sig, amp):
    n = Image.fromarray(((rng.normal(0, 1, (S, S)) * 40) + 128).clip(0, 255).astype(np.uint8))
    n = np.asarray(n.filter(ImageFilter.GaussianBlur(sig)), float)
    return (n - n.mean()) / (n.std() + 1e-6) * amp
canvas = 1 + blur_noise(10, .03) + np.where(((xx + yy) % 4) < 2, .02, -.02)       # waxed canvas: soft mottle + fine twill
leather = 1 + blur_noise(16, .05) + blur_noise(2.5, .03)
col = np.broadcast_to(BODY, (S, S, 3)).copy(); f = canvas.copy()
LEA = np.zeros((S, S), bool)
front = (U > .08) & (U < .42)
if VAR == 'A': LEA |= legs & front & (V < .62)
if VAR == 'B': LEA |= legs & (V < .40); LEA |= legs & front & (V < .66)
if VAR == 'C':
    LEA |= legs & (U > .13) & (U < .37) & (V > .34) & (V < .52)                    # knee pad
    LEA |= legs & (V < .07)                                                         # hem band
    LEA |= (V >= .785) & (V < .93) & (U > .62)                                      # seat panel
col[LEA] = DARK2; f = np.where(LEA, leather, f)
img = Image.fromarray(np.clip(col * f[..., None], 0, 255).astype(np.uint8), 'RGB'); d = ImageDraw.Draw(img)
P = lambda u, v: (u * S, (1 - v) * S)
SEAM, THREAD, THREAD2 = (58, 43, 30), (196, 170, 132), (150, 124, 92)
def line(pts, col=SEAM, w=3): d.line([P(*p) for p in pts], fill=col, width=w, joint='curve')
def dashed(pts, col=THREAD, w=2, on=7, off=4):
    q = [P(*p) for p in pts]
    for (x0, y0), (x1, y1) in zip(q, q[1:]):
        L = math.hypot(x1 - x0, y1 - y0); n = max(1, int(L / (on + off)))
        for i in range(n):
            t0, t1 = i / n, (i + on / (on + off)) / n
            d.line([(x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0), (x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1)], fill=col, width=w)
def seam(pts, w=3): line(pts, SEAM, w); dashed([(u + .006, v) for u, v in pts])
def outline(u0, u1, v0, v1):
    for a, b in (((u0, v0), (u1, v0)), ((u1, v0), (u1, v1)), ((u1, v1), (u0, v1)), ((u0, v1), (u0, v0))): seam([a, b], 2)
def curve(fn, a, b, n=24): return [fn(a + (b - a) * i / n) for i in range(n + 1)]
# legs: outseam, inseam, hem
seam([(.5, .02), (.5, .79)])
for u in (0, 1): line([(u, .02), (u, .79)], SEAM, 4)
for u in (.012, .988): dashed([(u, .03), (u, .79)])
line([(0, .034), (1, .034)], SEAM, 2); dashed([(0, .026), (1, .026)])
# leather facings, stitched round
if VAR == 'A': outline(.08, .42, .035, .62)
if VAR == 'B':
    seam([(0, .40), (1, .40)]); outline(.08, .42, .40, .66)
    ru0, ru1, rv0, rv1 = .44, .56, .50, .64                                           # zip cargo pocket, outer thigh
    d.rectangle([P(ru0, rv1), P(ru1, rv0)], fill=tuple(int(c * .95) for c in BODY), outline=SEAM, width=2)
    dashed([(ru0 + .006, rv1 - .004), (ru0 + .006, rv0 + .006), (ru1 - .006, rv0 + .006), (ru1 - .006, rv1 - .004)])
    d.line([P(ru0 + .01, rv1 - .012), P(ru1 - .01, rv1 - .012)], fill=(72, 74, 76), width=4)
if VAR == 'C':
    outline(.13, .37, .34, .52)
    for k in range(1, 3): dashed([(.13, .34 + .18 * k / 3), (.37, .34 + .18 * k / 3)], col=THREAD2, w=1)
    seam([(0, .07), (1, .07)])
    for vv in np.arange(.37, .50, .022):                                              # perforated vents behind the knee
        for uu in np.arange(.66, .84, .02):
            cx, cy = P(uu, vv); d.ellipse([cx - 1.6, cy - 1.6, cx + 1.6, cy + 1.6], fill=(70, 55, 40))
# pelvis: waistband, loops, fly, slant pockets, side seam, back yoke and pockets
d.rectangle([P(0, .99), P(1, .952)], fill=tuple(int(c * .9) for c in DARK2)); line([(0, .952), (1, .952)], SEAM, 3)
dashed([(0, .957), (1, .957)]); dashed([(0, .985), (1, .985)])
for u in (.17, .45, .72, .96): d.rectangle([P(u - .012, .995), P(u + .012, .946)], fill=tuple(int(c * .8) for c in DARK2))
cx, cy = P(.012, .978); d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=(90, 84, 70), outline=(50, 44, 36), width=2)
seam([(.5, .79), (.5, .95)]); line([(.003, .80), (.003, .95)], SEAM, 4)
dashed(curve(lambda t: (.055 - .055 * max(0, (t - .75) / .25) ** 1.5, .95 - .13 * t), 0, 1, 20))
fp = [(.22, .952), (.40, .86)]; line(fp, SEAM, 4); dashed([(u + .008, v - .004) for u, v in fp])
if VAR == 'C': outline(.62, 1.0, .785, .93)
else:
    seam([(.6, .90), (1, .87)], 2)
    d.rectangle([P(.68, .86), P(.92, .80)], fill=tuple(int(c * 1.03) for c in BODY), outline=SEAM, width=2)
    dashed([(.69, .853), (.69, .807), (.91, .807), (.91, .853)])
img = img.filter(ImageFilter.GaussianBlur(.6)); img.save(OUT); print('saved', VAR)
