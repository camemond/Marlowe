# Hawaiian print tile for Manny's shirt (13 Dec 2026, Claude's own drawing, no reference): teal ground, darker teal-green
# monstera and palm leaves, cream hibiscus with coral centres. Seamless 1024 tile.  python3 -I tex_hawaii.py <out.png> [ground hex]
import sys,math,random
from PIL import Image,ImageDraw,ImageFilter
OUT=sys.argv[1];G=sys.argv[2] if len(sys.argv)>2 else '#2f7a8a'
N=1024;SS=2;W=N*SS
h=lambda s:tuple(int(s.lstrip('#')[i:i+2],16) for i in (0,2,4))
def mix(a,b,t):return tuple(round(x+(y-x)*t) for x,y in zip(a,b))
g=h(G);leaf=mix(g,(10,40,30),.45);leaf2=mix(g,(30,90,50),.35);rib=mix(leaf,g,.5)
cream=(238,228,204);coral=(214,96,72);stam=(240,196,92)
im=Image.new('RGB',(W,W),g);d=ImageDraw.Draw(im)
R=random.Random(7)
def wrap(fn,x,y):
    for ox in (-W,0,W):
        for oy in (-W,0,W):
            if -W*.3<x+ox<W*1.3 and -W*.3<y+oy<W*1.3:fn(x+ox,y+oy)
def rot(p,a,cx,cy):x,y=p;c,s=math.cos(a),math.sin(a);return (cx+x*c-y*s,cy+x*s+y*c)
def leafshape(L,Wd,n=24):
    pts=[(L*t,Wd*math.sin(math.pi*t)**.8) for t in [i/n for i in range(n+1)]]
    return pts+[(x,-y) for x,y in reversed(pts)]
def palm(cx,cy,a,L,col):
    # frond: midrib with narrow leaflets
    d.line([rot((0,0),a,cx,cy),rot((L,0),a,cx,cy)],fill=col,width=int(L*.035))
    for k in range(1,12):
        t=k/12;bx=L*t;ll=L*.42*math.sin(math.pi*(.15+.8*t))
        for sg in (1,-1):
            pts=[(bx,0),(bx+ll*.55,sg*ll*.82),(bx+ll*.7,sg*ll*.9),(bx+L*.05,sg*ll*.05)]
            d.polygon([rot(p,a,cx,cy) for p in pts],fill=col)
def monstera(cx,cy,a,L,col):
    d.polygon([rot(p,a,cx,cy) for p in leafshape(L,L*.42)],fill=col)
    for k in range(1,6):  # splits
        t=k/6.2;x=L*t
        for sg in (1,-1):
            w=L*.42*math.sin(math.pi*t)**.8
            pts=[(x,sg*w*1.05),(x+L*.05,sg*w*.35),(x+L*.09,sg*w*1.05)]
            d.polygon([rot(p,a,cx,cy) for p in pts],fill=g)
    d.line([rot((L*.02,0),a,cx,cy),rot((L*.92,0),a,cx,cy)],fill=rib,width=int(L*.025))
def hibiscus(cx,cy,a,r):
    for k in range(5):
        aa=a+k*2*math.pi/5
        pts=[rot(p,aa,cx,cy) for p in [(r*.15*math.cos(t),r*.15*math.sin(t)) for t in [math.pi/2,0,-math.pi/2]]]
        petal=[(r*.1,0)]+[(r*(.1+.9*t),r*.48*math.sin(math.pi*t)**.7) for t in [i/12 for i in range(1,13)]]
        petal+= [(r*(.1+.9*t),-r*.48*math.sin(math.pi*t)**.7) for t in [i/12 for i in range(12,0,-1)]]
        d.polygon([rot(p,aa,cx,cy) for p in petal],fill=cream,outline=mix(cream,coral,.25))
        d.line([rot((r*.12,0),aa,cx,cy),rot((r*.7,0),aa,cx,cy)],fill=mix(cream,coral,.35),width=max(2,int(r*.025)))
    d.ellipse([cx-r*.2,cy-r*.2,cx+r*.2,cy+r*.2],fill=coral)
    sx,sy=rot((r*.62,0),a+.3,cx,cy)
    d.line([(cx,cy),(sx,sy)],fill=coral,width=max(3,int(r*.05)))
    d.ellipse([sx-r*.07,sy-r*.07,sx+r*.07,sy+r*.07],fill=stam)
# layer 1: leaves
for i in range(14):
    x,y=R.random()*W,R.random()*W;a=R.random()*6.28;L=W*R.uniform(.22,.3)
    wrap(lambda X,Y:palm(X,Y,a,L,leaf2),x,y)
for i in range(8):
    x,y=R.random()*W,R.random()*W;a=R.random()*6.28;L=W*R.uniform(.2,.26)
    wrap(lambda X,Y:monstera(X,Y,a,L,leaf),x,y)
# layer 2: flowers on a jittered grid so they spread evenly
for gx in range(3):
    for gy in range(3):
        x=(gx+.5+R.uniform(-.25,.25))*W/3+(gy%2)*W/6;y=(gy+.5+R.uniform(-.2,.2))*W/3
        a=R.random()*6.28;r=W*R.uniform(.075,.095)
        wrap(lambda X,Y:hibiscus(X,Y,a,r),x%W,y%W)
im=im.resize((N,N),Image.LANCZOS)
im.save(OUT);print('TEX',OUT)
