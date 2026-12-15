"""Work boot texture (15 Dec 2026, Cam: "lets do the work boots"; designed by Claude, no reference). Greyscale so the page can tint
it with the look's shoe colour (like the thrift pants). u = angle round the boot (0 and 1 at the front centre, .5 at the heel),
v = up the upper (0 at the welt, 1 at the collar). Leather grain, a stitched toe cap, a stitched quarter seam, the lace row with
eyelets and crossed laces down the front, a heel counter seam and a pull tab at the back.
Usage: python3 -I tex_boots.py <out dir>"""
import sys, random, math
from PIL import Image, ImageDraw, ImageFilter
O = sys.argv[1]; random.seed(11); W, H = 512, 256
im = Image.new('L', (W, H), 168); px = im.load()
for y in range(H):
    for x in range(W):
        px[x, y] = max(0, min(255, int(168 + random.gauss(0, 7))))
im = im.filter(ImageFilter.GaussianBlur(.8)); d = ImageDraw.Draw(im)
def U(u): return u * W
def V(v): return H - v * H
# toe cap: curve across the front low on the upper
for side in (1, -1):
    pts = []
    for i in range(13):
        t = i / 12; u = .19 * math.sin(t * math.pi / 2); u = u if side > 0 else 1 - u
        pts.append((U(u), V(.42 - .22 * (1 - math.cos(t * math.pi / 2)))))
    d.line(pts, fill=110, width=3)
    d.line([(x + 3 * side, y - 3) for x, y in pts], fill=205, width=1)
# welt stitching all round
for x in range(0, W, 6): d.line((x, V(.06), x + 3, V(.06)), fill=215, width=1)
# quarter seams up the sides
for u in (.27, .73):
    d.line((U(u), V(.05), U(u + (.03 if u < .5 else -.03)), V(.98)), fill=115, width=3)
    d.line((U(u) + 4, V(.05), U(u + (.03 if u < .5 else -.03)) + 4, V(.98)), fill=210, width=1)
# heel counter and pull tab
d.rectangle((U(.47), V(.98), U(.53), V(.82)), fill=96)
d.line((U(.44), V(.05), U(.44), V(.55)), fill=120, width=2); d.line((U(.56), V(.05), U(.56), V(.55)), fill=120, width=2)
d.arc((U(.40), V(.62), U(.60), V(.30)), 180, 360, fill=118, width=2)
# tongue and laces on the front (u near 0/1): eyelets in two rows, crossed laces between
def front(u, v, c, r=0):
    for off in (0, 1):
        x = U(u) + off * W
        d.ellipse((x - r, V(v) - r, x + r, V(v) + r), fill=c)
d.rectangle((0, V(.98), U(.06), V(.38)), fill=140); d.rectangle((U(.94), V(.98), W, V(.38)), fill=140)
ys = [.42 + i * .1 for i in range(6)]
for i, v in enumerate(ys):
    for u in (.065, .935): front(u, v, 60, 4); front(u, v, 200, 2)
for i in range(len(ys) - 1):
    a, b = ys[i], ys[i + 1]
    d.line((U(.935), V(a), W + U(.065), V(b)), fill=70, width=4); d.line((U(.935) - W, V(a), U(.065), V(b)), fill=70, width=4)
    d.line((U(.065), V(a), U(.935) - W, V(b)), fill=88, width=4); d.line((W + U(.065), V(a), U(.935), V(b)), fill=88, width=4)
# collar padding band
d.rectangle((0, V(1), W, V(.93)), fill=120)
im.save(O + '/boots.png')
# sole: dark rubber with lug blocks round the side
s = Image.new('L', (128, 32), 60); ds = ImageDraw.Draw(s)
for x in range(0, 128, 8): ds.rectangle((x, 14, x + 5, 32), fill=42)
ds.line((0, 3, 128, 3), fill=95, width=2)
s.save(O + '/boot_sole.png'); print('ok')
