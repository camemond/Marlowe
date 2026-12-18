"""p88: combat closer to OSRS (Cam: "All", to the list of differences found after p85-p87). Rules from the OSRS wiki
(Hit_delay, Auto_Retaliate, Line_of_sight, Combat_level, Arrows, Aggressiveness, Tolerance):
1. Ranged hits land later: bows and slingshots 1 + floor((3 + distance) / 6) ticks, thrown weapons 1 + floor(distance / 6).
   XP comes on the shot; the damage, the kill and the enemy's reaction come when it lands (PHIT, phitTick, hitNpc). Melee
   still lands on the tick you swing.
2. Ranged needs a clear straight line (losClear): blocked tiles and walls stop it. Enemies behind the sanctuary wall (n.wall)
   are left as they were (the story has you shoot over it).
3. Auto-retaliate: your attack timer is set to half your weapon speed, rounded up, when you hit back.
4. Combat level counts Nerve like Prayer: base = (Defence + Health + floor(Nerve / 2)) / 4.
5. Arrows, slingshot ammo, bricks, spikes and throwing knives drop under the target 80% of the time (bottles break).
6. Aggression: stray dogs, coyotes and sewer rats attack you on sight (3 tiles) if your combat level is no more than twice
   theirs, until you have spent 10 minutes (1000 ticks) in the same 21x21 area (TOL). Punks and scrappers stay as they were
   (no crime in Marlowe itself). Not during the tour, cutscenes or story rooms.
7. Enemies can step next to you and hit in the same tick (npcChase, then the attack check).
Page: your shot's flight lasts until the game lands it (pa event e[5] = ticks), the release frames are unchanged.
python3 tests/patches_p88_osrs_combat.py, then python3 3d-test/build.py"""
import os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
def rep(p, pairs):
    s = open(p, encoding='utf-8').read()
    for a, b in pairs:
        n = s.count(a); assert n == 1, (p, n, a[:90]); s = s.replace(a, b)
    open(p, 'w', encoding='utf-8').write(s)
CHASE = ("  else if(!n.ybCrew){/* 0.131: OSRS-style dumb chase. Step diagonally toward the player when both side tiles are open, else along x, else along y. Never pathfinds, so safespots work. */"
         "const sx=Math.sign(player.tx-n.tx),sy=Math.sign(player.ty-n.ty),F=(x,y)=>npcFree(x,y,n,true);let m=null;if(sx&&sy&&F(n.tx+sx,n.ty+sy)&&F(n.tx+sx,n.ty)&&F(n.tx,n.ty+sy)&&!(Math.abs(player.tx-n.tx)===1&&Math.abs(player.ty-n.ty)===1))m=[n.tx+sx,n.ty+sy];else if(sx&&F(n.tx+sx,n.ty))m=[n.tx+sx,n.ty];else if(sy&&F(n.tx,n.ty+sy))m=[n.tx,n.ty+sy];if(m){n.tx=m[0];n.ty=m[1];}}}")
CHASE_FN = ("/* 0.131: OSRS-style dumb chase. Step diagonally toward the player when both side tiles are open, else along x, else along y. Never pathfinds, so safespots work. */\n"
            "function npcChase(n){const sx=Math.sign(player.tx-n.tx),sy=Math.sign(player.ty-n.ty),F=(x,y)=>npcFree(x,y,n,true);let m=null;if(sx&&sy&&F(n.tx+sx,n.ty+sy)&&F(n.tx+sx,n.ty)&&F(n.tx,n.ty+sy)&&!(Math.abs(player.tx-n.tx)===1&&Math.abs(player.ty-n.ty)===1))m=[n.tx+sx,n.ty+sy];else if(sx&&F(n.tx+sx,n.ty))m=[n.tx+sx,n.ty];else if(sy&&F(n.tx,n.ty+sy))m=[n.tx,n.ty+sy];if(m){n.tx=m[0];n.ty=m[1];}}\n"
            "/* p88: OSRS aggression. These attack you within 3 tiles if your combat level is at most twice theirs, until you have spent 10 minutes in one 21x21 area (Tolerance). */\n"
            "const AGGR=new Set(['srat','sdog','coyote']),npcLvl=n=>n._lv||(n._lv=+((/level (\\d+)/.exec(n.name)||[0,0])[1]));let TOL=null;\n"
            "function tolTick(){if(!TOL||TOL.sc!==scene||Math.max(Math.abs(player.tx-TOL.x),Math.abs(player.ty-TOL.y))>10)TOL={x:player.tx,y:player.ty,sc:scene,t:ticks};}\n"
            "function npcAggro(n){return AGGR.has(n.type)&&!n.passive&&!n.camp&&!tutActive&&!cine&&!chap&&!player.dieT&&TOL&&ticks-TOL.t<1000&&cmbLvl()<=2*npcLvl(n)&&Math.max(Math.abs(n.tx-player.tx),Math.abs(n.ty-player.ty))<=3;}\n"
            "/* p88: ranged needs a clear straight line (OSRS line of sight): no blocked tile or wall between you and the target */\n"
            "function losClear(x0,y0,x1,y1){const BK=player.fl&&scene==='world'?BL1:block,dx=Math.abs(x1-x0),dy=Math.abs(y1-y0),sx=Math.sign(x1-x0),sy=Math.sign(y1-y0);let x=x0,y=y0,e=dx-dy;\n"
            " while(x!==x1||y!==y1){const e2=2*e,px=x,py=y;if(e2>-dy){e-=dy;x+=sx;}if(e2<dx){e+=dx;y+=sy;}if(edgeBlk(px,py,x,y))return false;if((x!==x1||y!==y1)&&BK[y*N+XO+x])return false;}return true;}\n"
            "/* p88: a shot lands after its hit delay (OSRS: bows 1+floor((3+d)/6), thrown 1+floor(d/6)); the ammo drops under the target 80% of the time */\n"
            "const PHIT=[],AMMO_BACK=new Set(['garrows','washers','nuts','bearings','brick','rspike','tknife']);\n"
            "function phitTick(){for(let i=PHIT.length-1;i>=0;i--){const p=PHIT[i];if(--p.t>0)continue;PHIT.splice(i,1);const n=p.n;if((n.sc||'world')!==scene||player.dieT)continue;\n"
            " if(AMMO_BACK.has(p.id)&&Math.random()<.8){const g=ground.find(g=>g.id===p.id&&g.x===n.tx&&g.y===n.ty&&(g.sc||'world')===scene);if(g)g.n++;else ground.push({id:p.id,n:1,x:n.tx,y:n.ty,t:performance.now(),sc:scene});}\n"
            " if(!n.dead)hitNpc(n,p.dmg);}}\n")
HIT_OLD = (" a.cd=Math.max(1,wSpeed()-(rng&&cstR===1?1:0));atkNext=ticks+a.cd;if(iw&&n.type==='innoclone'){a.cd=0;atkNext=ticks;}if(n.oneHit)dmg=n.hp;n.hp-=dmg;if(n.type==='vet'&&story.fence.st===7&&!YB.ph&&n.hp<=n.hpMax*.25){n.hp=Math.max(1,n.hp);hits.push({e:n,dmg,t:now+(rng?300:0)});n.hbar=now;ybStart(n);return;}hits.push({e:n,dmg,t:now+(rng?300:0)});n.hbar=now;if(!n.target){n.target=true;n.cd=Math.max(n.cd,2);}\n"
           " if(n.hp<=0){n.dead=n.respawn||25;n.dying=now+(rng?300:0);n.target=false;action=null;storyKill(n);if(n.boss)setTimeout(()=>chat('Innolugu straightens his tie, steps back into the dark, and is gone. He will be back.','w'),700);}}")
HIT_NEW = (" a.cd=Math.max(1,wSpeed()-(rng&&cstR===1?1:0));atkNext=ticks+a.cd;if(iw&&n.type==='innoclone'){a.cd=0;atkNext=ticks;}\n"
           " if(rng){const d=cheb(player.tx,player.ty),w=weapon(),dl=w&&w.eq.thrown?1+Math.floor(d/6):1+Math.floor((3+d)/6);player.shotDl=dl;PHIT.push({n,dmg,t:dl,id:player.shotId});return;}   /* p88: lands later */\n"
           " hitNpc(n,dmg);}\n"
           "/* p88: a hit landing on an enemy (melee at once, ranged after its delay) */\n"
           "function hitNpc(n,dmg){const now=performance.now();if(n.oneHit)dmg=n.hp;dmg=Math.min(dmg,n.hp);n.hp-=dmg;if(n.type==='vet'&&story.fence.st===7&&!YB.ph&&n.hp<=n.hpMax*.25){n.hp=Math.max(1,n.hp);hits.push({e:n,dmg,t:now});n.hbar=now;ybStart(n);return;}hits.push({e:n,dmg,t:now});n.hbar=now;if(!n.target){n.target=true;n.cd=Math.max(n.cd,2);}\n"
           " if(n.hp<=0){n.dead=n.respawn||25;n.dying=now;n.target=false;if(action&&action.npc===n)action=null;storyKill(n);if(n.boss)setTimeout(()=>chat('Innolugu straightens his tie, steps back into the dark, and is gone. He will be back.','w'),700);}}")
rep('index.html', [
 # 7. step then hit in the same tick
 ("  if(orthoAdj(n.tx,n.ty,player.tx,player.ty)){if(n.cd<=0){n.cd=n.speed;n.atk=now;",
  "  if(!orthoAdj(n.tx,n.ty,player.tx,player.ty)&&!n.ybCrew)npcChase(n);   /* p88: step, then swing if that brought it in reach */\n  if(orthoAdj(n.tx,n.ty,player.tx,player.ty)){if(n.cd<=0){n.cd=n.speed;n.atk=now;"),
 (CHASE, "}"),
 # 6. aggression
 (" else if(Math.random()<(n.body==='human'?.07:.12)){const d=DIRS[",
  " else if(npcAggro(n))n.target=true;   /* p88 */\n else if(Math.random()<(n.body==='human'?.07:.12)){const d=DIRS["),
 ("function npcFree(x,y,n,chase){", CHASE_FN + "function npcFree(x,y,n,chase){"),
 # 3. auto-retaliate timer
 ("if(SETS.ar!==false&&!action&&!player.path.length&&!interact&&!k3dMove)action={type:'fight',npc:n,cd:2};",
  "if(SETS.ar!==false&&!action&&!player.path.length&&!interact&&!k3dMove){action={type:'fight',npc:n,cd:2};atkNext=ticks+Math.ceil(wSpeed()/2);}   /* p88: OSRS sets your timer to half your weapon speed */"),
 # 1. hit delay
 (HIT_OLD, HIT_NEW),
 ("const col={bottle:'#4a8a5a',brick:'#9a4a32',washers:'#a9adb0',nuts:'#6f767c'}[ammo.id]||'#888';",
  "const col={bottle:'#4a8a5a',brick:'#9a4a32',washers:'#a9adb0',nuts:'#6f767c'}[ammo.id]||'#888';player.shotId=ammo.id;"),
 # 2. line of sight (n.wall: the story shoots over the sanctuary wall)
 (" const rng=isRanged(),R=wRange(),cheb=(x,y)=>Math.max(Math.abs(x-n.tx),Math.abs(y-n.ty)),ok=rng?cheb(player.tx,player.ty)<=R&&cheb(player.tx,player.ty)>0:orthoAdj(player.tx,player.ty,n.tx,n.ty);\n"
  " if(!ok&&post)return;\n if(!ok){const p=bfsTo(player.tx,player.ty,rng?(x,y)=>cheb(x,y)<=R&&cheb(x,y)>0:(x,y)=>orthoAdj(x,y,n.tx,n.ty));",
  " const rng=isRanged(),R=wRange(),cheb=(x,y)=>Math.max(Math.abs(x-n.tx),Math.abs(y-n.ty)),inR=(x,y)=>cheb(x,y)<=R&&cheb(x,y)>0&&(n.wall||losClear(x,y,n.tx,n.ty)),ok=rng?inR(player.tx,player.ty):orthoAdj(player.tx,player.ty,n.tx,n.ty);   /* p88: and a clear line */\n"
  " if(!ok&&post)return;\n if(!ok){const p=bfsTo(player.tx,player.ty,rng?inR:(x,y)=>orthoAdj(x,y,n.tx,n.ty));"),
 # 4. combat level with Nerve as Prayer
 ("function cmbLvl(){const base=.25*(lvl('defence')+lvl('health')),",
  "function cmbLvl(){const base=.25*(lvl('defence')+lvl('health')+Math.floor(lvl('nerve')/2)),   /* p88: Nerve counts like Prayer */"),
 # tick order: landing shots and the tolerance area, with the NPCs
 (" for(const f of[osrTick,npcTick,perkTick,storyTick,ybTick,fenceTick,campTick,innoTick])guard(f);",
  " for(const f of[tolTick,phitTick,osrTick,npcTick,perkTick,storyTick,ybTick,fenceTick,campTick,innoTick])guard(f);   /* p88: + tolerance area, shots landing */"),
 # page: tell the 3D view how long the shot flies
 ("ev.push(['pa',npcs.indexOf(n),r?1:0,q?q.col:null,mv]);",
  "ev.push(['pa',npcs.indexOf(n),r?1:0,q?q.col:null,mv,r?player.shotDl||1:0]);"),
])
rep('3d-test/template.html', [
 ("t:now+(k==='sling'||k==='bow'?1080:460),d:k==='bow'?140:k==='sling'?220:300,",
  "t:now+(k==='sling'||k==='bow'?1080:460),d:Math.max(k==='bow'?140:k==='sling'?220:300,(e[5]||0)*600-(k==='sling'||k==='bow'?1080:460)),   /* p88: flies until the game lands it */"),
])
print('p88 ok')
