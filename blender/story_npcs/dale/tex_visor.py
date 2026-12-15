"""Dale's Kwik Stop visor textures (15 Dec 2026, Cam: "make Dale a visor with the Quikmart logo on it. Based on our hat"; designed by Claude,
no reference). The store is the Kwik Stop in the game (sign KWIK STOP, lime #7fd65a on dark green #1a3a2a), so the patch copies the sign.
Baked colours (the page doesn't tint them): visor.png teal #2a7a7a twill with stitch rows; visor_logo.png the front patch.
Usage: python3 -I tex_visor.py <out dir>"""
import sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
O = sys.argv[1]; random.seed(3)
T = (42, 122, 122)
def tw(w, h, base):
    im = Image.new('RGB', (w, h), base); px = im.load()
    for y in range(h):
        for x in range(w):
            k = 1 + .05 * (((x + y) // 2) % 2) - .03 + random.uniform(-.02, .02)
            px[x, y] = tuple(max(0, min(255, int(c * k))) for c in base)
    return im
im = tw(128, 64, T); d = ImageDraw.Draw(im)
for y in (4, 59): d.line((0, y, 128, y), fill=(28, 92, 92), width=1)  # stitch rows near the band edges
for x in range(0, 128, 4): d.point((x, 8), fill=(170, 210, 205)); d.point((x, 55), fill=(170, 210, 205))
im.save(O + '/visor.png')
W, H = 256, 72
im = tw(W, H, T); d = ImageDraw.Draw(im)
d.rounded_rectangle((18, 10, W - 18, H - 10), 9, fill=(26, 58, 42), outline=(127, 214, 90), width=3)
f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 34)
tx = 'KWIK STOP'; bb = d.textbbox((0, 0), tx, font=f); tw_, th = bb[2] - bb[0], bb[3] - bb[1]
lay = Image.new('L', (tw_ + 4, th + 8), 0); ImageDraw.Draw(lay).text((2 - bb[0], 2 - bb[1]), tx, font=f, fill=255)
lay = lay.resize((int((tw_ + 4) * .86), th + 8))  # a little condensed, like the sign
glow = lay.filter(ImageFilter.GaussianBlur(2.5))
x0, y0 = (W - lay.width) // 2, (H - lay.height) // 2 + 1
im.paste((80, 160, 70), (x0, y0), glow.point(lambda v: v // 3)); im.paste((127, 214, 90), (x0, y0), lay)
im.save(O + '/visor_logo.png'); print('ok')
