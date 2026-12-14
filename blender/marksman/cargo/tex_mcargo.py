"""Textures for the Marksmanship Cargo pants (14 Dec 2026; designed by Claude, no reference; olive from the 2D item #5e6448).
UVs as build_mcargo.py / build_cargo.py: legs u 0 inseam, .25 front, .5 outer side, .75 back, v = .02 + (z - .05) * .95;
pelvis u 0 front centre .. 1 back centre, v .785 .. .99. Pocket faces keep the side's UVs (u .417-.583).
A: field cargo in olive ripstop (grid weave, thigh and calf bellows pockets with flaps, reinforced knees, gathered ankle).
B: rag-sewn cargo (panels of olive rags in different shades stitched together, thigh pockets, frayed ragged hem, grime).
Usage: python3 -I tex_mcargo.py <A|B> out.png"""
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
D, OUT = sys.argv[1], sys.argv[2]
S = 1024
rng = np.random.default_rng(41 if D == 'A' else 43)
U = np.linspace(0, 1, S)[None, :].repeat(S, 0); Vv = (1 - np.linspace(0, 1, S))[:, None].repeat(S, 1)
X, Y = np.meshgrid(np.arange(S), np.arange(S))
OLIVE = np.array([0x5e, 0x64, 0x48], float) / 255
def vz(z): return .02 + (z - .05) * .95
def noise(cell, seed):
    r = np.random.default_rng(seed); n = r.normal(0, 1, (S // cell + 2, S // cell + 2))
    n = (n - n.min()) / (n.max() - n.min())
    return np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((S, S), Image.BICUBIC), float) / 255 - .5
leg = Vv < .785
shade = 1 + rng.normal(0, .018, (S, S)) + noise(32, 3) * .08
if D == 'A':
    # ripstop: fine weave with a heavier thread every 5 mm (about 16 px)
    shade += np.sin(X * 2.1) * .012 + np.sin(Y * 2.1) * .012
    shade -= ((X % 16 < 1.5) | (Y % 16 < 1.5)) * .045
else:
    shade += np.sin((X + Y) * 1.25) * .015
    # rag panels: each patch of the leg a different shade of olive (and a little browner or greener)
    seeds = [(rng.uniform(0, 1), rng.uniform(.05, .99)) for _ in range(22)]
    best = np.full((S, S), 9.); lab = np.zeros((S, S), int); warp = noise(48, 9) * .05
    for i, (su, sv) in enumerate(seeds):
        du = np.abs(U - su); du = np.minimum(du, 1 - du)
        dd = np.hypot(du, (Vv - sv) * .8) + warp; m = dd < best; best[m] = dd[m]; lab[m] = i
    tones = rng.uniform(.80, 1.18, len(seeds)); hue = rng.uniform(-.06, .06, len(seeds))
    shade *= tones[lab]
col = OLIVE[None, None, :] * shade[..., None]
if D == 'B':
    col[..., 0] *= 1 + hue[lab]; col[..., 2] *= 1 - hue[lab]
def g(cu, cv, su, sv): return np.exp(-((U - cu) / su) ** 2 - ((Vv - cv) / sv) ** 2)
# wear: lighter knees and seat, grime toward the hem
col *= (1 + np.where(leg, .10 * g(.25, vz(.52), .08, .05), 0))[..., None]
col *= (1 - np.where(leg, .28 * np.clip((vz(.20) - Vv) / (vz(.20) - vz(.07)), 0, 1), 0))[..., None]
img = Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8), 'RGB')
d = ImageDraw.Draw(img)
P = lambda u, v: (u * S, (1 - v) * S)
c8 = lambda f: tuple(int(x * 255 * f) for x in OLIVE)
DARK, LITE, THREAD = c8(.55), c8(1.25), (176, 166, 128)
def dashed(pts, col=THREAD, w=2, on=6, off=4):
    q = [P(*p) for p in pts]
    for (x0, y0), (x1, y1) in zip(q, q[1:]):
        L = math.hypot(x1 - x0, y1 - y0); k = max(1, int(L / (on + off)))
        for i in range(k):
            t0, t1 = i / k, (i + on / (on + off)) / k
            d.line([(x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0), (x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1)], fill=col, width=w)
def seam(pts, both=True):
    d.line([P(*p) for p in pts], fill=DARK, width=3)
    dashed([(u + .006, v) for u, v in pts])
    if both: dashed([(u - .006, v) for u, v in pts])
def flap(u0, u1, z0, z1, snaps=2):
    v0, v1 = vz(z0), vz(z1)
    d.rectangle([P(u0, v0), P(u1, v1)], fill=c8(.92), outline=DARK, width=3)
    d.line([P(u0, v1), P(u1, v1)], fill=c8(.45), width=4)
    dashed([(u0 + .008, v1 + .008), (u1 - .008, v1 + .008)])
    for k in range(snaps):
        cu = u0 + (u1 - u0) * (k + 1) / (snaps + 1); x, y = P(cu, v1 + .015)
        d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(70, 66, 52), outline=(40, 38, 30))
# outseam and inseam (legs)
seam([(.5, vz(.79)), (.5, vz(.05))], both=False); seam([(0.002, vz(.79)), (0.002, vz(.05))], both=False); seam([(.998, vz(.79)), (.998, vz(.05))], both=False)
# thigh pocket (bellows face sits on u .417-.583, z .54-.70): outline, flap
d.rectangle([P(.425, vz(.70)), P(.575, vz(.545))], outline=DARK, width=3)
dashed([(.432, vz(.69)), (.432, vz(.552)), (.568, vz(.552)), (.568, vz(.69))])
flap(.42, .58, .705, .655)
if D == 'A':
    # calf pocket and flap, reinforced knee panels, gathered ankle with a drawcord
    d.rectangle([P(.43, vz(.39)), P(.57, vz(.255))], outline=DARK, width=3)
    flap(.425, .575, .395, .36, 1)
    for u0, u1 in ((.15, .35),):
        d.rectangle([P(u0, vz(.60)), P(u1, vz(.42))], outline=DARK, width=3)
        dashed([(u0 + .008, vz(.592)), (u1 - .008, vz(.592)), (u1 - .008, vz(.428)), (u0 + .008, vz(.428)), (u0 + .008, vz(.592))])
    for i in range(48):
        u = i / 48 + .01; d.line([P(u, vz(.11)), P(u + .004, vz(.075))], fill=c8(.6), width=2)
    d.line([P(0, vz(.105)), P(1, vz(.105))], fill=DARK, width=3); d.line([P(.47, vz(.10)), P(.49, vz(.06))], fill=THREAD, width=3)
else:
    # stitched rag panel edges
    lab2 = Image.fromarray((lab * 11 % 256).astype(np.uint8))
    e = np.asarray(lab2.filter(ImageFilter.FIND_EDGES)) > 0
    a = np.asarray(img).copy(); a[e] = (np.array(DARK) * .9).astype(np.uint8)
    yy, xx = np.nonzero(e); keep = ((xx + yy) % 9) < 4
    for x, y in zip(xx[keep][::3], yy[keep][::3]):
        if 2 < x < S - 3 and 2 < y < S - 3: a[y - 1:y + 1, x + 3:x + 5] = THREAD
    img = Image.fromarray(a); d = ImageDraw.Draw(img)
    # frayed hem: loose threads hanging below the ragged edge
    for i in range(160):
        u = rng.uniform(0, 1); v0 = vz(.075) + rng.uniform(-.004, .01); L = rng.uniform(.006, .02)
        d.line([P(u, v0), P(u + rng.uniform(-.004, .004), v0 - L)], fill=c8(rng.uniform(.7, 1.2)), width=1)
    d.line([P(0, vz(.088)), P(1, vz(.088))], fill=c8(.5), width=2)
# pelvis: waistband with belt loops, fly, front pockets, back pockets
pv = lambda z: .785 + (z - .855) / (1.065 - .855) * .205
d.rectangle([P(0, pv(1.065)), P(1, pv(1.03))], fill=c8(.82)); d.line([P(0, pv(1.03)), P(1, pv(1.03))], fill=DARK, width=3)
for u in (.18, .46, .72, .95): d.rectangle([P(u - .008, pv(1.068)), P(u + .008, pv(1.02))], fill=c8(.7), outline=DARK)
d.line([P(.02, pv(1.03)), P(.02, pv(.9))], fill=DARK, width=3); dashed([(.045, pv(1.025)), (.045, pv(.92)), (.01, pv(.89))])
d.line([P(.2, pv(1.03)), P(.36, pv(.93))], fill=DARK, width=3)
d.rectangle([P(.66, pv(1.0)), P(.84, pv(.9))], outline=DARK, width=3); flap(.655, .845, 1.0, 1.0, 1) if False else d.rectangle([P(.655, pv(1.01)), P(.845, pv(.975))], fill=c8(.9), outline=DARK, width=3)
img.save(OUT); print('ok', OUT)
