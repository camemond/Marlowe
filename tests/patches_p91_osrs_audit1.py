"""p91: OSRS audit, pass 1 (rules). From the OSRS Wiki, osrs-docs.com and the RuneLite / rsmod / LostCity sources (Cam: "Do deep
research and extensive testing ... make sure ours is identical"):
 1. Your hits land in the enemy's turn of the NEXT tick (NPCs are processed before players): melee 1 tick after the swing, bows
    2+floor((3+d)/6), thrown 2+floor(d/6). Before: melee at once, ranged one tick early.
 2. A hit that passes its accuracy roll does at least 1 (29 May 2024).
 3. An enemy you start a fight with swings back ceil(speed/2) ticks after your hit lands (speed 4: 3 ticks after your swing; was 2).
 4. Eating adds 3 ticks to your attack delay (was: at least 3).
 5. Nerve perks drain like Prayer: a counter gains each perk's drain every tick and takes a point each time it passes 60; a perk
    costs nothing on the tick it is switched on. Same average rates as before.
 6. Enemies heal 1 health per 100 ticks, like you.
 7. Compound bow range 7 (OSRS shortbows; was 8).
 8. Enemy chase step: diagonal, else along x, else along y only when more than 1 tile away; diagonal to you it tries x only.
 9. Max range 7 from spawn; an enemy gives up when you are more than 8 tiles from its spawn (was: 8, and 10 tiles from it) and
    then walks home. Story fights keep their old leash.
10. Tolerance: two 21x21 regions (the one you arrived in stays; the other moves to where you leave both, restarting the timer).
11. A ground click you cannot reach walks to the nearest reachable tile within 10 tiles of it, or nowhere (was: anywhere).
python3 tests/patches_p91_osrs_audit1.py"""
import os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
def rep(p, pairs):
    s = open(p, encoding='utf-8').read()
    for a, b, *k in pairs:
        n = s.count(a); assert n == (k[0] if k else 1), (p, n, a[:90]); s = s.replace(a, b)
    open(p, 'w', encoding='utf-8').write(s)
rep('index.html', [
 # 1. hits land next tick
 ("dl=w&&w.eq.thrown?1+Math.floor(d/6):1+Math.floor((3+d)/6);player.shotDl=dl;PHIT.push({n,dmg,t:dl,id:player.shotId});return;}   /* p88: lands later */\n hitNpc(n,dmg);}",
  "dl=1+(w&&w.eq.thrown?1+Math.floor(d/6):1+Math.floor((3+d)/6));player.shotDl=dl;PHIT.push({n,dmg,t:dl,id:player.shotId});return;}   /* p88: lands later; p91: +1, NPCs are processed before you */\n PHIT.push({n,dmg,t:1});}   /* p91: melee lands in the enemy's turn next tick */"),
 # 2. at least 1 on a successful roll
 ("hit=Math.random()<hitChance(RR.A,npcDefRoll(n));dmg=Math.min(n.hp,hit?Math.floor(Math.random()*(mx+1)):0);",
  "hit=Math.random()<hitChance(RR.A,npcDefRoll(n));dmg=Math.min(n.hp,hit?Math.max(1,Math.floor(Math.random()*(mx+1))):0);"),
 ("hit=Math.random()<hitChance(MR.A,npcDefRoll(n));dmg=Math.min(n.hp,hit?Math.floor(Math.random()*(mx+1)):0);",
  "hit=Math.random()<hitChance(MR.A,npcDefRoll(n));dmg=Math.min(n.hp,hit?Math.max(1,Math.floor(Math.random()*(mx+1))):0);"),
 # 3. retaliation delay
 ("if(!n.target){n.target=true;n.cd=Math.max(n.cd,2);}", "if(!n.target){n.target=true;n.cd=Math.max(n.cd,Math.ceil((n.speed||4)/2)+1);}   /* p91: swings back ceil(speed/2) ticks after the hit lands */"),
 # 4. eating adds 3
 ("if(action&&action.type==='fight')action.cd=Math.max(action.cd,3);const before=hp;",
  "atkNext=Math.max(atkNext,ticks)+3;if(action&&action.type==='fight')action.cd=atkNext-ticks+1;   /* p91: adds 3 ticks to the attack delay */const before=hp;"),
 # 5. nerve drain counter
 ("function perkTick(){if(!perkOn.size)return;for(const id of perkOn){const p=PERKS.find(x=>x[0]===id);if(ticks%p[4]===0)nv=Math.max(0,nv-1);}",
  "let NVD=0;const PKNEW=new Set();   /* p91: drains like Prayer: a counter, 60 a point; nothing on the tick a perk goes on */\n"
  "function perkTick(){if(!perkOn.size){PKNEW.clear();return;}for(const id of perkOn){if(PKNEW.has(id))continue;const p=PERKS.find(x=>x[0]===id);NVD+=60/p[4];}PKNEW.clear();while(NVD>60){NVD-=60;nv=Math.max(0,nv-1);}"),
 ("for(const q of PERKS)if(q[5]===p[5])perkOn.delete(q[0]);perkOn.add(id);storyPerkOn();}", "for(const q of PERKS)if(q[5]===p[5])perkOn.delete(q[0]);perkOn.add(id);PKNEW.add(id);storyPerkOn();}"),
 # 6. enemies heal + 9. leash, give up, walk home
 (" if(n.ownAtk)continue;if(n.passive||player.dieT){n.target=false;continue;}",
  " if(n.ownAtk)continue;if(ticks%100===0&&n.hp<n.hpMax)n.hp++;   /* p91: 1 a minute, like you */if(n.passive||player.dieT){n.target=false;continue;}"),
 (" if(n.target){if(Math.max(Math.abs(n.tx-player.tx),Math.abs(n.ty-player.ty))>10){n.target=false;continue;}if(n.cd>0)n.cd--;",
  " if(n.target){if(npcLeash(n)?Math.max(Math.abs(player.tx-n.sx),Math.abs(player.ty-n.sy))>8:Math.max(Math.abs(n.tx-player.tx),Math.abs(n.ty-player.ty))>10){n.target=false;continue;}if(n.cd>0)n.cd--;   /* p91: gives up when you are past max range + 1 from its spawn */"),
 (" else if(npcAggro(n))n.target=true;   /* p88 */\n",
  " else if(npcAggro(n))n.target=true;   /* p88 */\n"
  " else if(npcLeash(n)&&n.ar&&(n.tx<n.ar.x1||n.tx>n.ar.x2||n.ty<n.ar.y1||n.ty>n.ar.y2))npcHome(n);   /* p91: walks back after a chase */\n"),
 ("function npcFree(x,y,n,chase){", "const npcLeash=n=>n._ls!==undefined?n._ls:(n._ls=(n.camp||n.sstory||n.ybCrew||n.boss||n.oneHit||n.wall||n.type==='vet'||n.type==='innocent'||(n.sc&&n.sc!=='world'))?0:1);   /* p91: story fights keep their own leash */\n"
  "function npcHome(n){const sx=Math.sign(n.sx-n.tx),sy=Math.sign(n.sy-n.ty),F=(x,y)=>npcFree(x,y,n,true);if(sx&&sy&&F(n.tx+sx,n.ty+sy)&&F(n.tx+sx,n.ty)&&F(n.tx,n.ty+sy)){n.tx+=sx;n.ty+=sy;}else if(sx&&F(n.tx+sx,n.ty))n.tx+=sx;else if(sy&&F(n.tx,n.ty+sy))n.ty+=sy;}\n"
  "function npcFree(x,y,n,chase){"),
 (" if(chase)return Math.max(Math.abs(x-n.sx),Math.abs(y-n.sy))<=8;return x>=n.ar.x1", " if(chase)return Math.max(Math.abs(x-n.sx),Math.abs(y-n.sy))<=(npcLeash(n)?7:8);return x>=n.ar.x1"),
 # 7. bow range
 ("sling:1,bow:1,rng:47,speed:4,range:8,req:{marks:40}", "sling:1,bow:1,rng:47,speed:4,range:7,req:{marks:40}", 2),   # the bow and the wired bow
 # 8. chase step
 ("m=[n.tx+sx,n.ty+sy];else if(sx&&F(n.tx+sx,n.ty))m=[n.tx+sx,n.ty];else if(sy&&F(n.tx,n.ty+sy))m=[n.tx,n.ty+sy];if(m){n.tx=m[0];n.ty=m[1];}}",
  "m=[n.tx+sx,n.ty+sy];else if(sx&&F(n.tx+sx,n.ty))m=[n.tx+sx,n.ty];else if(sy&&Math.max(Math.abs(player.tx-n.tx),Math.abs(player.ty-n.ty))>1&&F(n.tx,n.ty+sy))m=[n.tx,n.ty+sy];   /* p91: the y step only from more than a tile away */if(m){n.tx=m[0];n.ty=m[1];}}"),
 # 10. tolerance: two regions
 ("function tolTick(){if(!TOL||TOL.sc!==scene||Math.max(Math.abs(player.tx-TOL.x),Math.abs(player.ty-TOL.y))>10)TOL={x:player.tx,y:player.ty,sc:scene,t:ticks};}",
  "function tolTick(){const out=(x,y)=>Math.max(Math.abs(player.tx-x),Math.abs(player.ty-y))>10;if(!TOL||TOL.sc!==scene)TOL={x:player.tx,y:player.ty,x2:player.tx,y2:player.ty,sc:scene,t:ticks};\n"
  " else if(out(TOL.x,TOL.y)&&out(TOL.x2,TOL.y2)){TOL.x=player.tx;TOL.y=player.ty;TOL.t=ticks;}}   /* p91: two 21x21 regions; leaving both moves the first and restarts the 10 minutes */"),
 ("&&cmbLvl()<=2*npcLvl(n)&&Math.max(Math.abs(n.tx-player.tx),Math.abs(n.ty-player.ty))<=3;}",
  "&&cmbLvl()<=2*npcLvl(n)&&Math.max(Math.abs(n.tx-player.tx),Math.abs(n.ty-player.ty))<=3&&Math.max(Math.abs(player.tx-n.sx),Math.abs(player.ty-n.sy))<=8;}"),
 # 11. unreachable ground click: nearest within 10 tiles, or nowhere
 ("if(dist[i]<0)continue;const dx=i%N-XO-tx,dy=((i/N)|0)-ty,d=dx*dx+dy*dy;if(d<bd", "if(dist[i]<0)continue;const dx=i%N-XO-tx,dy=((i/N)|0)-ty,d=dx*dx+dy*dy;if(Math.max(Math.abs(dx),Math.abs(dy))>10||dist[i]>=100)continue;   /* p91: the 21x21 round the click, as in OSRS */if(d<bd"),
 ("const path=[];for(let c=best;c!==s&&c>=0;c=prev[c])path.push([c%N-XO,(c/N)|0]);return path.reverse();}", "const path=[];if(best<0)return path;for(let c=best;c!==s&&c>=0;c=prev[c])path.push([c%N-XO,(c/N)|0]);return path.reverse();}"),
])
print('p91 ok')
