"""The bank in 3D (12 Dec 2026, Cam: "I can't access the bank in the 3d test"). Marlowe Savings was built in 3D but a
click only walked to its door and said its examine line. Now a click (or "Bank Marlowe Savings" in the right-click menu)
walks to the door like the 2D game and opens the game's own bank window over the 3D view (marlowe3dBank).
Run: python3 -I tests/patches_p17_3d_bank.py   then   python3 3d-test/build.py"""
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rep(path,a,b):
    s=open(path,encoding='utf-8').read();assert s.count(a)==1,(path,a[:70],s.count(a));open(path,'w',encoding='utf-8').write(s.replace(a,b))
G=os.path.join(R,'index.html');T=os.path.join(R,'3d-test','template.html')
rep(G,"addEventListener('message',e=>{if(e.data&&e.data.marlowe3dNpc)k3dNpc(e.data.marlowe3dNpc);",
      "addEventListener('message',e=>{if(e.data&&e.data.marlowe3dNpc)k3dNpc(e.data.marlowe3dNpc);if(e.data&&e.data.marlowe3dBank&&document.getElementById('k3dw')&&!shopv&&!chap){try{if(shopOpen)closeShop();dlgClose();}catch(_){}openBank();}")
rep(T,"      if(skArrive(t)){}else if(t.npc&&INIT.ui)",
      "      if(skArrive(t)){}else if(t.building&&t.building.bank&&INIT.ui){try{parent.postMessage({marlowe3dBank:1},'*');}catch(e){}}else if(t.npc&&INIT.ui)")
rep(T,"else if(p.building)opts.push(['Enter ',p.name,'cy',()=>walkToObj(p)]);}",
      "else if(p.building)opts.push([p.building.bank?'Bank ':'Enter ',p.name,'cy',()=>walkToObj(p)]);}")
rep(T,"textContent=obj?(obj.npc?'Talk-to ':obj.act?skVerb(obj):'Examine ')+obj.name:'Walk here';}",
      "textContent=obj?(obj.npc?'Talk-to ':obj.act?skVerb(obj):obj.building&&obj.building.bank?'Bank ':'Examine ')+obj.name:'Walk here';}")
# the bank is not a walk-in, so its click target had no building to walk to: give it one
rep(T,"  if(b.ex||b.name)pickable(b.name,b.ex||b.name,b.x1,b.y1,b.x2,b.y2,H0);",
      "  if(b.ex||b.name)pickable(b.name,b.ex||b.name,b.x1,b.y1,b.x2,b.y2,H0,b.bank&&b.doorTile?{building:b}:{});")
print('ok')
