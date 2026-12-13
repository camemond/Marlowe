"""Grey cotton canvas texture for the thrift store Bucket hat, tinted in game by the hat colour.
Atlas (v up): crown sides v .46-.88 (u round the head from the front; six panel seams, two eyelets each side,
a stitch row above the band), crown top v .88-1, brim top v .22-.44 (rings of stitching parallel to the edge),
rolled edge .20-.22, brim underside v 0-.18, sweatband v .44-.46.
Usage: python3 -I tex_bucket.py <out.png>"""
import sys, random, math
from PIL import Image, ImageDraw, ImageFilter
S = 1024; random.seed(5)
im = Image.new('L', (S, S), 200); px = im.load()
for y in range(S):          # plain-weave canvas
    for x in range(S):
        px[x, y] = max(0, min(255, 198 + (5 if (x // 2 + y // 2) % 2 else -5) + random.randint(-8, 8)))
im = im.filter(ImageFilter.GaussianBlur(.6)); d = ImageDraw.Draw(im)
def Y(v): return int((1 - v) * S)
def stitch(p0, p1, c=150, step=7):
    (x0, y0), (x1, y1) = p0, p1; n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
    for i in range(0, n, 2):
        a, b = i / n, (i + 1) / n
        d.line([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)], fill=c, width=2)
for k in range(7):          # crown panel seams
    x = min(S - 3, int(k / 6 * S + 2))
    d.line([(x, Y(.88)), (x, Y(.46))], fill=150, width=3); stitch((x + 8, Y(.88)), (x + 8, Y(.46)))
stitch((0, Y(.875)), (S, Y(.875)), 140); stitch((0, Y(.49)), (S, Y(.49)), 140)
for u in (.18, .32, .68, .82):   # eyelets on the sides
    x = u * S; y = Y(.74); d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=150); d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=40)
for i in range(7):          # brim rings of stitching
    v = .425 - i * .03; stitch((0, Y(v)), (S, Y(v)), 145, 6)
for y in range(Y(.22), Y(.20)):
    for x in range(S): px[x, y] = int(px[x, y] * .85)
for y in range(Y(.18), Y(0.)):
    for x in range(S): px[x, y] = 190 + (px[x, y] - 190) // 2
for y in range(Y(.46), Y(.44)):
    for x in range(S): px[x, y] = 70 + (px[x, y] - 200) // 4
d.ellipse([S / 2 - 30, Y(.97) - 30, S / 2 + 30, Y(.97) + 30], outline=150, width=3)
im.save(sys.argv[1]); print('ok')
