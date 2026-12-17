"""3D page: smaller cars and the wider streets (17 Dec 2026, Cam: "Put it in the game").
1. Cars and wrecks 3.4 x 1.55 m (cruiser 3.6 x 1.6 m, its own model), standing on their whole game footprint, wheels inside the
   body; stall lines for the bigger Kwik Stop lot and the back lot (the stall by the Kwik Stop lane left unpainted).
2. The 3D map is the game's map drawn wider (3d-test/widen.json, applied by build.py): 2 more rows in Main Street, 2 more columns
   in the north-south street, 1 more column beside the Kwik Stop lane; north of Main Street and west of the street everything sits
   2 tiles further out, east of the lane 1 further. The game's rules grid is unchanged, so every position crossing between the game
   and this page is translated here: K3W tile maps (tX/tY game->3D, iX/iY 3D->game) for things on tiles, and the smooth knot map
   (cX/cY) for things that move freely (the cruiser, Ray walking, cutscene points). The minimap's own position (marlowe3dView) and
   its clicks (marlowe3dWalk) are in 3D coordinates and pass through untouched.
  python3 tests/patches_p35_3d_wide_roads_page.py 3d-test/template.html   (then python3 3d-test/build.py)"""
import sys, re
def rep(s, a, b):
    assert s.count(a) == 1, (s.count(a), a[:90]); return s.replace(a, b)
f = sys.argv[1]; t = open(f).read()
# ---- 1. cars ----
t = rep(t, "CAR_L={'cbcar,13,41':3.6,'wreck,107,81':3.3},CARX={};", "CAR_L={'wreck,108,81':3.3},CAR_O={'hatch,2,24':[0,-.2]},CARX={};")
t = rep(t, "c={L:CAR_L[k]??4.4,sx:0,sz:0,ax1:p.x1,ay1:p.y1,ax2:x2,ay2:y2,hz};CARX[k]=c;if(c.L<4)continue;",
           "c={L:CAR_L[k]??3.4,sx:(CAR_O[k]||[0,0])[0],sz:(CAR_O[k]||[0,0])[1],ax1:p.x1,ay1:p.y1,ax2:x2,ay2:y2,hz:(x2-p.x1)>(y2-p.y1)};CARX[k]=c;continue;")
t = rep(t, "L=X?X.L:4.4,W=1.75,K=1.2;", "L=X?X.L:3.4,W=1.55,K=1.12;")
t = rep(t, "hl=X.L/2,hw=.9;", "hl=X.L/2,hw=.8;")
t = rep(t, "car:p=>car(cx_(p),cz_(p),(p.x2??p.x1)>p.x1?Math.PI/2:Math.PI,", "car:p=>car(cx_(p),cz_(p),((p.x2??p.x1)-p.x1)>((p.y2??p.y1)-p.y1)?Math.PI/2:Math.PI,")
t = rep(t, "blocks:p=>car(cx_(p),cz_(p),(p.x2??p.x1)>p.x1?Math.PI/2:Math.PI,", "blocks:p=>car(cx_(p),cz_(p),((p.x2??p.x1)-p.x1)>((p.y2??p.y1)-p.y1)?Math.PI/2:Math.PI,")
t = rep(t, "k2=(X?X.L:4.4)/2.12;", "k2=(X?X.L:3.4)/2.12;")
t = rep(t, "l.box(0,0,0,.78,1.75,4.2,P);l.box(-.4,.1,0,.03,1.5,3.8,'#1a1a1a');for(const z of [-1.36,1.36])for(const y of [.38,1.37])",
           "l.box(0,0,0,.78,1.55,3.3,P);l.box(-.4,.1,0,.03,1.33,3.0,'#1a1a1a');for(const z of [-1.05,1.05])for(const y of [.36,1.2])")
t = rep(t, "l.box(.4,.55,-.3,.02,.8,1.7,'#1c2228');", "l.box(.4,.5,-.25,.02,.7,1.35,'#1c2228');")
t = rep(t, "const px=cx+dir.x*a*L/2+side.x*s*W/2,pz=cz+dir.z*a*L/2+side.z*s*W/2;",
           "const ins=o.wheels?.145:o.wreck?.18:.2,px=cx+dir.x*a*L/2+side.x*s*(W/2-ins),pz=cz+dir.z*a*L/2+side.z*s*(W/2-ins);")
t = rep(t, "for(let x=24;x<=30;x++){ paint(x*S,34*S,.06,2*S,'#e6e3da',LOT_Y); paint(x*S,38*S,.06,2*S,'#e6e3da',LOT_Y); }",
           "/* p35 stall lines, 3D coordinates: Kwik Stop lot rows y 33-35 and 40-42 (the north stall by the lane left unpainted); back lot behind the pawn */\n"
           "for(let x=24;x<=30;x+=2){ if(x<=28) paint(x*S,34.5*S,.08,3*S,'#e6e3da',LOT_Y); paint(x*S,41.5*S,.08,3*S,'#e6e3da',LOT_Y); }"
           "for(const z of [32,34,36,38]) paint(-6.5*S,z*S,3*S,.08,'#e6e3da',LOT_Y); for(const x of [-5,-3,-1]) paint(x*S,39.5*S,.08,3*S,'#e6e3da',LOT_Y);")
t = rep(t, "for(const [x,y] of [[25,36],[27.4,35.6],[24.6,34],[28.2,33.9]]) paint(", "for(const [x,y] of [[25,37.6],[27.4,35.6],[24.6,34],[29.1,34.2]]) paint(")
# centre lines on 5-wide streets
t = rep(t, "const LOT_Y=H[LOT]+.004;", """for(let x=MX0;x<MX0+MW;x++)for(let y=MY0;y<MY0+MH;y++){if(tileAt(x,y)!==ROAD)continue;   /* p35: 5-wide streets */
  if(x%2===0&&[1,2].every(k=>tileAt(x,y-k)===ROAD&&tileAt(x,y+k)===ROAD)&&tileAt(x,y-3)!==ROAD&&tileAt(x,y+3)!==ROAD) paint((x+.5)*S,(y+.5)*S,.62*S,.07,'#d8b84a');
  if(y%2===0&&[1,2].every(k=>tileAt(x-k,y)===ROAD&&tileAt(x+k,y)===ROAD)&&tileAt(x-3,y)!==ROAD&&tileAt(x+3,y)!==ROAD) paint((x+.5)*S,(y+.5)*S,.07,.62*S,'#d8b84a');}
const LOT_Y=H[LOT]+.004;""")
# pigeons stay in the town square (3D coordinates: the square is 2 tiles further north)
t = rep(t, "let x=16.5+pgRnd(i,1)*12,y=13.3+pgRnd(i,2)*6.5;", "let x=16.5+pgRnd(i,1)*12,y=11.3+pgRnd(i,2)*6.5;")
t = rep(t, "y=13.3+pgRnd(i,k+50)*6.5;", "y=11.3+pgRnd(i,k+50)*6.5;")
# ---- 2. translation between the game's grid and the wider 3D map ----
t = rep(t, "const INIT=window.MARLOWE_INIT||{};", r"""const K3W=__K3W__;   /* p35: the 3D map is the game's map drawn wider (widen.json); see tests/patches_p35_3d_wide_roads_page.py */
const K3T=(()=>{const off=(v,cuts)=>{let d=0;for(const [L,n,s] of cuts){if(s<0&&v<L)d-=n;if(s>0&&v>=L)d+=n;}return v+d;};
  const inv=(V,cuts)=>{let v=V;for(let k=0;k<4;k++){const w=off(v,cuts);if(w===V)return v;v+=V-w;}for(const [L,n,s] of cuts){const a=off(L-1,cuts);if((s<0&&V>a&&V<=a+n)||(s>0&&V>a&&V<=a+n))return L-1;}return v;};
  const knot=(u,K,back)=>{if(!K||!K.length)return u;const P=back?K.map(([a,b])=>[b,a]):K;if(u<=P[0][0])return u+P[0][1]-P[0][0];
    for(let i=1;i<P.length;i++)if(u<=P[i][0]){const [a0,b0]=P[i-1],[a1,b1]=P[i];return b0+(u-a0)*(b1-b0)/(a1-a0);}const L=P[P.length-1];return u+L[1]-L[0];};
  const C=K3W.cols||[],R=K3W.rows||[],KX=(K3W.knots||{}).x,KY=(K3W.knots||{}).y;
  return {tX:x=>off(Math.floor(x),C)+(x-Math.floor(x)),tY:y=>off(Math.floor(y),R)+(y-Math.floor(y)),iX:X=>inv(Math.floor(X),C)+(X-Math.floor(X)),iY:Y=>inv(Math.floor(Y),R)+(Y-Math.floor(Y)),
    cX:x=>knot(x,KX),cY:y=>knot(y,KY),cXi:x=>knot(x,KX,1),cYi:y=>knot(y,KY,1)};})();
const tKey=k=>{if(typeof k!=='string')return k;const p=k.split(',');if(p.length===3&&p[0]!=='b'&&isFinite(+p[1]))return p[0]+','+K3T.tX(+p[1])+','+K3T.tY(+p[2]);if(p.length===2&&isFinite(+p[0]))return K3T.tX(+p[0])+','+K3T.tY(+p[1]);return k;};
const iKey=k=>{if(typeof k!=='string')return k;const p=k.split(',');if(p.length===3&&p[0]!=='b'&&isFinite(+p[1]))return p[0]+','+K3T.iX(+p[1])+','+K3T.iY(+p[2]);return k;};
const tXY=a=>{if(!Array.isArray(a))return a;const r=a.slice();for(let i=0;i+1<r.length&&i<4;i+=2){if(typeof r[i]==='number')r[i]=K3T.tX(r[i]);if(typeof r[i+1]==='number')r[i+1]=K3T.tY(r[i+1]);}return r;};
const iXY=a=>Array.isArray(a)?[K3T.iX(a[0]),K3T.iY(a[1])].concat(a.slice(2)):a;
function k3wIn(d){   /* game -> page: positions on the game's grid -> the wider 3D map */
  const s=d.marlowe3dState;if(s){if(s.act&&s.act.at)s.act.at=tXY(s.act.at);if(s.spots)s.spots=s.spots.map(q=>{const r=q.slice();r[1]=K3T.tX(q[1]);r[2]=K3T.tY(q[2]);return r;});
    for(const k of ['lk','objk'])if(s[k]){const o={};for(const j in s[k])o[tKey(j)]=s[k][j];s[k]=o;}if(s.lsp)s.lsp=s.lsp.map(tKey);if(s.drive)s.drive=tXY(s.drive);
    if(s.cop)s.cop=[K3T.cX(s.cop[0]),K3T.cY(s.cop[1])].concat(s.cop.slice(2));if(s.foes)s.foes=s.foes.map(f=>{const r=f.slice();r[2]=K3T.tX(f[2]);r[3]=K3T.tY(f[3]);return r;});
    if(s.me)s.me=tXY(s.me);if(s.gnd)s.gnd=s.gnd.map(g=>{const r=g.slice();r[2]=K3T.tX(g[2]);r[3]=K3T.tY(g[3]);return r;});}
  const st=d.marlowe3dStory;if(st&&st.act)st.act=st.act.map(a=>{const r=a.slice();r[1]=K3T.cX(a[1]);r[2]=K3T.cY(a[2]);return r;});
  const cn=d.marlowe3dCine;if(cn){if(cn.pt)cn.pt=[K3T.cX(cn.pt[0]),K3T.cY(cn.pt[1])].concat(cn.pt.slice(2));if(cn.marks)cn.marks=cn.marks.map(tXY);}}
function k3wOut(m){   /* page -> game: the wider 3D map -> the game's grid */
  const d=m.marlowe3dDo;if(d){if(typeof d.x==='number'){d.x=K3T.iX(d.x);d.y=K3T.iY(d.y);}if(d.pos)d.pos=iXY(d.pos);}
  const c=m.marlowe3dClick;if(c){c.key=iKey(c.key);if(c.pos)c.pos=iXY(c.pos);}
  const mn=m.marlowe3dMenu;if(mn)mn.key=iKey(mn.key);
  const p=m.marlowe3dPos;if(p&&p.pos)p.pos=iXY(p.pos);
  if(Array.isArray(m.marlowe3dAt))m.marlowe3dAt=iXY(m.marlowe3dAt);
  const n=m.marlowe3dNpc;if(n&&typeof n.x==='number'){n.x=K3T.iX(n.x);n.y=K3T.iY(n.y);}
  return m;}
addEventListener('message',e=>{const d=e.data;if(d&&typeof d==='object')try{k3wIn(d);}catch(err){console.warn('k3w',err);}},true);
const INIT=window.MARLOWE_INIT||{};
if(Array.isArray(INIT.pos))INIT.pos=tXY(INIT.pos);""")
t = rep(t, "const skPost=m=>{if(INIT.ui)try{parent.postMessage(m,'*');}catch(e){}};", "const skPost=m=>{if(INIT.ui)try{parent.postMessage(k3wOut(m),'*');}catch(e){}};")
t = rep(t, "try{parent.postMessage({marlowe3dNpc:{t:t.t,x:t.x1,y:t.y1,say:t.say}},'*');}", "try{parent.postMessage(k3wOut({marlowe3dNpc:{t:t.t,x:t.x1,y:t.y1,say:t.say}}),'*');}")
# enemy areas and spawns are copies of the game's (game grid)
m = re.search(r"const ESPAWN=\[.*?\];", t, re.S); assert m
t = t[:m.end()] + "\nfor(const k in EAREA){const a=EAREA[k];EAREA[k]=[K3T.tX(a[0]),K3T.tX(a[1]),K3T.tY(a[2]),K3T.tY(a[3])];}for(const e of ESPAWN){e[1]=K3T.tX(e[1]);e[2]=K3T.tY(e[2]);}   /* p35: game grid -> wider 3D map */" + t[m.end():]
open(f, 'w').write(t); print('ok')
