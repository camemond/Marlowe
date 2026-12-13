"""Grey polyester tricot texture for the thrift store Track pants (tinted in game by the pants colour; the side stripe
material 'trackp_stripe' reads the same image, tinted by a light mix of the pants colour).
UVs as build_track.py: legs u 0 inseam, .25 front, .5 outer side, .75 back, v = .02 + (z - .05) * .95;
pelvis u 0 front centre .. 1 back centre, v .785 .. .99. Side stripe faces: legs u .472-.528, pelvis u .444-.556.
Usage: python3 -I tex_track.py out.png"""
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
S = 1024
rng = np.random.default_rng(47)
U = np.linspace(0, 1, S)[None, :].repeat(S, 0); Vv = (1 - np.linspace(0, 1, S))[:, None].repeat(S, 1)
X, Y = np.meshgrid(np.arange(S), np.arange(S))
# tricot: smooth, very fine vertical knit, faint mottling
base = np.full((S, S), .80) + np.sin(X * 2.1) * .008 + rng.normal(0, .006, (S, S))
n = rng.normal(0, 1, (S // 64 + 2, S // 64 + 2)); n = (n - n.min()) / (n.max() - n.min()) - .5
base += np.asarray(Image.fromarray((n * 255 + 128).clip(0, 255).astype(np.uint8)).resize((S, S), Image.BICUBIC), float) / 255 * .03 - .015
def vz(z): return .02 + (z - .05) * .95
leg = Vv < .785
# soft folds: behind the knee, a few gathers above the ankle, sheen along the front of the thigh
for cv in (vz(.47) - .01, vz(.47) + .015):
    base -= np.where(leg, .035 * np.exp(-((U - .75) / .06) ** 2 - ((Vv - cv) / .006) ** 2), 0)
for k, cv in enumerate((vz(.13), vz(.16), vz(.195))):
    for cu in (.18, .34, .62, .86):
        base -= np.where(leg, .03 * np.exp(-((U - cu - .01 * k) / .035) ** 2 - ((Vv - cv) / .005) ** 2), 0)
base += np.where(leg, .035 * np.exp(-((U - .25) / .09) ** 2 - ((Vv - vz(.62)) / .12) ** 2), 0)
img = Image.fromarray((np.clip(base, 0, 1) * 255).astype(np.uint8), 'L').convert('RGB')
d = ImageDraw.Draw(img)
P = lambda u, v: (u * S, (1 - v) * S)
DARK, THREAD = (118, 118, 118), (170, 170, 170)
def line(pts, col, w): d.line([P(*p) for p in pts], fill=col, width=w, joint='curve')
def dashed(pts, col=THREAD, w=2, on=5, off=4):
    q = [P(*p) for p in pts]
    for (x0, y0), (x1, y1) in zip(q, q[1:]):
        L = math.hypot(x1 - x0, y1 - y0); k = max(1, int(L / (on + off)))
        for i in range(k):
            t0, t1 = i / k, (i + on / (on + off)) / k
            d.line([(x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0), (x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1)], fill=col, width=w)
# ---------- legs
for u in (0, 1): line([(u, .02), (u, .79)], DARK, 3)                       # inseam
for u in (.008, .992): dashed([(u, .04), (u, .79)])
d.rectangle([P(0, .032), P(1, 0)], fill=(192, 192, 192)); line([(0, .032), (1, .032)], DARK, 2); dashed([(0, .025), (1, .025)])  # narrow hem
# ankle zips at the back of the outer side
zu = .655; z0, z1 = vz(.085), vz(.21)
d.rectangle([P(zu - .007, z1), P(zu + .007, z0)], fill=(140, 140, 140))
for i in range(int((z1 - z0) * S / 3)):
    v = z0 + i * 3 / S; d.line([P(zu - .004, v), P(zu + .004, v)], fill=(96, 96, 96) if i % 2 else (165, 165, 165), width=1)
d.rectangle([P(zu - .004, z1 + .006), P(zu + .004, z1 - .002)], fill=(205, 205, 205))   # pull
dashed([(zu - .011, z0), (zu - .011, z1 + .004), (zu + .011, z1 + .004), (zu + .011, z0)])
# ---------- pelvis (v .785 .. .99)
d.rectangle([P(0, 1), P(1, .935)], fill=(0, 0, 0))
wb = np.array(img)[: int((1 - .935) * S) + 1].astype(float)   # elastic waistband: ribbed and gathered
h = wb.shape[0]; xx = np.arange(S)[None, :].repeat(h, 0)
wb[:] = (182 + np.sin(xx * .55) * 16 + np.sin(xx * .07 + 1.3) * 10 + rng.normal(0, 3, (h, S)))[:, :, None]
img.paste(Image.fromarray(wb.clip(0, 255).astype(np.uint8)), (0, 0)); d = ImageDraw.Draw(img)
line([(0, .935), (1, .935)], DARK, 3); dashed([(0, .942), (1, .942)]); dashed([(0, .928), (1, .928)])
for u in (.022,): d.ellipse([P(u - .006, .975), P(u + .006, .963)], fill=(70, 70, 70), outline=(200, 200, 200), width=2)   # drawcord eyelet
line([(0, .785), (0, .935)], DARK, 3); line([(1, .785), (1, .935)], DARK, 3)                                # centre seams
dashed([(.012, .80), (.012, .92)]); dashed([(.988, .80), (.988, .92)])
# side pockets: slanted openings just in front of the stripe
line([(.395, .925), (.43, .83)], DARK, 3); dashed([(.385, .925), (.42, .83)])
# back zip pocket
d.rectangle([P(.70, .885), P(.84, .874)], fill=(110, 110, 110)); line([(.70, .88), (.84, .88)], (80, 80, 80), 2)
d.rectangle([P(.835, .889), P(.845, .868)], fill=(200, 200, 200))
dashed([(.695, .893), (.845, .893)]); dashed([(.695, .866), (.845, .866)])
# ---------- stripe material area (faces read only this band): near white with piping at both edges
for (ua, ub), (va, vb) in (((.462, .538), (0, .785)), ((.434, .566), (.785, 1.0))):
    d.rectangle([P(ua, vb), P(ub, va)], fill=(236, 236, 236))
    span = ub - ua
    for e in (ua + span * .16, ub - span * .16):
        d.line([P(e, vb), P(e, va)], fill=(196, 196, 196), width=3)
d.rectangle([P(.474, .024), P(.526, .0)], fill=(212, 212, 212))     # stripe hem fold
d.rectangle([P(.434, 1.0), P(.566, .935)], fill=(226, 226, 226))    # stripe over the waistband
img = img.filter(ImageFilter.GaussianBlur(.6))
img.save(sys.argv[-1]); print('saved')
