"""Grey cotton twill texture for the NPC mail carrier cap (Snapback atlas; bill underside u .5-.88; patch at u .94 v .25, r .045;
strap is cloth with a stitch row, not plastic studs). Usage: python3 -I tex_mailcap.py <out.png>"""
import sys, random, math
from PIL import Image, ImageDraw, ImageFilter
S = 1024; random.seed(7)
im = Image.new('L', (S, S), 200); px = im.load()
for y in range(S):          # fine twill: diagonal ribs + noise
    for x in range(S):
        r = 200 + (10 if ((x + y) // 3) % 2 else -6) + random.randint(-7, 7)
        px[x, y] = max(0, min(255, r))
im = im.filter(ImageFilter.GaussianBlur(.6)); d = ImageDraw.Draw(im)
def Y(v): return int((1 - v) * S)
def stitch(p0, p1, c=150, step=7):
    (x0, y0), (x1, y1) = p0, p1; n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
    for i in range(n):
        if i % 2: continue
        a, b = i / n, (i + 1) / n
        d.line([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)], fill=c, width=2)
# crown: six panel seams (dark line with a stitch row each side), eyelets, a faint fade at the top
c0, c1 = Y(1.0), Y(.42)
for k in range(7):
    x = int(k / 6 * S) % S
    for xx in (x, S - 1) if k == 6 else (x,):
        d.line([(xx, c0), (xx, c1)], fill=95, width=5)
        stitch((xx - 9, c0), (xx - 9, c1)); stitch((xx + 9, c0), (xx + 9, c1))
for k in []:          # no eyelets high on each panel
    x = (k + .5) / 6 * S; y = Y(.86)
    d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=120); d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=40)
for y in range(c1 - 30, c1):  # band stitching just above the opening
    pass
stitch((0, c1 - 22), (S, c1 - 22), 145)
for y in range(c0, c0 + 120):   # sun fade near the top
    for x in range(S):
        px[x, y] = min(255, px[x, y] + int(16 * (1 - (y - c0) / 120)))
# brim top: eight rows of stitching following the outer edge (rows run along u)
b0, b1 = Y(.30), Y(0.0)
for i in range(8):
    y = b0 + 18 + i * 13
    stitch((8, y), (S // 2 - 8, y), 140, 6)
d.line([(S // 2, b0), (S // 2, b1)], fill=110, width=4)
# brim underside: plain, a little smoother
for y in range(b0, b1):
    for x in range(S // 2 + 3, S):
        px[x, y] = 190 + (px[x, y] - 190) // 3
# strap: plastic snap strap with a row of studs and holes
s0, s1 = Y(.40), Y(.31)
for y in range(s0, s1):
    for x in range(0, int(.7 * S)):
        px[x, y] = 120 + (px[x, y] - 200) // 4
stitch((10, s0 + 14), (int(.7 * S) - 10, s0 + 14), 90); stitch((10, s1 - 14), (int(.7 * S) - 10, s1 - 14), 90)
# sweatband: dark grey with a stitch row
for y in range(s0, s1):
    for x in range(int(.7 * S), S):
        px[x, y] = 70 + (px[x, y] - 200) // 4
stitch((int(.7 * S) + 6, s0 + 20), (S - 6, s0 + 20), 100)
# patch: cream twill disc, dark stitched border, an envelope in plain lines
PX, PY, PRr = int(.94 * S), Y(.25), int(.045 * S)
d.ellipse([PX - PRr - 4, PY - PRr - 4, PX + PRr + 4, PY + PRr + 4], fill=232)
d.ellipse([PX - PRr + 2, PY - PRr + 2, PX + PRr - 2, PY + PRr - 2], outline=70, width=5)
ew, eh = int(PRr * .62), int(PRr * .42)
d.rectangle([PX - ew, PY - eh, PX + ew, PY + eh], outline=60, width=4)
d.line([(PX - ew, PY - eh), (PX, PY + 2), (PX + ew, PY - eh)], fill=60, width=4)
im.save(sys.argv[1]); print('ok')
