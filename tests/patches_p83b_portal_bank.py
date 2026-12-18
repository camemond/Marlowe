"""p83b: (1) dying in the test portal brings you round outside Innolugu's cave, not in the town square
(Cam: "When the player dies in the test portal they should spawn outside innos cave").
(2) banks: right click (or hold on a phone) an item for Withdraw-1 / 5 / 10 / All / Examine
(Cam: "Allow players to right click withdraw 1 5 10 all in banks"). A left click still withdraws the amount picked at the top.
python3 tests/patches_p83b_portal_bank.py"""
import os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
def rep(p, pairs):
    s = open(p, encoding='utf-8').read()
    for a, b in pairs:
        n = s.count(a); assert n == 1, (p, n, a[:90]); s = s.replace(a, b)
    open(p, 'w', encoding='utf-8').write(s)
rep('index.html', [
 # (1) test portal death
 ("function playerDie2(){player.dieT=0;chat('You black out.','w');chat('You come to in the town square, sore all over.');hp=lvl('health');if(scene!=='world'){setScene('world');instOut=null;}player.tx=21;player.ty=19;player.x=21.5;player.y=19.5;player.route=[[21.5,19.5]];",
  "function playerDie2(){player.dieT=0;chat('You black out.','w');const rx=TESTM?TBP[0]:21,ry=TESTM?TBP[1]:19;   /* p83b: the test portal brings you round outside the cave */\n"
  " chat(TESTM?'You come to outside the cave, sore all over.':'You come to in the town square, sore all over.');hp=lvl('health');if(scene!=='world'){setScene('world');instOut=null;}player.tx=rx;player.ty=ry;player.x=rx+.5;player.y=ry+.5;player.route=[[rx+.5,ry+.5]];"),
 # (2) bank menu
 ("d.onclick=e=>{e.stopPropagation();withdraw(b.id);};d.oncontextmenu=e=>{e.preventDefault();chat(ITEMS[b.id].ex);};g.appendChild(d);});}",
  "d.onclick=e=>{e.stopPropagation();if(d.held){d.held=0;return;}withdraw(b.id);};\n"
  " /* p83b: right click, or hold on a phone, for Withdraw-1/5/10/All (OSRS) */\n"
  " const menu=(x,y)=>{const it=ITEMS[b.id],nm={t:it.name,c:'or'};showMenu(x,y,[['Withdraw-1 ',nm,()=>withdraw(b.id,1)],['Withdraw-5 ',nm,()=>withdraw(b.id,5)],['Withdraw-10 ',nm,()=>withdraw(b.id,10)],['Withdraw-All ',nm,()=>withdraw(b.id,'All')],['Examine ',nm,()=>chat(it.ex)]]);};\n"
  " d.oncontextmenu=e=>{e.preventDefault();e.stopPropagation();menu(e.clientX,e.clientY);};\n"
  " d.addEventListener('touchstart',e=>{const t=e.touches[0];d.held=0;clearTimeout(d.ht);d.ht=setTimeout(()=>{d.held=1;menu(t.clientX,t.clientY);},450);},{passive:true});\n"
  " for(const k of['touchend','touchmove','touchcancel'])d.addEventListener(k,()=>clearTimeout(d.ht),{passive:true});g.appendChild(d);});}"),
 ("function withdraw(id){const b=bank.find(x=>x.id===id);if(!b)return;let k=bankQty==='All'?b.n:Math.min(bankQty,b.n),got=0;",
  "function withdraw(id,q){const b=bank.find(x=>x.id===id);if(!b)return;q=q||bankQty;let k=q==='All'?b.n:Math.min(q,b.n),got=0;"),
])
print('p83b ok')
