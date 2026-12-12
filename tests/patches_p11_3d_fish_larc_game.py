"""Fishing and Larceny in the 3D test run on the game's own code (12 Dec 2026).
The 3D page keeps its own walking. When it reaches a fishing spot, a lockable thing, a house door or a
Larceny search spot, it posts marlowe3dDo; the game puts its player on the 3D tile (standing still) and
runs the same 2D functions (startFish, lkClick/lkDo, wiDoorAct -> larcDoor and the lock screen, larcGo).
The game posts back what you are doing, where the fish are and the lock states (marlowe3dState).
Run: python3 -I patch_game.py index.html"""
import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:80], s.count(a))
    s = s.replace(a, b)

BLOCK = r'''/* ---------- 3D test: fishing and Larceny on the game's own code (12 Dec 2026) ----------
   The 3D page walks on its own. When it arrives at a fishing spot, a car / trunk / mailbox / shed, an Old Sable Road
   front door or a Larceny search spot, it posts marlowe3dDo {k, t, x, y, p, a, pos}. The game puts its player on the
   3D tile (standing still) and runs the same code as a 2D click. marlowe3dStop (you walked off) cancels the action and
   closes the lock screen; marlowe3dAt (you went through a house door in 3D) moves the game's player so the house's
   enter/leave hooks run (the door locks behind you). k3dState posts what you are doing, the fishing spots and the lock
   states whenever they change. */
const K3D_ACTS=new Set(['fish','lpick','lsrch','lsearch','approach']);
function k3dAt(pos){if(!Array.isArray(pos))return false;const x=Math.floor(+pos[0]),y=Math.floor(+pos[1]);if(!isFinite(x)||!isFinite(y))return false;
 if(scene!=='world'){setScene('world');instOut=null;}player.fl=0;player.tx=x;player.ty=y;player.x=x+.5;player.y=y+.5;player.route=[[player.x,player.y]];player.path=[];interact=null;try{wiUpdate();}catch(e){}return true;}
const k3dObj=(t,x,y)=>(scene==='world'?objs:SC.world.objs).find(o=>o.kind==='p'&&o.type===t&&o.x1===x&&o.y1===y);
const k3dHouse=nm=>WI.find(w=>LARC[w.id]&&w.b&&w.b.name===nm);
const k3dLsp=(x,y)=>{for(const w of WI){if(!LARC[w.id])continue;const o=(w.inner||[]).find(q=>q.lsp&&q.x1===x&&q.y1===y);if(o)return o;}return null;};
function k3dAct(d){if(!d||typeof d.k!=='string'||!document.getElementById('k3dw'))return;if(shopv||chap||cine)return;
 try{if(shopOpen)closeShop();dlgClose();}catch(e){}lockClose();if(action&&K3D_ACTS.has(action.type))action=null;
 if(!k3dAt(d.pos))return;const x=d.x|0,y=d.y|0;
 if(d.k==='fish'){const sp=spots.find(q=>q.x1===x&&q.y1===y);if(!sp){chat('The fish have moved.');return;}player.face=sp.x1+.5>=player.x?1:-1;startFish(sp);return;}
 if(d.k==='lk'){const o=k3dObj(d.t,x,y);if(!o||!isLk(o))return;if(d.p&&LKT[d.p]&&(d.a==='p'||d.a==='s'))lkDo(o,d.p,d.a);else lkClick(o);return;}
 if(d.k==='door'){const w=k3dHouse(d.name);if(!w)return;const dr=w.doors[0];if(dr.open){chat('The door is open.');return;}wiDoorAct(dr,false);return;}
 if(d.k==='lsp'){const o=k3dLsp(x,y);if(o)larcGo(o);return;}}
function k3dStop(){if(LK)lockClose();if(action&&K3D_ACTS.has(action.type))action=null;}
let k3dStJ='';
function k3dState(){const f=document.querySelector('#k3dw iframe');if(!f||!f.contentWindow)return;
 const a=action&&K3D_ACTS.has(action.type)&&action.type!=='approach'?action:null;
 const act=LK?{type:'lock',at:[LK.o.x1,LK.o.y1]}:a?{type:a.type,rod:!!a.rod,at:a.sp?[a.sp.x1,a.sp.y1]:a.o?[a.o.x1,a.o.y1,a.o.x2??a.o.x1,a.o.y2??a.o.y1]:null,p:a.p||null,box:!!(a.o&&a.o.type==='lbox'),walk:!!a.walk}:null;
 const lk={};for(const o of (SC.world?SC.world.objs:objs))if(isLk(o))lk[o.type+','+o.x1+','+o.y1]=lkActs(o).map(v=>[v[0].trim(),v[1],v[2]]).concat([[lkVerb(o).trim()]]);
 const doors={};for(const w of WI)if(LARC[w.id]&&w.b&&w.doors&&w.doors[0])doors[w.b.name]=w.doors[0].open?1:0;
 const lsp=[];for(const w of WI){if(!LARC[w.id])continue;for(const o of w.inner||[])if(o.lsp&&o.done)lsp.push(o.x1+','+o.y1);}
 const st={act,spots:spots.map(q=>[q.fish,q.x1,q.y1,q.name,q.ex]),lk,doors,lsp};
 const j=JSON.stringify(st);if(j===k3dStJ)return;k3dStJ=j;try{f.contentWindow.postMessage({marlowe3dState:st},'*');}catch(e){}}
setInterval(()=>{if(document.getElementById('k3dw'))try{k3dState();}catch(e){logErr&&logErr(e);}else k3dStJ='';},200);
addEventListener('message',e=>{const d=e.data;if(!d||!document.getElementById('k3dw'))return;
 if(d.marlowe3dDo)k3dAct(d.marlowe3dDo);if(d.marlowe3dStop)k3dStop();if(d.marlowe3dAt&&!LK&&!(action&&K3D_ACTS.has(action.type)))k3dAt(d.marlowe3dAt);});
/* the test character also gets a hand line, a rod, bait and bobby pins, and keeps room in the pack for fish */
const K3D_KIT=[['handline',1],['rod',1],['bread',300],['worms',300],['bpins',200]];
function k3dKit(){for(const[id,n]of K3D_KIT){if(!ITEMS[id])continue;const have=countItem(id)+(bank.find(b=>b.id===id)||{n:0}).n;if(ITEMS[id].stack?have>=n:have)continue;if(!addItem(id,ITEMS[id].stack?n-have:1))bankAdd(id,ITEMS[id].stack?n-have:1);}}
'''
rep("function eq3d(){", BLOCK + "function eq3d(){")
# open3d: kit first, then the 3D items, keeping 8 slots free for catches (the rest go to the bank)
rep("for(const id of K3D_ITEMS){if(!ITEMS[id]||countItem(id)||bank.some(b=>b.id===id)||Object.values(equip).some(e=>e&&e.id===id))continue;if(!addItem(id,1))bankAdd(id,1);}",
    "k3dKit();for(const id of K3D_ITEMS){if(!ITEMS[id]||countItem(id)||bank.some(b=>b.id===id)||Object.values(equip).some(e=>e&&e.id===id))continue;if(freeSlots()<=8||!addItem(id,1))bankAdd(id,1);}")
open(p, 'w', encoding='utf-8').write(s)
print('ok')
