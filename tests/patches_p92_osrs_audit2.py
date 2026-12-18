"""p92: OSRS audit, pass 1 (movement and the 3D page).
 1. One tick clock. The game posts its state at the end of every tick with `marlowe3dTick`; the 3D page runs its own tick (your
    step, arrival) on that message instead of a separate 0.6 s timer (which ran out of phase: what you saw lagged the rules by
    up to a tick, and enemies reacted to where you had been up to a tick ago). The page still ticks alone if the game is silent
    for 1.5 s, and when it runs outside the game.
 2. Reach is cardinal only, as in OSRS (melee distance: W, E, S, N of the thing, never a corner), for people and things; a thing
    with no open side tile still takes a corner. Things wait a tick after you arrive (already so); people answer the tick you arrive.
 3. The page's path search checks W, E, S, N, SW, SE, NW, NE (was N before S), and a click you cannot reach walks to the nearest
    reachable tile within 10 tiles of it, or nowhere.
 4. Facing: an enemy with a target keeps facing you, also while it walks; you keep facing the enemy you are fighting; both turn at
    the OSRS client's rate (180 degrees in 0.64 s) instead of easing.
 5. Hit splats show when the hit lands (or at the swing's contact frame, whichever is later), not a fixed time after it.
python3 tests/patches_p92_osrs_audit2.py   then 3d-test/build.py"""
import os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
def rep(p, pairs):
    s = open(p, encoding='utf-8').read()
    for a, b, *k in pairs:
        n = s.count(a); assert n == (k[0] if k else 1), (p, n, a[:90]); s = s.replace(a, b)
    open(p, 'w', encoding='utf-8').write(s)
rep('index.html', [
 # 1. state on the tick
 ("function k3dState(){const f=document.querySelector('#k3dw iframe');if(!f||!f.contentWindow)return;", "function k3dState(tk){const f=document.querySelector('#k3dw iframe');if(!f||!f.contentWindow)return;"),
 ("const j=JSON.stringify(st);if(j===k3dStJ)return;k3dStJ=j;try{f.contentWindow.postMessage({marlowe3dState:st},'*');}catch(e){}}",
  "const j=JSON.stringify(st);if(j===k3dStJ&&!tk)return;const m=j===k3dStJ?{}:{marlowe3dState:st};k3dStJ=j;if(tk)m.marlowe3dTick=ticks;try{f.contentWindow.postMessage(m,'*');}catch(e){}}   /* p92: tk: the end of a game tick; the 3D page steps on it */"),
 (" if(player.route.length>1&&!player.path.length&&action&&action.type==='fight')guard(()=>fightTick(1));}   /* p85: step and hit in one tick */",
  " if(player.route.length>1&&!player.path.length&&action&&action.type==='fight')guard(()=>fightTick(1));   /* p85: step and hit in one tick */\n guard(()=>{if(document.getElementById('k3dw'))k3dState(1);});}   /* p92: one tick clock for the rules and the 3D view */"),
 # 2. cardinal reach
 ("dx=Math.max(o.x1-x,0,x-x2),dy=Math.max(o.y1-y,0,y-y2);return Math.max(dx,dy)<=1&&(dx||dy);}",
  "dx=Math.max(o.x1-x,0,x-x2),dy=Math.max(o.y1-y,0,y-y2);if(Math.max(dx,dy)>1||!(dx||dy))return false;if(!(dx&&dy))return true;\n"
  " for(let i=o.x1;i<=x2;i++)if(!block[(o.y1-1)*N+XO+i]||!block[(y2+1)*N+XO+i])return false;for(let j=o.y1;j<=y2;j++)if(!block[j*N+XO+o.x1-1]||!block[j*N+XO+x2+1])return false;return true;}   /* p92: OSRS reach is W, E, S, N only; a corner only when no side tile is open */"),
])
T = '3d-test/template.html'
rep(T, [
 # 3. search order, unreachable click
 ("const DIRS=[[-1,0],[1,0],[0,-1],[0,1],[-1,-1],[1,-1],[-1,1],[1,1]];", "const DIRS=[[-1,0],[1,0],[0,1],[0,-1],[-1,1],[1,1],[-1,-1],[1,-1]];   /* p92: OSRS order W, E, S, N, SW, SE, NW, NE */"),
 ("for(const [x,y,f] of seen){const d=(x-tx)**2+(y-ty)**2+(f===tf?0:50);", "for(const [x,y,f] of seen){if(Math.max(Math.abs(x-tx),Math.abs(y-ty))>10)continue;   /* p92: the 21x21 round the click */const d=(x-tx)**2+(y-ty)**2+(f===tf?0:50);"),
 # 2. cardinal reach in the page
 ("  const near=(r)=>(x,y,f)=>{if(f!==of)return false;", "  const near=(r,dg)=>(x,y,f)=>{if(f!==of)return false;"),
 ("      else if(o.act!=='lsp'&&!W_(x,y,dx,0)", "      else if(dg&&o.act!=='lsp'&&!W_(x,y,dx,0)"),
 ("  let p=findPath(player.x,player.y,near(1),player.fl);\n", "  let p=findPath(player.x,player.y,near(1),player.fl);if(!p)p=findPath(player.x,player.y,near(1,1),player.fl);   /* p92: a side tile, as in OSRS; a corner only if no side can be reached */\n"),
 # 1. the game's tick drives the page's
 ("setInterval(gameTick,TICK);", "let GTK=-1e9;setInterval(()=>{if(!INIT.ui||performance.now()-GTK>1500)gameTick();},TICK);   /* p92: in the game, its tick drives this one (marlowe3dTick); alone, or if the game goes quiet, this timer does */"),
 ("addEventListener('message',e=>{const d=e.data||{};if(d.marlowe3dState)skState(d.marlowe3dState);if(d.marlowe3dEnemy)",
  "addEventListener('message',e=>{const d=e.data||{};if(d.marlowe3dState)skState(d.marlowe3dState);if(typeof d.marlowe3dTick==='number'){GTK=performance.now();gameTick();}if(d.marlowe3dEnemy)"),
 ("    player.from.set((player.x+.5)*S,posH(player.x,player.y,player.fl),(player.y+.5)*S);\n    player.to=[];",
  "    if(player.moving&&model)player.from.copy(model.position);else player.from.set((player.x+.5)*S,posH(player.x,player.y,player.fl),(player.y+.5)*S);   /* p92: from where the model is, so a tick a few ms early does not jump */\n    player.faceT=null;player.to=[];"),
 ("function gameTick(){if(CH.on)return;\n  const steps=player.run&&player.path.length>1?2:1;", "let GTN=0;window.__k3dtick=()=>GTN;   /* p92: test hook: how many ticks this page has run */\nfunction gameTick(){GTN++;if(CH.on)return;\n  const steps=player.run&&player.path.length>1?2:1;"),
 ("window.__dbg={hlGlow,", "window.__dbg={K3T,hlGlow,"),   # test hook
 # people answer the tick you arrive
 ("  updateInside();ftTick();\n}\n", "  updateInside();ftTick();\n"
  "  if(player.moving&&!player.path.length&&player.target&&player.target.npc&&!player.target.act&&!player.target.building&&INIT.ui&&OBJ.ut!==player.target){   /* p92: OSRS: a person answers on the tick you arrive (things wait a tick) */\n"
  "    const t=player.target;player.target=null;player.faceT=Math.atan2((t.x1+t.x2+1)/2-(player.x+.5),(t.y1+t.y2+1)/2-(player.y+.5));try{parent.postMessage(k3wOut({marlowe3dNpc:{t:t.t,x:t.x1,y:t.y1,say:t.say}}),'*');}catch(e){}}\n}\n"),
 ("      if(k>=1&&!player.path.length)player.moving=false;\n", "      if(k>=1&&!player.path.length){player.moving=false;if(player.faceT!=null){player.face=player.faceT;player.faceT=null;}}\n"),
 # 4. facing
 ("model.position.lerpVectors(a,b,f);if(b.distanceTo(a)>.01)player.face=Math.atan2(b.x-a.x,b.z-a.z);", "model.position.lerpVectors(a,b,f);if(b.distanceTo(a)>.01&&!(FT.fight>=0&&FT.foes.get(FT.fight)))player.face=Math.atan2(b.x-a.x,b.z-a.z);   /* p92: in a fight you keep facing the enemy */"),
 ("model.rotation.y+=dr*Math.min(1,dt*14);}", "model.rotation.y+=Math.sign(dr)*Math.min(Math.abs(dr),dt*TURN);}   /* p92: the OSRS client's turn rate */"),
 ("function frame(){\n", "const TURN=Math.PI/.64;   /* p92: OSRS client: 32 of 2048 units per 20 ms = 180 degrees in 0.64 s */\nfunction frame(){\n"),
 ("function ftFaceFoe(f){if(f)player.face=Math.atan2((f.x+.5)-(player.x+.5),(f.y+.5)-(player.y+.5));}",
  "function ftFaceFoe(f){if(!f)return;if(f.g&&model){const dx=f.g.position.x-model.position.x,dz=f.g.position.z-model.position.z;if(dx*dx+dz*dz>.01)player.face=Math.atan2(dx,dz);return;}player.face=Math.atan2((f.x+.5)-(player.x+.5),(f.y+.5)-(player.y+.5));}"),
 ("if(FT.fight>=0&&!player.moving&&!player.path.length)ftFaceFoe(FT.foes.get(FT.fight));", "if(FT.fight>=0)ftFaceFoe(FT.foes.get(FT.fight));"),
 ("if(to.distanceTo(f.from||to)>.01&&!f.busy)f.face=Math.atan2(to.x-f.from.x,to.z-f.from.z);", "if(to.distanceTo(f.from||to)>.01&&!f.busy&&!f.tgt)f.face=Math.atan2(to.x-f.from.x,to.z-f.from.z);"),
 ("    if(f.tgt&&!f.dead&&!f.moveT0&&!f.rack)f.face=Math.atan2((player.x+.5)-(f.x+.5),(player.y+.5)-(f.y+.5));\n    let dr=f.face-f.g.rotation.y;dr=Math.atan2(Math.sin(dr),Math.cos(dr));f.g.rotation.y+=dr*Math.min(1,dt*10);",
  "    if(f.tgt&&!f.dead&&!f.rack&&model){const dx=model.position.x-f.g.position.x,dz=model.position.z-f.g.position.z;if(dx*dx+dz*dz>.01)f.face=Math.atan2(dx,dz);}   /* p92: locked on you, also while it walks */\n    let dr=f.face-f.g.rotation.y;dr=Math.atan2(Math.sin(dr),Math.cos(dr));f.g.rotation.y+=Math.sign(dr)*Math.min(Math.abs(dr),dt*TURN);"),
 # 5. splats when the hit lands
 ("d=pa&&now-pa.t<1800?Math.max(d,pa.k==='sling'?1300:pa.k==='bow'?1230:pa.r?760:pa.k==='kick'?560:pa.k==='swing'?625:250):d;",
  "d=pa&&now-pa.t<3600?Math.max(d,(pa.k==='sling'?1300:pa.k==='bow'?1230:pa.r?760:pa.k==='kick'?560:pa.k==='swing'?625:250)-(FT.pend&&FT.pend.i===e[1]?0:now-pa.t)):d;   /* p92: counted from the swing, not from the hit landing */"),
 ("else FT.pend={k,t:now,pj};}", "else FT.pend={k,t:now,pj,i:e[1]};}"),
 ("const P=FT.pend;FT.pend=null;if(now-P.t<1500&&!FT.dead){doAct(P.k);", "const P=FT.pend;FT.pend=null;if(now-P.t<1500&&!FT.dead){const L=FT.lastPa.get(P.i);if(L)L.t=now;doAct(P.k);"),
])
print('p92 ok')
