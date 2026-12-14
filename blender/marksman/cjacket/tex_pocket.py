# canvas jacket body texture: flat tan everywhere, a painted chest pocket on his left chest (same tan, darker stitching, a faint
# shadow under the top band and at the pocket edges). Front faces are mapped flat: u = (x + .2) / .4, v = (z - 1.0) / .5.
# python3 tex_pocket.py <out.png> [tan hex]   (pocket box in metres: PX0..PX1, PZ0..PZ1 below)
import sys
from PIL import Image, ImageDraw
OUT=sys.argv[1];TAN=sys.argv[2] if len(sys.argv)>2 else '#b08d5c'
S=1024
PX0,PX1,PZ0,PZ1=.040,.118,1.235,1.345   # pocket: his left chest, clear of the zipper (|x| < .014)
BAND=.016                               # top band (hem of the pocket opening)
h=TAN.lstrip('#');T=tuple(int(h[i:i+2],16) for i in (0,2,4))
sh=lambda f:tuple(max(0,min(255,int(c*f))) for c in T)
im=Image.new('RGB',(S,S),T);d=ImageDraw.Draw(im)
px=lambda x:(x+.2)/.4*S;pz=lambda z:(1-(z-1.0)/.5)*S
x0,x1,z0,z1=px(PX0),px(PX1),pz(PZ1),pz(PZ0)   # image y grows downward
# soft edge shadow round the patch, then the patch itself in the same tan
for k,f in ((5,.93),(3,.9)):d.rectangle([x0-k,z0,x1+k,z1+k],outline=sh(f),width=2)
d.rectangle([x0,z0,x1,z1],fill=T)
# shadow under the top band (the pocket opening)
zb=pz(PZ1-BAND);d.rectangle([x0+2,zb,x1-2,zb+5],fill=sh(.88))
# stitching: dashes round the sides and bottom, and along the band
def dash(a,b,horiz):
    (ax,ay),(bx,by)=a,b;L=abs(bx-ax) if horiz else abs(by-ay);n=int(L//10)
    for i in range(n):
        t0,t1=i/n,(i+.55)/n
        d.line([(ax+(bx-ax)*t0,ay+(by-ay)*t0),(ax+(bx-ax)*t1,ay+(by-ay)*t1)],fill=sh(.72),width=2)
m=6
dash((x0+m,z0+m),(x0+m,z1-m),False);dash((x1-m,z0+m),(x1-m,z1-m),False);dash((x0+m,z1-m),(x1-m,z1-m),True)
dash((x0+m,zb-4),(x1-m,zb-4),True)
d.line([(x0,z0),(x1,z0)],fill=sh(.8),width=2)  # top edge of the opening
im.save(OUT)
