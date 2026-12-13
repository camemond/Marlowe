"""Grey cotton canvas texture for the thrift store Shorts (tinted in game by the pants colour).
UVs as build_shorts.py: legs u 0 inseam, .25 front, .5 outer side, .75 back, v = .02 + (z - .05) * .95 (the shorts
legs use z .528-.765); pelvis u 0 front centre .. 1 back centre, v .785 .. .99. The rolled hem runs from z .528 to .568.
Usage: python3 -I tex_shorts.py out.png"""
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
S = 1024
rng = np.random.default_rng(59)
U = np.linspace(0, 1, S)[None, :].repeat(S, 0); Vv = (1 - np.linspace(0, 1, S))[:, None].repeat(S, 1)
X, Y = np.meshgrid(np.arange(S), np.arange(S))
base = np.full((S, S), .83) + (np.sin(X * 1.6) * np.sin(Y * 1.6)) * .018 + rng.normal(0, .009, (S, S))  # plain canvas weave
n = rng.normal(0, 1, (S // 48 + 2, S // 48 + 2)); n = (n - n.min()) / (n.max() - n.min()) - .5
base += np.asarray(Image.fromarray((n * 255 + 128).clip(0, 255).astype(np.uint8)).resize((S, S), Image.BICUBIC), float) / 255 * .03 - .015
def vz(z): return .02 + (z - .05) * .95
leg = Vv < .785
# soft folds at the hip crease and across the front of the thigh
for cv in (vz(.70), vz(.66)):
    base -= np.where(leg, .025 * np.exp(-((U - .25) / .09) ** 2 - ((Vv - cv) / .006) ** 2), 0)
base -= np.where(leg, .025 * np.exp(-((U - .75) / .08) ** 2 - ((Vv - vz(.62)) / .007) ** 2), 0)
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
line([(.5, vz(.52)), (.5, .79)], DARK, 3); dashed([(.49, vz(.57)), (.49, .79)])          # outseam
for u in (0, 1): line([(u, vz(.52)), (u, .79)], DARK, 3)                                  # inseam
for u in (.01, .99): dashed([(u, vz(.57)), (u, .79)])
# rolled hem: fold at the top, stitching inside the roll
c0, c1 = vz(.528), vz(.568)
d.rectangle([P(0, c1), P(1, c0)], fill=(206, 206, 206))
line([(0, c1), (1, c1)], (108, 108, 108), 3); line([(0, c1 - .004), (1, c1 - .004)], (232, 232, 232), 2)
dashed([(0, c0 + .008), (1, c0 + .008)]); line([(0, c0 + .002), (1, c0 + .002)], (150, 150, 150), 2)
for u in (0, .5, 1): line([(u, c0), (u, c1)], DARK, 2)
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
# back: two patch pockets with a top hem and bar tacks
for u0, u1 in ((.60, .86),):
    d.rectangle([P(u0, .915), P(u1, .815)], fill=(196, 196, 196), outline=(112, 112, 112), width=3)
    line([(u0, .898), (u1, .898)], (140, 140, 140), 2); dashed([(u0 + .006, .906), (u1 - .006, .906)])
    dashed([(u0 + .006, .898), (u0 + .006, .822), (u1 - .006, .822), (u1 - .006, .898)])
    for u in (u0 + .004, u1 - .004): d.rectangle([P(u - .003, .915), P(u + .003, .905)], fill=(110, 110, 110))
img = img.filter(ImageFilter.GaussianBlur(.6))
img.convert('L').save(sys.argv[-1]); print('saved')
