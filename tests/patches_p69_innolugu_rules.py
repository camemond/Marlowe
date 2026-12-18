"""p69 (18 Dec 2026, Cam: "turn him into scurrius from osrs with around the same hitpoints and the same boss mechanics").
Innocent Lugumamu becomes Innolugu, the endgame boss: OSRS Scurrius (solo) with Cam's changes (innolugu_plan.md). Rules only;
the 3D cave shows the new pieces in a later step.
- Name Innolugu, shown level 100. 500 hitpoints, attacks every 4 ticks. Scurrius's levels: attack 300 (melee roll), defence 60,
  ranged 50, magic 50 (here cybernetics). Max hits: melee 13, cybernetics 8, ranged 7, falling rocks 22.
- Nerve protections (Marlowe's protection prayers): Shield Cybernetics 34, Shield Ranged 37, Shield Melee 40, one at a time, one
  Nerve point every 5 ticks (OSRS's protect prayers). Like OSRS they block all of that kind of attack from enemies.
- Phase 1: melee, chasing you. If you stay out of his reach he shoots instead, with a warning (3 ticks).
- At 80% (OSRS's food pile point, but no healing) he walks to his spot in the north-east of the cave and alternates cybernetics
  and ranged shots, each warned 2 ticks ahead.
- At 30% he stops, takes off his glasses (4 ticks), walks to the middle and fights with all three: melee by default (no warning),
  and a third of his attacks are a warned ranged or cybernetics shot.
- Falling rocks the whole fight: one on your tile and more round it, landing 3 ticks after the warning (8-22 damage); more often
  and more of them in later phases. Shields don't stop them.
- Every so often he calls six flickering copies of himself (Scurrius's giant rats): one hit kills one, max hit 4.
- Drops: the pocket square and tie no longer drop (the items stay so old saves keep theirs). The wig and the spine-like item
  come with their designs.
Leaving the cave or dying resets him."""
P = 'index.html'; h = open(P, encoding='utf-8').read()
def rep(a, b, n=1):
    global h
    assert h.count(a) == n, (h.count(a), a[:90]); h = h.replace(a, b)
# --- name, stats, drops
rep("innocent:{name:'Innocent Lugumamu (level 25)',ex:'Innocent Lugumamu. A sharp grey suit, tinted glasses, and the tallest hair in the county. He does not look surprised to see you.',hp:45,def:21,acc:.48,max:5,speed:5,size:1.15,body:'human',boss:1,respawn:50,cols:['#9a9ca6','#8e909a','#4a2e1e','#8a8a8e'],area:'boss',drops:[['cash',[25,60],1],['energy',[1,2],.5],['psquare',1,.12],['ltie',1,.04]]}});",
    "innocent:{name:'Innolugu (level 100)',ex:'Innolugu. A sharp grey suit, tinted glasses, and the tallest hair in the county. He does not look surprised to see you.',hp:500,def:60,_ar:309*64,aroll:{r:59*64,c:59*64},maxk:{r:7,c:8},max:13,speed:4,size:1.15,body:'human',boss:1,respawn:50,cols:['#9a9ca6','#8e909a','#4a2e1e','#8a8a8e'],area:'boss',drops:[['cash',[25,60],1],['energy',[1,2],.5]]},\n"
    " innoclone:{name:'Innolugu (level 46)',ex:'It flickers. It looks just like him, and it is not really there.',hp:1,def:1,_ar:55*64,max:4,speed:4,size:1.15,body:'human',respawn:1e9,cols:['#9a9ca6','#8e909a','#4a2e1e','#8a8a8e'],area:'boss',drops:[]}});")
rep("psquare:{name:'Pocket square',value:40,ex:\"A patterned pocket square from Innocent Lugumamu's jacket. Still crisp.\"}",
    "psquare:{name:'Pocket square',value:40,ex:\"A patterned pocket square from Innolugu's jacket. Still crisp.\"}")
rep("ltie:{name:\"Lugumamu's tie\"", "ltie:{name:\"Innolugu's tie\"")
rep("if(n.boss)setTimeout(()=>chat('Innocent Lugumamu straightens his tie, steps back into the dark, and is gone. He will be back.','w'),700);}}",
    "if(n.boss)setTimeout(()=>chat('Innolugu straightens his tie, steps back into the dark, and is gone. He will be back.','w'),700);}}")
rep("[25,'Innocent Lugumamu','Boss. Deep in the cave at the south end of Marlowe Park. Level 25.','ltie',1],", "")
rep("[40,'Titanium machete','Made with Fabrication.','machete',1]]},",
    "[40,'Titanium machete','Made with Fabrication.','machete',1],[40,'Innolugu','Boss. Deep in the cave at the south end of Marlowe Park. Level 100. Keep Shield Melee on, watch for his shots, and step off the falling rocks.',null,1]]},")
# --- Nerve protections
rep("['dead','Dead Eye',30,'Ranged accuracy and max hit up.',12,'r']];",
    "['dead','Dead Eye',30,'Ranged accuracy and max hit up.',12,'r'],['scyb','Shield Cybernetics',34,'Blocks cybernetic attacks.',5,'p'],['srng','Shield Ranged',37,'Blocks ranged attacks.',5,'p'],['smel','Shield Melee',40,'Blocks melee attacks.',5,'p']];")
rep("[30,'Dead Eye','Ranged accuracy and max hit up.',null,1]]},",
    "[30,'Dead Eye','Ranged accuracy and max hit up.',null,1],[34,'Shield Cybernetics','Blocks cybernetic attacks. One shield at a time; uses nerve fast.',null,1],[37,'Shield Ranged','Blocks ranged attacks.',null,1],[40,'Shield Melee','Blocks melee attacks.',null,1]]},")
# enemy melee: Shield Melee blocks it
rep("if(n.cd<=0){n.cd=n.speed;n.atk=now;const dmg=n.sure?",
    "if(n.cd<=0){n.cd=n.speed;n.atk=now;const dmg=perk('smel')?0:n.sure?")
# the copies die to any hit
rep("a.cd=Math.max(1,wSpeed()-(rng&&cstR===1?1:0));atkNext=ticks+a.cd;n.hp-=dmg;",
    "a.cd=Math.max(1,wSpeed()-(rng&&cstR===1?1:0));atkNext=ticks+a.cd;if(n.oneHit)dmg=n.hp;n.hp-=dmg;")
# --- the fight
INNO = r"""
/* p69: Innolugu, the endgame boss (OSRS Scurrius solo, Cam's changes; innolugu_plan.md). Phase 1 melee (shots only if you keep away),
   80%: walks to his spot and alternates cybernetics and ranged, 30%: glasses off, to the middle, melee with warned shots.
   Rocks fall all fight; he calls six copies of himself. All in the cave scene; leaving or dying resets him. */
const INNO={ph:1,mv:null,wind:null,alt:0,rock:[],rt:12,ct:20,far:0,ev:0,seq:0,stuck:0},INNO_RIG=[27,13],INNO_MID=[21,16];
function innoN(){return npcs.find(q=>q.type==='innocent');}
function innoClear(){for(let k=npcs.length-1;k>=0;k--)if(npcs[k].innoClone){if(action&&action.npc===npcs[k])action=null;npcs.splice(k,1);}}
function innoReset(){Object.assign(INNO,{ph:1,mv:null,wind:null,alt:0,rock:[],rt:12,ct:20,far:0,ev:0,stuck:0});const n=innoN();if(n){n.ownAtk=0;n.glass=0;}innoClear();}
function innoDmg(dmg){hp=Math.max(0,hp-dmg);const now=performance.now();hits.push({e:player,dmg,t:now});player.hbar=now;renderSkills();if(hp<=0)playerDie();}
function innoShot(n,k){const pm=perk('iron')?.85:perk('thick')?.92:1;let d=Math.random()<hitChance(n.aroll[k],plyDefRoll())*pm?Math.floor(Math.random()*(n.maxk[k]+1)):0;if(perk(k==='r'?'srng':'scyb'))d=0;innoDmg(d);}
function innoFree(x,y,n){return x>=8&&x<=34&&y>=4&&y<=30&&!block[y*N+XO+x]&&!(x===player.tx&&y===player.ty)&&!npcs.some(o=>o!==n&&!o.dead&&(o.sc||'world')==='cave'&&o.tx===x&&o.ty===y);}
function innoStep(n,g){const dx=Math.sign(g[0]-n.tx),dy=Math.sign(g[1]-n.ty);if(!dx&&!dy)return true;
 for(const[a,b]of[[dx,dy],[dx,0],[0,dy]])if((a||b)&&innoFree(n.tx+a,n.ty+b,n)){n.tx+=a;n.ty+=b;if(a)n.face=a;return n.tx===g[0]&&n.ty===g[1];}
 if(++INNO.stuck>6){INNO.stuck=0;return true;}return false;}
function innoClones(n){let c=0;for(let r=1;r<=3&&c<6;r++)for(let dy=-r;dy<=r&&c<6;dy++)for(let dx=-r;dx<=r&&c<6;dx++){if(Math.max(Math.abs(dx),Math.abs(dy))!==r)continue;const x=n.tx+dx,y=n.ty+dy;if(!innoFree(x,y,null)||Math.random()<.35)continue;
  const d=NPCDEF.innoclone;npcs.push(Object.assign({},d,{kind:'npc',type:'innoclone',innoClone:1,oneHit:1,sc:'cave',hpMax:1,hp:1,ar:AREAS.boss,sx:x,sy:y,tx:x,ty:y,px:x,py:y,x:x+.5,y:y+.5,cd:2,target:true,dead:0,dying:0,face:1,h:50,hbar:-1e9,atk:-1e9,walk:0}));c++;}
 if(c)chat('Innolugu touches his glasses. Copies of him step out of the dark.','w');}
function innoRocks(){const k=INNO.ph===1?3:INNO.ph===2?5:7,t=[[player.tx,player.ty]];for(let i=0;i<40&&t.length<=k;i++){const x=player.tx+Math.floor(Math.random()*7)-3,y=player.ty+Math.floor(Math.random()*7)-3;if(!block[y*N+XO+x]&&!t.some(q=>q[0]===x&&q[1]===y))t.push([x,y]);}
 INNO.rock.push({id:++INNO.seq,t:3,tiles:t});}
function innoTick(){const n=innoN();if(!n)return;
 if(scene!=='cave'){if(INNO.ph!==1||INNO.rock.length||npcs.some(q=>q.innoClone)||(!n.dead&&n.hp<n.hpMax)){innoReset();if(!n.dead)n.hp=n.hpMax;n.target=false;n.tx=n.sx;n.ty=n.sy;}return;}
 for(let k=npcs.length-1;k>=0;k--){const q=npcs[k];if(q.innoClone&&q.dead&&performance.now()-q.dying>1600)npcs.splice(k,1);}
 if(n.dead){if(INNO.ph!==1||INNO.rock.length||npcs.some(q=>q.innoClone&&!q.dead)){innoReset();for(const q of npcs)if(q.innoClone&&!q.dead){q.dead=1e9;q.hp=0;q.dying=performance.now();}}return;}
 if(player.dieT)return;
 INNO.rock=INNO.rock.filter(r=>{if(--r.t>0)return true;if(r.tiles.some(q=>q[0]===player.tx&&q[1]===player.ty))innoDmg(8+Math.floor(Math.random()*15));return false;});
 if(!n.target)return;
 if(--INNO.rt<=0){innoRocks();INNO.rt=INNO.ph===1?16:INNO.ph===2?12:8;}
 if(--INNO.ct<=0){INNO.ct=50;if(!npcs.some(q=>q.innoClone&&!q.dead))innoClones(n);}
 const now=performance.now(),adj=orthoAdj(n.tx,n.ty,player.tx,player.ty);
 if(INNO.ph===1&&n.hp<=n.hpMax*.8){INNO.ph=2;INNO.mv=INNO_RIG;INNO.wind=null;INNO.stuck=0;n.ownAtk=1;n.cd=2;chat('Innolugu backs away across the cave.','w');}
 else if(INNO.ph===2&&n.hp<=n.hpMax*.3){INNO.ph=3;INNO.wind=null;INNO.mv=null;INNO.ev=4;n.ownAtk=1;n.glass=1;chat('Innolugu takes off his glasses. His eyes are lit from inside.','w');}
 if(INNO.ev>0){if(--INNO.ev===0){INNO.mv=INNO_MID;INNO.stuck=0;}return;}
 if(INNO.mv){if(innoStep(n,INNO.mv)){INNO.mv=null;if(INNO.ph===3)n.ownAtk=0;n.cd=2;}return;}
 if(INNO.wind){if(--INNO.wind.t<=0){innoShot(n,INNO.wind.k);n.cd=Math.max(1,4-INNO.wind.L);INNO.wind=null;if(INNO.ph!==2)n.ownAtk=0;}return;}   /* attacks stay 4 ticks apart, warning included */
 if(INNO.ph===2){if(n.cd>0)n.cd--;if(n.cd<=0){INNO.wind={k:INNO.alt?'r':'c',t:2,L:2};INNO.alt^=1;n.atk=now;n.face=player.tx<n.tx?-1:1;}return;}
 INNO.far=adj?0:INNO.far+1;
 if((INNO.far>=4&&n.cd<=0)||(INNO.ph===3&&n.cd===1&&Math.random()<1/3)){n.ownAtk=1;INNO.wind={k:Math.random()<.5?'r':'c',t:3,L:3};n.atk=now;n.face=player.tx<n.tx?-1:1;INNO.far=0;}}
"""
rep("function campAlive(){", INNO.lstrip('\n') + "function campAlive(){")
rep("for(const f of[osrTick,npcTick,perkTick,storyTick,ybTick,fenceTick,campTick])guard(f);",
    "for(const f of[osrTick,npcTick,perkTick,storyTick,ybTick,fenceTick,campTick,innoTick])guard(f);")
# --- what the 3D cave gets (shown in the 3D step): phase, warning, glasses, walking; rocks; copies
rep("return {walk:1,foe:n?[n.x-.5,n.y-.5,n.hp,n.hpMax,n.dead?1:0,n.atk,n.face,n.dead?Math.round(now-n.dying):0]:null,me:[hp,lvl('health'),player.punch,player.dieT?1:0],hits:hs};}",
    "return {walk:1,foe:n?[n.x-.5,n.y-.5,n.hp,n.hpMax,n.dead?1:0,n.atk,n.face,n.dead?Math.round(now-n.dying):0]:null,me:[hp,lvl('health'),player.punch,player.dieT?1:0],hits:hs,\n"
    "  boss:n?[INNO.ph,INNO.wind?INNO.wind.k:'',INNO.wind?INNO.wind.t:0,n.glass?1:0,INNO.mv?1:0,INNO.ev]:null,rocks:INNO.rock.map(r=>[r.id,r.t,r.tiles]),\n"
    "  copies:npcs.filter(q=>q.innoClone).map(q=>[q.x-.5,q.y-.5,q.dead?1:0,q.atk,q.face,q.dead?Math.round(now-q.dying):0])};}")
open(P, 'w', encoding='utf-8').write(h); print('p69 rules ok')
