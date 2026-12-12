"""3D side of fishing and Larceny (12 Dec 2026). Run: python3 -I patch_tpl.py 3d-test/template.html
The 3D page keeps its own walking. Fishing spots, lockable cars / trunks / mailboxes / sheds, the Larceny houses'
front doors and their search spots become clickable once the game sends marlowe3dState. On arrival the page posts
marlowe3dDo to the game, which runs the 2D code; the game's state drives the approved animations and simple props."""
import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:90], s.count(a))
    s = s.replace(a, b)

# props remember whether they lock (cars, mailboxes, sheds)
rep("npc:!!LOOKS[p.t],t:p.t}", "npc:!!LOOKS[p.t],t:p.t,lk:p.lk}")
# left click: fishing spots and Larceny things work like NPCs and buildings
rep("if(!all&&!p.npc&&!p.building)continue;", "if(!all&&!p.npc&&!p.building&&!(p.act&&SK.st))continue;")
# search spots are worked from beside them, not from a corner (like 2D)
rep("else if(!W_(x,y,dx,0)&&", "else if(o.act!=='lsp'&&!W_(x,y,dx,0)&&")
# walking off stops what you were doing
rep("player.moving=true;player.t0=performance.now();doing=null;", "player.moving=true;player.t0=performance.now();doing=null;skWalk();")
# arriving runs the game's action
rep("if(t.npc&&INIT.ui){try{parent.postMessage({marlowe3dNpc", "if(skArrive(t)){}else if(t.npc&&INIT.ui){try{parent.postMessage({marlowe3dNpc")
rep("if(obj){walkToObj(obj);return;}", "if(obj){skPend=null;walkToObj(obj);return;}")
# going in or out of a Larceny house
rep("if(now!==insideB){insideB=now;", "if(now!==insideB){skInside(insideB,now);insideB=now;")
# right-click options and hover text
rep("for(const p of hits){if(p.npc)opts.push(", "for(const p of hits){if(p.act&&SK.st)opts.push(...skOpts(p));else if(p.npc)opts.push(")
rep("textContent=obj?(obj.npc?'Talk-to ':'Examine ')+obj.name", "textContent=obj?(obj.npc?'Talk-to ':obj.act?skVerb(obj):'Examine ')+obj.name")
# the game's state
rep("addEventListener('message',e=>{const d=e.data||{};", "addEventListener('message',e=>{const d=e.data||{};if(d.marlowe3dState)skState(d.marlowe3dState);")
# props follow the hand every frame
rep("mixer.update(dt);for(const m of NPCMIX)m.update(dt);", "mixer.update(dt);for(const m of NPCMIX)m.update(dt);skFrame(dt,now);")
rep("The 3D view has no fighting, dying, fishing, welding, picking or throwing of its own yet, so nothing calls these from play;\n   the game can start one with postMessage({marlowe3dAct:'fish'}) once those actions exist in 3D. */",
    "Fishing and Larceny drive fish, fishline, pick and pickend from the game's marlowe3dState (skAnim, 12 Dec 2026); the others\n   are not called from play yet. The game can start one with postMessage({marlowe3dAct:'fish'}). */")
rep("window.__dbg={openMenu,", "window.__dbg={SK,skState,skArrive,skOpts,skVerb,openMenu,")

BLOCK = r'''/* ------------------------------------------------------------------ fishing and Larceny (12 Dec 2026)
   The game owns the rules (levels, XP, chances, bait, catches, pins, the lock screen). The 3D page walks; when it
   reaches a fishing spot, a lockable car / trunk / mailbox / shed, a Larceny house's front door or a search spot it
   posts marlowe3dDo {k, t, x, y, p, a, name, pos}. Walking off posts marlowe3dStop; going in or out of a Larceny
   house posts marlowe3dAt so the game's enter/leave rules run (the door locks behind you). The game answers with
   marlowe3dState {act, spots, lk, doors, lsp}: what you're doing drives the approved animations (fish / fishline,
   pick / pickend) and plain three.js props: the rod, the line and float, and two bobby pins. Closed Larceny doors
   block the doorway from outside. Without the game (the standalone 3D page) none of this is on. */
const SK={st:null,spotJ:'',spots:[],act:null,akey:'',kind:null,t0:0,endT:-1e9,door:null,stopKey:'',blocked:new Set(),fl:null,props:null};
var skPend=null;
const skPost=m=>{if(INIT.ui)try{parent.postMessage(m,'*');}catch(e){}};
const SK_LSP=new Set(['lcab','ldrawer','lnight','lbox','lward','ldesk']),SK_LK=new Set(['wreck','mbox','shed']);
for(const q of PICK){if(SK_LK.has(q.t)&&q.lk)q.act='lk';else if(SK_LSP.has(q.t))q.act='lsp';}
const skKey=q=>q.t+','+q.x1+','+q.y1;
const skDone=q=>!!(SK.st&&SK.st.lsp&&SK.st.lsp.includes(q.x1+','+q.y1));
function skVerb(q){if(q.act==='fish')return 'Catch ';
  if(q.act==='lsp')return skDone(q)?'Examine ':q.t==='lbox'?'Pick-lock ':'Search ';
  const L=SK.st&&SK.st.lk&&SK.st.lk[skKey(q)];return L?L[L.length-1][0]+' ':'Examine ';}
function skGo(q,pend){skPend=pend;walkToObj(q);}
function skOpts(q){const o=[];
  if(q.act==='fish')o.push(['Catch ',q.fish,'cy',()=>skGo(q,null)]);
  else if(q.act==='lsp'){if(!skDone(q))o.push([skVerb(q),q.name,'cy',()=>skGo(q,null)]);}
  else{const L=SK.st.lk&&SK.st.lk[skKey(q)];if(L)for(const v of L.slice(0,-1))o.push([v[0]+' ',q.name,'cy',()=>skGo(q,{p:v[1],a:v[2]})]);}
  return o;}
const skLarc=b=>!!(b&&SK.st&&SK.st.doors&&b.name in SK.st.doors);
const SK_V={N:[0,-1],S:[0,1],E:[1,0],W:[-1,0]};
const skIn=b=>{const v=SK_V[b.door.side];return [b.doorTile[0]-v[0],b.doorTile[1]-v[1]];};
function skArrive(t){if(!SK.st)return false;const pos=[player.x,player.y];
  if(t.building){const b=t.building;if(!skLarc(b)||!b.doorTile||!b.door)return false;
    if(!SK.st.doors[b.name]){SK.door=b;skPost({marlowe3dDo:{k:'door',name:b.name,pos}});}
    else{const [ix,iy]=skIn(b);walkTo(ix,iy);}
    return true;}
  if(!t.act)return false;const pend=skPend;skPend=null;
  if(t.act==='fish')skPost({marlowe3dDo:{k:'fish',x:t.x1,y:t.y1,pos}});
  else if(t.act==='lk')skPost({marlowe3dDo:{k:'lk',t:t.t,x:t.x1,y:t.y1,p:pend&&pend.p,a:pend&&pend.a,pos}});
  else if(t.act==='lsp'){if(skDone(t))chat(t.ex||t.name,'ex');else skPost({marlowe3dDo:{k:'lsp',x:t.x1,y:t.y1,pos}});}
  return true;}
function skWalk(){SK.door=null;skPend=player.target?skPend:null;
  if(SK.st&&SK.st.act&&SK.stopKey!==SK.akey){SK.stopKey=SK.akey;skPost({marlowe3dStop:1});}}
function skInside(a,b){if(a===undefined)return;if(skLarc(a)||skLarc(b))skPost({marlowe3dAt:[player.x,player.y]});skDoors();}
/* a Larceny door the game says is shut blocks its doorway, but only while you're outside it (you can always leave) */
function skDoors(){const want=new Set();if(SK.st&&SK.st.doors){const here=walkinAt(player.x,player.y);
    for(const b of WALKINS)if(b.name in SK.st.doors&&!SK.st.doors[b.name]&&b.doorTile&&b.door&&here!==b)want.add(b);}
  for(const b of SK.blocked)if(!want.has(b)){const v=SK_V[b.door.side];unWall(b.doorTile[0],b.doorTile[1],-v[0],-v[1]);SK.blocked.delete(b);}
  for(const b of want)if(!SK.blocked.has(b)){const v=SK_V[b.door.side];wallEdge(b.doorTile[0],b.doorTile[1],-v[0],-v[1]);SK.blocked.add(b);}}
/* fishing spots: two slow rings on the water, clickable like the 2D spot */
const SK_RING=new THREE.MeshBasicMaterial({color:'#dfe8e0',transparent:true,opacity:.45,depthWrite:false,side:THREE.DoubleSide});
function skSpots(list){for(const s0 of SK.spots){scene.remove(s0.g);const i=PICK.indexOf(s0.q);if(i>=0)PICK.splice(i,1);}SK.spots=[];
  for(const [fish,x,y,name,ex] of list||[]){const g=new THREE.Group();g.position.set((x+.5)*S,-.735,(y+.5)*S);
    const rs=[0,1].map(k=>{const r=new THREE.Mesh(new THREE.RingGeometry(.16,.2,24),SK_RING.clone());r.rotation.x=-Math.PI/2;r.userData.ph=k*.5;g.add(r);return r;});scene.add(g);
    const q={name,ex,x1:x,y1:y,x2:x,y2:y,act:'fish',fish,box:new THREE.Box3(new THREE.Vector3(x*S,-1,y*S),new THREE.Vector3((x+1)*S,.35,(y+1)*S))};PICK.push(q);
    SK.spots.push({g,rs,q});}}
function skState(st){if(!st||typeof st!=='object')return;SK.st=st;
  const j=JSON.stringify(st.spots||[]);if(j!==SK.spotJ){SK.spotJ=j;skSpots(st.spots);}
  skDoors();
  if(SK.door&&st.doors&&st.doors[SK.door.name]){const b=SK.door;SK.door=null;   // the lock gave: go in once the hands come down
    setTimeout(()=>{if(!player.path.length&&!player.moving&&player.x===b.doorTile[0]&&player.y===b.doorTile[1]){const [ix,iy]=skIn(b);walkTo(ix,iy);}},700);}
  skAnim(st.act||null);}
function skAnim(act){const key=act?act.type+':'+JSON.stringify(act.at)+(act.rod?'r':''):'';if(key===SK.akey)return;SK.akey=key;SK.act=act;
  const kind=!act?null:act.type==='fish'?(act.rod?'fish':'fishline'):act.type==='lpick'||act.type==='lock'||act.type==='lsearch'&&act.box?'pick':null;
  if(kind){const a=act.at||[];if(a.length>=2){const fx=(a[0]+(a.length>2?a[2]:a[0])+1)/2,fy=(a[1]+(a.length>2?a[3]:a[1])+1)/2;player.face=Math.atan2(fx-(player.x+.5),fy-(player.y+.5));}
    if(!player.moving&&!player.path.length&&kind!==SK.kind)doAct(kind);SK.kind=kind;SK.t0=performance.now();SK.fl=null;return;}
  if(SK.kind==='pick'&&!player.moving&&!player.path.length&&doing&&doing.k==='pick'){doAct('pickend');SK.endT=performance.now();}
  else if((SK.kind==='fish'||SK.kind==='fishline')&&doing&&(doing.k==='fish'||doing.k==='fishline'))stopAct();
  SK.kind=null;}
/* props: plain shapes for items the game already has (fishing rod, hand line, float, bobby pins) */
function skMakeProps(){const hand=model.getObjectByName('handR')||model.getObjectByName('hand.R');if(!hand)return null;
  const ws=hand.getWorldScale(new THREE.Vector3()).x||1,inv=1/ws,dir=new THREE.Vector3(1,.8,0).normalize(),q=new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0,1,0),dir);
  const grip=new THREE.Group();grip.position.set(0,.05*inv,0);grip.quaternion.copy(q);grip.scale.setScalar(inv);hand.add(grip);
  const rod=new THREE.Group();grip.add(rod);
  const blank=new THREE.Mesh(new THREE.CylinderGeometry(.004,.011,1.85,8).translate(0,.925,0),new THREE.MeshStandardMaterial({color:'#2a2826',roughness:.5}));rod.add(blank);
  const cork=new THREE.Mesh(new THREE.CylinderGeometry(.016,.016,.3,8).translate(0,-.05,0),new THREE.MeshStandardMaterial({color:'#9a7a52',roughness:.9}));rod.add(cork);
  const reel=new THREE.Mesh(new THREE.CylinderGeometry(.03,.03,.03,12).rotateZ(Math.PI/2).translate(.035,.12,0),new THREE.MeshStandardMaterial({color:'#5a5c60',roughness:.4,metalness:.5}));rod.add(reel);
  const tip=new THREE.Object3D();tip.position.set(0,1.85,0);rod.add(tip);
  const pins=new THREE.Group();grip.add(pins);const pm=new THREE.MeshStandardMaterial({color:'#2b2b2e',roughness:.4,metalness:.6});
  for(const [a,z] of [[.12,.004],[-.1,-.004]]){const m=new THREE.Mesh(new THREE.CylinderGeometry(.0022,.0022,.075,5).translate(0,.04,0),pm);m.rotation.z=a;m.position.z=z;pins.add(m);}
  const N=24,lg=new THREE.BufferGeometry().setFromPoints(Array.from({length:N},()=>new THREE.Vector3()));
  const line=new THREE.Line(lg,new THREE.LineBasicMaterial({color:'#d8dccc',transparent:true,opacity:.8}));line.frustumCulled=false;scene.add(line);
  const flo=new THREE.Group();flo.add(new THREE.Mesh(new THREE.SphereGeometry(.035,12,8,0,Math.PI*2,0,Math.PI/2),new THREE.MeshStandardMaterial({color:'#c8281e',roughness:.5})),
    new THREE.Mesh(new THREE.SphereGeometry(.035,12,8,0,Math.PI*2,Math.PI/2,Math.PI/2),new THREE.MeshStandardMaterial({color:'#eeeeea',roughness:.5})));scene.add(flo);
  rod.visible=pins.visible=line.visible=flo.visible=false;return {hand,rod,tip,pins,line,flo,N};}
const SK_V1=new THREE.Vector3(),SK_V2=new THREE.Vector3(),SK_V3=new THREE.Vector3();
function skFrame(dt,now){
  for(const s0 of SK.spots)for(const r of s0.rs){const k=((now/2200)+r.userData.ph)%1;r.scale.setScalar(.6+k*1.6);r.material.opacity=.5*(1-k);}
  if(!SK.props){if(!SK.kind)return;SK.props=skMakeProps();if(!SK.props)return;}
  const P=SK.props,moving=player.moving||player.path.length>0,fishing=!moving&&(SK.kind==='fish'||SK.kind==='fishline'),rodOn=fishing&&SK.kind==='fish';
  const t=(now-SK.t0)/1000;
  P.rod.visible=rodOn;
  P.pins.visible=!moving&&(SK.kind==='pick'&&t>=22/24||now-SK.endT<8/24*1000);
  P.line.visible=P.flo.visible=fishing;if(!fishing){SK.fl=null;return;}
  const from=(rodOn?P.tip:P.hand).getWorldPosition(SK_V1);const a=SK.act&&SK.act.at||[0,0];const wy=-.735;
  if(!SK.fl&&t>=(rodOn?18/24:28.5/24))SK.fl={p0:from.clone(),p1:new THREE.Vector3((a[0]+.5)*S,wy,(a[1]+.5)*S),t:0,sit:0};
  let fp;if(!SK.fl)fp=SK_V2.copy(from).add(SK_V3.set(0,rodOn?-.45:-.3,0));
  else{const F=SK.fl;F.t+=dt;const k=Math.min(1,F.t/(rodOn?1.05:.85));fp=SK_V2.copy(F.p0).lerp(F.p1,k);fp.y+=Math.sin(Math.PI*k)*(rodOn?2.2:1.3);
    if(k>=1){F.sit+=dt;fp.y=wy+.012+Math.sin(now/1000*2.1)*.008+(F.sit<.4?-.03*Math.sin(F.sit/.4*Math.PI):0);}}
  P.flo.position.copy(fp);
  const pa=P.line.geometry.attributes.position,sag=SK.fl&&SK.fl.sit>0?Math.min(1,SK.fl.sit*1.5)*(.35+from.distanceTo(fp)*.06):SK.fl?.05:0;
  for(let i=0;i<P.N;i++){const u=i/(P.N-1);SK_V3.copy(from).lerp(fp,u);SK_V3.y-=sag*4*u*(1-u);if(SK_V3.y<wy+.005)SK_V3.y=wy+.005;pa.setXYZ(i,SK_V3.x,SK_V3.y,SK_V3.z);}
  pa.needsUpdate=true;}

'''
rep("/* ------------------------------------------------------------------ camera controls */", BLOCK + "/* ------------------------------------------------------------------ camera controls */")
open(p, 'w', encoding='utf-8').write(s)
print('ok')
