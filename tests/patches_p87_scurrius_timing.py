"""p87: Innolugu's boulders and rack attacks on Scurrius's timings (Cam: "make it the same time as the boulders at osrs. same
as the rack attacks, same attack speed as scurrius' mage and range attacks").
Sources (no official numbers exist): OSRS wiki infobox, attack speed 4 ticks; a private-server project's live captures
(github.com/RSPSApp/tsps issue 828, PR 1404): rubble hits 9 ticks after the stomp, the shadow shows 2 ticks after it (7 before
the hit), the falling graphic moves for the last ~3 ticks; ranged and magic land 4 ticks after the cast.
Rules: boulders land 7 ticks after the shadows (was 3). Rack shots land 4 ticks after he starts (was 2 at the rack, 3 elsewhere),
and his next attack can come on the tick a shot lands, so attacks stay 4 ticks apart: at the rack the next shot starts at
once; elsewhere he swings if you're beside him (innoSwing) or may start another shot. The phase-3 "swap a swing for a shot"
now waits for the swing's tick (INNO.pre) instead of coming a tick early. Each shot has an id (INNO.cid, boss[6]) so the page
restarts the rack glow for back-to-back shots of the same kind.
Page: the boulder is seen falling for the last 1.8 s (RK.FALL, was .55).
python3 tests/patches_p87_scurrius_timing.py, then python3 3d-test/build.py"""
import os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
def rep(p, pairs):
    s = open(p, encoding='utf-8').read()
    for a, b in pairs:
        n = s.count(a); assert n == 1, (p, n, a[:90]); s = s.replace(a, b)
    open(p, 'w', encoding='utf-8').write(s)
rep('index.html', [
 ("INNO.rock.push({id:++INNO.seq,t:3,tiles:t});}",
  "INNO.rock.push({id:++INNO.seq,t:7,tiles:t});}   /* p87: Scurrius's rubble lands 7 ticks after its shadows */"),
 ("const INNO={ph:1,mv:null,wind:null,alt:0,rock:[],rt:12,ct:20,far:0,ev:0,seq:0,stuck:0},",
  "const INNO={ph:1,mv:null,wind:null,alt:0,rock:[],rt:12,ct:20,far:0,ev:0,seq:0,stuck:0,pre:0,cid:0},"),
 ("function innoShot(n,k){",
  "/* p87: his swing, for the tick a rack shot lands (npcTick has already passed him by then) */\nfunction innoSwing(n){const pm=perk('iron')?.85:perk('thick')?.92:1;n.cd=n.speed;n.atk=performance.now();innoDmg(perk('smel')?0:Math.random()<npcHitChance(n)*pm?Math.floor(Math.random()*(n.max+1)):0);}\nconst innoCast=(n,now)=>{INNO.wind={k:Math.random()<.5?'r':'c',t:4,L:4,id:++INNO.cid};n.atk=now;n.face=player.tx<n.tx?-1:1;};   /* p87: lands 4 ticks after he starts, like Scurrius's ranged and magic */\nfunction innoShot(n,k){"),
 ("Object.assign(INNO,{ph:1,mv:null,wind:null,alt:0,rock:[],rt:12,ct:20,far:0,ev:0,stuck:0});",
  "Object.assign(INNO,{ph:1,mv:null,wind:null,alt:0,rock:[],rt:12,ct:20,far:0,ev:0,stuck:0,pre:0});"),
 (" if(INNO.wind){if(--INNO.wind.t<=0){innoShot(n,INNO.wind.k);n.cd=Math.max(1,4-INNO.wind.L);INNO.wind=null;if(INNO.ph!==2)n.ownAtk=0;}return;}   /* attacks stay 4 ticks apart, warning included */\n"
  " if(INNO.ph===2){if(n.cd>0)n.cd--;if(n.cd<=0){INNO.wind={k:Math.random()<.5?'r':'c',t:2,L:2};   /* p83: a random pick, not alternating (Cam) */n.atk=now;n.face=player.tx<n.tx?-1:1;}return;}\n"
  " INNO.far=adj?0:INNO.far+1;\n"
  " if((INNO.far>=4&&n.cd<=0)||(INNO.ph===3&&n.cd===1&&Math.random()<1/3)){n.ownAtk=1;INNO.wind={k:Math.random()<.5?'r':'c',t:3,L:3};n.atk=now;n.face=player.tx<n.tx?-1:1;INNO.far=0;}}",
  " /* p87: a shot lands 4 ticks after it starts and his next attack comes on that same tick (Scurrius: 4-tick attacks) */\n"
  " if(INNO.wind){if(--INNO.wind.t>0)return;innoShot(n,INNO.wind.k);INNO.wind=null;n.cd=0;\n"
  "  if(INNO.ph===2){innoCast(n,now);return;}   /* p83: a random pick, not alternating (Cam) */\n"
  "  n.ownAtk=0;if(adj){innoSwing(n);return;}}\n"
  " if(INNO.ph===2){if(n.cd>0)n.cd--;if(n.cd<=0)innoCast(n,now);return;}\n"
  " INNO.far=adj?0:INNO.far+1;\n"
  " if(INNO.pre||(INNO.far>=4&&n.cd<=0)){INNO.pre=0;n.ownAtk=1;innoCast(n,now);INNO.far=0;}\n"
  " else if(INNO.ph===3&&n.cd===1&&Math.random()<1/3){INNO.pre=1;n.ownAtk=1;}}   /* p87: the shot replaces next tick's swing */"),
 ("return {boss:n?[INNO.ph,INNO.wind?INNO.wind.k:'',INNO.wind?INNO.wind.t:0,n.glass?1:0,INNO.mv?1:0,INNO.ev]:null,",
  "return {boss:n?[INNO.ph,INNO.wind?INNO.wind.k:'',INNO.wind?INNO.wind.t:0,n.glass?1:0,INNO.mv?1:0,INNO.ev,INNO.wind?INNO.wind.id:0]:null,"),
])
rep('3d-test/template.html', [
 ("const RK={live:new Map(),fx:[],geo:null,frag:[],mats:null,sh:null,dust:null,TICK:.6,FALL:.55,H:6};",
  "const RK={live:new Map(),fx:[],geo:null,frag:[],mats:null,sh:null,dust:null,TICK:.6,FALL:1.8,H:6};   /* p87: seen falling for the last 3 ticks, like Scurrius's rubble */"),
 ("if(k&&k!==RF.wk&&CV.rack&&CV.rack!==1)rfStart(k,(b[2]||2)*TICK/1000);RF.wk=k;",
  "const wk=k&&k+(b[6]||'');if(wk&&wk!==RF.wk&&CV.rack&&CV.rack!==1)rfStart(k,(b[2]||2)*TICK/1000);RF.wk=wk;   /* p87: b[6] = the shot's id, so back-to-back shots restart */"),
])
print('p87 ok')
