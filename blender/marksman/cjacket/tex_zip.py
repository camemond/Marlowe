# zipper texture for the canvas jacket placket: tan tape, stitch lines, silver interlocking teeth down the middle. python3 tex_zip.py <out.png> [tape hex]
import sys
from PIL import Image, ImageDraw
OUT=sys.argv[1];TAPE=sys.argv[2] if len(sys.argv)>2 else '#a5834f'
W,H=128,512;im=Image.new('RGB',(W,H),TAPE);d=ImageDraw.Draw(im)
def sh(h,f):h=h.lstrip('#');return tuple(max(0,min(255,int(int(h[i:i+2],16)*f))) for i in (0,2,4))
for x in (18,W-19):
    for y in range(0,H,10):d.line([(x,y),(x,y+5)],fill=sh(TAPE,.7),width=2)
d.rectangle([40,0,W-41,H],fill=sh(TAPE,.55))
N=16;th=H/N
for k in range(N):
    y=k*th
    for side,x0,x1 in ((0,42,W//2+6),(1,W//2-6,W-43)):
        yy=y+(th/2 if side else 0)
        d.rectangle([x0,yy+2,x1,yy+th/2-2],fill=(196,200,206));d.line([(x0,yy+2),(x1,yy+2)],fill=(232,234,238),width=2);d.line([(x0,yy+th/2-2),(x1,yy+th/2-2)],fill=(120,124,130),width=2)
im.save(OUT)
