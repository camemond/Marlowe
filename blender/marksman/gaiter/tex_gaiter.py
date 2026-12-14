"""Neck gaiter textures (14 Dec 2026, designed by Claude, no reference; olive from the 2D item #4c5238 / #5e6448).
UVs from build_gaiter.py: u = angle round the head (0 front, .5 back), v = (z - 1.43) / .25 (top edge about .87 in front, .6 at the back).
A: knit jersey tube, heathered olive, fine knit, a ribbed band at the top edge and the bottom, a flat seam at the back.
B: rag wrap: strips of olive rag in different shades sewn together, stitched seam at the back, frayed top edge.
Usage: python3 -I tex_gaiter.py <A|B> out.png"""
import sys, math, numpy as np
from PIL import Image, ImageDraw
D, OUT = sys.argv[1:3]; S = 512
rng = np.random.default_rng(5 if D == 'A' else 6)
X, Y = np.meshgrid(np.arange(S), np.arange(S)); U = X / S; Vv = 1 - Y / S
OL = np.array([0x4c, 0x52, 0x38], float) / 255
def noise(cell, seed):
    r = np.random.default_rng(seed); n = r.normal(0, 1, (S // cell + 2, S // cell + 2)); n = (n - n.min()) / (n.max() - n.min())
    return np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((S, S), Image.BICUBIC), float) / 255 - .5
sh = 1 + rng.normal(0, .03, (S, S)) + noise(16, 2) * .10
if D == 'A':
    sh += np.sin(X * 1.6) * .03 * (np.sin(Y * 3.1) > 0)          # stockinette V rows
    top = 1 - np.clip((Vv - .55) / .3, 0, 1); rib = (np.sin(X * .9) > 0) * .07
    sh -= np.where((Vv < .12) | (Vv > .80), rib, 0)
else:
    # rag strips wrapped round: bands of height with their own shade, slanting a little
    band = ((Vv * 6 + U * .8 + noise(64, 4) * .6) // 1).astype(int)
    tones = rng.uniform(.78, 1.22, 40); sh *= tones[band % 40]
    edge = np.abs(((Vv * 6 + U * .8 + noise(64, 4) * .6) % 1) - .5) > .47
    sh = np.where(edge, sh * .7, sh)
col = OL[None, None, :] * sh[..., None]
col *= (1 + .08 * np.exp(-((U - .02) / .06) ** 2 - ((Vv - .7) / .12) ** 2))[..., None]   # worn where the nose rubs
img = Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(img)
DARK = tuple(int(c * 255 * .55) for c in OL); TH = (150, 146, 110)
x = int(.5 * S); d.line([(x, 0), (x, S)], fill=DARK, width=3)
for y in range(0, S, 9): d.line([(x - 5, y), (x - 5, y + 5)], fill=TH if D == 'B' else DARK, width=1); d.line([(x + 5, y), (x + 5, y + 5)], fill=TH if D == 'B' else DARK, width=1)
if D == 'B':
    for i in range(260):
        u = rng.uniform(0, 1); v0 = .60 + .27 * max(0, math.cos(u * 2 * math.pi)) ** 1.6
        y0 = (1 - v0) * S; L = rng.uniform(3, 10); d.line([(u * S, y0), (u * S + rng.uniform(-2, 2), y0 - L)], fill=tuple(int(c * 255 * rng.uniform(.8, 1.3)) for c in OL), width=1)
img.save(OUT); print('ok')
