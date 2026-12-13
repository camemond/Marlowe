"""Grey jeans texture for the thrift store Jeans (tinted in game by the pants colour). Usage: python3 -I tex_jeans.py out.png"""
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
S = 1024
rng = np.random.default_rng(7)
U = np.linspace(0, 1, S)[None, :].repeat(S, 0); Vv = (1 - np.linspace(0, 1, S))[:, None].repeat(S, 1)
base = np.full((S, S), .86)
# denim slub: faint vertical streaks + fine noise
streak = rng.normal(0, 1, S); streak = np.convolve(streak, np.ones(3) / 3, 'same')
base += streak[None, :] * .018 + rng.normal(0, .012, (S, S))
def g(cu, cv, su, sv, a):  # soft fade blob
    return a * np.exp(-((U - cu) / su) ** 2 - ((Vv - cv) / sv) ** 2)
leg = Vv < .785
# leg fades (u: 0 inseam, .25 front, .5 outer side, .75 back): front thigh, knee, back of thigh
base += np.where(leg, g(.26, .64, .09, .12, .085) + g(.25, .47, .06, .04, .06) + g(.74, .66, .10, .10, .035), 0)
# pelvis fades (u: 0 front centre, .5 side, 1 back centre): seat
base += np.where(~leg, g(.85, .83, .12, .05, .05), 0)
img = Image.fromarray((np.clip(base, 0, 1) * 255).astype(np.uint8), 'L').convert('RGB')
d = ImageDraw.Draw(img)
P = lambda u, v: (u * S, (1 - v) * S)
DARK, SEAM, THREAD = (128, 128, 128), (150, 150, 150), (238, 238, 238)
def line(pts, col, w): d.line([P(*p) for p in pts], fill=col, width=w, joint='curve')
def dashed(pts, col=THREAD, w=2, on=7, off=4):
    q = [P(*p) for p in pts]
    for (x0, y0), (x1, y1) in zip(q, q[1:]):
        L = math.hypot(x1 - x0, y1 - y0); n = max(1, int(L / (on + off)))
        for i in range(n):
            t0, t1 = i / n, (i + on / (on + off)) / n
            d.line([(x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0), (x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1)], fill=col, width=w)
def curve(f, a, b, n=24): return [f(a + (b - a) * i / n) for i in range(n + 1)]
# ---------- legs ----------
# outseam (outer side, u .5): seam line with one row of stitching beside it
line([(.5, .02), (.5, .79)], DARK, 3); dashed([(.488, .03), (.488, .79)])
# inseam (u 0 / 1): flat-felled, two rows of stitching
for u in (0, 1): line([(u, .02), (u, .79)], DARK, 4)
for u in (.012, .024, .976, .988): dashed([(u, .03), (u, .79)])
# hem: folded band with a stitch row
d.rectangle([P(0, .034), P(1, .002)], fill=(176, 176, 176)); line([(0, .034), (1, .034)], DARK, 2); dashed([(0, .026), (1, .026)])
# whiskers at the front top of the thigh (fanning out from the crotch side)
for i, (a, l) in enumerate([(-.18, .13), (-.05, .15), (.07, .14), (.19, .11)]):
    v0 = .735 - i * .016; u0 = .09 + i * .012
    pts = curve(lambda t: (u0 + t * l, v0 + t * l * a * .6 - t * t * .01), 0, 1, 8)
    line(pts, (246, 246, 246), 7)
# back-of-knee creases
for i in range(3):
    v0 = .455 + i * .014
    line(curve(lambda t: (.70 + t * .10, v0 + math.sin(t * math.pi) * .006), 0, 1, 10), (150, 150, 150), 3)
# break creases just above the hem at the front: short slanted strokes
for u0, v0, du, dv in [(.17, .075, .05, .012), (.23, .092, .06, -.010), (.30, .072, .05, .014)]:
    line([(u0, v0), (u0 + du, v0 + dv)], (168, 168, 168), 4)
# ---------- pelvis (u 0 front centre .. .5 side .. 1 back centre; v .785 junction .. .99 waist top) ----------
# waistband
d.rectangle([P(0, .99), P(1, .952)], fill=(184, 184, 184)); line([(0, .952), (1, .952)], DARK, 3)
dashed([(0, .957), (1, .957)]); dashed([(0, .985), (1, .985)])
for u in (.17, .45, .72, .96):  # belt loops
    d.rectangle([P(u - .012, .995), P(u + .012, .946)], fill=(160, 160, 160)); dashed([(u - .007, .99), (u - .007, .95)], w=1); dashed([(u + .007, .99), (u + .007, .95)], w=1)
d.ellipse([P(.012, .978)[0] - 9, P(.012, .978)[1] - 9, P(.012, .978)[0] + 9, P(.012, .978)[1] + 9], fill=(214, 214, 214), outline=(110, 110, 110), width=2)
# side seam and back centre seam
line([(.5, .79), (.5, .95)], DARK, 3); dashed([(.488, .79), (.488, .95)])
line([(.998, .79), (.998, .95)], SEAM, 2); dashed([(.988, .80), (.988, .89)], w=1)
# fly: front centre line and a J of stitching
line([(.003, .80), (.003, .95)], DARK, 4)
dashed(curve(lambda t: (.055 - .055 * max(0, (t - .75) / .25) ** 1.5, .95 - .13 * t), 0, 1, 20))
# front pocket opening (curved, from the waistband to the side seam) + coin pocket
fp = curve(lambda t: (.20 + .26 * t, .952 - .075 * math.sin(t * math.pi / 2) ** 1.4), 0, 1, 20)
line(fp, DARK, 4); dashed([(x + .006, y - .012) for x, y in fp])
d.rectangle([P(.255, .945), P(.335, .905)], outline=(150, 150, 150), width=2); dashed([(.258, .938), (.332, .938)])
# back yoke: V from the side seam up to the waistband at the back... dips to the back centre
yk = [(.5, .94), (.75, .915), (1, .895)]
line(yk, DARK, 3); dashed([(u, v + .012) for u, v in yk]); dashed([(u, v + .022) for u, v in yk])
# back patch pocket
pk = [(.66, .893), (.93, .885), (.925, .825), (.80, .805), (.67, .83)]
d.polygon([P(*p) for p in pk], fill=(200, 200, 200), outline=(118, 118, 118))
line(pk + [pk[0]], (118, 118, 118), 3)
dashed([(u + (.008 if u < .8 else -.008), v - .006) for u, v in pk[2:]] + [(pk[0][0] + .008, pk[0][1] - .006)])
dashed([(.665, .872), (.925, .864)]); dashed([(.665, .865), (.925, .857)])
img = img.filter(ImageFilter.GaussianBlur(.6))
img.convert('L').save(sys.argv[1])
print('saved')
