"""p46 (17 Dec 2026, Cam's Q19): use an item on things in the 3D view.

Pick Use on an inventory item, then click something in 3D: the item is used on it, as the old 2D click did
(evidence into a dumpster, trash can, fire or the canal at a fishing spot; raw fish on the burn barrel;
fish on Mr. Wen; anything on the open grave). Anything else: "Nothing interesting happens."
While an item is selected the hover label reads "Use <item> → <thing>", the right-click menu offers
"Use <item> → <thing>" for everything under the cursor, and clicking the ground walks there and drops the item
(OSRS rules). Scenery counts too (the burn barrel is scenery: it has no left click of its own).

Game: useRes(o,id) is the old use result, shared; k3dClick i -2 = use on a prop (walks like a left click);
marlowe3dUseAt {k:'n'|'fs'|'x', t, x, y} for people, fishing spots and the rest; a ground walk clears the item;
marlowe3dState.use = the selected item's name.
"""
import sys
G=sys.argv[1] if len(sys.argv)>1 else 'index.html'
T=sys.argv[2] if len(sys.argv)>2 else '3d-test/template.html'
def patch(P,R):
    h=open(P,encoding='utf-8').read()
    for a,b in R:
        n=h.count(a);assert n==1,(P,n,a[:90]);h=h.replace(a,b)
    open(P,'w',encoding='utf-8').write(h)

patch(G,[
 # the use result, shared by the old walk-up (interact) and the 3D view
 ("if(it.act==='use'){const id=it.item,t=ITEMS[id];if(!countItem(id)){interact=null;return;}if(t.ev&&(DITCH[o.type]||o.type==='canal'||o.kind==='fs'||o.kind==='r'&&o.style!=='bridge')){const k=inv.findIndex(x=>x&&x.id===id);ditch(k,DITCH[o.type]||'canal');}else if(o.type==='dgrave'){interact=null;graveStart(o);return;}else if(o.type==='barrel'&&t.raw)startCook(id,o);else if(o.type==='barrel'&&ITEMS[id].heal)chat('That is already cooked.');else if(o.vendor==='wen'&&t.fish)openSell();else if(o.vendor==='wen')chat('Mr. Wen: Fish only.');else chat('Nothing interesting happens.');interact=null;return;}",
  "if(it.act==='use'){const id=it.item;if(!countItem(id)){interact=null;return;}if(useRes(o,id))return;interact=null;return;}"),
 ("function useOnItem(i,j){",
  "/* what using item id on o does (p46: shared with the 3D view). true: it cleared interact itself (the open grave) */\n"
  "function useRes(o,id){const t=ITEMS[id];if(t.ev&&(DITCH[o.type]||o.type==='canal'||o.kind==='fs'||o.kind==='r'&&o.style!=='bridge')){const k=inv.findIndex(x=>x&&x.id===id);ditch(k,DITCH[o.type]||'canal');}else if(o.type==='dgrave'){interact=null;graveStart(o);return true;}else if(o.type==='barrel'&&t.raw)startCook(id,o);else if(o.type==='barrel'&&ITEMS[id].heal)chat('That is already cooked.');else if(o.vendor==='wen'&&t.fish)openSell();else if(o.vendor==='wen')chat('Mr. Wen: Fish only.');else chat('Nothing interesting happens.');return false;}\n"
  "function useOnItem(i,j){"),
 # 3D: use on a prop (scenery too): the game walks there like a left click, then runs useRes
 ("lockClose();clearUse();\n if(action&&K3D_ACTS.has(action.type))action=null;if(Array.isArray(d.pos)&&!k3dAt(d.pos))return;\n const i=d.i|0;k3dDrive=true;\n if(i<0){",
  "lockClose();const uS=d.i===-2?useSel:null;clearUse();\n if(action&&K3D_ACTS.has(action.type))action=null;if(Array.isArray(d.pos)&&!k3dAt(d.pos))return;\n const i=d.i|0;k3dDrive=true;\n if(i===-2){if(uS!==null){useSel=uS;useOn(o);}return;}   /* p46: Use item -> this */\n if(i<0){"),
 # 3D: use on a person, a fishing spot or anything else the page has walked up to
 ("function k3dNpc(d){",
  "/* p46 (Cam, Q19): an item used on a person (k 'n'), a fishing spot ('fs') or anything else ('x') in the 3D view */\n"
  "function k3dUseAt(d){if(!d||!document.getElementById('k3dw')||useSel===null)return;const k=useSel,s=inv[k],id=s&&s.id;clearUse();if(!id||shopv||chap)return;\n"
  " try{if(shopOpen)closeShop();dlgClose();}catch(e){}\n"
  " if(d.k==='fs'){if(ITEMS[id].ev)ditch(k,'canal');else chat('Nothing interesting happens.');return;}\n"
  " if(d.k==='n'&&typeof d.t==='string'){const L=scene==='world'?objs:SC.world.objs,o=L.find(p=>p.kind==='p'&&p.type===d.t&&Math.floor(p.x1)===d.x&&Math.floor(p.y1)===d.y)||L.find(p=>p.kind==='p'&&p.type===d.t&&(p.head||p.vendor));if(o){useRes(o,id);return;}}\n"
  " chat('Nothing interesting happens.');}\n"
  "function k3dNpc(d){"),
 ("addEventListener('message',e=>{if(e.data&&e.data.marlowe3dNpc)k3dNpc(e.data.marlowe3dNpc);",
  "addEventListener('message',e=>{if(e.data&&e.data.marlowe3dNpc)k3dNpc(e.data.marlowe3dNpc);if(e.data&&e.data.marlowe3dUseAt)k3dUseAt(e.data.marlowe3dUseAt);"),
 # a walk you click drops the selected item (OSRS)
 ("function k3dWalked(){if(dlg&&!tutActive&&!cine)dlgClose();}",
  "function k3dWalked(){if(dlg&&!tutActive&&!cine)dlgClose();clearUse();}   /* p46: and drops a selected Use item */"),
 # the page shows the selected item
 ("verbs:scene==='world'?k3dVerbs():null};Object.assign(st,k3dFight());",
  "verbs:scene==='world'?k3dVerbs():null,use:useSel!==null&&inv[useSel]?ITEMS[inv[useSel].id].name:null};Object.assign(st,k3dFight());"),
])

patch(T,[
 # fix (found 17 Dec while testing p46): a prop key 'p,<type>,<x>,<y>' (marlowe3dClick / marlowe3dMenu) was sent with
 # 3D positions since the streets were widened (p35), so the game couldn't find props east or south of a widened street
 ("const iKey=k=>{if(typeof k!=='string')return k;const p=k.split(',');if(p.length===3&&",
  "const iKey=k=>{if(typeof k!=='string')return k;const p=k.split(',');if(p.length===4&&p[0]==='p'&&isFinite(+p[2]))return 'p,'+p[1]+','+K3T.iX(+p[2])+','+K3T.iY(+p[3]);if(p.length===3&&"),
 ("  const n=m.marlowe3dNpc;if(n&&typeof n.x==='number'){n.x=K3T.iX(n.x);n.y=K3T.iY(n.y);}\n  return m;}",
  "  const n=m.marlowe3dNpc;if(n&&typeof n.x==='number'){n.x=K3T.iX(n.x);n.y=K3T.iY(n.y);}\n"
  "  const ua=m.marlowe3dUseAt;if(ua&&typeof ua.x==='number'){ua.x=K3T.iX(ua.x);ua.y=K3T.iY(ua.y);}\n  return m;}"),
 ("if(skArrive(t)){}else if(t.building&&t.building.bank&&INIT.ui)",
  "if(OBJ.ut===t){OBJ.ut=null;skPost({marlowe3dUseAt:{k:t.npc?'n':t.act==='fish'?'fs':'x',t:t.t||'',x:t.x1,y:t.y1}});}else if(skArrive(t)){}else if(t.building&&t.building.bank&&INIT.ui)"),
 ("function walkToObj(o){\n  if(o.act==='foe')",
  "function walkToObj(o,use){OBJ.ut=use?o:null;   /* p46: use: walking up to use an item on it */\n  if(o.act==='foe')"),
 ("function onTap0(cx,cy){if(!model||FT.dead)return;const {obj,ground,gfl}=pickAt(cx,cy);",
  "function onTap0(cx,cy){if(!model||FT.dead)return;if(OBJ.use&&SK.st){const u=pickAt(cx,cy,true).obj;if(u){skPend=null;useClick(u);return;}}const {obj,ground,gfl}=pickAt(cx,cy);"),
 ("  if(!got&&objAsk(hits,cx,cy))return;\n  for(const p of hits){",
  "  const U=OBJ.use&&SK.st?OBJ.use:null;   /* p46: an item is selected: every option is Use item -> thing */\n"
  "  if(!U&&!got&&objAsk(hits,cx,cy))return;\n"
  "  for(const p of hits){if(U){opts.push(['Use ',p.name,useCls(p),()=>useClick(p),U]);continue;}"),
 ("  for(const [a,n,c,fn] of opts){const d=document.createElement('div');d.className='op';d.append(a);",
  "  for(const [a,n,c,fn,u] of opts){const d=document.createElement('div');d.className='op';d.append(a);if(u){const s=document.createElement('span');s.className='or';s.textContent=u;d.append(s,' \\u2192 ');}"),
 ("function hoverAt(cx,cy){HOV.x=cx;HOV.y=cy;HOV.in=true;const el=document.getElementById('hover');\n"
  "  const off=!model||CN.on||LK.on||CH.on||FT.dead;let obj=null,v=null;if(!off){obj=pickAt(cx,cy).obj;v=hoverVerb(obj);}\n"
  "  const cls=obj&&(obj.npc||obj.act==='foe')?'ye':obj&&obj.act==='take'?'or':'cy',k=off?'':v?v+'|'+obj.name+'|'+cls:'w';if(k===HOV.k)return;HOV.k=k;\n"
  "  el.textContent='';if(off)return;",
  "function hoverAt(cx,cy){HOV.x=cx;HOV.y=cy;HOV.in=true;const el=document.getElementById('hover');\n"
  "  const off=!model||CN.on||LK.on||CH.on||FT.dead,U=!off&&OBJ.use&&SK.st?OBJ.use:null;let obj=null,v=null;if(!off){obj=pickAt(cx,cy,!!U).obj;v=hoverVerb(obj);}\n"
  "  const cls=obj?useCls(obj):'cy',k=off?'':U?'u|'+U+'|'+(obj?obj.name+'|'+cls:''):v?v+'|'+obj.name+'|'+cls:'w';if(k===HOV.k)return;HOV.k=k;\n"
  "  el.textContent='';if(off)return;\n"
  "  if(U){const s=document.createElement('span');s.className='or';s.textContent=U;el.append('Use ',s,' \\u2192 ');if(obj){const sp=document.createElement('span');sp.className=cls;sp.textContent=obj.name;el.append(sp);}return;}   /* p46 */"),
 ("setInterval(()=>{if(HOV.in&&!ptr.size)hoverAt(HOV.x,HOV.y);},160);",
  "setInterval(()=>{if(HOV.in&&!ptr.size)hoverAt(HOV.x,HOV.y);},160);\n"
  "/* p46 (Cam, Q19): Use item -> thing. A prop (scenery too) goes to the game, which walks there and uses it; people and\n"
  "   fishing spots are walked up to here, then the game is told (marlowe3dUseAt); anything else: nothing interesting */\n"
  "const useCls=p=>p.npc||p.act==='foe'||p.enemy!=null?'ye':p.act==='take'?'or':'cy';\n"
  "function useClick(p){if(!p||FT.dead)return;\n"
  "  if(p.act==='obj'&&p.t){objClick(objKey(p),-2,'');return;}\n"
  "  if(p.npc||p.act==='fish'){walkToObj(p,true);return;}\n"
  "  skPost({marlowe3dUseAt:{k:'x'}});}\n"
  "window.__k3duse={useClick,hoverAt,openMenu0,closeMenu,get OBJ(){return OBJ;},get PICK(){return PICK;},iKey,objKey:q=>objKey(q),objOn:q=>objOn(q)};   /* test hook */"),
 ("const OBJ={keys:{},kj:'',verbs:{},rid:0,",
  "const OBJ={keys:{},kj:'',verbs:{},use:null,ut:null,rid:0,"),
 ("  if(st.verbs)OBJ.verbs=st.verbs;",
  "  if(st.verbs)OBJ.verbs=st.verbs;\n  OBJ.use=typeof st.use==='string'?st.use:null;   /* p46: the item picked with Use, if any */"),
])
print('p46 ok')
