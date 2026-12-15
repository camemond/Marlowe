"""3D: every object through the game's own click and menu code, page side (15 Dec 2026; game side and the messages are in
tests/patches_p16_3d_bridge_game.py).

- Props with no 3D action of their own get act 'obj'. They can be clicked when the game lists them in marlowe3dState
  `objk` (key -> hover verb: everything but scenery, like the 2D game). A left click posts marlowe3dClick {key, i:-1}.
- Buildings that aren't walk-ins or Larceny houses (the bank, the kitchen door, the Calloway, the chapel, the Lucky Pawn...)
  go to the game the same way (key 'b,<name>').
- Right click asks the game for the options of every such object under the cursor (marlowe3dMenu), waits for the answers
  (marlowe3dOpts, at most 250 ms) and shows them with the page's own Walk here / Examine / Cancel.
- `drive` in the state: where the game is walking its player for that click; the page walks there too (re-pathing only
  when the goal changes). A walk of your own cancels it (marlowe3dStop). If the page can't get there it jumps.
- `scn`: back in the world from a scene the 3D view doesn't have (the game shows 2D for those), jump to the game's tile.
Run: py -X utf8 tests/patches_p16_3d_bridge_page.py 3d-test/template.html
"""
import sys

P = sys.argv[1] if len(sys.argv) > 1 else "3d-test/template.html"
s = open(P, encoding="utf-8").read()


def once(old, new):
    global s
    n = s.count(old)
    assert n == 1, (n, old[:120])
    s = s.replace(old, new)


# props with nothing of their own go to the game
once("for(const q of PICK){if(SK_LK.has(q.t)&&q.lk)q.act='lk';else if(SK_LSP.has(q.t))q.act='lsp';else if(q.t==='workbench')q.act='bench';}",
     "for(const q of PICK){if(SK_LK.has(q.t)&&q.lk)q.act='lk';else if(SK_LSP.has(q.t))q.act='lsp';else if(q.t==='workbench')q.act='bench';}\n"
     "for(const q of PICK)if(!q.act&&q.t&&!q.npc&&!q.building)q.act='obj';   /* everything else: the game's own click (p16, 15 Dec 2026) */")

# left click: only what the game says isn't scenery
once("  for(const p of PICK){if(!all&&!p.npc&&!p.building&&!(p.act&&SK.st))continue;",
     "  for(const p of PICK){if(!all&&!p.npc&&!p.building&&!(p.act&&SK.st))continue;if(!all&&p.act==='obj'&&!objOn(p))continue;")

# walkToObj: objects and plain buildings go to the game
once("  if(o.act==='foe'){ftAttack(o);return;}if(o.act==='take'){ftTake(o);return;}",
     "  if(o.act==='foe'){ftAttack(o);return;}if(o.act==='take'){ftTake(o);return;}\n"
     "  if(o.act==='obj'&&SK.st){objClick(objKey(o),-1);return;}if(o.building&&objBld(o.building)){objClick('b,'+o.building.name,-1);return;}")

# right click menu
once("function openMenu(cx,cy){if(!model||FT.dead)return;closeMenu();const hits=picksAt(cx,cy),{ground,gfl}=pickAt(cx,cy),opts=[];\n"
     "  for(const p of hits){if(p.act&&SK.st)opts.push(...skOpts(p));",
     "function openMenu(cx,cy,got){if(!model||FT.dead)return;closeMenu();const hits=picksAt(cx,cy),{ground,gfl}=pickAt(cx,cy),opts=[];\n"
     "  if(!got&&objAsk(hits,cx,cy))return;\n"
     "  for(const p of hits){const ok=p.act==='obj'?objKey(p):p.building&&objBld(p.building)?'b,'+p.building.name:null;\n"
     "    if(ok&&got){const L=got.get(ok)||[];L.forEach(([v,n,c],i)=>opts.push([v,n||p.name,c||'cy',()=>objClick(ok,i,v)]));continue;}\n"
     "    if(p.act&&SK.st)opts.push(...skOpts(p));")
once("function hoverAt(cx,cy){const {obj}=pickAt(cx,cy);document.getElementById('hover').textContent=obj?(obj.npc?'Talk-to ':obj.act?skVerb(obj):",
     "function hoverAt(cx,cy){const {obj}=pickAt(cx,cy);document.getElementById('hover').textContent=obj?(obj.npc?'Talk-to ':obj.act==='obj'?objVerb(obj):obj.act?skVerb(obj):")

# state, walking
once("  skAnim(st.act||null);ftState(st);}", "  skAnim(st.act||null);ftState(st);objState(st);}")
once("function skWalk(){ftWalk();", "function skWalk(){ftWalk();objWalk();")

BLOCK = r"""
/* ------------------------------------------------------------------ everything else through the game (p16, 15 Dec 2026)
   Job stations, salvage, cooking, church pews, story props, buildings with a visit or a shop: the page sends the game a
   key, the game runs its own 2D click or menu option, walks its player and the page walks with it (drive). */
const OBJ={keys:{},kj:'',rid:0,pend:null,drv:null,dgoal:'',scn:'world'};
const objKey=q=>'p,'+q.t+','+q.x1+','+q.y1;
const objOn=q=>!!(SK.st&&(q.t+','+q.x1+','+q.y1) in OBJ.keys);
const objVerb=q=>(OBJ.keys[q.t+','+q.x1+','+q.y1]||'Examine ');
const objBld=b=>!!(SK.st&&b&&!b.walkin&&!skLarc(b)&&('b,'+b.name) in OBJ.keys);
function objClick(key,i,label){if(FT.dead)return;player.path=[];player.target=null;marker.visible=false;OBJ.dgoal='';OBJ.drv=null;
  skPost({marlowe3dClick:{key,i,label:label||'',pos:[player.x,player.y]}});}
function objAsk(hits,cx,cy){if(!SK.st)return false;const need=[];
  for(const p of hits){if(p.act==='obj')need.push(objKey(p));else if(p.building&&objBld(p.building))need.push('b,'+p.building.name);}
  if(!need.length)return false;const rid=++OBJ.rid;OBJ.pend={rid,cx,cy,got:new Map(),n:need.length};
  for(const key of need)skPost({marlowe3dMenu:{key,rid}});
  setTimeout(()=>objDone(rid),250);return true;}
function objDone(rid){const p=OBJ.pend;if(!p||p.rid!==rid)return;OBJ.pend=null;openMenu(p.cx,p.cy,p.got);}
addEventListener('message',e=>{const d=e.data&&e.data.marlowe3dOpts;if(!d||!OBJ.pend||d.rid!==OBJ.pend.rid)return;
  OBJ.pend.got.set(d.key,Array.isArray(d.opts)?d.opts:[]);if(OBJ.pend.got.size>=OBJ.pend.n)objDone(d.rid);});
function objState(st){
  if(st.objk){const j=JSON.stringify(st.objk);if(j!==OBJ.kj){OBJ.kj=j;OBJ.keys=st.objk;}}
  if(st.drive&&!FT.dead){const [x,y,f]=st.drive,g=x+','+y+','+f,userWalk=player.path.length&&player.path!==OBJ.drv;
    if(!userWalk&&g!==OBJ.dgoal){OBJ.dgoal=g;if(player.x!==x||player.y!==y||(player.fl||0)!==f){if(walkTo(x,y,f)&&player.path.length){OBJ.drv=player.path;marker.visible=false;}else tp(x,y,f);}}}
  else{OBJ.dgoal='';OBJ.drv=null;}
  const scn=st.scn||'world';if(scn!==OBJ.scn){const was=OBJ.scn;OBJ.scn=scn;if(was!=='world'&&scn==='world'&&st.me)tp(st.me[0],st.me[1]);}}
/* a walk of your own while the game was walking you somewhere stops that */
function objWalk(){if(OBJ.dgoal&&player.path!==OBJ.drv){OBJ.dgoal='';OBJ.drv=null;skPost({marlowe3dStop:1});}}
"""
once("/* ------------------------------------------------------------------ fighting (12 Dec 2026)", BLOCK + "/* ------------------------------------------------------------------ fighting (12 Dec 2026)")

open(P, "w", encoding="utf-8", newline="").write(s)
print("ok", P)
