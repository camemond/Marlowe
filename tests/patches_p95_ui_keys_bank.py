"""p95: interface (Cam, 18 Dec): "add escape to close window. when right clicking in a bank the right click window opens under the
bank window and you cant click it. let the player set f keys in settings. put skills inv nerve quest tabs in the same order as osrs
... allow the player to right click an item in their inventory while in the bank interface to deposit 1 5 10 all."
 1. Escape closes the open window: settings, patch notes, a shop, the bank and the other centre windows (the right-click menu and
    the world map already closed on Escape first). Works with the 3D view focused too (the page passes Escape and F1-F12 up).
 2. The right-click menu sits above every window (it was under the bank: z-index 5 vs the bank's 6).
 3. In the bank, right click (or hold on a phone) an inventory item: Deposit-1 / 5 / 10 / All / Examine. Left click still uses the
    bank's quantity buttons.
 4. Tabs in the OSRS order: Combat, Skills, Story (quests), Bag (inventory), Gear (equipment), Nerve (prayer).
 5. Settings > Hotkeys: F1-F12 or none per tab; defaults F1-F6 in tab order. A key already used by another tab swaps with it.
    A hotkey opens its tab (it does not close it, as OSRS's default). Not during cutscenes or before the tour shows a tab.
python3 tests/patches_p95_ui_keys_bank.py   then 3d-test/build.py"""
import os, re
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
def rep(p, pairs):
    s = open(p, encoding='utf-8').read()
    for a, b, *k in pairs:
        n = s.count(a); assert n == (k[0] if k else 1), (p, n, a[:90]); s = s.replace(a, b)
    open(p, 'w', encoding='utf-8').write(s)

# 4. tab order
s = open('index.html', encoding='utf-8').read()
m = re.search(r'<div id="tabs" class="row tabs">(.*?)</div>', s)
btns = re.findall(r'<button class="btn" id="([a-z]+)".*?</button>', m.group(1))
parts = dict(zip(btns, re.findall(r'<button class="btn" id="[a-z]+".*?</button>', m.group(1))))
assert btns == ['bag', 'skb', 'cbb', 'gearb', 'nvb', 'stb'], btns
new = ''.join(parts[k] for k in ['cbb', 'skb', 'stb', 'bag', 'gearb', 'nvb'])
assert ''.join(parts[k] for k in btns) == m.group(1)
s = s[:m.start(1)] + new + s[m.end(1):]
open('index.html', 'w', encoding='utf-8').write(s)

rep('index.html', [
 # 2. menu above windows
 ("#menu{position:fixed;display:none;background:#5d5447;border:2px solid #000;min-width:160px;z-index:5}", "#menu{position:fixed;display:none;background:#5d5447;border:2px solid #000;min-width:160px;z-index:70}"),
 # 3. deposit amounts
 ("function deposit(i){const s=inv[i];if(!s)return;const id=s.id,k=bankQty==='All'?countItem(id):Math.min(bankQty,countItem(id));",
  "function deposit(i,q){const s=inv[i];if(!s)return;q=q||bankQty;const id=s.id,k=q==='All'?countItem(id):Math.min(q,countItem(id));"),
 ("function depositAll(){",
  "/* p95: right click (hold on a phone) an inventory item in the bank: Deposit-1/5/10/All, as in OSRS */\n"
  "function depMenu(i,x,y){const s=inv[i];if(!s)return;const it=ITEMS[s.id],nm={t:it.name,c:'or'};showMenu(x,y,[['Deposit-1 ',nm,()=>deposit(i,1)],['Deposit-5 ',nm,()=>deposit(i,5)],['Deposit-10 ',nm,()=>deposit(i,10)],['Deposit-All ',nm,()=>deposit(i,'All')],['Examine ',nm,()=>chat(it.ex)]]);}\n"
  "function depHold(d,i){d.addEventListener('touchstart',e=>{if(!bankOpen)return;const t=e.touches[0];d.held=0;clearTimeout(d.ht);d.ht=setTimeout(()=>{d.held=1;depMenu(i,t.clientX,t.clientY);},450);},{passive:true});for(const k of['touchend','touchmove','touchcancel'])d.addEventListener(k,()=>clearTimeout(d.ht),{passive:true});}\n"
  "function depositAll(){"),
 ("if(bankOpen){deposit(i);return;}", "if(bankOpen){if(d.held){d.held=0;return;}deposit(i);return;}"),
 ("if(!bankOpen&&useSel===null)invMenu(i,e.clientX,e.clientY);};invEl.appendChild(d);",
  "if(bankOpen){depMenu(i,e.clientX,e.clientY);return;}if(useSel===null)invMenu(i,e.clientX,e.clientY);};if(s)depHold(d,i);invEl.appendChild(d);"),
 # 1 + 5. Escape and hotkeys
 ("function closeShop(){shopOpen=false;shop=null;shopEl.classList.remove('open');}",
  "function closeShop(){shopOpen=false;shop=null;shopEl.classList.remove('open');}\n"
  "/* p95: Escape closes the open window; F-keys open tabs (Settings > Hotkeys) */\n"
  "const FKT=[['combat','Combat','cbb'],['skills','Skills','skb'],['story','Story','stb'],['inv','Bag','bag'],['gear','Gear','gearb'],['perks','Nerve','nvb']],FKD={combat:'F1',skills:'F2',story:'F3',inv:'F4',gear:'F5',perks:'F6'};\n"
  "const fkOf=t=>SETS.fk&&t in SETS.fk?SETS.fk[t]:FKD[t];\n"
  "function escClose(){const sw=document.getElementById('setw');if(sw&&sw.style.display==='block'){sw.style.display='none';return true;}const pn=document.getElementById('pnw');if(pn&&pn.style.display==='block'){pn.style.display='none';return true;}\n"
  " if(shopOpen){closeShop();return true;}if(bankOpen||document.querySelector('.pane.open')){closePanes();return true;}return false;}\n"
  "function hotKey(k){if(k==='Escape')return escClose();if(!/^F([1-9]|1[0-2])$/.test(k))return false;const r=FKT.find(r=>fkOf(r[0])===k);if(!r)return false;\n"
  " const b=document.getElementById(r[2]);if(!b||cine||document.body.classList.contains('cut')||getComputedStyle(b).visibility==='hidden')return true;if(tab!==r[0])b.click();return true;}\n"
  "addEventListener('keydown',e=>{if(e.target&&/^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName))return;if(hotKey(e.key))e.preventDefault();});"),
 (" if(d.marlowe3dDo||d.marlowe3dWalked", " if(typeof d.marlowe3dHotkey==='string')hotKey(d.marlowe3dHotkey);   /* p95: keys pressed with the 3D view focused */\n if(d.marlowe3dDo||d.marlowe3dWalked"),
 # settings: hotkeys section, scroll if tall
 ("min-width:260px;color:#e8dcc0;font:14px Verdana,sans-serif;box-shadow:0 8px 30px rgba(0,0,0,.6)';",
  "min-width:260px;max-height:90vh;overflow:auto;color:#e8dcc0;font:14px Verdana,sans-serif;box-shadow:0 8px 30px rgba(0,0,0,.6)';"),
 ("<div id=\"settg\"></div>", "<div id=\"settg\"></div><div style=\"border-top:1px solid #4a3f30;margin:12px 0 10px\"></div><div style=\"margin-bottom:6px\">Hotkeys</div><div id=\"setfk\" style=\"display:grid;grid-template-columns:1fr 1fr;gap:4px 12px\"></div><div style=\"margin-top:6px;font-size:11px;color:#a89878\">A key opens its tab. Escape closes the open window.</div>"),
 ("document.getElementById('setb').onclick=e=>{e.stopPropagation();paint();",
  "const fkw=sw.querySelector('#setfk'),fkPaint=()=>{fkw.innerHTML='';for(const[t,n]of FKT){const r=document.createElement('label');r.style.cssText='display:flex;justify-content:space-between;align-items:center;gap:6px';r.textContent=n;const s=document.createElement('select');s.style.cssText='background:#3e3529;color:#e8dcc0;border:1px solid #6a5a48;border-radius:4px;font:12px Verdana,sans-serif;padding:2px';\n"
  "  for(const k of['',...Array.from({length:12},(_,j)=>'F'+(j+1))]){const o=document.createElement('option');o.value=k;o.textContent=k||'None';s.appendChild(o);}s.value=fkOf(t)||'';\n"
  "  s.onchange=()=>{const fk={};for(const[u]of FKT)fk[u]=fkOf(u)||'';const old=fk[t];for(const[u]of FKT)if(u!==t&&s.value&&fk[u]===s.value)fk[u]=old;fk[t]=s.value;SETS.fk=fk;setSave();fkPaint();};r.appendChild(s);fkw.appendChild(r);}};\n"
  " document.getElementById('setb').onclick=e=>{e.stopPropagation();paint();fkPaint();"),
])
rep('3d-test/template.html', [
 ("addEventListener('keydown',e=>{const k=e.key.toLowerCase();if(k==='arrowleft'||k==='a')hold.rl=1;",
  "addEventListener('keydown',e=>{if(INIT.ui&&(e.key==='Escape'||/^F([1-9]|1[0-2])$/.test(e.key))){e.preventDefault();skPost({marlowe3dHotkey:e.key});}});   /* p95: Escape and the tab hotkeys reach the game */\n"
  "addEventListener('keydown',e=>{const k=e.key.toLowerCase();if(k==='arrowleft'||k==='a')hold.rl=1;"),
])
print('p95 ok')
