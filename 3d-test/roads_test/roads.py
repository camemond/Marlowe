"""Wider roads test (17 Dec 2026, Cam: 2 extra rows in Main Street and 2 extra columns in the north-south street; nothing removed,
no building or prop resized). Built on the small-cars preview (3d-test/cars_preview/mk.py).
The new tiles come from moving the far side outward: everything north of Main Street (y <= 22) moves 2 north and everything
west of the north-south street (x <= 9) moves 2 west; the 2 new rows copy Main Street's row 22 and the 2 new columns copy the
street's column 9. Nothing crosses either cut line except the brick park gate (x 7-13, y 49), which moves 1 west as a whole so it
stays centred on the wider street; two fence tiles close the gaps beside it. Writes before.html (small cars) and after.html."""
import json, os, re, sys, copy, base64
S=os.path.dirname(os.path.abspath(__file__)); MK=os.environ.get('MK','/tmp/claude-0/s/579379020590/scratchpad/cars/mk.py')
src=open(MK).read().replace("build(T,M,CR,os.path.join(S,'before.html'),'before')\n","").replace("build(t,m,CR2,os.path.join(S,'after.html'),'after')","")
ns={'__file__':os.path.join(os.path.dirname(MK),'mk.py')}; exec(src,ns)
CRDIR=os.environ.get('CRDIR','/home/user/Marlowe/models/preview/cruiser')
ns['CR2']=base64.b64encode(open(os.path.join(CRDIR,'cruiser_small_hi.glb'),'rb').read()).decode()
t0,m0=ns['t'],ns['m']; rep=ns['rep']
CX,RY,N=10,23,2
FENCE={'ifence','fence','cfence'}
fx=lambda x:x-N if x<CX else x            # tile / edge x on the west side
fy=lambda y:y-N if y<RY else y
def side_seg(s):                           # a segment moves with the side its middle is on
    a,b,c,d=s; mx,my=(a+c)/2,(b+d)/2; dx=-N if mx<CX else 0; dy=-N if my<RY else 0; return [a+dx,b+dy,c+dx,d+dy]
m=copy.deepcopy(m0); x0,y0=m['x0'],m['y0']; T=m0['tiles']; B=m0['blk']; H,W=len(T),len(T[0])
nx0,ny0=x0-N,y0-N; NW,NH=W+N,H+N
def src(X,Y):                               # new tile -> original tile it shows
    x=X+N if X<CX-N else (CX-1 if X<CX else X); y=Y+N if Y<RY-N else (RY-1 if Y<RY else Y); return x,y
propcell=set()
for p in m0['props']:
    if p['t'] in FENCE or p['t']=='gate': continue
    for yy in range(int(p['y1']),int(p['y2'])+1):
        for xx in range(int(p['x1']),int(p['x2'])+1): propcell.add((xx,yy))
tiles=[[0]*NW for _ in range(NH)]; blk=[['.']*NW for _ in range(NH)]
for j in range(NH):
    for i in range(NW):
        X,Y=nx0+i,ny0+j; x,y=src(X,Y); dup=(CX-N<=X<CX) or (RY-N<=Y<RY)
        tiles[j][i]=T[y-y0][x-x0]; bb=B[y-y0][x-x0]
        if dup and bb=='#' and (x,y) in propcell: bb='.'
        blk[j][i]=bb
m['tiles']=tiles; m['x0'],m['y0'],m['w'],m['h']=nx0,ny0,NW,NH
new=[]; moved=[]
for p in m['props']:
    if p['t']=='gate' and p['x1']<CX<=p['x2']:
        p['x1']-=1; p['x2']-=1; moved.append(p)
        for fxp in (p['x1']-1,p['x2']+1):
            q={'t':'ifence','x1':fxp,'y1':p['y1'],'x2':fxp,'y2':p['y1'],'name':'Iron fence','ex':'An iron fence.'}; new.append(q)
        continue
    assert not (p['x1']<CX<=p['x2']) and not (p['y1']<RY<=p['y2']), p
    if p['t'] in FENCE:
        if p['x1']==CX-1 and any(q['t'] in FENCE and q['x1']==CX and q['y1']==p['y1'] for q in m0['props']):
            for k in range(N): q=dict(p); q['x1']=q['x2']=CX-N+k; q['y1']=q['y2']=fy(p['y1']); new.append(q)
        if p['y1']==RY-1 and any(q['t'] in FENCE and q['y1']==RY and q['x1']==p['x1'] for q in m0['props']):
            for k in range(N): q=dict(p); q['y1']=q['y2']=RY-N+k; q['x1']=q['x2']=fx(p['x1']); new.append(q)
    dx=-N if p['x2']<CX else 0; dy=-N if p['y2']<RY else 0
    p['x1']+=dx; p['x2']+=dx; p['y1']+=dy; p['y2']+=dy
    if 'segs' in p: p['segs']=[side_seg(s) for s in p['segs']]
m['props']+=new
for b in m['blds']:
    assert not (b['x1']<CX<=b['x2']) and not (b['y1']<RY<=b['y2']), b['name']
    dx=-N if b['x2']<CX else 0; dy=-N if b['y2']<RY else 0; b['x1']+=dx; b['x2']+=dx; b['y1']+=dy; b['y2']+=dy
for w in m['walls']+m['rails']: w['seg']=side_seg(w['seg'])
for d in m['doors']:
    if d['x']<CX: d['x']-=N
    if d['y']<RY: d['y']-=N
g=moved[0] if moved else None
if g:
    for xx in (g['x1'],g['x2'],g['x1']-1,g['x2']+1): blk[g['y1']-ny0][xx-nx0]='#'
m['blk']=[''.join(r) for r in blk]
# ---- checks: nothing lost, nothing resized, everything moved as a whole ----
def key(p): return (p['t'],p.get('name'),p.get('ex'))
assert len(m['props'])==len(m0['props'])+len(new) and len(m['blds'])==len(m0['blds']) and len(m['walls'])==len(m0['walls']) and len(m['rails'])==len(m0['rails']) and len(m['doors'])==len(m0['doors'])
offs={}
for a,b in zip(m0['props'],m['props']):
    assert a['t']==b['t'] and (a['x2']-a['x1'],a['y2']-a['y1'])==(b['x2']-b['x1'],b['y2']-b['y1']), (a,b)
    o=(b['x1']-a['x1'],b['y1']-a['y1']); offs[o]=offs.get(o,0)+1
    if o!=((-N if a['x2']<CX else 0),(-N if a['y2']<RY else 0)): assert a['t']=='gate' and o==(-1,0), (a,o)
    for s,s2 in zip(a.get('segs',[]),b.get('segs',[])): assert (s[2]-s[0],s[3]-s[1])==(s2[2]-s2[0],s2[3]-s2[1])
for a,b in zip(m0['blds'],m['blds']): assert (a['x2']-a['x1'],a['y2']-a['y1'])==(b['x2']-b['x1'],b['y2']-b['y1']) and a['name']==b['name']
for a,b in zip(m0['walls']+m0['rails'],m['walls']+m['rails']): s,s2=a['seg'],b['seg']; assert (s[2]-s[0],s[3]-s[1])==(s2[2]-s2[0],s2[3]-s2[1])
bad=0
for y in range(y0,y0+H):
    for x in range(x0,x0+W):
        if tiles[fy(y)-ny0][fx(x)-nx0]!=T[y-y0][x-x0]: bad+=1
assert bad==0
print('CHECK props %d (+%d fence tiles), buildings %d, walls %d, railings %d, doors %d: none lost, none resized; every original tile in place; offsets %s'%(len(m0['props']),len(new),len(m['blds']),len(m['walls']),len(m['rails']),len(m['doors']),offs))
# ---- the 3D page's own coordinates north / west of the cuts ----
t=t0
t=rep(t,"let x=16.5+pgRnd(i,1)*12,y=13.3+pgRnd(i,2)*6.5;","let x=16.5+pgRnd(i,1)*12,y=11.3+pgRnd(i,2)*6.5;")
t=rep(t,"y=13.3+pgRnd(i,k+50)*6.5;","y=11.3+pgRnd(i,k+50)*6.5;")
t=rep(t,"CAR_O={'hatch,4,24':[0,-.2]}","CAR_O={'hatch,2,24':[0,-.2]}")
t=rep(t,"for(const z of [32,34,36,38]) paint(-4.5*S,z*S,3*S,.08,'#e6e3da',LOT_Y); for(const x of [-3,-1,1]) paint(x*S,39.5*S,.08,3*S,'#e6e3da',LOT_Y);",
        "for(const z of [32,34,36,38]) paint(-6.5*S,z*S,3*S,.08,'#e6e3da',LOT_Y); for(const x of [-5,-3,-1]) paint(x*S,39.5*S,.08,3*S,'#e6e3da',LOT_Y);")
ea=re.search(r"const EAREA=\{[^}]*\}",t).group(0)
t=t.replace(ea,re.sub(r"(\w+):\[(-?\d+),(-?\d+),(-?\d+),(-?\d+)\]",lambda q:'%s:[%d,%d,%d,%d]'%(q.group(1),fx(int(q.group(2))),fx(int(q.group(3))) if int(q.group(3))<CX else int(q.group(3)),fy(int(q.group(4))),fy(int(q.group(5))) if int(q.group(5))<RY else int(q.group(5))),ea))
es=re.search(r"const ESPAWN=\[.*?\];",t,re.S).group(0)
t=t.replace(es,re.sub(r"\['(\w+)',(-?\d+),(-?\d+),'(\w+)'\]",lambda q:"['%s',%d,%d,'%s']"%(q.group(1),fx(int(q.group(2))),fy(int(q.group(3))),q.group(4)),es))
# centre lines on 5-wide roads (the page only knew 2- and 3-wide ones)
t=rep(t,"const LOT_Y=H[LOT]+.004;","""for(let x=MX0;x<MX0+MW;x++)for(let y=MY0;y<MY0+MH;y++){if(tileAt(x,y)!==ROAD)continue;
  if(x%2===0&&[1,2].every(k=>tileAt(x,y-k)===ROAD&&tileAt(x,y+k)===ROAD)&&tileAt(x,y-3)!==ROAD&&tileAt(x,y+3)!==ROAD) paint((x+.5)*S,(y+.5)*S,.62*S,.07,'#d8b84a');
  if(y%2===0&&[1,2].every(k=>tileAt(x-k,y)===ROAD&&tileAt(x+k,y)===ROAD)&&tileAt(x-3,y)!==ROAD&&tileAt(x+3,y)!==ROAD) paint((x+.5)*S,(y+.5)*S,.07,.62*S,'#d8b84a');}
const LOT_Y=H[LOT]+.004;""")
print(re.search(r"const EAREA=\{[^}]*\}",t).group(0))
# the north stall at x 28-29 behind the Kwik Stop sits half in the widened lane: leave it unpainted (Cam, 17 Dec)
t=rep(t,"for(let x=24;x<=30;x+=2){ paint(x*S,34.5*S,.08,3*S,'#e6e3da',LOT_Y); paint(x*S,41.5*S,.08,3*S,'#e6e3da',LOT_Y); }",
        "for(let x=24;x<=30;x+=2){ if(x<=28) paint(x*S,34.5*S,.08,3*S,'#e6e3da',LOT_Y); paint(x*S,41.5*S,.08,3*S,'#e6e3da',LOT_Y); }")
# ---- the Kwik Stop column: one column just east of the Kwik Stop lane (x 29), everything at x >= 30 moves 1 east ----
KX=30
for p in m['props']: assert not (p['x1']<KX<=p['x2']), p
for b in m['blds']: assert not (b['x1']<KX<=b['x2']), b['name']
for w in m['walls']+m['rails']: a_,b_,c_,d_=w['seg']; assert not (min(a_,c_)<KX<max(a_,c_)), w
kx=lambda x:x+1 if x>=KX else x
x0b=m['x0']; c=KX-1-x0b
propcol={p['y1'] for p in m['props'] if p['x1']==p['x2']==KX-1 and p['t'] not in FENCE}
for r in m['tiles']: r.insert(c+1,r[c])
m['blk']=[r[:c+1]+(r[c] if not (r[c]=='#' and (y+m['y0']) in propcol) else '.')+r[c+1:] for y,r in enumerate(m['blk'])]
m['w']+=1
knew=[]
for p in list(m['props']):
    if p['t'] in FENCE and p['x1']==p['x2']==KX-1 and any(q['t'] in FENCE and q['x1']==KX and q['y1']==p['y1'] for q in m['props']):
        q=dict(p); q['x1']=q['x2']=KX; knew.append(q)
    p['x1']=kx(p['x1']); p['x2']=kx(p['x2'])
    if 'segs' in p: p['segs']=[[kx(a_) if a_!=KX or True else a_,b_,kx(c_),d_] for a_,b_,c_,d_ in p['segs']]
m['props']+=knew
for b in m['blds']: b['x1']=kx(b['x1']); b['x2']=kx(b['x2'])
for w in m['walls']+m['rails']:
    a_,b_,c_,d_=w['seg']; mid=(a_+c_)/2; dx=1 if mid>=KX else 0; w['seg']=[a_+dx,b_,c_+dx,d_]
for d in m['doors']:
    if d['x']>=KX: d['x']+=1
# combined check against the game's map: every original tile, every object, same size
FX=lambda x:kx(fx(x))
bad=0
for y in range(y0,y0+H):
    for x in range(x0,x0+W):
        if m['tiles'][fy(y)-m['y0']][FX(x)-m['x0']]!=T[y-y0][x-x0]: bad+=1
assert bad==0
n0=len(m0['props'])
for a_,b_ in zip(m0['props'],m['props'][:n0]): assert a_['t']==b_['t'] and (a_['x2']-a_['x1'],a_['y2']-a_['y1'])==(b_['x2']-b_['x1'],b_['y2']-b_['y1'])
for a_,b_ in zip(m0['blds'],m['blds']): assert (a_['x2']-a_['x1'],a_['y2']-a_['y1'])==(b_['x2']-b_['x1'],b_['y2']-b_['y1'])
for a_,b_ in zip(m0['walls']+m0['rails'],m['walls']+m['rails']): s_,s2=a_['seg'],b_['seg']; assert (s_[2]-s_[0],s_[3]-s_[1])==(s2[2]-s2[0],s2[3]-s2[1])
print('CHECK with the Kwik Stop column: %d props kept (+%d fence tiles in total), %d buildings, %d walls, %d railings, %d doors; none lost, none resized; every original tile in place'%(n0,len(m['props'])-n0,len(m['blds']),len(m['walls']),len(m['rails']),len(m['doors'])),[ (q['t'],q['x1'],q['y1']) for q in knew])
t=rep(t,"'wreck,107,81':3.3","'wreck,108,81':3.3")
ea=re.search(r"const EAREA=\{[^}]*\}",t).group(0)
t=t.replace(ea,re.sub(r"(\w+):\[(-?\d+),(-?\d+),(-?\d+),(-?\d+)\]",lambda q:'%s:[%d,%d,%s,%s]'%(q.group(1),kx(int(q.group(2))),kx(int(q.group(3))),q.group(4),q.group(5)),ea))
es=re.search(r"const ESPAWN=\[.*?\];",t,re.S).group(0)
t=t.replace(es,re.sub(r"\['(\w+)',(-?\d+),(-?\d+),'(\w+)'\]",lambda q:"['%s',%d,%s,'%s']"%(q.group(1),kx(int(q.group(2))),q.group(3),q.group(4)),es))
print(re.search(r"const EAREA=\{[^}]*\}",t).group(0))
# ---- spot buttons (before coords, after coords) and pages ----
SP=[('Main Street + cruiser',(5,26,2.0,1.0,14,5.5,22.5,1,0),(3,26,2.0,1.0,14,3.5,21.5,1,0)),
    ('North-south street',(12,30,2.6,1.1,16),(12,30,2.6,1.1,16)),
    ('Crossroads',(13,26,2.4,1.25,20),(13,26,2.4,1.25,20)),
    ('Park gate',(10,47,2.4,1.1,14),(9,47,2.4,1.1,14)),
    ('Town square',(21,19,2.4,1.1,16),(21,17,2.4,1.1,16)),
    ('Kwik Stop lane',(29,31,2.4,1.25,15),(29,31,2.4,1.25,15)),
    ('Old Sable Road',(51,23,2.4,1.15,16),(52,23,2.4,1.15,16))]
def bar(ver):
    sp=json.dumps([list(a if ver=='before' else b) for n,a,b in SP]); bs=''.join('<button data-i="%d">%s</button>'%(i,n) for i,(n,a,b) in enumerate(SP))
    return '''<div id="pv" style="position:absolute;left:8px;top:70px;display:flex;flex-direction:column;gap:6px;z-index:5">
<div style="display:flex;gap:6px"><button id="pvb">Before</button><button id="pva">After</button></div>%s</div>
<script>{const V='__VER__',SP=%s,cur=()=>{const i=+((location.hash.split('i=')[1])||0);return isNaN(i)?0:i;};
document.getElementById(V==='after'?'pva':'pvb').classList.add('on');
const go=(f,i)=>{location.href=f+'#'+SP[i].join(',')+',i='+i;if(f===(V==='after'?'index.html':'before.html'))location.reload();};
document.getElementById('pvb').onclick=()=>go('before.html',cur());document.getElementById('pva').onclick=()=>go('index.html',cur());
document.querySelectorAll('#pv [data-i]').forEach(b=>{if(+b.dataset.i===cur())b.classList.add('on');b.onclick=()=>{location.hash=SP[+b.dataset.i].join(',')+',i='+b.dataset.i;location.reload();};});}</script>
'''%(bs,sp)
ns['HOOK']=ns['HOOK'].replace('h=[26,38,2.4,1.25,18]','h=[3,26,2.0,1.0,14,3.5,21.5,1,0]')
def page(tt,mm,out,ver):
    ns['BAR']=bar(ver); ns['build'](tt,mm,ns['CR2'],out,ver)
    s=open(out).read().replace('<title>Smaller cars preview</title>','<title>Wider roads test</title>',1).replace('comparing parked cars and parking stalls before and after a size change','comparing the streets before and after extra rows and columns of road are added',1)
    if ver=='before': s=s.replace('h=[3,26,2.0,1.0,14,3.5,21.5,1,0]','h=[5,26,2.0,1.0,14,5.5,22.5,1,0]',1)
    open(out,'w').write(s)
page(t0,m0,os.path.join(S,'before.html'),'before'); page(t,m,os.path.join(S,'after.html'),'after')
json.dump(m,open(os.path.join(S,'map_after.json'),'w'))
