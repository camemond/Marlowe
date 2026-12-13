"""Grey stonewash texture for the thrift store Ripped jeans (tinted in game by the pants colour).
UVs as build_ripped.py: legs u 0 inseam, .25 front, .5 outer side, .75 back, v = .02 + (z - .05) * .95;
pelvis u 0 front centre .. 1 back centre, v .785 .. .99.  Usage: python3 -I tex_ripped.py out.png"""
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
S = 1024
rng = np.random.default_rng(23)
U = np.linspace(0, 1, S)[None, :].repeat(S, 0); Vv = (1 - np.linspace(0, 1, S))[:, None].repeat(S, 1)
def blur_noise(sc, seed):
    r = np.random.default_rng(seed); n = r.normal(0, 1, (S // sc + 2, S // sc + 2))
    im = Image.fromarray(((n - n.min()) / (n.max() - n.min()) * 255).astype(np.uint8), 'L').resize((S, S), Image.BICUBIC)
    return np.asarray(im, float) / 255 - .5
# stonewash: mottled clouds, twill streaks, fine grain
base = np.full((S, S), .74) + blur_noise(24, 1) * .10 + blur_noise(8, 2) * .05
streak = np.convolve(rng.normal(0, 1, S), np.ones(2) / 2, 'same'); base += streak[None, :] * .02
diag = np.sin((U * S + Vv * S) * .9) * .012; base += diag + rng.normal(0, .014, (S, S))
def g(cu, cv, su, sv, a): return a * np.exp(-((U - cu) / su) ** 2 - ((Vv - cv) / sv) ** 2)
leg = Vv < .785
# heavy fades down the front of both thighs and the knees, lighter seat, dark creases behind the knee
base += np.where(leg, g(.25, .62, .10, .16, .20) + g(.25, .47, .07, .06, .10) + g(.74, .62, .09, .12, .08) + g(.25, .22, .08, .10, .06), 0)
base += np.where(~leg, g(.86, .84, .12, .06, .08) + g(.18, .86, .10, .05, .05), 0)
img = Image.fromarray((np.clip(base, 0, 1) * 255).astype(np.uint8), 'L').convert('RGB')
d = ImageDraw.Draw(img)
P = lambda u, v: (u * S, (1 - v) * S)
DARK, THREAD = (112, 112, 112), (232, 232, 232)
def line(pts, col, w): d.line([P(*p) for p in pts], fill=col, width=w, joint='curve')
def dashed(pts, col=THREAD, w=2, on=6, off=4):
    q = [P(*p) for p in pts]
    for (x0, y0), (x1, y1) in zip(q, q[1:]):
        L = math.hypot(x1 - x0, y1 - y0); n = max(1, int(L / (on + off)))
        for i in range(n):
            t0, t1 = i / n, (i + on / (on + off)) / n
            d.line([(x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0), (x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1)], fill=col, width=w)
def curve(f, a, b, n=24): return [f(a + (b - a) * i / n) for i in range(n + 1)]
r = np.random.default_rng(5)
def vz(z): return .02 + (z - .05) * .95
def fray_zone(u0, u1, z0, z1, pad=.018):
    """Worn, torn-denim patch round a rip (reads as an abraded patch where the other leg has no hole):
    a soft light area crossed by white weft threads, with no hard outline."""
    v0, v1 = vz(z0), vz(z1)
    cu, cv = (u0 + u1) / 2, (v0 + v1) / 2; su, sv = (u1 - u0) / 2 + pad, (v1 - v0) / 2 + pad
    m = np.exp(-(((U - cu) / (su * 1.1)) ** 2 + ((Vv - cv) / (sv * 1.1)) ** 2) * 1.6)
    a = np.asarray(img.convert('L'), float) / 255
    a = a * (1 - .6 * m) + .97 * .6 * m
    img.paste(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8), 'L').convert('RGB'))
    for k in range(int((v1 - v0 + 2 * pad) * S / 4)):
        v = v0 - pad + k * 4 / S
        a0 = u0 - pad * r.uniform(.2, .9); b0 = u1 + pad * r.uniform(.2, .9)
        d.line([P(a0, v), P(b0, v)], fill=(int(r.uniform(236, 255)),) * 3, width=2)
# rip zones (same UVs on both legs): knee .470-.535 across phi -30..30, thigh .655-.700
fray_zone(.1667, .3333, .470, .535)
fray_zone(.1667, .3333, .655, .700, pad=.014)
# small worn patch low on the shin and a nick above the right back pocket
# ---------- legs: seams
line([(.5, .02), (.5, .79)], DARK, 3); dashed([(.49, .05), (.49, .79)])
for u in (0, 1): line([(u, .02), (u, .79)], DARK, 4)
for u in (.011, .989): dashed([(u, .05), (u, .79)])
# raw cut hem: no fold, a frayed fringe of loose vertical threads and a ragged edge
d.rectangle([P(0, .022), P(1, 0)], fill=(206, 206, 206))
for k in range(260):
    u = r.uniform(0, 1); l = r.uniform(.006, .02)
    d.line([P(u, .0), P(u + r.uniform(-.002, .002), l)], fill=(int(r.uniform(215, 250)),) * 3, width=2)
line(curve(lambda u: (u, .022 + .004 * math.sin(u * 61) + .002 * math.sin(u * 173)), 0, 1, 120), (150, 150, 150), 2)
# whiskers: sharp light fans at the top front of both thighs
for i, (a, l) in enumerate([(-.22, .12), (-.10, .14), (.02, .15), (.12, .13), (.22, .10)]):
    v0 = .74 - i * .014; u0 = .085 + i * .011
    line(curve(lambda t: (u0 + t * l, v0 + t * l * a * .7 - t * t * .012), 0, 1, 8), (250, 250, 250), 6)
    line(curve(lambda t: (u0 + t * l, v0 - .004 + t * l * a * .7 - t * t * .012), 0, 1, 8), (150, 150, 150), 2)
# soft honeycomb creases behind the knee (light only)
for i in range(3):
    v0 = .45 + i * .015
    line(curve(lambda t: (.70 + t * .10, v0 + math.sin(t * math.pi * 2) * .004), 0, 1, 12), (226, 226, 226), 5)
# ---------- pelvis (low rise: the waistband starts at v .96)
d.rectangle([P(0, .962), P(1, .93)], fill=(196, 196, 196)); line([(0, .93), (1, .93)], DARK, 3)
dashed([(0, .935), (1, .935)]); dashed([(0, .957), (1, .957)])
for u in (.20, .47, .75, .97):  # belt loops, one frayed
    d.rectangle([P(u - .011, .966), P(u + .011, .926)], fill=(176, 176, 176)); dashed([(u - .006, .962), (u - .006, .93)], w=1); dashed([(u + .006, .962), (u + .006, .93)], w=1)
for k in range(8): d.line([P(.47 + r.uniform(-.011, .011), .926), P(.47 + r.uniform(-.011, .011), .918)], fill=(236, 236, 236), width=2)
c = P(.012, .946); d.ellipse([c[0] - 9, c[1] - 9, c[0] + 9, c[1] + 9], fill=(206, 206, 206), outline=(96, 96, 96), width=2)
line([(.5, .79), (.5, .93)], DARK, 3); dashed([(.49, .79), (.49, .93)])
line([(.998, .79), (.998, .93)], DARK, 2)
line([(.003, .80), (.003, .93)], DARK, 4)
dashed(curve(lambda t: (.05 - .05 * max(0, (t - .72) / .28) ** 1.5, .93 - .12 * t), 0, 1, 20))
# front pocket: straight slant from the waistband to the side seam
line([(.19, .93), (.46, .86)], DARK, 4); dashed([(.20, .92), (.465, .852)])
# back yoke and back pockets with a worn, frayed top edge
yk = [(.5, .915), (.75, .895), (1, .88)]
line(yk, DARK, 3); dashed([(u, v + .01) for u, v in yk])
pk = [(.66, .872), (.93, .865), (.925, .80), (.80, .785), (.67, .808)]
d.polygon([P(*p) for p in pk], fill=(206, 206, 206), outline=(110, 110, 110)); line(pk + [pk[0]], (110, 110, 110), 3)
for k in range(30):
    u = r.uniform(.67, .92); d.line([P(u, .87), P(u, .87 - r.uniform(.004, .012))], fill=(240, 240, 240), width=2)
dashed([(.67, .852), (.92, .845)])
img = img.filter(ImageFilter.GaussianBlur(.6))
img.convert('L').save(sys.argv[1]); print('saved')
