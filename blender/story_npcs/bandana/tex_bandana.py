"""Bandana texture (16 Dec 2026; designed by Claude from the 2D icon: red #b8322a with cream marks; no reference).
Baked colour (the page doesn't tint it). v 0-.14 is the hemmed border with a row of dots, above it scattered small diamonds.
Tiles in u. Usage: python3 tex_bandana.py <out.png>"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
S = 256; rng = np.random.default_rng(7)
R = np.array([184, 50, 42], float); CR = (240, 232, 216)
f = 1 + rng.normal(0, .03, (S, S)); f += .03 * ((np.arange(S)[None, :] + np.arange(S)[:, None]) // 2 % 2) - .015
im = Image.fromarray(np.clip(R[None, None] * f[..., None], 0, 255).astype(np.uint8), 'RGB'); d = ImageDraw.Draw(im)
Y = lambda v: (1 - v) * S
d.rectangle([0, Y(.14), S, S], fill=(150, 38, 32)); d.line([0, Y(.14), S, Y(.14)], fill=CR, width=2); d.line([0, Y(.02), S, Y(.02)], fill=(110, 26, 22), width=2)
for x in range(8, S, 16): d.ellipse([x - 3, Y(.08) - 3, x + 3, Y(.08) + 3], fill=CR)
def dia(x, y, r): d.polygon([(x, y - r), (x + r * .7, y), (x, y + r), (x - r * .7, y)], fill=CR)
for j, v in enumerate((.26, .42, .58, .74, .90)):
    for i in range(4):
        x = (i + (.5 if j % 2 else 0)) * S / 4 + 16; dia(x % S, Y(v), 7)
        for dx, dy in ((-11, 0), (11, 0), (0, -11), (0, 11)): d.ellipse([x % S + dx - 1.5, Y(v) + dy - 1.5, x % S + dx + 1.5, Y(v) + dy + 1.5], fill=CR)
im.filter(ImageFilter.GaussianBlur(.4)).save(sys.argv[1]); print('ok')
