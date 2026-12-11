"""Code review batch 4: one table-driven job system. Run: python3 -I p4_jobs.py index.html
Replaces kTick + jobTick + jobTick2 (three copies of the same take / work / hand-in pattern) with JOBT and jobStep,
and the six 'one per N' counters with payN. Behaviour must match tests/jobs_baseline.txt exactly."""
import sys, re
P = sys.argv[1]
s = open(P, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (n, old[:120]); s = s.replace(old, new)
def body(name):
    i = s.index('function ' + name + '('); k = s.index('{', i); d = 0
    for j in range(k, len(s)):
        if s[j] == '{': d += 1
        elif s[j] == '}':
            d -= 1
            if d == 0: return s[i:j + 1]

old_k, old_j1, old_j2 = body('kTick'), body('jobTick'), body('jobTick2')
# sanity: the exact texts this patch was written against
assert old_k.startswith("function kTick(){const a=action,o=a.o;if(!nearRectAt(o,player.tx,player.ty))") and "boxFill=(boxFill+n)%60" in old_k
assert "if(t==='kssort'){a.timer=4;removeItem('jscrap',1);addXp('salvage',24);" in old_j1
assert "if(t==='kmtake'||t==='kmburn'){if(!a.started){a.started=true;a.timer=t==='kmtake'?3:8;chat(a.msg);}" in old_j2

NEW = r"""/* ---------- Jobs (code review, Dec 2026) ----------
   Every job is the same loop: take items until your arms are full, work them one at a time for XP,
   then hand them in. Take and work steps are rows in JOBT; jobStep runs them. Hand-ins pay one token
   per N pieces through payN (the leftover is kept in that job's carry counter and saved).
   take: item id or function giving one; full/fullStart: chat lines when the pack fills / is already full.
   work: use (item id), make (item id or function of the used id), xp [skill, amount], after() extra effects,
   none: chat when there is nothing to work, done: chat when the last one is worked, save: save when done. */
const payN=(carry,n,every)=>[Math.floor((carry+n)/every),(carry+n)%every];
const JOBT=Object.assign(Object.create(null),{
 kgrab:{take:'wfish',fullStart:'Your hands are full.',full:'Your hands are full. Take them to the cutting board.',quiet:1},
 krpick:{take:()=>Math.random()<.5?'rbottle':'rcan',fullStart:'Your arms are full.',full:'Your arms are full. Feed the machines.'},
 kspick:{take:'jscrap',fullStart:'Your arms are full.',full:'Your arms are full. Take the scrap back to Manny.'},
 kfpick:{take:()=>BROKEN[Math.floor(Math.random()*3)],fullStart:'Your arms are full.',full:'Your arms are full. Take them to the repair bench.'},
 kcpick:{take:'tcloth',fullStart:'Your arms are full.',full:'Your arms are full. Take them to the sewing table.'},
 kgut:{use:'wfish',make:'gfish',xp:['cooking',16],none:'You have no fish to gut. Grab some from the tub.',done:'You have gutted every fish. Box them up.',quiet:1},
 krbot:{use:'rbottle',xp:['scav',22],after:()=>{fenceJob(4);const[p,c]=payN(rcarry,1,2);rcarry=c;if(p)addItem('kslip',p);},none:'You have no bottles. Grab some from the pile.',done:'The machine takes the last bottle.',save:1},
 krcan:{use:'rcan',xp:['scav',22],after:()=>{fenceJob(4);const[p,c]=payN(rcarry,1,2);rcarry=c;if(p)addItem('kslip',p);},none:'You have no cans. Grab some from the pile.',done:'The machine takes the last can.',save:1},
 kssort:{use:'jscrap',xp:['salvage',24],after:()=>{if(Math.random()<.25){let r=Math.random()*100,f=FINDS[0][0];for(const[id,w]of FINDS){if(r<w){f=id;break;}r-=w;}addItem(f,1);chat('You find '+(ITEMS[f].name.match(/^[aeiou]/i)?'an ':'a ')+ITEMS[f].name.toLowerCase()+' in the scrap.');}},none:'You have no scrap to sort. Fill your arms at the scrap yard.',done:'You have sorted all your scrap.',save:1},
 kffix:{use:()=>BROKEN.find(b=>countItem(b)),make:id=>FIXOF[id],xp:['fab',17],has:()=>hasBroken(),none:'You have nothing to repair.',done:'Everything works again. Put it on the repaired shelf.',save:1},
 kcsew:{use:'tcloth',make:'mcloth',xp:['craft',17],none:'You have nothing to mend.',done:'Everything is mended. Hang it on the mended rack.',save:1},
 kbox:{handin:()=>{const n=countItem('gfish');removeItem('gfish',n);if(n)fenceJob(2);boxFill=(boxFill+n)%60;addXp('cooking',n*3);const[sl,c]=payN(slipCarry,n,2);slipCarry=c;if(sl){if(!countItem('slip')&&freeSlots()<1)slipCarry+=sl*2;else{addItem('slip',sl);chat('You box '+n+' fish. Mr. Wen leaves '+sl+' order slips on the counter.');}}else chat('You box '+n+' fish.');renderInv();save();},need:'gfish',none:'You have no gutted fish to box.'}});
function jobStep(a){const J=JOBT[a.type];if(!J)return false;const val=v=>typeof v==='function'?v():v,has=()=>J.has?J.has():countItem(val(J.use))>0;
 if(!a.started){a.started=true;
  if(J.take&&freeSlots()<1){chat(J.fullStart);action=null;return true;}
  if(J.use&&!has()){chat(J.none);action=null;return true;}
  if(J.need&&!countItem(J.need)){chat(J.none);action=null;return true;}
  chat(a.msg);}
 if(--a.timer>0)return true;
 if(J.handin){J.handin();action=null;return true;}
 if(!J.quiet)player.punch=performance.now();
 if(J.take){a.timer=2;addItem(val(J.take),1);renderInv();if(freeSlots()<1){chat(J.full);action=null;}return true;}
 a.timer=4;const id=val(J.use);removeItem(id,1);if(J.make)addItem(typeof J.make==='function'?J.make(id):J.make,1);addXp(J.xp[0],J.xp[1]);if(J.after)J.after();renderInv();
 if(!has()){chat(J.done);action=null;if(J.save)save();}return true;}
/* Morgue steps keep their own timing: 3 ticks to take a body, 8 to cremate. */
function morgueTick(a){const t=a.type;if(t!=='kmtake'&&t!=='kmburn')return false;if(!a.started){a.started=true;a.timer=t==='kmtake'?3:8;chat(a.msg);}if(--a.timer>0){if(a.timer%2)player.punch=performance.now();return true;}
 if(t==='kmtake'){addItem('body',1);chat('You lift the body onto your shoulder.');}else{removeItem('body',1);addItem('urn',1);addXp('nerve',35);chat('The retort roars, then dies down. You sweep the ashes into an urn.');}renderInv();action=null;return true;}
function kTick(){const a=action,o=a.o;if(!nearRectAt(o,player.tx,player.ty)){const p=bfsTo(player.tx,player.ty,(x,y)=>nearRectAt(o,x,y));if(!p){action=null;return;}player.path=p;return;}player.path=[];
 if(graveTick(a)||morgueTick(a)||jobStep(a))return;
 if(!a.started){a.started=true;chat(a.msg);}--a.timer;}"""

# the old kTick fallback for unknown 'k' types: chat the message once and count down (kept identical)
assert old_k.endswith("renderInv();save();action=null;}}")
rep(old_k, NEW)
rep(old_j1 + "\n", "")
rep(old_j2 + "\n", "")

# hand-ins: same 'one per N' maths through payN
rep("fenceJob(16);addXp('fab',n*3);const tot=fcarry+n,tk=Math.floor(tot/2);fcarry=tot%2;",
    "fenceJob(16);addXp('fab',n*3);const[tk,fc2]=payN(fcarry,n,2);fcarry=fc2;")
rep("fenceJob(32);addXp('craft',n*3);const tot=ccarry+n,tg=Math.floor(tot/2);ccarry=tot%2;",
    "fenceJob(32);addXp('craft',n*3);const[tg,cc2]=payN(ccarry,n,2);ccarry=cc2;")
rep("removeItem('urn',1);addXp('nerve',10);cremDone++;mcarry++;renderInv();if(mcarry>=3){mcarry=0;addItem('cash',12);",
    "removeItem('urn',1);addXp('nerve',10);cremDone++;const[mp,mc2]=payN(mcarry,1,3);mcarry=mc2;renderInv();if(mp){addItem('cash',12);")
rep("if(gjob&&gdig>=3){gdone++;gpay++;gmound[gplot]=performance.now()+180000;let m='Walt looks down the hole. '+pickLine([\"'Square enough.'\",\"'That'll do.'\",\"'Good corners.'\"]);if(gpay>=3){gpay=0;addItem('cash',8);",
    "if(gjob&&gdig>=3){gdone++;const[gp2,gc2]=payN(gpay,1,3);gpay=gc2;gmound[gplot]=performance.now()+180000;let m='Walt looks down the hole. '+pickLine([\"'Square enough.'\",\"'That'll do.'\",\"'Good corners.'\"]);if(gp2){addItem('cash',8);")

open(P, 'w', encoding='utf-8').write(s); print('patched')
