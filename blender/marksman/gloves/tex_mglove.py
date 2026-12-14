"""Marksman's gloves texture (lgloves, 14 Dec 2026): thin stitched brown leather (2D colour #7a5232), designed by Claude, no reference.
UVs (build_mglove.py): u = along the hand, (|x| - .703) / .147 (0 at the wrist, 1 at the fingertips); v = angle round the hand axis
(y .-005, z 1.41) / 2pi + .5, so v .5 is the top of the hand in the T-pose (back of the hand) and v 0/1 the palm.
Back of the hand: three stitched points; knuckle seam; fingers with seams; wrist: darker cuff with a strap across the back and a snap.
Usage: python3 -I tex_mglove.py out.png [hex]"""
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
S = 512; OUT = sys.argv[1]; HEX = (sys.argv[2] if len(sys.argv) > 2 else '#7a5232').lstrip('#')
C = np.array([int(HEX[i:i + 2], 16) for i in (0, 2, 4)], float)
rng = np.random.default_rng(5)
f = 1 + rng.normal(0, .035, (S, S))                       # leather grain
yy, xx = np.mgrid[0:S, 0:S] / S
f += .05 * np.exp(-((xx - .62) / .12) ** 2 - ((yy - .5) / .12) ** 2)   # worn shine over the knuckles (u .62, back of hand)
img = Image.fromarray(np.clip(C[None, None, :] * f[..., None], 0, 255).astype(np.uint8), 'RGB'); d = ImageDraw.Draw(img)
sh = lambda k: tuple(int(max(0, min(255, c * k))) for c in C)
P = lambda u, v: (u * S, (1 - v) * S)
def dashed(a, b, col, w=2, on=6, off=4):
    (x0, y0), (x1, y1) = P(*a), P(*b); L = math.hypot(x1 - x0, y1 - y0); n = max(1, int(L / (on + off)))
    for i in range(n):
        t0, t1 = i / n, (i + on / (on + off)) / n
        d.line([(x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0), (x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1)], fill=col, width=w)
ST = sh(1.35); DK = sh(.6)
# wrist cuff (u 0-.2): darker band all round, stitched edge
d.rectangle([P(0, 1), P(.2, 0)], fill=sh(.8)); d.line([P(.2, 1), P(.2, 0)], fill=DK, width=3); dashed((.185, 0), (.185, 1), ST)
# strap across the back of the cuff with a snap
d.rectangle([P(.06, .66), P(.15, .34)], fill=sh(.68), outline=DK, width=2); dashed((.075, .64), (.075, .36), ST, 1); dashed((.135, .64), (.135, .36), ST, 1)
cx, cy = P(.105, .40); d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=(150, 140, 120), outline=(70, 60, 50), width=2)
# three stitched points on the back of the hand
for v in (.43, .5, .57): dashed((.24, v), (.52, v + (v - .5) * .3), sh(.72), 2)
# knuckle seam and finger seams
d.line([P(.58, .75), P(.58, .25)], fill=DK, width=2); dashed((.565, .74), (.565, .26), ST, 1)
for v in (.38, .46, .54, .62): d.line([P(.6, v), P(1, v)], fill=sh(.75), width=2)
# palm: a reinforced pad (v near 0/1)
for lo, hi in ((0, .12), (.88, 1)): d.rectangle([P(.24, hi), P(.56, lo)], fill=sh(.9))
dashed((.24, .12), (.56, .12), ST, 1); dashed((.24, .88), (.56, .88), ST, 1)
img.filter(ImageFilter.GaussianBlur(.5)).save(OUT); print('saved')
