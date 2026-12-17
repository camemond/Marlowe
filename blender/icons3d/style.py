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
