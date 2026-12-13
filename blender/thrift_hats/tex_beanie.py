"""Grey rib-knit texture for the thrift store Beanie, tinted in game by the hat colour.
Atlas (v up): body v .40-1 (u round the head, 16 columns; 2x2 rib knit running up, gathered at the top),
cuff v .05-.33 (same rib, a little bolder), rolled lip v .33-.40, inside / bottom edge v 0-.05 (plain, darker).
Usage: python3 -I tex_beanie.py <out.png>"""
import sys, random, math
from PIL import Image, ImageFilter
S = 1024; random.seed(11)
im = Image.new('L', (S, S), 200); px = im.load()
def Y(v): return int((1 - v) * S)
RIBS = 64                                   # ribs round the head (4 per column)
for y in range(S):
    v = 1 - y / S
    for x in range(S):
        u = x / S; ph = (u * RIBS) % 1.0
        rib = math.cos(ph * 2 * math.pi)    # raised wale / sunk purl
        st = math.cos((v * 180 + (0.5 if ph < .5 else 0)) * 2 * math.pi)   # stitch "V" bumps along each wale
        if v >= .40:
            amp = 22 * (1 - .4 * max(0, (v - .9) / .1))
            val = 196 + amp * rib + 6 * st * (rib > 0) + random.randint(-6, 6)
        elif v >= .33:
            val = 185 + 10 * st + random.randint(-6, 6)
        elif v >= .05:
            val = 192 + 26 * rib + 7 * st * (rib > 0) + random.randint(-6, 6)
        else:
            val = 150 + 8 * rib + random.randint(-5, 5)
        px[x, y] = max(0, min(255, int(val)))
for y in range(Y(1.0), Y(.94)):             # gathered crown: ribs crowd and shade in
    for x in range(S):
        f = (Y(.94) - y) / (Y(.94) - Y(1.0)); px[x, y] = int(px[x, y] * (1 - .25 * f))
for y in range(Y(.335), Y(.325)): 
    for x in range(S): px[x, y] = int(px[x, y] * .8)   # fold line at the cuff top
im = im.filter(ImageFilter.GaussianBlur(.7)); im.save(sys.argv[1]); print('ok')
