"""Padded jacket texture (jacket, 14 Dec 2026, Marksmanship 30 body): baked colour (not tinted), designed by Claude, no reference.
Dark green quilted nylon (2D colour #2e3a2e, a touch lighter so it reads in 3D). UV layout from build_padj.py:
torso v .47-1: z .95-1.55, u = angle round the spine (front centre .5, his left > .5, back centre 0/1);
sleeves v 0-.45: |x| .18-.72, u = angle round the arm (top of the T-pose arm .5).
Painted only: horizontal stitched baffles with puffed shading, side seams, rib hem band (z < 1.04), rib cuffs (|x| > .642),
a slanted zip chest pocket on his left chest, a stitched yoke across the back.
Usage: python3 -I tex_padj.py out.png [hex]"""
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
S = 1024; OUT = sys.argv[1]; HEX = (sys.argv[2] if len(sys.argv) > 2 else '#3b4a3b').lstrip('#')
C = np.array([int(HEX[i:i + 2], 16) for i in (0, 2, 4)], float)
rng = np.random.default_rng(5)
yy, xx = np.mgrid[0:S, 0:S]
V = 1 - (yy + .5) / S; U = (xx + .5) / S
f = 1 + rng.normal(0, .018, (S, S))
torso = V >= .47; sleeve = V <= .45
Z = .95 + (V - .47) / .53 * .60
X = .18 + V / .45 * .54
# puffs: brightness peaks between stitch lines, darker at the stitches
def puff(t, lines):
    out = np.zeros_like(t)
    for a, b in zip(lines, lines[1:]):
        m = (t >= a) & (t < b); s = (t - a) / (b - a)
        out = np.where(m, .82 + .3 * np.clip(np.sin(np.pi * s), 0, 1) ** .6, out)
    return out
ZL = [1.04, 1.15, 1.26, 1.37, 1.48, 1.60]
XL = [.18, .30, .41, .52, .642]
p = np.ones_like(V)
p = np.where(torso & (Z >= 1.04), puff(Z, ZL), p)
p = np.where(sleeve & (X < .642), puff(X, XL), p)
# rib hem and cuffs: darker, fine ribs across
rib_t = torso & (Z < 1.04); rib_s = sleeve & (X >= .642)
p = np.where(rib_t, .72 + np.where((xx % 8) < 3, -.08, 0), p)
p = np.where(rib_s, .72 + np.where((yy % 8) < 3, -.08, 0), p)
f = f * p
img = Image.fromarray(np.clip(C[None, None, :] * f[..., None], 0, 255).astype(np.uint8), 'RGB')
d = ImageDraw.Draw(img)
sh = lambda k: tuple(int(max(0, min(255, c * k))) for c in C)
vz = lambda z: .47 + (z - .95) / .60 * .53
vx = lambda x: (x - .18) / .54 * .45
P = lambda u, v: (u * S, (1 - v) * S)
DARK, THREAD = sh(.5), sh(1.35)
def dashed(pts, col=None, w=2, on=6, off=4):
    col = col or THREAD; q = [P(*p) for p in pts]
    for (x0, y0), (x1, y1) in zip(q, q[1:]):
        L = math.hypot(x1 - x0, y1 - y0); n = max(1, int(L / (on + off)))
        for i in range(n):
            t0, t1 = i / n, (i + on / (on + off)) / n
            d.line([(x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0), (x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1)], fill=col, width=w)
for z in ZL[:-1]:
    d.line([P(0, vz(z)), P(1, vz(z))], fill=DARK, width=3); dashed([(0, vz(z) + .004), (1, vz(z) + .004)])
for x in XL[1:]:
    d.line([P(0, vx(x)), P(1, vx(x))], fill=DARK, width=3); dashed([(0, vx(x) + .004), (1, vx(x) + .004)])
for u in (.25, .75):  # side seams
    d.line([P(u, vz(1.04)), P(u, 1)], fill=DARK, width=3); dashed([(u + .006, vz(1.04)), (u + .006, 1)])
# (no line at the sleeve top: points under the arm clamp there)
# back yoke: a stitched curve across the shoulder blades (back centre at u 0/1)
for side in (0, 1):
    pts = [((side + (t - .5) * .5) % 1 if False else (side + (t - .5) * .44), vz(1.43 - .04 * math.cos(math.pi * (t - .5)) ** 2)) for t in [i / 24 for i in range(25)]]
    pts = [(u, v) for u, v in pts if 0 <= u <= 1]
    if len(pts) > 1: d.line([P(*q) for q in pts], fill=DARK, width=3); dashed([(u, v - .005) for u, v in pts])
# slanted zip chest pocket on his left chest (u > .5)
a, b = (.555, vz(1.30)), (.615, vz(1.345))
d.line([P(*a), P(*b)], fill=sh(.35), width=7); d.line([P(*a), P(*b)], fill=(70, 74, 78), width=3)
for k in (-.008, .008): dashed([(a[0], a[1] + k), (b[0], b[1] + k)], w=1)
cx, cy = P(*b); d.rectangle([cx - 3, cy - 2, cx + 3, cy + 9], fill=(90, 94, 98))
img = img.filter(ImageFilter.GaussianBlur(.6)); img.save(OUT); print('saved')
