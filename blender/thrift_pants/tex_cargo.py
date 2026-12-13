"""Grey cotton twill texture for the thrift store Cargo pants (tinted in game by the pants colour).
UVs as build_cargo.py: legs u 0 inseam, .25 front, .5 outer side, .75 back, v = .02 + (z - .05) * .95;
pelvis u 0 front centre .. 1 back centre, v .785 .. .99. The cargo pocket face keeps the side's UVs (u .417-.583, z .54-.70).
Usage: python3 -I tex_cargo.py out.png"""
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
S = 1024
rng = np.random.default_rng(31)
U = np.linspace(0, 1, S)[None, :].repeat(S, 0); Vv = (1 - np.linspace(0, 1, S))[:, None].repeat(S, 1)
X, Y = np.meshgrid(np.arange(S), np.arange(S))
# cotton twill: fine diagonal ribs, soft mottling, grain
base = np.full((S, S), .82) + np.sin((X + Y) * 1.25) * .018 + rng.normal(0, .01, (S, S))
n = rng.normal(0, 1, (S // 32 + 2, S // 32 + 2)); n = (n - n.min()) / (n.max() - n.min()) - .5
base += np.asarray(Image.fromarray((n * 255 + 128).clip(0, 255).astype(np.uint8)).resize((S, S), Image.BICUBIC), float) / 255 * .05 - .025
def g(cu, cv, su, sv, a): return a * np.exp(-((U - cu) / su) ** 2 - ((Vv - cv) / sv) ** 2)
leg = Vv < .785
base += np.where(leg, g(.25, .60, .10, .14, .04) + g(.25, .45, .06, .04, .03), 0)
img = Image.fromarray((np.clip(base, 0, 1) * 255).astype(np.uint8), 'L').convert('RGB')
d = ImageDraw.Draw(img)
P = lambda u, v: (u * S, (1 - v) * S)
DARK, THREAD = (120, 120, 120), (178, 178, 178)
def line(pts, col, w): d.line([P(*p) for p in pts], fill=col, width=w, joint='curve')
def dashed(pts, col=THREAD, w=2, on=6, off=4):
    q = [P(*p) for p in pts]
    for (x0, y0), (x1, y1) in zip(q, q[1:]):
        L = math.hypot(x1 - x0, y1 - y0); k = max(1, int(L / (on + off)))
        for i in range(k):
            t0, t1 = i / k, (i + on / (on + off)) / k
            d.line([(x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0), (x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1)], fill=col, width=w)
def curve(f, a, b, k=24): return [f(a + (b - a) * i / k) for i in range(k + 1)]
def vz(z): return .02 + (z - .05) * .95
# ---------- legs
pv0, pv1 = vz(.54), vz(.70)          # cargo pocket face
pu0, pu1 = 150 / 360, 210 / 360
line([(.5, .03), (.5, pv0)], DARK, 3); line([(.5, pv1), (.5, .79)], DARK, 3)      # outseam, hidden under the pocket
dashed([(.49, .04), (.49, pv0)]); dashed([(.49, pv1), (.49, .79)])
for u in (0, 1): line([(u, .02), (u, .79)], DARK, 3)
for u in (.01, .99): dashed([(u, .04), (u, .79)])
d.rectangle([P(0, .045), P(1, 0)], fill=(196, 196, 196)); line([(0, .045), (1, .045)], DARK, 2); dashed([(0, .036), (1, .036)])  # hem
# articulated knee: a curved seam across the front with two darts below it
line(curve(lambda t: (.10 + .30 * t, vz(.47) + .012 * math.sin(t * math.pi)), 0, 1, 16), DARK, 3)
dashed(curve(lambda t: (.10 + .30 * t, vz(.47) + .012 * math.sin(t * math.pi) - .008), 0, 1, 16))
for u in (.19, .31): line([(u, vz(.47)), (u + .004, vz(.43))], DARK, 2)
# cargo pocket: box with a centre pleat, flap over the top third with two snaps
d.rectangle([P(pu0, pv1), P(pu1, pv0)], fill=(200, 200, 200))
for e in (.008, .016): d.rectangle([P(pu0 + e, pv1 - e), P(pu1 - e, pv0 + e)], outline=THREAD, width=2)
line([(.5, pv0 + .01), (.5, pv1 - .05)], (150, 150, 150), 4); line([(.505, pv0 + .01), (.505, pv1 - .05)], (226, 226, 226), 2)
fv = pv1 - .045
d.rectangle([P(pu0, pv1), P(pu1, fv)], fill=(214, 214, 214)); line([(pu0, fv), (pu1, fv)], (96, 96, 96), 4)
dashed([(pu0 + .006, fv + .007), (pu1 - .006, fv + .007)]); dashed([(pu0 + .006, pv1 - .006), (pu1 - .006, pv1 - .006)])
for u in (pu0 + .03, pu1 - .03):
    c = P(u, fv + .016); d.ellipse([c[0] - 8, c[1] - 8, c[0] + 8, c[1] + 8], fill=(150, 150, 150), outline=(90, 90, 90), width=2)
# ---------- pelvis
d.rectangle([P(0, .99), P(1, .945)], fill=(190, 190, 190)); line([(0, .945), (1, .945)], DARK, 3)
dashed([(0, .95), (1, .95)]); dashed([(0, .985), (1, .985)])
for u in (.17, .44, .70, .96):
    d.rectangle([P(u - .013, .995), P(u + .013, .94)], fill=(170, 170, 170)); dashed([(u - .007, .99), (u - .007, .945)], w=1); dashed([(u + .007, .99), (u + .007, .945)], w=1)
c = P(.012, .968); d.ellipse([c[0] - 9, c[1] - 9, c[0] + 9, c[1] + 9], fill=(160, 160, 160), outline=(96, 96, 96), width=2)
line([(.5, .79), (.5, .945)], DARK, 3); dashed([(.49, .79), (.49, .945)])
line([(.998, .79), (.998, .945)], DARK, 2)
line([(.003, .80), (.003, .945)], DARK, 4)
dashed(curve(lambda t: (.055 - .055 * max(0, (t - .72) / .28) ** 1.5, .945 - .12 * t), 0, 1, 20))
# front pockets: deep slant from the waistband to the side seam
line([(.22, .945), (.46, .84)], DARK, 4); dashed([(.23, .935), (.465, .832)])
# back: yoke-free seat with two flap pockets (button on each flap)
for u0 in (.66, .80):
    pass
pk0, pk1, pv_top, pv_bot = .64, .94, .905, .825
d.rectangle([P(pk0, pv_top), P(pk1, pv_bot)], fill=(198, 198, 198), outline=(110, 110, 110), width=3)
dashed([(pk0 + .006, pv_bot + .006), (pk1 - .006, pv_bot + .006)])
d.rectangle([P(pk0 - .004, pv_top + .004), P(pk1 + .004, pv_top - .028)], fill=(214, 214, 214), outline=(96, 96, 96), width=3)
dashed([(pk0 + .004, pv_top - .022), (pk1 - .004, pv_top - .022)])
c = P((pk0 + pk1) / 2, pv_top - .016); d.ellipse([c[0] - 8, c[1] - 8, c[0] + 8, c[1] + 8], fill=(150, 150, 150), outline=(90, 90, 90), width=2)
img = img.filter(ImageFilter.GaussianBlur(.6))
img.convert('L').save(sys.argv[1]); print('saved')
