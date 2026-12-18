"""p94: OSRS audit, pass 2 (auto-retaliate and click timing).
 1. Auto-retaliate, as the OSRS Wiki has it: "walks/runs towards the monster attacking and fights back", "1 tick after they are
    attacked ... if no player input is given". Being hit while walking or working now turns you round to fight on the next tick
    (before: only when standing idle). A click in between (walk, minimap, a thing, a person, an attack) cancels it. Your attack
    timer is set to half the weapon speed at the hit, as before. Not in the tour, cutscenes or story rooms.
 2. A click on something you are already next to is handled on the next tick, like every other click (the page ran it at once).
python3 tests/patches_p94_osrs_audit4.py   then 3d-test/build.py"""
import os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
def rep(p, pairs):
    s = open(p, encoding='utf-8').read()
    for a, b, *k in pairs:
        n = s.count(a); assert n == (k[0] if k else 1), (p, n, a[:90]); s = s.replace(a, b)
    open(p, 'w', encoding='utf-8').write(s)
rep('index.html', [
 ("if(SETS.ar!==false&&!action&&!player.path.length&&!interact&&!k3dMove){action={type:'fight',npc:n,cd:2};atkNext=ticks+Math.ceil(wSpeed()/2);}   /* p88: OSRS sets your timer to half your weapon speed */",
  "if(SETS.ar!==false&&!(action&&action.type==='fight')&&!player.retal&&retalOK()){player.retal={n,t:ticks+1};atkNext=ticks+Math.ceil(wSpeed()/2);}   /* p88: OSRS sets your timer to half your weapon speed; p94: you turn on it a tick later, also from a walk or work */"),
 ("guard(()=>{if(action&&action.type==='fight')fightTick();});   /* p85: after the NPCs, as in OSRS */",
  "guard(retalTick);guard(()=>{if(action&&action.type==='fight')fightTick();});   /* p85: after the NPCs, as in OSRS */"),
 ("function attackNpc(n){if(n.dead)return;",
  "/* p94: OSRS auto-retaliate: one tick after the hit, unless you clicked something in between */\n"
  "const retalOK=()=>!tutActive&&!cine&&!chap&&!player.dieT;\n"
  "function retalTick(){const r=player.retal;if(!r||ticks<r.t)return;player.retal=null;if(r.n.dead||(action&&action.type==='fight')||!retalOK()||SETS.ar===false)return;\n"
  " if(typeof k3dStop==='function')k3dStop();interact=null;if(shopOpen)closeShop();action={type:'fight',npc:r.n,cd:0};player.path=[];\n"
  " try{const f=document.querySelector('#k3dw iframe');f&&f.contentWindow.postMessage({marlowe3dRetal:1},'*');}catch(e){}}\n"
  "function attackNpc(n){if(n.dead)return;"),
 (" if(d.marlowe3dDo)k3dAct(d.marlowe3dDo);if(d.marlowe3dStop)k3dStop();", " if(d.marlowe3dDo||d.marlowe3dWalked||d.marlowe3dClick||d.marlowe3dNpc||d.marlowe3dUseAt)player.retal=null;   /* p94: a click cancels a pending auto-retaliate */\n if(d.marlowe3dDo)k3dAct(d.marlowe3dDo);if(d.marlowe3dStop)k3dStop();"),
 ("function k3dWalked(){if(dlg&&!tutActive&&!cine)dlgClose();clearUse();}", "function k3dWalked(){player.retal=null;if(dlg&&!tutActive&&!cine)dlgClose();clearUse();}"),   # walk clicks and the minimap
 (' for(let i=o.x1;i<=x2;i++)if(!block[(o.y1-1)*N+XO+i]||!block[(y2+1)*N+XO+i])return false;for(let j=o.y1;j<=y2;j++)if(!block[j*N+XO+o.x1-1]||!block[j*N+XO+x2+1])return false;return true;}   /* p92: OSRS reach is W, E, S, N only; a corner only when no side tile is open */', " return !bfsTo(x,y,(a,b)=>Math.max(o.x1-a,0,a-x2)+Math.max(o.y1-b,0,b-y2)===1);}   /* p92: OSRS reach is W, E, S, N only; p94: a corner only when no side tile can be walked to from it (the 3D page's rule) */"),   # corners: the same rule as the 3D page
])
T = '3d-test/template.html'
rep(T, [
 ("if(typeof d.marlowe3dTick==='number'){GTK=performance.now();gameTick();}", "if(d.marlowe3dRetal&&!FT.dead){player.path=[];player.target=null;marker.visible=false;FT.fpath=null;FT.cancelT=-1e9;}   /* p94: auto-retaliate: the walk ends, the game leads you to the enemy */if(typeof d.marlowe3dTick==='number'){GTK=performance.now();gameTick();}"),
 ("if(p){player.path=p;player.target=o;marker.visible=false;if(!p.length)gameTick();}else chat(\"You can't reach that.\");", "if(p){player.path=p;player.target=o;marker.visible=false;}else chat(\"You can't reach that.\");   /* p94: already next to it: handled on the next tick, like any click */"),
 ("if(walkTo(q.x1,q.y1)){player.target=q;marker.visible=false;if(!player.path.length)gameTick();}}", "if(walkTo(q.x1,q.y1)){player.target=q;marker.visible=false;}}"),
])
print('p94 ok')
