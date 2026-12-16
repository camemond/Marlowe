"""Work gloves texture (item `gloves`, 16 Dec 2026; designed by Claude from the 2D icon: tan #c9a46a, darker cuff #8a6a3a; no reference).
Same UV layout as the marksman's gloves (build_mglove.py): u 0 wrist to 1 fingertips, v .5 back of the hand, v 0/1 palm.
Canvas back, knit rib cuff, leather palm and fingertips, seams. Usage: python3 tex_wglove.py out.png"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
S = 512; rng = np.random.default_rng(4); C = np.array([201, 164, 106], float)
f = 1 + rng.normal(0, .03, (S, S)); f += .04 * (np.arange(S)[None, :] % 4 < 2) * (np.arange(S)[:, None] % 4 < 2) - .01   # canvas weave
im = Image.fromarray(np.clip(C[None, None] * f[..., None], 0, 255).astype(np.uint8), 'RGB'); d = ImageDraw.Draw(im)
sh = lambda k, c=C: tuple(int(max(0, min(255, x * k))) for x in c)
P = lambda u, v: (u * S, (1 - v) * S); L = np.array([154, 116, 68], float)
# leather palm (v near 0/1) and fingertips all round
for lo, hi in ((0, .22), (.78, 1)): d.rectangle([P(.2, hi), P(1, lo)], fill=sh(1, L))
d.rectangle([P(.84, 1), P(1, 0)], fill=sh(1, L))
for v in (.22, .78): d.line([P(.2, v), P(.84, v)], fill=sh(.6, L), width=3)
d.line([P(.84, .78), P(.84, .22)], fill=sh(.6, L), width=3)
for i in range(0, 60): 
    for v in (.235, .765): d.line([P(.2 + i * .0107, v), P(.2 + i * .0107 + .005, v)], fill=sh(1.25), width=2)
# knit cuff (u 0-.2): darker, ribbed along the hand
d.rectangle([P(0, 1), P(.2, 0)], fill=(138, 106, 58))
for k in range(0, 40): d.line([P(0, k / 40), P(.2, k / 40)], fill=(112, 84, 44), width=3)
d.line([P(.2, 1), P(.2, 0)], fill=(90, 66, 34), width=4)
# knuckle seam and finger seams on the back
d.line([P(.58, .76), P(.58, .24)], fill=sh(.7), width=2)
for v in (.38, .46, .54, .62): d.line([P(.6, v), P(.84, v)], fill=sh(.78), width=2)
# grime
g = Image.fromarray((rng.random((S // 8, S // 8)) * 255).astype(np.uint8)).resize((S, S), Image.BICUBIC).filter(ImageFilter.GaussianBlur(6))
im = Image.composite(Image.new('RGB', (S, S), (70, 56, 40)), im, g.point(lambda v: max(0, v - 150) * 2 // 3))
im.filter(ImageFilter.GaussianBlur(.5)).save(sys.argv[1]); print('ok')
