"""Padded pants texture (mlg_pad, 14 Dec 2026; built from tex_mdk.py's layout): baked colour (not tinted), on the base jeans' UV layout
(legs v 0-.785: u 0 inseam, .25 front, .5 outer side, .75 back; pelvis v .785-.99: u 0 front centre, .5 side, 1 back centre).
Dark green quilted nylon to match the padded jacket (2D colour #2e3a2e, a touch lighter): painted horizontal baffles with puffed
shading round each leg and over the seat, a darker stitched knee pad with diamond quilting, the jeans' seams and waistband, slant
front pockets, a cargo pocket on the outer thigh, back patch pockets. Designed by Claude, no reference.
Usage: python3 -I tex_mdk.py out.png [hex]"""
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
S = 1024; OUT = sys.argv[1]; HEX = (sys.argv[2] if len(sys.argv) > 2 else '#3b4a3b').lstrip('#')
C = np.array([int(HEX[i:i + 2], 16) for i in (0, 2, 4)], float)
rng = np.random.default_rng(11)
y, x = np.mgrid[0:S, 0:S]
f = 1 + rng.normal(0, .025, (S, S))
VV = 1 - (y + .5) / S
BL = [.034 + .062 * k for k in range(13)]                     # leg baffles every ~6% of the leg (quilted), hem to crotch
pu = np.ones((S, S))
for a, b in zip(BL, BL[1:]):
    m = (VV >= a) & (VV < b); t = np.clip(np.sin(np.pi * (VV - a) / (b - a)), 0, 1)
    pu = np.where(m, .82 + .3 * t ** .6, pu)
PB = [.79, .87, .952]                                         # seat/hip baffles
for a, b in zip(PB, PB[1:]):
    m = (VV >= a) & (VV < b); t = np.clip(np.sin(np.pi * (VV - a) / (b - a)), 0, 1)
    pu = np.where(m, .82 + .3 * t ** .6, pu)
f *= pu
img = Image.fromarray(np.clip(C[None, None, :] * f[..., None], 0, 255).astype(np.uint8), 'RGB')
d = ImageDraw.Draw(img)
sh = lambda k: tuple(int(max(0, min(255, c * k))) for c in C)
P = lambda u, v: (u * S, (1 - v) * S)
DARK, THREAD = sh(.62), sh(1.28)
def line(pts, col, w): d.line([P(*p) for p in pts], fill=col, width=w, joint='curve')
def dashed(pts, col=None, w=2, on=7, off=4):
    col = col or THREAD; q = [P(*p) for p in pts]
    for (x0, y0), (x1, y1) in zip(q, q[1:]):
        L = math.hypot(x1 - x0, y1 - y0); n = max(1, int(L / (on + off)))
        for i in range(n):
            t0, t1 = i / n, (i + on / (on + off)) / n
            d.line([(x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0), (x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1)], fill=col, width=w)
def curve(fn, a, b, n=24): return [fn(a + (b - a) * i / n) for i in range(n + 1)]
def snap(u, v, r=8):
    cx, cy = P(u, v); d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=sh(.8), outline=sh(.5), width=2)
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=sh(1.15))
# ---------- legs ----------
line([(.5, .02), (.5, .79)], DARK, 3); dashed([(.488, .03), (.488, .79)])                       # outseam
for u in (0, 1): line([(u, .02), (u, .79)], DARK, 4)                                              # inseam
for u in (.012, .988): dashed([(u, .03), (u, .79)])
d.rectangle([P(0, .034), P(1, .002)], fill=sh(.9)); line([(0, .034), (1, .034)], DARK, 2); dashed([(0, .026), (1, .026)])  # hem
# knee pad: a darker stitched pad over the front of the knee with diamond quilting
for bv in BL[1:-1]:
    line([(0, bv), (1, bv)], DARK, 3); dashed([(0, bv + .004), (1, bv + .004)])
ku0, ku1, kv0, kv1 = .13, .37, .36, .50
d.rounded_rectangle([P(ku0 - .004, kv1 + .005), P(ku1 + .004, kv0 - .007)], 14, fill=sh(.55))
d.rounded_rectangle([P(ku0, kv1), P(ku1, kv0)], 12, fill=sh(.74), outline=DARK, width=2)
for k in range(-6, 7):
    c = ku0 + (ku1 - ku0) * (k + 3) / 6
    for sg in (1, -1):
        q = [(c + sg * (t * (ku1 - ku0)), kv0 + t * (kv1 - kv0) * 1.6) for t in (0, 1)]
        q = [(min(max(u, ku0 + .006), ku1 - .006), min(max(v, kv0 + .006), kv1 - .006)) for u, v in q]
        dashed(q, w=1, on=5, off=4)
dashed([(ku0 + .008, kv1 - .006), (ku1 - .008, kv1 - .006), (ku1 - .008, kv0 + .008), (ku0 + .008, kv0 + .008), (ku0 + .008, kv1 - .006)])
# zip cargo pocket on the outer thigh
ru0, ru1, rv0, rv1 = .44, .56, .56, .70
d.rectangle([P(ru0, rv1), P(ru1, rv0)], fill=sh(.95), outline=DARK, width=2)
dashed([(ru0 + .006, rv1 - .004), (ru0 + .006, rv0 + .006), (ru1 - .006, rv0 + .006), (ru1 - .006, rv1 - .004)])
# ---------- pelvis ----------
d.rectangle([P(0, .99), P(1, .952)], fill=sh(.92)); line([(0, .952), (1, .952)], DARK, 3)          # waistband
dashed([(0, .957), (1, .957)]); dashed([(0, .985), (1, .985)])
for u in (.17, .45, .72, .96):                                                                     # belt loops
    d.rectangle([P(u - .012, .995), P(u + .012, .946)], fill=sh(.84))
cx, cy = P(.012, .978); d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=sh(.7), outline=sh(.45), width=2)   # waist button
line([(.5, .79), (.5, .95)], DARK, 3); dashed([(.488, .79), (.488, .95)])                         # side seam
line([(.998, .79), (.998, .95)], DARK, 2)
line([(.003, .80), (.003, .95)], DARK, 4)                                                         # fly
dashed(curve(lambda t: (.055 - .055 * max(0, (t - .75) / .25) ** 1.5, .95 - .13 * t), 0, 1, 20))
fp = [(.22, .952), (.40, .86)]; line(fp, DARK, 4); dashed([(u + .008, v - .004) for u, v in fp])    # slant front pocket
# back patch pockets
bu0, bu1 = .68, .92
for bv in PB[1:-1]: line([(0, bv), (1, bv)], DARK, 3); dashed([(0, bv + .004), (1, bv + .004)])
d.rectangle([P(bu0, .90), P(bu1, .815)], fill=sh(1.0), outline=DARK, width=2)
dashed([(bu0 + .01, .893), (bu0 + .01, .823), (bu1 - .01, .823), (bu1 - .01, .893)]); dashed([(bu0, .885), (bu1, .885)])
img = img.filter(ImageFilter.GaussianBlur(.6)); img.save(OUT); print('saved')
