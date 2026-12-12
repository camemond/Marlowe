# Abstract warm starburst for the graphic tee print (own drawing, loosely after the Claude mark).
# python3 burst_tex.py <mask.png> <baked.png> <trim hex> [coral hex]
import sys,math
from PIL import Image,ImageDraw
mask_p,baked_p,trim=sys.argv[1:4];coral=sys.argv[4] if len(sys.argv)>4 else '#d0704a'
S=4;W,H=256,192;im=Image.new('L',(W*S,H*S),0);d=ImageDraw.Draw(im)
cx,cy=W*S/2,H*S/2;R=min(W,H)*S*.40
N=11
for k in range(N):
    a=-math.pi/2+2*math.pi*k/N+.06*math.sin(k*2.3)
    L=R*(.78+.22*((k*7)%5)/4)
    r0=R*.12;w0,w1=R*.15,R*.055
    # tapered spoke: polygon from the hub out to a rounded tip
    ca,sa=math.cos(a),math.sin(a);px,py=-sa,ca
    pts=[(cx+ca*r0+px*w0/2,cy+sa*r0+py*w0/2),(cx+ca*L+px*w1/2,cy+sa*L+py*w1/2),(cx+ca*L-px*w1/2,cy+sa*L-py*w1/2),(cx+ca*r0-px*w0/2,cy+sa*r0-py*w0/2)]
    d.polygon(pts,fill=255)
    tx,ty=cx+ca*L,cy+sa*L;d.ellipse((tx-w1/2,ty-w1/2,tx+w1/2,ty+w1/2),fill=255)
d.ellipse((cx-R*.2,cy-R*.2,cx+R*.2,cy+R*.2),fill=255)
m=im.resize((W,H),Image.LANCZOS);m.save(mask_p)
h=lambda c:tuple(int(c[i:i+2],16) for i in (1,3,5))
bg=Image.new('RGB',(W,H),h(trim));fg=Image.new('RGB',(W,H),h(coral));Image.composite(fg,bg,m).save(baked_p)
