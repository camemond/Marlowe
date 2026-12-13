"""Grey fine cotton twill texture for the thrift store Chinos (tinted in game by the pants colour).
UVs as build_chinos.py: legs u 0 inseam, .25 front, .5 outer side, .75 back, v = .02 + (z - .05) * .95;
pelvis u 0 front centre .. 1 back centre, v .785 .. .99. The cuff runs from z .085 to .135.
Usage: python3 -I tex_chinos.py out.png"""
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
S = 1024
rng = np.random.default_rng(53)
U = np.linspace(0, 1, S)[None, :].repeat(S, 0); Vv = (1 - np.linspace(0, 1, S))[:, None].repeat(S, 1)
X, Y = np.meshgrid(np.arange(S), np.arange(S))
base = np.full((S, S), .84) + np.sin((X + Y) * 1.9) * .012 + rng.normal(0, .007, (S, S))
n = rng.normal(0, 1, (S // 48 + 2, S // 48 + 2)); n = (n - n.min()) / (n.max() - n.min()) - .5
base += np.asarray(Image.fromarray((n * 255 + 128).clip(0, 255).astype(np.uint8)).resize((S, S), Image.BICUBIC), float) / 255 * .03 - .015
def vz(z): return .02 + (z - .05) * .95
leg = Vv < .785
# pressed crease down the front and back: a light ridge with a soft shadow beside it
for cu in (.25, .75):
    base += np.where(leg, .05 * np.exp(-((U - cu) / .004) ** 2) - .03 * np.exp(-((U - cu - .012) / .008) ** 2), 0)
# soft folds behind the knee and a little break above the cuff
for cv in (vz(.47) - .012, vz(.47) + .012):
    base -= np.where(leg, .03 * np.exp(-((U - .75) / .07) ** 2 - ((Vv - cv) / .006) ** 2), 0)
base -= np.where(leg, .03 * np.exp(-((U - .25) / .08) ** 2 - ((Vv - vz(.16)) / .008) ** 2), 0)
img = Image.fromarray((np.clip(base, 0, 1) * 255).astype(np.uint8), 'L').convert('RGB')
d = ImageDraw.Draw(img)
P = lambda u, v: (u * S, (1 - v) * S)
DARK, THREAD = (124, 124, 124), (178, 178, 178)
def line(pts, col, w): d.line([P(*p) for p in pts], fill=col, width=w, joint='curve')
def dashed(pts, col=THREAD, w=2, on=5, off=4):
    q = [P(*p) for p in pts]
    for (x0, y0), (x1, y1) in zip(q, q[1:]):
        L = math.hypot(x1 - x0, y1 - y0); k = max(1, int(L / (on + off)))
        for i in range(k):
            t0, t1 = i / k, (i + on / (on + off)) / k
            d.line([(x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0), (x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1)], fill=col, width=w)
def curve(f, a, b, k=24): return [f(a + (b - a) * i / k) for i in range(k + 1)]
# ---------- legs
line([(.5, .02), (.5, .79)], DARK, 3); dashed([(.49, .14), (.49, .79)])          # outseam
for u in (0, 1): line([(u, .02), (u, .79)], DARK, 3)                               # inseam
# cuff: turned-up band with its fold edge at the top and a seam line at the hem
c0, c1 = vz(.085), vz(.135)
d.rectangle([P(0, c1), P(1, c0)], fill=(206, 206, 206))
line([(0, c1), (1, c1)], (110, 110, 110), 3); line([(0, c1 - .004), (1, c1 - .004)], (230, 230, 230), 2)
line([(0, c0 + .003), (1, c0 + .003)], (150, 150, 150), 2)
for u in (0, .5, 1): line([(u, c0), (u, c1)], DARK, 2)
d.rectangle([P(0, c0), P(1, 0)], fill=(180, 180, 180))
# ---------- pelvis
d.rectangle([P(0, .99), P(1, .942)], fill=(196, 196, 196)); line([(0, .942), (1, .942)], DARK, 3)
dashed([(0, .948), (1, .948)]); dashed([(0, .984), (1, .984)])
for u in (.20, .46, .72, .97):                                                       # belt loops
    d.rectangle([P(u - .011, .996), P(u + .011, .936)], fill=(176, 176, 176)); dashed([(u - .006, .99), (u - .006, .942)], w=1); dashed([(u + .006, .99), (u + .006, .942)], w=1)
c = P(.012, .966); d.ellipse([c[0] - 8, c[1] - 8, c[0] + 8, c[1] + 8], fill=(168, 168, 168), outline=(98, 98, 98), width=2)   # waist button
line([(.5, .79), (.5, .942)], DARK, 3); line([(.998, .79), (.998, .942)], DARK, 2); line([(.003, .80), (.003, .942)], DARK, 4)
dashed(curve(lambda t: (.05 - .05 * max(0, (t - .74) / .26) ** 1.5, .942 - .11 * t), 0, 1, 20))   # fly J-stitch
# slant front pockets
line([(.25, .942), (.47, .85)], DARK, 4); dashed([(.26, .933), (.475, .842)])
# back: two darts and two buttoned welt pockets
for u0, u1 in ((.60, .86),):
    d.rectangle([P(u0, .905), P(u1, .893)], fill=(104, 104, 104)); line([(u0, .899), (u1, .899)], (70, 70, 70), 2)
    dashed([(u0 - .004, .911), (u1 + .004, .911)]); dashed([(u0 - .004, .887), (u1 + .004, .887)])
    c = P((u0 + u1) / 2, .88); d.ellipse([c[0] - 7, c[1] - 7, c[0] + 7, c[1] + 7], fill=(168, 168, 168), outline=(96, 96, 96), width=2)
for u in (.66, .80): line([(u, .935), (u + .004, .91)], (150, 150, 150), 2)
img = img.filter(ImageFilter.GaussianBlur(.6))
img.convert('L').save(sys.argv[-1]); print('saved')
