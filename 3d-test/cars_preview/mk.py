import json, os, re, sys, base64, copy
R='/home/user/Marlowe/3d-test'; S=os.path.dirname(os.path.abspath(__file__))
sys.argv=['x']; src=open(os.path.join(R,'build.py')).read()
def build(t, m, cruiser_b64, out, ver='after'):
    g={'__file__':os.path.join(R,'build.py')}
    code=src[:src.index("open(os.path.join(here, 'kwik3d.html')")]
    code=code.replace("t = open(os.path.join(here, 'template.html')).read()","t = T_").replace("m = json.load(open(os.path.join(here, 'map.json')))","m = M_")
    code=code.replace("base64.b64encode(open(os.path.join(here, 'cruiser', 'cruiser.glb'), 'rb').read()).decode()","CR_")
    g.update(T_=t,M_=m,CR_=cruiser_b64); exec(code,g)
    page=g['page'].replace('<script type="importmap">', HOOK+'<script type="importmap">',1)
    page=page.replace('<title>Marlowe 3D test</title>','<title>Smaller cars preview</title>\n<meta name="claude:search" content="A walkable 3D preview of the Marlowe town comparing parked cars and parking stalls before and after a size change. Buttons jump between parking spots and switch between the before and after versions.">',1)
    page=page.replace('</body>',BAR.replace('__VER__',ver)+'</body>',1)
    open(out,'w').write(page); print(out, len(page)//1024,'KB')
# start spot from the url hash (#x,y) and a parked cruiser for scale (#x,y,cx,cy,hx,hy)
HOOK='''<script>(function(){var h=(location.hash||'').slice(1).split(',').map(Number);if(h.length<2||isNaN(h[0]))h=[26,38,2.4,1.25,18];if(true)window.MARLOWE_INIT={pos:[h[0],h[1]]};
var t=setInterval(function(){var k=window.__k3d;if(!k||!k.model||!k.cam)return;clearInterval(t);if(h.length>=5)Object.assign(k.cam,{yaw:h[2],pitch:h[3],dist:h[4]});},100);
if(h.length>=9)setInterval(function(){if(window.__k3d)window.__k3d.cop([h[5],h[6],h[7],h[8],0]);},150);})();</script>
'''
T=open(os.path.join(R,'template.html')).read().replace('window.__k3d={enemyAct,','window.__k3d={get cam(){return cam},enemyAct,',1); M=json.load(open(os.path.join(R,'map.json')))
CR=base64.b64encode(open(os.path.join(R,'cruiser','cruiser.glb'),'rb').read()).decode()

BAR="""<div id="pv" style="position:absolute;left:8px;top:70px;display:flex;flex-direction:column;gap:6px;z-index:5">
<div style="display:flex;gap:6px"><button id="pvb">Before</button><button id="pva">After</button></div>
<button data-h="26,38,2.4,1.25,18">Kwik Stop lot</button><button data-h="-1,37,0.8,1.3,14">Back lot</button>
<button data-h="5,25,2.0,1.0,13,5.5,22.5,1,0">Main Street + cruiser</button><button data-h="51,23,2.4,1.15,16">Old Sable Road</button></div>
<script>{const V='__VER__',h=()=>location.hash||'#26,38,2.4,1.25,18';
document.getElementById(V==='after'?'pva':'pvb').classList.add('on');
document.getElementById('pvb').onclick=()=>{if(V!=='before')location.href='before.html'+h();};
document.getElementById('pva').onclick=()=>{if(V!=='after')location.href='index.html'+h();};
for(const b of document.querySelectorAll('#pv [data-h]')){if('#'+b.dataset.h===h())b.classList.add('on');b.onclick=()=>{location.hash=b.dataset.h;location.reload();};}}</script>
"""
build(T,M,CR,os.path.join(S,'before.html'),'before')
# ---------- after ----------
def rep(s,a,b):
    assert s.count(a)==1,(s.count(a),a[:80]); return s.replace(a,b)
t=T
# smaller cars, footprints are now the full car (3 long, 2 wide); no overhang tiles or slides
t=rep(t,"CAR_L={'cbcar,13,41':3.6,'wreck,107,81':3.3},CARX={};","CAR_L={'wreck,107,81':3.3},CAR_O={'hatch,4,24':[0,-.2]},CARX={};")
t=rep(t,"c={L:CAR_L[k]??4.4,sx:0,sz:0,ax1:p.x1,ay1:p.y1,ax2:x2,ay2:y2,hz};CARX[k]=c;if(c.L<4)continue;",
        "c={L:CAR_L[k]??3.4,sx:(CAR_O[k]||[0,0])[0],sz:(CAR_O[k]||[0,0])[1],ax1:p.x1,ay1:p.y1,ax2:x2,ay2:y2,hz:(x2-p.x1)>(y2-p.y1)};CARX[k]=c;continue;")
t=rep(t,"L=X?X.L:4.4,W=1.75,K=1.2;","L=X?X.L:3.4,W=1.55,K=1.12;")
t=rep(t,"hl=X.L/2,hw=.9;","hl=X.L/2,hw=.8;")
t=rep(t,"car:p=>car(cx_(p),cz_(p),(p.x2??p.x1)>p.x1?Math.PI/2:Math.PI,","car:p=>car(cx_(p),cz_(p),((p.x2??p.x1)-p.x1)>((p.y2??p.y1)-p.y1)?Math.PI/2:Math.PI,")
t=rep(t,"blocks:p=>car(cx_(p),cz_(p),(p.x2??p.x1)>p.x1?Math.PI/2:Math.PI,","blocks:p=>car(cx_(p),cz_(p),((p.x2??p.x1)-p.x1)>((p.y2??p.y1)-p.y1)?Math.PI/2:Math.PI,")
t=rep(t,"k2=(X?X.L:4.4)/2.12;","k2=(X?X.L:3.4)/2.12;")
t=rep(t,"l.box(0,0,0,.78,1.75,4.2,P);l.box(-.4,.1,0,.03,1.5,3.8,'#1a1a1a');for(const z of [-1.36,1.36])for(const y of [.38,1.37])",
        "l.box(0,0,0,.78,1.55,3.3,P);l.box(-.4,.1,0,.03,1.33,3.0,'#1a1a1a');for(const z of [-1.05,1.05])for(const y of [.36,1.2])")
t=rep(t,"l.box(.4,.55,-.3,.02,.8,1.7,'#1c2228');","l.box(.4,.5,-.25,.02,.7,1.35,'#1c2228');")
# wheels and wheel blocks sit inside the body's outline (Cam: no wheels poking out the sides)
t=rep(t,"const px=cx+dir.x*a*L/2+side.x*s*W/2,pz=cz+dir.z*a*L/2+side.z*s*W/2;",
        "const ins=o.wheels?.145:o.wreck?.18:.2,px=cx+dir.x*a*L/2+side.x*s*(W/2-ins),pz=cz+dir.z*a*L/2+side.z*s*(W/2-ins);")
# stall lines: Kwik Stop back lot two rows of 2 x 3 stalls; back lot behind the pawn
t=rep(t,"for(let x=24;x<=30;x++){ paint(x*S,34*S,.06,2*S,'#e6e3da',LOT_Y); paint(x*S,38*S,.06,2*S,'#e6e3da',LOT_Y); }",
 "for(let x=24;x<=30;x+=2){ paint(x*S,34.5*S,.08,3*S,'#e6e3da',LOT_Y); paint(x*S,41.5*S,.08,3*S,'#e6e3da',LOT_Y); }"
 "for(const z of [32,34,36,38]) paint(-4.5*S,z*S,3*S,.08,'#e6e3da',LOT_Y); for(const x of [-3,-1,1]) paint(x*S,39.5*S,.08,3*S,'#e6e3da',LOT_Y);")
t=rep(t,"for(const [x,y] of [[25,36],[27.4,35.6],[24.6,34],[28.2,33.9]]) paint(","for(const [x,y] of [[25,37.6],[27.4,35.6],[24.6,34],[29.1,34.2]]) paint(")
# the parked cruiser in the preview hook uses the same sizes
m=copy.deepcopy(M); x0,y0=m['x0'],m['y0']
B=[list(r) for r in m['blk']]
def setb(x,y,v):B[y-y0][x-x0]=v
def find(tp,x,y): return [p for p in m['props'] if p['t']==tp and p['x1']==x and p['y1']==y][0]
def move(tp,x,y,nx1,ny1,nx2,ny2):
    p=find(tp,x,y)
    for yy in range(p['y1'],p.get('y2',p['y1'])+1):
        for xx in range(p['x1'],p.get('x2',p['x1'])+1): setb(xx,yy,'.')
    p.update(x1=nx1,y1=ny1,x2=nx2,y2=ny2)
    for yy in range(ny1,ny2+1):
        for xx in range(nx1,nx2+1): setb(xx,yy,'#')
move('qcar',26,33,26,33,27,35)
move('car',24,37,24,40,25,42)
move('blocks',28,37,28,40,29,42)
move('car',-6,35,-6,34,-4,35)
move('blocks',-3,39,-3,38,-2,40)
move('hatch',4,24,4,24,6,24)
for yy in range(39,43):
    for xx in range(24,30): m['tiles'][yy-y0][xx-x0]=7
c=find('cone',26,35); c.update(x1=25,x2=25); setb(26,35,'.')
for p in m['props']:
    if p['t']=='wreck' and not p.get('campW') and not p.get('vert'):
        x2=p['x2']+1; 
        if B[p['y1']-y0][x2-x0]!='#': setb(x2,p['y1'],'#'); p['x2']=x2
        else: p['x1']-=1; setb(p['x1'],p['y1'],'#')
m['blk']=[''.join(r) for r in B]
CR2=base64.b64encode(open(os.path.join(S,'cruiser','cruiser_hi.glb'),'rb').read()).decode()
build(t,m,CR2,os.path.join(S,'after.html'),'after')
