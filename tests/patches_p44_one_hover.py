"""One hover label, top left, showing the left-click option (17 Dec 2026, Cam: "can we move the 3d game walk here to
the top left and delete the old one? ... it should always display what the players left click option would be where
their mouse currently is. so if youre hovering a rat it would say attack rat, if youre hovering nothing or an item we
cant interact with beyond examining it, it would say walk here").
Game (index.html): the old 2D hover label (#hover, hoverEl and its update in frameBody) is gone. The game sends the 3D
page the left-click verb of every person and building (marlowe3dState.verbs, refreshed with objk every 3 s), worked
out the way a left click runs: people as k3dNpc (Trade for a vendor without talkFirst, else Talk-to), buildings as
actOf (Enter, Bank, Visit...; plain buildings: nothing, so Walk here).
Page (3d-test/template.html): #hover moves to the top left (where the old one was). hoverAt shows the verb in white
and the name in yellow (people, enemies), orange (things to take) or cyan (other things), the same colours as the menu;
Walk here for nothing, scenery or anything whose left click is only Examine. It refreshes 6 times a second at the last
mouse position, so it stays right when the camera, enemies or people move under a still mouse. Hidden during
cutscenes, the lock screen and church/forge/cave sets.
"Use <item> ->" (picking an item, then a target) comes with Q19 (item on world things in 3D).
Run from the repo root, then python3 3d-test/build.py."""
def rep(path, pairs):
    s = open(path, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:80], s.count(a)); s = s.replace(a, b)
    open(path, 'w', encoding='utf-8').write(s)

h = open('index.html', encoding='utf-8').read()
a = h.index("\n const ho=null,hk=(ho?ho.name:'')+'|'+useSel;")
b = h.index("\n drawMini();}", a)
upd = h[a:b]; assert upd.count('{') == upd.count('}')
h = h[:a] + h[b:]
open('index.html', 'w', encoding='utf-8').write(h)

rep('index.html', [
 ("\n#hover{position:fixed;left:8px;top:6px;pointer-events:none}", ""),
 ("\n#hud,#hover,#area{transition:opacity .6s}", "\n#hud,#area{transition:opacity .6s}"),
 ("body.cut #hud,body.cut #hover,body.cut #area{opacity:0;pointer-events:none}", "body.cut #hud,body.cut #area{opacity:0;pointer-events:none}"),
 ('<div id="hover" class="sh">Walk here</div>', ''),
 ("const hoverEl=document.getElementById('hover'),chatEl=", "const chatEl="),
 ("""  else if(o.kind==='b'&&o.name&&!o.wi&&(o.go||o.inst||o.bank||o.rest||o.kitchen||o.calloway||o.name==='Lucky Pawn'))o2['b,'+o.name]=actOf(o);}   /* buildings with a visit (not walk-ins: the page walks into those) */
 return k3dOK=o2;}""",
  """  else if(o.kind==='b'&&o.name&&!o.wi&&(o.go||o.inst||o.bank||o.rest||o.kitchen||o.calloway||o.name==='Lucky Pawn'))o2['b,'+o.name]=actOf(o);}   /* buildings with a visit (not walk-ins: the page walks into those) */
 k3dVB=null;return k3dOK=o2;}
/* p44: the left-click verb of people and buildings, for the 3D hover label (same rules as k3dNpc and actOf) */
let k3dVB=null;
function k3dVerbs(){if(k3dVB)return k3dVB;k3dObjKeys();const W=scene==='world'?objs:SC.world.objs,v={'n,lou':'Talk-to '};
 for(const o of W){if(o.kind==='p'&&(o.talk||o.head||o.vendor))v['n,'+o.type+','+Math.floor(o.x1)+','+Math.floor(o.y1)]=o.vendor&&!o.talkFirst?'Trade ':'Talk-to ';
  else if(o.kind==='b'&&o.name){const a=actOf(o);if(a!=='Walk here '&&a!=='Examine ')v['b,'+o.name]=a;}}
 return k3dVB=v;}"""),
 ("let HINT='minimap',hoverO=null,menuO=null;", "let HINT='minimap',menuO=null;"),
 ("let mouse={x:-1,y:-1,in:false,touch:false},hovered=null,pick=[],", "let mouse={x:-1,y:-1,in:false,touch:false},pick=[],"),
 ("objk:scene==='world'?k3dObjKeys():null};", "objk:scene==='world'?k3dObjKeys():null,verbs:scene==='world'?k3dVerbs():null};"),
])

rep('3d-test/template.html', [
 ("  body.ui #hover{top:8px;left:250px}", "  body.ui #hover{top:6px;left:8px}   /* p44: the only hover label, where the game's old one was */\n  #hover .ye{color:#ff0}#hover .cy{color:#0ff}#hover .or{color:#ff9040}"),
 ("const OBJ={keys:{},kj:'',rid:0,pend:null,drv:null,dgoal:'',scn:'world'};",
  "const OBJ={keys:{},kj:'',verbs:{},rid:0,pend:null,drv:null,dgoal:'',scn:'world'};"),
 ("  if(st.objk){const j=JSON.stringify(st.objk);if(j!==OBJ.kj){OBJ.kj=j;OBJ.keys=st.objk;}}",
  "  if(st.objk){const j=JSON.stringify(st.objk);if(j!==OBJ.kj){OBJ.kj=j;OBJ.keys=st.objk;}}\n  if(st.verbs)OBJ.verbs=st.verbs;   /* p44: left-click verbs of people and buildings for the hover label */"),
 ("function hoverAt(cx,cy){const {obj}=pickAt(cx,cy);document.getElementById('hover').textContent=obj?(obj.npc?'Talk-to ':obj.act==='obj'?objVerb(obj):obj.act?skVerb(obj):obj.building&&obj.building.bank?'Bank ':'Examine ')+obj.name:'Walk here';}",
  """/* p44 (Cam, 17 Dec 2026): the hover label always says what a left click there would do ("Attack Rat", "Trade Manny");
   nothing, scenery, or a thing whose left click only examines: "Walk here". It follows the mouse and refreshes 6 times
   a second, so it stays right while things move under a still mouse. */
const HOV={x:-1,y:-1,in:false,k:''};
function hoverVerb(obj){if(!obj)return null;let v=null;
  if(obj.npc)v=OBJ.verbs['n,'+obj.t+','+obj.x1+','+obj.y1]||OBJ.verbs['n,'+obj.t]||'Talk-to ';
  else if(obj.act==='obj')v=objVerb(obj);else if(obj.act)v=skVerb(obj);
  else if(obj.building)v=OBJ.verbs['b,'+obj.building.name]||null;
  return v==='Examine '||v==='Walk here '?null:v;}
function hoverAt(cx,cy){HOV.x=cx;HOV.y=cy;HOV.in=true;const el=document.getElementById('hover');
  const off=!model||CN.on||LK.on||CH.on||FT.dead;let obj=null,v=null;if(!off){obj=pickAt(cx,cy).obj;v=hoverVerb(obj);}
  const cls=obj&&(obj.npc||obj.act==='foe')?'ye':obj&&obj.act==='take'?'or':'cy',k=off?'':v?v+'|'+obj.name+'|'+cls:'w';if(k===HOV.k)return;HOV.k=k;
  el.textContent='';if(off)return;if(!v){el.textContent='Walk here';return;}
  const sp=document.createElement('span');sp.className=cls;sp.textContent=obj.name;el.append(v,sp);}
setInterval(()=>{if(HOV.in&&!ptr.size)hoverAt(HOV.x,HOV.y);},160);"""),
])
print('p44 ok')
