"""Textures for Manny's gold chain (15 Dec 2026, designed by Claude, no reference; gold from the 2D chain #e0b83a).
chain_A: rope chain, one twist per tile (u along the chain, v round it); chain_B: curb links, one pair of links per tile;
pend_A: gold coin (raised rim, a plain profile-less star of rays, worn); pend_B: horseshoe (gold with six nail holes, worn edge).
Usage: python3 -I tex_chain.py <out dir>"""
import sys, math, random
from PIL import Image, ImageDraw, ImageFilter
O = sys.argv[1]; random.seed(7)
G = (224, 184, 58); HI = (250, 226, 140); MID = (196, 152, 40); LO = (120, 86, 22); DK = (78, 54, 14)
def mix(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
def shade(t):  # t 0 dark .. 1 bright
    if t < .5: return mix(DK, MID, t / .5)
    if t < .8: return mix(MID, G, (t - .5) / .3)
    return mix(G, HI, (t - .8) / .2)
W, H = 128, 64
# A rope: strands at 45 deg; each strand is a rounded band, the groove between them dark
im = Image.new('RGB', (W, H)); px = im.load()
for y in range(H):
    v = y / H; light = .55 + .45 * math.cos((v - .5) * 2 * math.pi)  # brighter on the top of the tube
    for x in range(W):
        u = x / W; ph = (u * 2 + v * 2) % 1  # two strands per tile
        s = math.sin(ph * math.pi)  # 0 in the groove
        t = .15 + .85 * (s ** .6) * light
        px[x, y] = shade(t)
im.filter(ImageFilter.GaussianBlur(.6)).save(O + '/chain_A.png')
# B curb: interlocking flattened ovals seen from the top; two links per tile, the second turned (offset in v)
im = Image.new('RGB', (W, H), DK); d = ImageDraw.Draw(im)
for k in range(3):
    cx = -W / 4 + k * W / 2
    for j, (cy) in enumerate((H / 2,)):
        d.ellipse((cx - W * .34, cy - H * .42, cx + W * .34, cy + H * .42), fill=MID)
        d.ellipse((cx - W * .30, cy - H * .36, cx + W * .30, cy + H * .36), fill=G)
        d.ellipse((cx - W * .16, cy - H * .12, cx + W * .16, cy + H * .12), fill=DK)
        d.line((cx - W * .25, cy - H * .26, cx + W * .1, cy - H * .3), fill=HI, width=3)
for k in range(2):
    cx = k * W / 2 + W / 4
    d.rectangle((cx - W * .05, 0, cx + W * .05, H), fill=LO)
    d.rectangle((cx - W * .03, H * .2, cx + W * .03, H * .8), fill=G)
im = im.filter(ImageFilter.GaussianBlur(.7)); px = im.load()
for y in range(H):  # light across the flat face
    t = .75 + .25 * math.cos((y / H - .5) * 2 * math.pi)
    for x in range(W): px[x, y] = tuple(int(c * t) for c in px[x, y])
im.save(O + '/chain_B.png')
# coin: 128 px, centre .5 .5 of a 3 cm square; radius 1.2 cm -> 51 px
S = 128; im = Image.new('RGB', (S, S), G); d = ImageDraw.Draw(im); c = S / 2; r = 51
d.ellipse((c - r, c - r, c + r, c + r), fill=MID); d.ellipse((c - r + 5, c - r + 5, c + r - 5, c + r - 5), fill=G)
d.ellipse((c - r + 8, c - r + 8, c + r - 8, c + r - 8), outline=LO, width=2)
for k in range(16):
    a = 2 * math.pi * k / 16; d.line((c + math.cos(a) * 10, c + math.sin(a) * 10, c + math.cos(a) * 34, c + math.sin(a) * 34), fill=MID if k % 2 else HI, width=3)
d.ellipse((c - 9, c - 9, c + 9, c + 9), fill=HI); d.ellipse((c - 5, c - 5, c + 5, c + 5), fill=MID)
for _ in range(160):  # wear
    x, y = random.uniform(c - r, c + r), random.uniform(c - r, c + r)
    if (x - c) ** 2 + (y - c) ** 2 < r * r: d.point((x, y), fill=mix(G, LO, random.random() * .5))
im.filter(ImageFilter.GaussianBlur(.5)).save(O + '/pend_A.png')
# horseshoe: plain gold with a groove and nail holes; the shoe's centre sits at .5, .5 - (ro - (R+.004+.012))... just paint broadly
im = Image.new('RGB', (S, S), G); d = ImageDraw.Draw(im)
d.ellipse((c - 44, c - 44, c + 44, c + 44), outline=LO, width=3)  # groove ring between the rims
for k in range(6):
    a = math.radians(-110 + k * 44); x, y = c + math.sin(a) * 44, c + math.cos(a) * 44
    d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=DK)
for _ in range(200):
    x, y = random.uniform(0, S), random.uniform(0, S); d.point((x, y), fill=mix(G, HI, random.random() * .6))
im.filter(ImageFilter.GaussianBlur(.5)).save(O + '/pend_B.png')
print('ok')
