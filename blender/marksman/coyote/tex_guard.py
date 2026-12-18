"""Coyote arm guard bracer texture (17 Dec 2026; preview). Designed by Claude, no reference.
Bracer UVs (build_guard.py): u round the arm (0/1 the top of the T-pose arm, .5 underneath), v along it (.02 elbow end, .98 wrist end).
  A tawny leather bracer, three dark straps with steel buckles on top, stitched edges.
  B short tawny cuff, one dark strap and buckle.
  C tawny bracer laced up the top with dark cord through steel eyelets, stitched edges.
Usage: python3 tex_guard.py out.png A|B|C"""
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
S = 512; OUT, VAR = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else 'A').upper()
hexc = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
TAWNY, DARK = hexc('#8a6c4c'), hexc('#4f3b29')
base = TAWNY; strap = DARK   # tawny on every design so the bracer stands out on jacket B's dark forearms
rng = np.random.default_rng(17)
n = Image.fromarray(((rng.normal(0, 1, (S, S)) * 40) + 128).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10))
n = np.asarray(n, float); n = (n - n.mean()) / (n.std() + 1e-6)
f = 1 + .05 * n + rng.normal(0, .02, (S, S))
img = Image.fromarray(np.clip(np.array(base, float)[None, None, :] * f[..., None], 0, 255).astype(np.uint8), 'RGB'); d = ImageDraw.Draw(img)
P = lambda u, v: (u * S, (1 - v) * S)
SEAM, THREAD, STEEL = (40, 30, 22), (196, 170, 132), (120, 122, 124)
def dashed(a, b, col=THREAD, w=2, on=6, off=4):
    (x0, y0), (x1, y1) = P(*a), P(*b); L = math.hypot(x1 - x0, y1 - y0); k = max(1, int(L / (on + off)))
    for i in range(k):
        t0, t1 = i / k, (i + on / (on + off)) / k
        d.line([(x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0), (x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1)], fill=col, width=w)
# edges: a darker band and stitching at both ends
for v0, v1 in ((0, .07), (.93, 1)):
    d.rectangle([P(0, v1), P(1, v0)], fill=tuple(int(c * .8) for c in base))
dashed((0, .085), (1, .085)); dashed((0, .915), (1, .915))
def strap_at(v, w=.12):
    d.rectangle([P(0, v + w / 2), P(1, v - w / 2)], fill=strap)
    dashed((0, v + w / 2 - .012), (1, v + w / 2 - .012), col=(60, 46, 34) if strap == TAWNY else THREAD, w=1)
    dashed((0, v - w / 2 + .012), (1, v - w / 2 + .012), col=(60, 46, 34) if strap == TAWNY else THREAD, w=1)
    for u in (.06,):   # buckle on top, just off the seam
        x0, y0 = P(u - .05, v + w / 2 + .015); x1, y1 = P(u + .05, v - w / 2 - .015)
        d.rectangle([x0, y0, x1, y1], outline=STEEL, width=4); d.line([((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)], fill=STEEL, width=3)
if VAR == 'A':
    for v in (.24, .5, .76): strap_at(v)
if VAR == 'B': strap_at(.5, .24)
if VAR == 'C':
    for u0 in (-.06, .94):            # the lacing panel straddles the top seam (u 0/1)
        d.rectangle([P(u0, .9), P(u0 + .12, .1)], fill=tuple(int(c * .88) for c in base))
    eyes = [(.1 + .8 * i / 6) for i in range(7)]
    for v in eyes:
        for u in (.045, .955):
            cx, cy = P(u, v); d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=STEEL, outline=(70, 72, 74), width=2)
    for a, b in zip(eyes, eyes[1:]):   # criss-cross between the two eyelet rows, drawn on both sides of the seam
        for sh in (0, 1):
            L, Rr = -.045 + sh, .045 + sh
            d.line([P(L, a), P(Rr, b)], fill=DARK, width=7); d.line([P(Rr, a), P(L, b)], fill=DARK, width=7)
img = img.filter(ImageFilter.GaussianBlur(.5)); img.save(OUT); print('saved', VAR)
