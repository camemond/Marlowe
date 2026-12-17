"""No 2D fallback (17 Dec 2026, Cam: step 2 of the 2D removal plan; "Yes" to removing the 2D backup and showing a retry
message if 3D fails to load).
Game (index.html): the 'leave' message (switch to the 2D view, SETS.v2d) and k3dToggle are gone. The 3D page says when it
has loaded (marlowe3dReady) or failed (marlowe3dFail). On a failure, or no 3D view after 2 minutes, a message offers
"Try again" (saves, then reloads). The 2-minute one also offers "Keep waiting" (slow phone connections on a first visit).
Page (3d-test/template.html): the hidden "2D view" button and leave() are gone; it posts marlowe3dReady once the town and
player are shown, marlowe3dFail if the player model can't load.
Live build (3d-test/build_live.py): a failed download of the 3D page shows the same message.
Run from the repo root, then python3 3d-test/build.py."""
def rep(path, pairs):
    s = open(path, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:80], s.count(a)); s = s.replace(a, b)
    open(path, 'w', encoding='utf-8').write(s)

RETRY = r"""/* p40 (Cam, 17 Dec 2026): there is no 2D view to fall back on. If the 3D view can't load, this offers to try again (the
   game saves, then reloads). No word from the 3D view after 2 minutes: the same, plus "Keep waiting". */
let k3dReadyAt=0,k3dFailEl=null,k3dWaitT=0;
function k3dWait(){clearTimeout(k3dWaitT);k3dWaitT=setTimeout(()=>{if(!k3dReadyAt)k3dLoadFail(null);},120000);}
k3dWait();
function k3dLoaded(){k3dReadyAt=performance.now();clearTimeout(k3dWaitT);if(k3dFailEl){k3dFailEl.remove();k3dFailEl=null;}}
function k3dLoadFail(why){if(k3dReadyAt||k3dFailEl)return;const slow=why===null;if(!slow)try{logErr('3D load',new Error(why));}catch(e){}
 const d=document.createElement('div');d.id='k3dfail';d.style.cssText='position:fixed;inset:0;z-index:60;display:flex;align-items:center;justify-content:center;background:rgba(10,9,7,.72)';
 const b=document.createElement('div');b.style.cssText='background:#3a3226;border:2px solid #6b5a3a;border-radius:8px;padding:18px 22px;max-width:290px;margin:0 16px;text-align:center;color:#efe6d2;font:14px Verdana,sans-serif;line-height:1.45';
 const h=document.createElement('div');h.style.cssText='font:bold 17px Georgia,serif;color:#ffb547;margin-bottom:8px';h.textContent=slow?'Still loading Marlowe':"Couldn't load Marlowe";
 const p=document.createElement('div');p.textContent=slow?'This is taking longer than it should. Check your connection, then tap to try again.':'Check your connection, then tap to try again.';
 const r=document.createElement('button');r.textContent='Try again';r.style.cssText='margin-top:14px;background:#ffb547;color:#2a2418;border:0;border-radius:6px;padding:9px 22px;font:bold 14px Verdana,sans-serif;cursor:pointer';
 r.onclick=()=>{try{save();}catch(e){}location.reload();};b.append(h,p,r);
 if(slow){const k=document.createElement('button');k.textContent='Keep waiting';k.style.cssText='display:block;margin:10px auto 0;background:none;border:0;color:#c8bc9a;font:12px Verdana,sans-serif;text-decoration:underline;cursor:pointer';
  k.onclick=()=>{d.remove();k3dFailEl=null;k3dWait();};b.append(k);}
 d.append(b);document.body.appendChild(d);k3dFailEl=d;}
"""

rep('index.html', [
 ("if(e.data&&e.data.marlowe3d==='leave'){SETS.v2d=1;setSave();if(k3dChar){try{save();}catch(_){}loadingBackup=true;location.reload();return;}const c2=document.getElementById('c');if(c2)c2.style.visibility='';const w=document.getElementById('k3dw');if(w){w.remove();chat('You are in the 2D view. Settings has the switch back to 3D.');}}});",
  "if(e.data&&e.data.marlowe3dReady)k3dLoaded();if(e.data&&e.data.marlowe3dFail)k3dLoadFail(String(e.data.marlowe3dFail).slice(0,200));});"),
 ("/* p28: the game opens in 3D unless you picked the 2D view */\n",
  "/* p28: the game always opens in 3D */\n" + RETRY),
 ("function k3dToggle(){if(document.getElementById('k3dw'))window.postMessage({marlowe3d:'leave'},'*');else open3d();}\n", ""),
])

rep('3d-test/template.html', [
 ('<button id="leave" style="display:none">2D view</button>', ''),
 ("const leaveB=document.getElementById('leave');function leave(){try{parent.postMessage({marlowe3d:'leave'},'*');}catch(e){}}\n", ""),
 ("  heldSetup();document.getElementById('load').remove();placePlayer();\n},e=>{document.getElementById('load').textContent='Could not load the player model: '+e;});",
  "  heldSetup();document.getElementById('load').remove();placePlayer();\n"
  "  try{parent.postMessage({marlowe3dReady:1},'*');}catch(_){}   /* p40: the game's \"Couldn't load\" message stands down */\n"
  "},e=>{document.getElementById('load').textContent='Could not load the player model: '+e;try{parent.postMessage({marlowe3dFail:'player model: '+e},'*');}catch(_){}});"),
])

rep('3d-test/build_live.py', [
 (""" .catch(e=>{chat(opened?"Couldn't load the enemies. Reload the page to try again.":"Couldn't load the 3D world. Reload the page to try again.");try{logErr(e);}catch(_){}});""",
  """ .catch(e=>{if(opened)chat("Couldn't load the enemies. Reload the page to try again.");else k3dLoadFail('3D page download: '+e);try{logErr(e);}catch(_){}});"""),
])

rep('tests/k3d_test.py', [
 ("""    check('2D view button is gone (3D only)', fr.evaluate("document.getElementById('leave').style.display") == 'none')""",
  """    check('2D view button is gone (3D only)', fr.evaluate("document.getElementById('leave')") is None)"""),
])

rep('tests/harness.py', [
 ("""        self.q("(()=>{const w=document.getElementById('k3dw');if(w)w.remove();})()")""",
  """        self.q("(()=>{const w=document.getElementById('k3dw');if(w)w.remove();k3dLoaded();})()")   # k3dLoaded: no 'Couldn't load' message later"""),
])
print('p40 ok')
