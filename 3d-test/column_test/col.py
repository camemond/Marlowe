"""Test: insert one column of tiles across the whole map just east of X0-1 (the Kwik Stop drive lane, x 29).
Column X0-1 is doubled; everything at x >= X0 moves one tile east. Writes before.html / after.html (standalone 3D pages)."""
import json, os, re, sys, base64, copy
R='/home/user/Marlowe/3d-test'; S=os.path.dirname(os.path.abspath(__file__)); X0=int(os.environ.get('X0','30'))
src=open(os.path.join(R,'build.py')).read()
HOOK='''<script>(function(){var h=(location.hash||'').slice(1).split(',').map(Number);if(h.length<2||isNaN(h[0]))h=__DEF__;window.MARLOWE_INIT={pos:[h[0],h[1]]};
var t=setInterval(function(){var k=window.__k3d;if(!k||!k.model||!k.cam)return;clearInterval(t);if(h.length>=5)Object.assign(k.cam,{yaw:h[2],pitch:h[3],dist:h[4]});},100);})();</script>
'''
SPOTS=[('Kwik Stop lane',(29,27),(29,27)),('Kwik Stop lot',(27,36),(27,36)),('Canal and bridge',(31,20),(32,20)),('Main Street east',(36,25),(37,25)),('Fence hole',(38,3),(39,3))]
def bar(ver):
    bs=''.join('<button data-i="%d">%s</button>'%(i,n) for i,(n,a,b) in enumerate(SPOTS))
    spots=json.dumps([[*(a if ver=='before' else b),2.4,1.05,14] for n,a,b in SPOTS])
    return '''<div id="pv" style="position:absolute;left:8px;top:70px;display:flex;flex-direction:column;gap:6px;z-index:5">
<div style="display:flex;gap:6px"><button id="pvb">Before</button><button id="pva">After</button></div>%s</div>
<script>{const V='%s',SP=%s,cur=()=>{const h=location.hash.slice(1);const i=+(h.split('i=')[1]||0);return isNaN(i)?0:i;};
document.getElementById(V==='after'?'pva':'pvb').classList.add('on');
const go=(f,i)=>{location.href=f+'#'+SP[i].join(',')+',i='+i;if(f===(V==='after'?'index.html':'before.html'))location.reload();};
document.getElementById('pvb').onclick=()=>go('before.html',cur());document.getElementById('pva').onclick=()=>go('index.html',cur());
document.querySelectorAll('#pv [data-i]').forEach(b=>{if(+b.dataset.i===cur())b.classList.add('on');b.onclick=()=>{location.hash=SP[+b.dataset.i].join(',')+',i='+b.dataset.i;location.reload();};});}</script>
'''%(bs,ver,spots)
def build(t, m, out, ver):
    g={'__file__':os.path.join(R,'build.py')}
    code=src[:src.index("open(os.path.join(here, 'kwik3d.html')")]
    code=code.replace("t = open(os.path.join(here, 'template.html')).read()","t = T_").replace("m = json.load(open(os.path.join(here, 'map.json')))","m = M_")
    g.update(T_=t,M_=m); exec(code,g)
    d=SPOTS[0][1] if ver=='before' else SPOTS[0][2]
    page=g['page'].replace('<script type="importmap">', HOOK.replace('__DEF__',json.dumps([d[0],d[1],2.4,1.05,14]))+'<script type="importmap">',1)
    page=page.replace('<title>Marlowe 3D test</title>','<title>Wider map test</title>\n<meta name="claude:search" content="A walkable 3D test of the Marlowe town with one extra column of tiles added across the whole map. Buttons switch between before and after and jump to places along the new column.">',1)
    page=page.replace('</body>',bar(ver)+'</body>',1)
    open(out,'w').write(page); print(out,len(page)//1024,'KB')
T=open(os.path.join(R,'template.html')).read().replace('window.__k3d={enemyAct,','window.__k3d={get cam(){return cam},enemyAct,',1)
M=json.load(open(os.path.join(R,'map.json')))
build(T,M,os.path.join(S,'before.html'),'before')
# ---------- after: insert the column ----------
sx=lambda x:x+1 if x>=X0 else x          # tile x
m=copy.deepcopy(M); x0=m['x0']; c=X0-1-x0   # index of the doubled column
FENCE={'ifence','fence','cfence','rail','railing','hedge'}
propcol={(p['y1']) for p in M['props'] if p['x1']==p['x2']==X0-1 and p['t'] not in FENCE}
for r in m['tiles']: r.insert(c+1, r[c])
m['blk']=[r[:c+1]+(r[c] if not (r[c]=='#' and y in propcol) else '.')+r[c+1:] for y,r in enumerate(m['blk'])]
m['w']+=1
new=[]
for p in m['props']:
    x1,x2=p['x1'],p.get('x2',p['x1'])
    if p['t'] in FENCE and x1==x2==X0-1: q=dict(p); q['x1']=q['x2']=X0; new.append(q)
    p['x1']=sx(x1); p['x2']=sx(x2) if not (x1<X0<=x2) else x2+1
    if 'segs' in p: p['segs']=[[a+1 if a>=X0 else a,b,cc+1 if cc>=X0 else cc,d] for a,b,cc,d in p['segs']]
m['props']+=new
for b in m['blds']:
    b['x1']=sx(b['x1']); b['x2']=b['x2']+1 if b['x2']>=X0 else b['x2']
for w in m['walls']+m['rails']:
    a,b,cc,d=w['seg']; w['seg']=[a+1 if a>=X0 else a,b,cc+1 if cc>=X0 else cc,d]
for d in m['doors']:
    if d['x']>=X0: d['x']+=1
t=T
t=t.replace("CAR_L={'cbcar,13,41':3.6,'wreck,107,81':3.3}","CAR_L={'cbcar,13,41':3.6,'wreck,%d,81':3.3}"%sx(107))
t=t.replace("for(let x=24;x<=30;x++){ paint(x*S,34*S","for(let x=24;x<=31;x++){ paint(x*S,34*S")
# enemy areas and spawns
def fa(mo):
    k,a,b,c2,d=mo.group(1),*map(int,mo.groups()[1:]);return '%s:[%d,%d,%d,%d]'%(k,sx(a),b if False else (b+1 if b>=X0-1 and a<X0 else sx(b)),c2,d)
ea=re.search(r"const EAREA=\{[^}]*\}",t).group(0)
ea2=re.sub(r"(\w+):\[(-?\d+),(-?\d+),(-?\d+),(-?\d+)\]",fa,ea); t=t.replace(ea,ea2)
es=re.search(r"const ESPAWN=\[.*?\];",t,re.S).group(0)
es2=re.sub(r"\['(\w+)',(-?\d+),(-?\d+),'(\w+)'\]",lambda mo:"['%s',%d,%s,'%s']"%(mo.group(1),sx(int(mo.group(2))),mo.group(3),mo.group(4)),es); t=t.replace(es,es2)
print(ea2)
build(t,m,os.path.join(S,'after.html'),'after')
