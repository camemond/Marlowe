"""Fighting in the 3D test runs on the game's own code (12 Dec 2026).
The 3D page shows the enemies where the game has them. Clicking one posts marlowe3dDo {k:'fight', i, pos}: the
game puts its player on the 3D tile and runs attackNpc, so fightTick / npcTick do everything as in 2D (attack
styles, rolls, damage, XP, ranged ammo, aggression and chasing, auto-retaliate, loot, death and respawn). While a
fight runs the game moves its player (walking up to the enemy, getting in range) and the page follows it; otherwise
the page posts its tile (marlowe3dPos) so enemies chase you in 3D. k3dState adds the enemies, the fight, your tile,
health and death, ground items and events (attacks, hits, thrown items). marlowe3dDo {k:'take'} picks up loot.
Run: python3 -I patch_fight_game.py index.html"""
import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:80], s.count(a))
    s = s.replace(a, b)

# fight is a 3D action: walking off in 3D (marlowe3dStop) cancels it, like fishing
rep("const K3D_ACTS=new Set(['fish','lpick','lsrch','lsearch','approach']);",
    "const K3D_ACTS=new Set(['fish','lpick','lsrch','lsearch','approach','fight']);")
rep(" if(d.k==='lsp'){const o=k3dLsp(x,y);if(o)larcGo(o);return;}}",
    " if(d.k==='lsp'){const o=k3dLsp(x,y);if(o)larcGo(o);return;}\n"
    " if(d.k==='fight'){const n=k3dFoe(d.i);if(n){attackNpc(n);K3F.lastN=n;K3F.lastT=performance.now();}return;}\n"
    " if(d.k==='take'){k3dTake(d);return;}}")
rep(" const a=action&&K3D_ACTS.has(action.type)&&action.type!=='approach'?action:null;",
    " const a=action&&K3D_ACTS.has(action.type)&&action.type!=='approach'&&action.type!=='fight'?action:null;")
rep(" const st={act,spots:spots.map(q=>[q.fish,q.x1,q.y1,q.name,q.ex]),lk,doors,lsp};",
    " const st={act,spots:spots.map(q=>[q.fish,q.x1,q.y1,q.name,q.ex]),lk,doors,lsp};Object.assign(st,k3dFight());")
# auto-retaliate waits while you are walking in 3D (in 2D it waits while you walk too)
rep("if(SETS.ar!==false&&!action&&!player.path.length&&!interact)action={type:'fight',npc:n,cd:1};",
    "if(SETS.ar!==false&&!action&&!player.path.length&&!interact&&!k3dMove)action={type:'fight',npc:n,cd:1};")
# test character: something to throw
rep("const K3D_KIT=[['handline',1],['rod',1],['bread',300],['worms',300],['bpins',200]];",
    "const K3D_KIT=[['handline',1],['rod',1],['bread',300],['worms',300],['bpins',200],['bottle',300],['brick',200],['rspike',200],['tknife',200],['slingshot',1],['washers',300]];")

BLOCK = r'''/* ---------- 3D test: fighting on the game's own code (12 Dec 2026) ----------
   The 3D page shows the rats, sewer rats, raccoons, street punks, scrappers and the yard boss where the game has them.
   Clicking one posts marlowe3dDo {k:'fight', i}; the game puts its player on the 3D tile and runs attackNpc, so the 2D
   fight code does everything (styles, rolls, damage, XP, ammo, chasing, auto-retaliate, loot, death and respawn).
   During a fight the game walks its player (up to the enemy, into throwing range) and the page follows; otherwise the
   page posts its tile (marlowe3dPos) so an enemy you hit chases you in 3D. k3dFight adds to marlowe3dState: foes,
   fight, me, dead, gnd (ground items) and ev (attacks, hits, thrown items since the last post). */
const K3D_FOES=new Set(['rat','srat','coon','punk','scrap','vet']);
let k3dMove=false;   /* the 3D player is walking: no auto-retaliate (the 2D game waits while you walk too) */
const k3dFoe=i=>{const n=npcs[i|0];return n&&K3D_FOES.has(n.type)&&(n.sc||'world')==='world'&&!n.wall&&!n.camp?n:null;};
const K3F={punch:undefined,sent:new WeakSet(),atk:new Map(),seq:0,ev:[],icons:new Set()};
function k3dPos(d){if(!d||!document.getElementById('k3dw'))return;k3dMove=!!d.mv;
 if(LK||action||player.dieT||scene!=='world'||!Array.isArray(d.pos))return;const x=Math.floor(+d.pos[0]),y=Math.floor(+d.pos[1]);if(!isFinite(x)||!isFinite(y))return;
 if(x===player.tx&&y===player.ty)return;player.fl=0;player.tx=x;player.ty=y;player.x=x+.5;player.y=y+.5;player.route=[[player.x,player.y]];player.path=[];interact=null;}
function k3dTake(d){const g=ground.find(q=>q.id===d.id&&q.x===(d.x|0)&&q.y===(d.y|0)&&(q.sc||'world')==='world');if(!g){chat('Too late, it\'s gone!');return;}
 if(player.tx!==g.x||player.ty!==g.y){chat("I can't reach that!");return;}
 if(!ITEMS[g.id].stack&&freeSlots()<1||ITEMS[g.id].stack&&!countItem(g.id)&&freeSlots()<1){chat("You don't have enough inventory space.");return;}
 addItem(g.id,g.n);ground.splice(ground.indexOf(g),1);renderInv();save();}
function k3dFight(){const now=performance.now(),ev=K3F.ev,foes=[];
 npcs.forEach((n,i)=>{if(!k3dFoe(i))return;const gone=n.gate&&!n.gate();if(gone)return;
  foes.push([i,n.type,n.tx,n.ty,n.hp,n.hpMax,n.dead?1:0,n.target?1:0,n.name,n.ex,n.passive?1:0]);
  const a=K3F.atk.get(n);if(a!==undefined&&n.atk!==a&&n.atk>0)ev.push(['na',i]);K3F.atk.set(n,n.atk);});
 if(action&&action.type==='fight'&&action.npc){K3F.lastN=action.npc;K3F.lastT=now;}
 if(K3F.punch===undefined)K3F.punch=player.punch;
 if(player.punch!==K3F.punch){const n=K3F.lastN;if(n&&now-K3F.lastT<1500&&now-player.punch<1000){const q=projs.find(q=>q.n===n&&q.t===player.punch),r=!!q||isRanged();
   ev.push(['pa',npcs.indexOf(n),r?1:0,q?q.col:null]);}K3F.punch=player.punch;}
 for(const h of hits){if(K3F.sent.has(h))continue;K3F.sent.add(h);const t=h.e===player?'p':npcs.indexOf(h.e);if(t===-1)continue;ev.push(['h',t,h.dmg,Math.max(0,Math.round(h.t-now))]);}
 const icons={};const gnd=[];for(const g of ground){if((g.sc||'world')!=='world'||!ITEMS[g.id])continue;gnd.push([g.id,g.n,g.x,g.y,ITEMS[g.id].name]);
  if(!K3F.icons.has(g.id)&&ICON[g.id]){K3F.icons.add(g.id);icons[g.id]=ICON[g.id].url;}}
 const out={foes,fight:action&&action.type==='fight'&&action.npc?npcs.indexOf(action.npc):-1,me:[player.tx,player.ty,hp,lvl('health'),player.dieT?1:0],gnd};
 if(Object.keys(icons).length)out.icons=icons;
 if(ev.length){out.ev=ev.splice(0);out.seq=++K3F.seq;}return out;}
'''
rep("setInterval(()=>{if(document.getElementById('k3dw'))try{k3dState();}catch(e){logErr&&logErr(e);}else k3dStJ='';},200);",
    "setInterval(()=>{if(document.getElementById('k3dw'))try{k3dState();}catch(e){logErr&&logErr(e);}else k3dStJ='';},200);\n" + BLOCK)
rep("if(d.marlowe3dDo)k3dAct(d.marlowe3dDo);if(d.marlowe3dStop)k3dStop();",
    "if(d.marlowe3dDo)k3dAct(d.marlowe3dDo);if(d.marlowe3dStop)k3dStop();if(d.marlowe3dPos)k3dPos(d.marlowe3dPos);")
rep("function k3dStop(){if(LK)lockClose();if(action&&K3D_ACTS.has(action.type))action=null;}",
    "function k3dStop(){if(LK)lockClose();if(action&&action.type==='fight')player.path=[];if(action&&K3D_ACTS.has(action.type))action=null;}")
open(p, 'w', encoding='utf-8').write(s)
print('ok')
