"""Coyote trapper cap texture (17 Dec 2026; preview), after Cam's reference photo: tawny-gold coyote fur with cream and grey
under-fur and dark-tipped guard hairs, a darker brown fur lining, brown leather ties. Painted by Claude.
Atlas (v up, build_trapper.py): crown v .52-1 (VAR B: tawny leather #8a6c4c, four stitched panels), brim + flap outer fur
v .22-.50, lining v .09-.20, ties v 0-.07. Strands run along v (down the cap).
Usage: python3 tex_trapper.py out.png A|B|C"""
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
S = 1024; OUT, VAR = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else 'A').upper()
rng = np.random.default_rng(40)
img = Image.new('RGB', (S, S), (150, 112, 70)); d = ImageDraw.Draw(img)
Y = lambda v: (1 - v) * S
def fur(v0, v1, pal, base, n, ln=(14, 40), w=(2, 4)):
    d.rectangle([0, Y(v1), S, Y(v0)], fill=base)
    blot = rng.random((8, 32))   # broad colour patches like a real pelt
    for _ in range(n):
        x = rng.uniform(0, S); y = rng.uniform(Y(v1), Y(v0)); L = rng.uniform(*ln)
        pi = rng.choice(len(pal), p=None); c = np.array(pal[pi], float)
        b = blot[int((y - Y(v1)) / max(1, Y(v0) - Y(v1)) * 7.99), int(x / S * 31.99)]
        c = np.clip(c * (.85 + .3 * b) + rng.normal(0, 6, 3), 0, 255).astype(int)
        dx = rng.normal(0, 4)
        d.line([(x, y), (x + dx, y + L)], fill=tuple(c), width=int(rng.integers(w[0], w[1] + 1)))
COY = [(184, 146, 96), (196, 160, 110), (172, 134, 88), (206, 176, 128), (164, 132, 96)]
def pelt(v0, v1, top, bottom, n):
    """soft coyote pelt: a smooth tawny ground (greyer and darker toward v1, cream toward v0), broad patches, then long
    low-contrast strands, a few dark guard hairs; blurred so it reads as fur, not speckle"""
    y0, y1 = int(Y(v1)), int(Y(v0)); H = y1 - y0
    t = np.linspace(0, 1, H)[:, None, None]
    g = np.array(top, float)[None, None] * (1 - t) + np.array(bottom, float)[None, None] * t
    blot = np.asarray(Image.fromarray((rng.random((H // 32 + 2, S // 32 + 2)) * 255).astype(np.uint8)).resize((S, H), Image.BICUBIC), float) / 255
    a = np.array(img); a[y0:y1] = np.clip(g * (.92 + .16 * blot[..., None]), 0, 255).astype(np.uint8)
    lay = Image.fromarray(a); ld = ImageDraw.Draw(lay)
    for _ in range(n):
        x = rng.uniform(0, S); y = rng.uniform(y0, y1); L = rng.uniform(26, 64)
        c = np.array(COY[rng.integers(len(COY))], float) * (.9 + .2 * (1 - (y - y0) / H)) * rng.uniform(.92, 1.08)
        ld.line([(x, y), (x + rng.normal(0, 3), min(y1, y + L))], fill=tuple(np.clip(c, 0, 255).astype(int)), width=int(rng.integers(3, 6)))
    for _ in range(n // 25):
        x = rng.uniform(0, S); y = rng.uniform(y0, y1 - 20)
        ld.line([(x, y), (x + rng.normal(0, 2), min(y1, y + rng.uniform(20, 40)))], fill=(92, 76, 60), width=2)
    sm = lay.filter(ImageFilter.GaussianBlur(2.2)); img.paste(Image.blend(sm, lay, .35).crop((0, y0, S, y1)), (0, y0))
pelt(.52, 1.0, (150, 128, 104), (190, 150, 98), 9000)     # crown: grey-brown on top, tawny at the band
pelt(.22, .50, (192, 152, 100), (214, 188, 146), 6000)   # brim and flaps: tawny to cream at the edge
fur(.09, .20, [(84, 58, 40), (70, 48, 34), (100, 72, 50), (60, 42, 30)], (74, 52, 36), 6000, (10, 26))
d.rectangle([0, Y(.07), S, Y(0)], fill=(110, 76, 50))
for _ in range(900):
    x = rng.uniform(0, .15 * S); y = rng.uniform(Y(.07), S); d.point((x, y), fill=(92, 62, 40))
for x in (4, int(.15 * S) - 6):
    d.line([(x, Y(.07)), (x, S)], fill=(150, 112, 80), width=2)
if VAR == 'B':   # leather crown, four stitched panels
    a = np.array(img); yy0, yy1 = int(Y(1)), int(Y(.52))
    n = rng.normal(0, 1, (yy1 - yy0, S)); g = np.asarray(Image.fromarray(((n * 40) + 128).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6)), float)
    g = (g - g.mean()) / (g.std() + 1e-6)
    a[yy0:yy1] = np.clip(np.array([138, 108, 76], float)[None, None] * (1 + .05 * g + rng.normal(0, .02, g.shape))[..., None], 0, 255).astype(np.uint8)
    img = Image.fromarray(a); d = ImageDraw.Draw(img)
    for k in range(4):
        x = (k + .5) / 4 * S
        d.line([(x, yy0), (x, yy1)], fill=(70, 52, 36), width=3)
        for y in range(yy0, yy1, 14):
            d.line([(x - 6, y), (x - 6, y + 7)], fill=(200, 176, 140), width=2); d.line([(x + 6, y), (x + 6, y + 7)], fill=(200, 176, 140), width=2)
img = img.filter(ImageFilter.GaussianBlur(.6)); img.save(OUT); print('saved', VAR)
