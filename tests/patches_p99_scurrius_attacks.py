"""p99: Innolugu picks his attacks like Scurrius (Cam: "Match Scurrius fully"). Sources: OSRS Wiki (Scurrius, Scurrius/Strategies,
Giant rat (Scurrius)) and the RSPSApp/tsps project's live captures (docs/scurrius.md, issues 828 and 1399, PRs 837 and 1404).
 - Phase 1 (to 80%): melee only. Beside you: 3 in 10 attacks are a stomp (falling rubble), the rest tail swipes. Out of reach he
   walks in, and when his attack is due he stomps from range 8 in 10 times (captured 46 stomps to 11 swipes). No rack shots any more.
 - Phase 2 (at his rack, 80% to 30%): each attack is ranged : cybernetics : stomp : copies = 4 : 4 : 2 : 1.
 - Phase 3 (under 30%, in the middle): no melee. ranged : cybernetics : stomp : copies = 2 : 2 : 3 : 1, one attack every 4 ticks.
 - Copies (his rats): one of his attacks, phases 2 and 3 only, never while any copy lives, at least 41 ticks between calls, at most
   12 waves a fight; the six appear 2 ticks after the call. The old 50-tick timer and the separate rock timer are gone.
 - Rubble does 15-22 (Wiki, solo), was 8-22. His swings and shots now set off auto-retaliate like any other enemy's.
Ranged/cybernetics shots still land 4 ticks after he starts and his next attack comes on that tick (p87).
python3 tests/patches_p99_scurrius_attacks.py"""
import os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
P = 'index.html'
s = open(P, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)

rep("const INNO={ph:1,mv:null,wind:null,alt:0,rock:[],rt:12,ct:20,far:0,ev:0,seq:0,stuck:0,pre:0,cid:0}",
    "const INNO={ph:1,mv:null,wind:null,rock:[],ev:0,seq:0,stuck:0,cid:0,waves:0,lastRat:-1e9,rc:0}")
rep("function innoReset(){Object.assign(INNO,{ph:1,mv:null,wind:null,alt:0,rock:[],rt:12,ct:20,far:0,ev:0,stuck:0,pre:0});",
    "function innoReset(){Object.assign(INNO,{ph:1,mv:null,wind:null,rock:[],ev:0,stuck:0,waves:0,lastRat:-1e9,rc:0});")
rep("function innoDmg(dmg){hp=Math.max(0,hp-dmg);const now=performance.now();hits.push({e:player,dmg,t:now});player.hbar=now;renderSkills();if(hp<=0)playerDie();}",
    "function innoDmg(dmg,n){hp=Math.max(0,hp-dmg);const now=performance.now();hits.push({e:player,dmg,t:now});player.hbar=now;renderSkills();if(hp<=0){playerDie();return;}\n"
    " if(n&&SETS.ar!==false&&!(action&&action.type==='fight')&&!player.retal&&retalOK()){player.retal={n,t:ticks+1};atkNext=ticks+Math.ceil(wSpeed()/2);}}   /* p99: his attacks set off auto-retaliate like any enemy's (npcTick no longer swings for him) */")
rep("innoDmg(perk('smel')?0:Math.random()<npcHitChance(n)*pm?Math.floor(Math.random()*(n.max+1)):0);}",
    "innoDmg(perk('smel')?0:Math.random()<npcHitChance(n)*pm?Math.floor(Math.random()*(n.max+1)):0,n);}")
rep("if(perk(k==='r'?'srng':'scyb'))d=0;innoDmg(d);}", "if(perk(k==='r'?'srng':'scyb'))d=0;innoDmg(d,n);}")
rep(" INNO.rock.push({id:++INNO.seq,t:7,tiles:t});}", " INNO.rock.push({id:++INNO.seq,t:7,tiles:t});}\n"
    "/* p99: Scurrius's attack picks (OSRS Wiki + tsps live captures). A stomp drops the rubble; the copies are one of his attacks below 80%,\n"
    "   never while any live, 41+ ticks apart, 12 waves at most, and step out 2 ticks after the call */\n"
    "const INNO_ATK={2:[['r',4],['c',4],['s',2],['k',1]],3:[['r',2],['c',2],['s',3],['k',1]]};\n"
    "const innoRatOK=()=>INNO.waves<12&&ticks-INNO.lastRat>=41&&!INNO.rc&&!npcs.some(q=>q.innoClone&&!q.dead);\n"
    "function innoStomp(n){innoRocks();n.cd=n.speed;}\n"
    "function innoPick(n,now){const L=INNO_ATK[INNO.ph].filter(([k])=>k!=='k'||innoRatOK());let r=Math.random()*L.reduce((a,b)=>a+b[1],0),k=L[0][0];for(const [q,w] of L){if((r-=w)<0){k=q;break;}}\n"
    " if(k==='r'||k==='c'){innoCast(n,now);INNO.wind.k=k;return;}if(k==='s'){innoStomp(n);return;}\n"
    " INNO.waves++;INNO.lastRat=ticks;INNO.rc=2;n.cd=n.speed;chat('Innolugu touches his glasses.','w');}")
rep("const n=innoN();if(n){n.ownAtk=0;n.glass=0;}innoClear();}", "const n=innoN();if(n){n.ownAtk=scene==='cave'?1:0;n.glass=0;}innoClear();}   /* p99: in the cave he always runs his own attacks */")
rep(" if(c)chat('Innolugu touches his glasses. Copies of him step out of the dark.','w');}", " if(c)chat('Copies of him step out of the dark.','w');}")
rep("(!n.dead&&n.hp<n.hpMax)){innoReset();if(!n.dead)n.hp=n.hpMax;n.target=false;n.tx=n.sx;n.ty=n.sy;}return;}",
    "(!n.dead&&n.hp<n.hpMax)){innoReset();if(!n.dead)n.hp=n.hpMax;n.target=false;n.tx=n.sx;n.ty=n.sy;}n.ownAtk=0;return;}")
rep("if(r.tiles.some(q=>q[0]===player.tx&&q[1]===player.ty))innoDmg(8+Math.floor(Math.random()*15));return false;});",
    "if(r.tiles.some(q=>q[0]===player.tx&&q[1]===player.ty))innoDmg(15+Math.floor(Math.random()*8));return false;});   /* p99: 15-22 in solo (Wiki) */\n"
    " n.ownAtk=1;   /* p99: he runs all his own moves and attacks (npcTick skips him) */\n"
    " if(INNO.rc&&--INNO.rc===0)innoClones(n);")
# the old timers and the old attack logic go; the new logic follows the phase switches
i = s.index(" if(INNO.ph!==2&&--INNO.rt<=0){innoRocks();"); j = s.index(" const now=performance.now(),adj=orthoAdj(n.tx,n.ty,player.tx,player.ty);", i)
s = s[:i] + s[j:]
rep(" const now=performance.now(),adj=orthoAdj(n.tx,n.ty,player.tx,player.ty);", " const now=performance.now();")
rep("INNO.ph=2;INNO.mv=INNO_RIG;INNO.wind=null;INNO.stuck=0;n.ownAtk=1;n.cd=2;", "INNO.ph=2;INNO.mv=INNO_RIG;INNO.wind=null;INNO.stuck=0;n.cd=2;")
rep("INNO.ph=3;INNO.wind=null;INNO.mv=null;INNO.ev=4;n.ownAtk=1;n.glass=1;", "INNO.ph=3;INNO.wind=null;INNO.mv=null;INNO.ev=4;n.glass=1;")
rep(" if(INNO.mv){if(innoStep(n,INNO.mv)){INNO.mv=null;if(INNO.ph===3)n.ownAtk=0;n.cd=2;}return;}", " if(INNO.mv){if(innoStep(n,INNO.mv)){INNO.mv=null;n.cd=2;}return;}")
i = s.index(" /* p87: a shot lands 4 ticks after it starts and his next attack comes on that same tick (Scurrius: 4-tick attacks) */")
j = s.index("/* p87: the shot replaces next tick's swing */", i) + len("/* p87: the shot replaces next tick's swing */")
s = s[:i] + (" /* p87: a shot lands 4 ticks after it starts and his next attack comes on that same tick (Scurrius: 4-tick attacks) */\n"
 " if(INNO.wind){if(--INNO.wind.t>0)return;innoShot(n,INNO.wind.k);INNO.wind=null;n.cd=0;}\n"
 " else if(n.cd>0)n.cd--;\n"
 " if(INNO.ph===1){let adj=meleeAdj(n.tx,n.ty,player.tx,player.ty);if(!adj){npcChase(n);adj=meleeAdj(n.tx,n.ty,player.tx,player.ty);}   /* p99: walks in, like npcTick */\n"
 "  if(n.cd>0)return;if(adj){if(Math.random()<.3)innoStomp(n);else innoSwing(n);}\n"
 "  else if(Math.random()<.8)innoStomp(n);return;}   /* out of reach: a stomp from range 8 in 10 ticks it is due, else he keeps walking in */\n"
 " if(n.cd<=0)innoPick(n,now);}") + s[j:]
rep("function innoFree(x,y,n){return x>=8&&x<=34&&y>=4&&y<=30&&!block[y*N+XO+x]&&!(x===player.tx&&y===player.ty)&&!npcs.some(o=>o!==n&&!o.dead&&(o.sc||'world')==='cave'&&o.tx===x&&o.ty===y);}",
    "function innoFree(x,y,n,walk){return x>=8&&x<=34&&y>=4&&y<=30&&!block[y*N+XO+x]&&!(x===player.tx&&y===player.ty)&&!npcs.some(o=>o!==n&&!o.dead&&!(walk&&o.innoClone)&&(o.sc||'world')==='cave'&&o.tx===x&&o.ty===y);}   /* p99: his own copies don't stop his walk to the rack or the middle */")
rep('for(const[a,b]of[[dx,dy],[dx,0],[0,dy]])if((a||b)&&innoFree(n.tx+a,n.ty+b,n)){', 'for(const[a,b]of[[dx,dy],[dx,0],[0,dy]])if((a||b)&&innoFree(n.tx+a,n.ty+b,n,1)){')
open(P, 'w', encoding='utf-8').write(s)
print('p99 ok')
