"""High-top sneaker textures (16 Dec 2026, Cam: "start on high tops"; designed by Claude from the 2D high-tops: a taller shoe in the
shoe colour with a white sole and a white lace stripe; no reference, no brand marks).
hitop.png: greyscale canvas the page tints with the shoe colour. u = angle round the shoe / 2pi (0 and 1 at the front centre,
.5 at the heel), v = up the upper (0 at the sole, 1 at the collar): weave, eyelet stays with eyelets beside the lace strip, a seam
round the ankle, a heel strip, a bound collar. hitop_rubber.png: off-white sole/toe cap with one thin dark line (not tinted).
hitop_lace.png: dark tongue with white crossed laces (not tinted); u across the strip, v up it.
Usage: python3 -I tex_hitops.py <out dir>"""
import sys, random, math
from PIL import Image, ImageDraw, ImageFilter
O = sys.argv[1]; random.seed(7); W, H = 512, 256
im = Image.new('L', (W, H), 200); px = im.load()
for y in range(H):
    for x in range(W):
        px[x, y] = max(0, min(255, int(200 + random.gauss(0, 5) - (10 if (x + y) % 4 == 0 else 0) - (6 if (x - y) % 4 == 0 else 0))))
im = im.filter(ImageFilter.GaussianBlur(.5)); d = ImageDraw.Draw(im)
def U(u): return u * W
def V(v): return H - v * H
TLU = .30 / (2 * math.pi)   # the lace strip's edge
for s in (0, 1):            # eyelet stays: a stitched band each side of the laces, with eyelets
    a, b = (TLU, TLU + .045) if s == 0 else (1 - TLU - .045, 1 - TLU)
    d.rectangle((U(a), V(1), U(b), V(.16)), fill=176)
    e = b if s == 0 else a
    d.line((U(e), V(1), U(e), V(.16)), fill=120, width=2)
    for i in range(8):
        v = .22 + i * .09; x = U((a + b) / 2)
        d.ellipse((x - 4, V(v) - 4, x + 4, V(v) + 4), fill=235); d.ellipse((x - 2, V(v) - 2, x + 2, V(v) + 2), fill=70)
for u0 in (.22, .78):       # ankle seam curving from the stay back and down to the sole
    pts = [(U(u0 + (.5 - u0) * 0 + (t * .09 if u0 < .5 else -t * .09)), V(.72 - .64 * t * t)) for t in [i / 10 for i in range(11)]]
    d.line(pts, fill=128, width=2); d.line([(x + 3, y) for x, y in pts], fill=228, width=1)
d.rectangle((U(.475), V(1), U(.525), V(.04)), fill=170)      # heel strip
d.line((U(.475), V(1), U(.475), V(.04)), fill=125, width=2); d.line((U(.525), V(1), U(.525), V(.04)), fill=125, width=2)
d.rectangle((0, V(1), W, V(.94)), fill=150)                  # collar binding
for x in range(0, W, 6): d.line((x, V(.925), x + 3, V(.925)), fill=232, width=1)
im.save(O + '/hitop.png')
r = Image.new('L', (64, 64), 238); dr = ImageDraw.Draw(r)
dr.line((0, 22, 64, 22), fill=60, width=3); dr.line((0, 60, 64, 60), fill=190, width=2)
for x in range(64):
    for y in range(64):
        r.putpixel((x, y), max(0, min(255, r.getpixel((x, y)) + int(random.gauss(0, 3)))))
r.convert('RGB').save(O + '/hitop_rubber.png')
l = Image.new('L', (64, 256), 64); dl = ImageDraw.Draw(l)
n = 8
for i in range(n):
    y0 = 256 - (.22 + i * .09) * 256; y1 = y0 - .09 * 256
    if i < n - 1:
        dl.line((4, y0, 60, y1), fill=205, width=7); dl.line((60, y0, 4, y1), fill=240, width=7)
dl.line((4, 256 - (.22 + (n - 1) * .09) * 256, 60, 256 - (.22 + (n - 1) * .09) * 256), fill=240, width=7)
dl.rectangle((0, 0, 64, 256 - .96 * 256), fill=110)
l.convert('RGB').save(O + '/hitop_lace.png'); print('ok')
