"""icon styles: 256 px renders -> 64 px icons (shown at 32 css px, crisp on phones)"""
from PIL import Image, ImageChops, ImageFilter
def down(im, n=64, fill=.9):
    bb = im.getbbox(); im = im.crop(bb); w, h = im.size; s = n * fill / max(w, h)
    im = im.resize((max(1, round(w * s)), max(1, round(h * s))), Image.LANCZOS)
    out = Image.new('RGBA', (n, n)); out.alpha_composite(im, ((n - im.width) // 2, (n - im.height) // 2)); return out
def outline(im, px, col):
    a = im.getchannel('A').point(lambda x: 255 if x > 40 else 0)
    d = a.filter(ImageFilter.MaxFilter(px * 2 + 1))
    o = Image.new('RGBA', im.size, col); o.putalpha(d); o.alpha_composite(im); return o
def shadow(im, off=2, alpha=110):
    a = im.getchannel('A').point(lambda x: alpha if x > 40 else 0)
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); blk = Image.new('RGBA', im.size, (0, 0, 0, 255)); blk.putalpha(a)
    sh.alpha_composite(blk, (off, off)); sh.alpha_composite(im); return sh
def A(im): return shadow(outline(down(im, 64, .84), 2, (0, 0, 0, 255)), 2)        # OSRS: black edge + drop shadow
def B(im): return shadow(down(im, 64, .9), 2, 90)                                 # no edge, soft drop shadow
def C(im): return outline(down(im, 64, .86), 1, (20, 14, 8, 230))                 # thin dark edge, no shadow
import math
def diag(im, min_ratio=2.2):
    """long thin items lie corner to corner (handle bottom left), like OSRS"""
    a = im.getchannel('A'); w, h = im.size; px = a.load(); xs = ys = n = 0; pts = []
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            if px[x, y] > 40: pts.append((x, y))
    if len(pts) < 10: return im
    mx = sum(p[0] for p in pts) / len(pts); my = sum(p[1] for p in pts) / len(pts)
    sxx = sum((p[0] - mx) ** 2 for p in pts); syy = sum((p[1] - my) ** 2 for p in pts); sxy = sum((p[0] - mx) * (p[1] - my) for p in pts)
    l1 = (sxx + syy) / 2 + math.sqrt(((sxx - syy) / 2) ** 2 + sxy ** 2); l2 = (sxx + syy) - l1
    if l2 <= 0 or math.sqrt(l1 / l2) < min_ratio: return im
    ang = math.degrees(math.atan2(2 * sxy, sxx - syy) / 2)   # main axis, image coords (y down)
    big = Image.new('RGBA', (w * 2, h * 2)); big.alpha_composite(im, (w // 2, h // 2))
    return big.rotate(ang + 45, resample=Image.BICUBIC)        # puts the axis on the rising diagonal
def Cd(im): return C(diag(im))
