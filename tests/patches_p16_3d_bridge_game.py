"""3D: every object works in 3D through the game's own 2D click and menu code (15 Dec 2026, Cam's goal: "convert all of
the 2d game to 3d").

Game side (index.html). Behaviour in 2D is unchanged: the body of leftClick after the pick becomes clickObj(o) (each
`return;` -> `return true;`, false when nothing was clicked, so leftClick still walks to the ground), and the object
part of openMenu becomes objOpts(o) (the same options in the same order).

Then the 3D bridge:
  marlowe3dMenu {key, rid}  -> the game answers marlowe3dOpts {rid, key, opts:[[verb, name, colour], ...]} with the
                               object's options (the 2D menu's, less Walk here / Examine / Cancel, which the page has).
  marlowe3dClick {key, i, label, pos} -> the game puts its player on the 3D tile and runs the left click (i -1) or option
                               i (only if its verb still matches label). The 2D code walks the game's player and starts
                               the job, shop, dialogue... exactly as in 2D.
  key: 'p,<type>,<x1>,<y1>' for a prop in the world (objs), 'b,<name>' for a building.
marlowe3dState gains `drive`: [tx, ty, fl] while the game's player is walking to something it was told to (a path, or
an approach), so the page walks there too; and `scn`: the game's scene (the page shows the 2D view while it isn't 'world').
Run: py -X utf8 tests/patches_p16_3d_bridge_game.py index.html
"""
import sys

P = sys.argv[1] if len(sys.argv) > 1 else "index.html"
s = open(P, encoding="utf-8").read()


def once(old, new):
    global s
    n = s.count(old)
    assert n == 1, (n, old[:120])
    s = s.replace(old, new)


# ---- 1. leftClick -> clickObj(o)
a = s.index("function leftClick(mx,my){")
b = s.index(" const w=screenToWorld(mx,my),x=Math.floor(w[0]),y=Math.floor(w[1]);walkTo(x,y);if(x>=XL&&y>=0&&x<XR&&y<N)markTile(x,y);}", a)
head_end = s.index(" if(o&&o.kind==='npc'){attackNpc(o);return;}", a)
assert head_end < b
body = s[head_end:b]
assert "return true" not in body
n_ret = body.count("return;")
assert body.count("return") == n_ret, "a return with a value in the click body"
body2 = body.replace("return;", "return true;")
s = s[:head_end] + " if(clickObj(o))return;\n" + s[b:]
fn = "/* the object part of a left click (15 Dec 2026, split out so the 3D view runs the same code): true if it did something */\nfunction clickObj(o){\n" + body2 + " return false;}\n"
once("function showMenu(mx,my,opts){", fn + "function showMenu(mx,my,opts){")
print("clickObj:", n_ret, "returns")

# ---- 2. openMenu's object options -> objOpts(o)
a = s.index("function openMenu(mx,my){")
o0 = s.index(" if(o&&['rcrate','dshelf','dbag','sewm','mrack','workbench','mdrawers','retort','urnshelf'].includes(o.type)", a)
o1 = s.index(" const xtra=[];", a)
part = s[o0:o1]
import re
assert not re.search(r"\b(mx|my)\b", part), "menu options use the cursor"
s = s[:o0] + " opts.push(...objOpts(o));\n" + s[o1:]
once("function showMenu(mx,my,opts){",
     "/* the 2D menu's options for an object (15 Dec 2026, split out of openMenu so the 3D view gets the same ones) */\n"
     "function objOpts(o){const opts=[];\n" + part + " return opts;}\n" + "function showMenu(mx,my,opts){")

# ---- 3. the bridge
BRIDGE = r"""
/* ---------- 3D: every object through the game's own click and menu code (15 Dec 2026, p16) ----------
   The page sends a key for what was clicked ('p,<type>,<x>,<y>' a prop, 'b,<name>' a building). marlowe3dMenu asks for
   its options (answered with marlowe3dOpts), marlowe3dClick runs a left click (i -1) or option i. The game's player is
   put on the 3D tile first; the 2D code then walks it and does the job, shop, dialogue... and the page follows (drive). */
function k3dFind(key){if(typeof key!=='string')return null;const W=scene==='world'?objs:SC.world.objs;
 if(key.startsWith('b,')){const nm=key.slice(2);return W.find(o=>o.kind==='b'&&o.name===nm)||null;}
 const m=/^p,([^,]+),(-?\d+),(-?\d+)$/.exec(key);if(!m)return null;const x=+m[2],y=+m[3];
 return W.find(o=>o.kind==='p'&&o.type===m[1]&&o.x1===x&&o.y1===y)||W.find(o=>o.type===m[1]&&o.x1===x&&o.y1===y)||null;}
const k3dTxt=n=>n==null?'':typeof n==='string'?n:n.t||'';
const k3dCol=n=>n==null?'':typeof n==='string'?'cy':n.c||'cy';
function k3dOptList(o){const L=[];if(o.go)L.push([o.go.verb||'Enter ',o.name,()=>goTo(o)]);for(const q of objOpts(o))L.push(q);return L;}
function k3dMenu(d){const f=document.querySelector('#k3dw iframe');if(!f||!f.contentWindow||!d)return;const o=k3dFind(d.key);
 const opts=o?k3dOptList(o).map(q=>[String(q[0]),k3dTxt(q[1]),k3dCol(q[1])]):[];
 try{f.contentWindow.postMessage({marlowe3dOpts:{rid:d.rid,key:d.key,opts,scenery:!!(o&&typeof isScenery==='function'&&isScenery(o))}},'*');}catch(e){}}
let k3dDrive=false;
function k3dClick(d){if(!d||!document.getElementById('k3dw'))return;if(shopv||chap||cine||csit)return;const o=k3dFind(d.key);if(!o)return;
 try{if(shopOpen)closeShop();dlgClose();}catch(e){}lockClose();clearUse();
 if(action&&K3D_ACTS.has(action.type))action=null;if(Array.isArray(d.pos)&&!k3dAt(d.pos))return;
 const i=d.i|0;k3dDrive=true;
 if(i<0){if(!clickObj(o))chat(o.ex||o.name);return;}
 const L=k3dOptList(o),q=L[i];if(!q||String(q[0])!==d.label){chat('Nothing interesting happens.');return;}q[2]();}
/* while the game walks its player to something it was told to in 3D, the page walks there too */
function k3dDriveSt(){if(!k3dDrive)return null;const busy=player.path.length||interact||(action&&action.type==='approach');
 if(!busy){k3dDrive=false;return null;}const p=player.path,d=p.length?p[p.length-1]:[player.tx,player.ty];return [d[0],d[1],player.fl||0];}   /* where it is going, not where it is */
/* what can be clicked in 3D: every prop in the world that isn't scenery, with its hover verb (actOf); refreshed every 3 s */
let k3dOK=null,k3dOKT=-1e9;
function k3dObjKeys(){const now=performance.now();if(k3dOK&&now-k3dOKT<3000)return k3dOK;k3dOKT=now;const W=scene==='world'?objs:SC.world.objs,o2={};
 for(const o of W){if(o.kind==='p'&&!isScenery(o)&&!o.talk&&!o.head)o2[o.type+','+o.x1+','+o.y1]=actOf(o);
  else if(o.kind==='b'&&o.name&&!o.wi&&(o.go||o.inst||o.bank||o.rest||o.kitchen||o.calloway||o.name==='Lucky Pawn'))o2['b,'+o.name]=actOf(o);}   /* buildings with a visit (not walk-ins: the page walks into those) */
 return k3dOK=o2;}
/* scenes, cutscenes and visits the 3D view doesn't have yet (the kitchen, the chapel, a cutscene...) show the 2D view
   until they're over */
setInterval(()=>{const w=document.getElementById('k3dw');if(!w)return;const two=scene!=='world'||!!cine||!!chap||!!csit||!!shopv;
 const c2=document.getElementById('c');if(c2)c2.style.visibility=two?'':'hidden';w.style.visibility=two?'hidden':'';},100);
addEventListener('message',e=>{const d=e.data;if(!d||!document.getElementById('k3dw'))return;if(d.marlowe3dMenu)k3dMenu(d.marlowe3dMenu);if(d.marlowe3dClick)k3dClick(d.marlowe3dClick);});
"""
once("/* ---------- 3D test: fighting on the game's own code (12 Dec 2026) ----------", BRIDGE + "/* ---------- 3D test: fighting on the game's own code (12 Dec 2026) ----------")

# state: drive + scene
once(" const st={act,spots:spots.map(q=>[q.fish,q.x1,q.y1,q.name,q.ex]),lk,doors,lsp};Object.assign(st,k3dFight());",
     " const st={act,spots:spots.map(q=>[q.fish,q.x1,q.y1,q.name,q.ex]),lk,doors,lsp,drive:k3dDriveSt(),scn:scene,objk:scene==='world'?k3dObjKeys():null};Object.assign(st,k3dFight());")
# the page's tile must not undo the game's own walk: k3dPos only while the game isn't driving
once("function k3dPos(d){if(!d||!document.getElementById('k3dw'))return;k3dMove=!!d.mv;\n if(LK||action||",
     "function k3dPos(d){if(!d||!document.getElementById('k3dw'))return;k3dMove=!!d.mv;\n if(k3dDrive||LK||action||")
# a 3D walk of the user's own (marlowe3dStop) stops a 2D walk the game was doing for a 3D click
once("function k3dStop(){if(LK)lockClose();",
     "function k3dStop(){if(k3dDrive){k3dDrive=false;player.path=[];interact=null;if(action&&action.type==='approach')action=null;}if(LK)lockClose();")

open(P, "w", encoding="utf-8", newline="").write(s)
print("ok", P)
