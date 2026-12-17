import json, sys
from PIL import Image, ImageDraw, ImageFont
m=json.load(open(sys.argv[2] if len(sys.argv)>2 else '/home/user/Marlowe/3d-test/map.json')); x0,y0=m['x0'],m['y0']; T=m['tiles']; H=len(T); W=len(T[0]); B=m['blk']
Z=16; L=44; TOP=44; LEG=110
COL={0:'#6f8a48',1:'#8a7350',2:'#bdbbb2',3:'#3a3c40',4:'#b0a898',5:'#3f7fa8',6:'#8a7a62',7:'#5a5b5e',8:'#6a4d36',9:'#8a857a',10:'#d9d2c2',11:'#4f5f38',14:'#d6c9a8',16:'#b8b8b0',17:'#3a4a2c',18:'#5c5a58',21:'#1f2a19'}
NAME={0:'Grass',1:'Dirt',2:'Sidewalk',3:'Road',4:'Plaza',5:'Water',6:'Bridge',7:'Parking lot',8:'Soil',9:'Gravel',10:'Kitchen floor',14:'Wood floor',16:'Shop floor',17:'Wild brush',18:'Old Sable Road',21:'Deep woods'}
img=Image.new('RGB',(L+W*Z+8,TOP+H*Z+LEG),'#14110c'); d=ImageDraw.Draw(img)
try: F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',10); FB=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',11); FT=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',16)
except: F=FB=FT=ImageFont.load_default()
P=lambda x,y:(L+(x-x0)*Z, TOP+(y-y0)*Z)
for j in range(H):
  for i in range(W):
    px,py=L+i*Z,TOP+j*Z; d.rectangle([px,py,px+Z-1,py+Z-1],fill=COL.get(T[j][i],'#ff00ff'))
# buildings
for b in m['blds']:
  a=P(b['x1'],b['y1']); c=P(b['x2']+1,b['y2']+1); d.rectangle([a[0],a[1],c[0]-1,c[1]-1],fill='#8c6f5a' if not b.get('house') else '#9a7c62',outline='#2a1f18',width=2)
# blocked tiles (not buildings): small dark mark
for j in range(H):
  for i in range(W):
    if B[j][i]=='#' and T[j][i] not in (5,21):
      px,py=L+i*Z,TOP+j*Z; d.rectangle([px+5,py+5,px+Z-6,py+Z-6],fill='#000000')
# walk-in walls
for w in m['walls']:
  a,b,c,e=w['seg']; d.line([P(a,b),P(c,e)],fill='#f0e6c8',width=3)
for w in m['rails']:
  a,b,c,e=w['seg']; d.line([P(a,b),P(c,e)],fill='#c8452e',width=2)
for dr in m['doors']:
  x,y=dr['x'],dr['y']; p=P(x,y); d.ellipse([p[0]-3,p[1]-3,p[0]+3,p[1]+3],fill='#ffd24a')
# grid
for i in range(W+1):
  x=L+i*Z; X=x0+i; d.line([x,TOP,x,TOP+H*Z],fill='#000000' if X%10 else '#ffffff',width=1)
for j in range(H+1):
  y=TOP+j*Z; Y=y0+j; d.line([L,y,L+W*Z,y],fill='#000000' if Y%10 else '#ffffff',width=1)
for i in range(W):
  X=x0+i
  if X%5==0: t=str(X); tw=d.textlength(t,font=F); d.text((L+i*Z+Z/2-tw/2,TOP-14),t,fill='#ffffff' if X%10==0 else '#a09880',font=F); d.text((L+i*Z+Z/2-tw/2,TOP+H*Z+2),t,fill='#ffffff' if X%10==0 else '#a09880',font=F)
for j in range(H):
  Y=y0+j
  if Y%5==0: t=str(Y); tw=d.textlength(t,font=F); d.text((L-tw-4,TOP+j*Z+2),t,fill='#ffffff' if Y%10==0 else '#a09880',font=F)
best={}
for b in m['blds']:
  n=b.get('name') or ''
  if not n or n=='Stair tower': continue
  ar=(b['x2']-b['x1']+1)*(b['y2']-b['y1']+1)
  if n not in best or ar>best[n][0]: best[n]=(ar,b)
for n,(ar,b) in best.items():
  a=P(b['x1'],b['y1']); c=P(b['x2']+1,b['y2']+1); cx,cy=(a[0]+c[0])/2,(a[1]+c[1])/2
  tw=d.textlength(n,font=FB)
  d.text((cx-tw/2,cy-6),n,fill='#ffffff',font=FB,stroke_width=2,stroke_fill='#000000')
d.text((L,8),'Marlowe tile map  (x %d to %d, y %d to %d; one square = one tile; white lines every 10 tiles)'%(x0,x0+W-1,y0,y0+H-1),fill='#ffffff',font=FT)
# legend
lx,ly=L,TOP+H*Z+22; k=0
items=[(COL[t],NAME[t]) for t in NAME]+[('#8c6f5a','Building'),('#000000','Blocked'),('#f0e6c8','Wall'),('#c8452e','Railing / fence'),('#ffd24a','Door')]
for c,n in items:
  x=lx+(k%11)*180; y=ly+(k//11)*28; d.rectangle([x,y,x+18,y+18],fill=c,outline='#ffffff'); d.text((x+24,y+2),n,fill='#ffffff',font=FB); k+=1
img.save(sys.argv[1]); print(img.size)
