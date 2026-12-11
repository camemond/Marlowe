"""Code review batch 1: saves and ticks. Run: python3 -I p1_save_tick.py path/to/index.html"""
import sys
P = sys.argv[1]
s = open(P, encoding='utf-8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    assert n == count, (n, old[:120])
    s = s.replace(old, new)

# ---- dead value: grantCook (saved as g20, never read) and g20c / g20b / grant20b
rep("let job=null,grantCook=false,kTut=false;", "let job=null,kTut=false;")
rep("let loadingBackup=false;let grant20b=false;", "let loadingBackup=false;")

# ---- one table of simple saved values, used by save() and load()
TABLE = r"""/* Saved values (code review, Dec 2026): one entry per simple value, read by save() and written back by load().
   [key in the save file, read the value, write it back from the file (v is undefined when the key is missing)].
   Add new simple values here so save and load can never get out of step. */
const SAVED=[
 ['tut',()=>tutDone,v=>tutDone=!!v],['kt',()=>kTut,v=>kTut=!!v],
 ['ch',()=>chapDay,v=>chapDay=typeof v==='string'?v:''],['chd',()=>churchDay,v=>churchDay=typeof v==='string'?v:''],
 ['kj',()=>kjob,v=>kjob=!!v],['mj',()=>mjob,v=>mjob=!!v],['gj',()=>gjob,v=>gjob=!!v],['sj',()=>sjob,v=>sjob=!!v],['fj',()=>fjob,v=>fjob=!!v],['cj',()=>cjob,v=>cjob=!!v],
 ['crd',()=>cremDone,v=>cremDone=Number.isFinite(v)?Math.max(0,Math.floor(v)):0],
 ['mcc',()=>mcarry,v=>mcarry=Number.isFinite(v)?Math.max(0,Math.min(2,Math.floor(v))):0],
 ['gd',()=>gdone,v=>gdone=Number.isFinite(v)?Math.max(0,Math.floor(v)):0],
 ['gp',()=>gplot,v=>gplot=Number.isInteger(v)&&v>=0&&v<5?v:-1],
 ['gg',()=>gdig,v=>gdig=Number.isInteger(v)?Math.max(0,Math.min(3,v)):0],
 ['gpy',()=>gpay,v=>gpay=Number.isInteger(v)?Math.max(0,Math.min(2,v)):0],
 ['fc',()=>fcarry,v=>fcarry=v===1?1:0],['cc',()=>ccarry,v=>ccarry=v===1?1:0],['rc',()=>rcarry,v=>rcarry=v===1?1:0],
 ['cm',()=>cstM,v=>{if(Number.isInteger(v))cstM=Math.max(0,Math.min(2,v));}],['cr',()=>cstR,v=>{if(Number.isInteger(v))cstR=Math.max(0,Math.min(2,v));}],
 ['wg',()=>glovesGiven,v=>glovesGiven=v?1:0],
 ['ld',()=>[...LDONE],v=>{if(Array.isArray(v))for(const id of v)if(typeof id==='string'&&LARC[id])LDONE.add(id);}]];/* ld: Old Sable Road houses already been through (was lost on reload before) */
function saveFields(){const o={};for(const[k,g]of SAVED)o[k]=g();return o;}
function loadFields(d){for(const[k,,set]of SAVED)set(d?d[k]:undefined);}
"""
rep("function save(){if(loadingBackup)return;", TABLE + "function save(){if(loadingBackup)return;")

rep("JSON.stringify({tut:tutDone,kt:kTut,g20:grantCook,job,", "JSON.stringify({...saveFields(),job,")
rep("bank,equip,xp,hp,nv,ch:chapDay,chd:churchDay,look,lf:lookFree,story,kj:kjob,cm:cstM,cr:cstR,mj:mjob,crd:cremDone,mcc:mcarry,gj:gjob,gd:gdone,gp:gplot,gg:gdig,gpy:gpay,sj:sjob,fj:fjob,cj:cjob,fc:fcarry,cc:ccarry,g20c:1,g20b:grant20b,rc:rcarry,pet:",
    "bank,equip,xp,hp,nv,look,lf:lookFree,story,pet:")
# floor: the Calloway second floor (Lou's) was lost on reload
rep("pgr:1,wg:glovesGiven,x:scene==='world'?player.tx:", "pgr:1,fl:scene==='world'&&player.fl?1:0,x:scene==='world'?player.tx:")

# ---- load: simple values from the table
rep("if(d&&Number.isInteger(d.cm))cstM=Math.max(0,Math.min(2,d.cm));if(d&&Number.isInteger(d.cr))cstR=Math.max(0,Math.min(2,d.cr));", "")
rep("renderJob();kTut=!!(d&&d.kt);chapDay=d&&typeof d.ch==='string'?d.ch:'';churchDay=d&&typeof d.chd==='string'?d.chd:'';look=validLook(d&&d.look);kjob=!!(d&&d.kj);mjob=!!(d&&d.mj);cremDone=d&&Number.isFinite(d.crd)?Math.max(0,Math.floor(d.crd)):0;mcarry=d&&Number.isFinite(d.mcc)?Math.max(0,Math.min(2,Math.floor(d.mcc))):0;gjob=!!(d&&d.gj);gdone=d&&Number.isFinite(d.gd)?Math.max(0,Math.floor(d.gd)):0;gplot=d&&Number.isInteger(d.gp)&&d.gp>=0&&d.gp<5?d.gp:-1;gdig=d&&Number.isInteger(d.gg)?Math.max(0,Math.min(3,d.gg)):0;gpay=d&&Number.isInteger(d.gpy)?Math.max(0,Math.min(2,d.gpy)):0;if(gjob&&gplot<0)gPick();",
    "renderJob();loadFields(d);look=validLook(d&&d.look);if(gjob&&gplot<0)gPick();")
rep("sjob=!!(d&&d.sj);fjob=!!(d&&d.fj);cjob=!!(d&&d.cj);fcarry=d&&d.fc===1?1:0;ccarry=d&&d.cc===1?1:0;rcarry=d&&d.rc===1?1:0;", "")
rep("tutDone=!!(d&&d.tut);grantCook=!!(d&&d.g20);grantCook=true;", "")
rep(" glovesGiven=d&&d.wg?1:0;if(d&&d.tut&&!glovesGiven)", " if(d&&d.tut&&!glovesGiven)")
# position, including the upstairs floor
rep("if(Number.isInteger(d.x)&&Number.isInteger(d.y)&&d.x>=XL&&d.y>=0&&d.x<XR&&d.y<N&&!block[d.y*N+XO+d.x]){player.tx=d.x;player.ty=d.y;player.x=d.x+.5;player.y=d.y+.5;player.route=[[player.x,player.y]];}",
    "if(Number.isInteger(d.x)&&Number.isInteger(d.y)&&d.x>=XL&&d.y>=0&&d.x<XR&&d.y<N){const i=d.y*N+XO+d.x,up=d.fl===1&&!BL1[i];if(up||!block[i]){player.tx=d.x;player.ty=d.y;player.x=d.x+.5;player.y=d.y+.5;player.route=[[player.x,player.y]];player.fl=up?1:0;}}")
rep(" if(scene==='world'&&block[player.ty*N+XO+player.tx]){let done=0;", " if(scene==='world'&&!player.fl&&block[player.ty*N+XO+player.tx]){let done=0;")

# ---- label the old-save conversions
rep("if(d&&d.mv===2&&Number.isFinite(d.x)", "/* conversion: 0.114/0.115 positions */if(d&&d.mv===2&&Number.isFinite(d.x)")
rep("if(d&&d.xp&&Number.isFinite(d.xp.melee)&&!Number.isFinite(d.xp.attack))", "/* conversion 0.131: Melee split */if(d&&d.xp&&Number.isFinite(d.xp.melee)&&!Number.isFinite(d.xp.attack))")
rep("if(d&&d.equip&&d.equip.hands&&d.equip.hands.id==='wraps')", "/* conversion 0.131: wraps are a weapon */if(d&&d.equip&&d.equip.hands&&d.equip.hands.id==='wraps')")
rep(" {for(let k=0;k<inv.length;k++)if(inv[k]&&inv[k].id==='rhelm')", " /* conversions 0.121-0.132: riot helmet removed, lockpick set, yard keys, fence padlock XP */{for(let k=0;k<inv.length;k++)if(inv[k]&&inv[k].id==='rhelm')")

# ---- game tick: one failing system no longer stops the tick; action lookup table
OLD_TICK = "function gameTick(){ticks++;if(eatCd>0)eatCd--;if(drinkCd>0)drinkCd--;while(invQ.length){try{invQ.shift()();}catch(e){console.error(e);}}roadTick();if(action&&action.type&&action.type[0]==='k'&&action.type!=='kitchen')kTick();if(action&&action.type==='fish')fishTick();else if(action&&action.type==='cook')cookTick();else if(action&&action.type==='fight')fightTick();else if(action&&action.type==='gather')gatherTick();else if(action&&action.type==='make')makeTick();else if(action&&action.type==='approach')approachTick();else if(action&&action.type==='lsearch')larcTick();else if(action&&action.type==='lpick')lpickTick();else if(action&&action.type==='lsrch')lsrchTick();osrTick();npcTick();perkTick();storyTick();ybTick();fenceTick();campTick();for(const o of objs)if(o.dep>0)o.dep--;if(ticks%100===0&&hp<lvl('health')){hp++;renderSkills();}if(interact&&!player.path.length)doInteract();if(ticks%50===0)restock();if(ticks%10===0)save();"
NEW_TICK = r"""/* Errors (code review, Dec 2026): an error in one game system is logged (console + bug reports) and the rest keeps running.
   Before this, one error stopped the animation loop and the game froze until reload. */
function logErr(where,e){console.error(e);try{ERRLOG.push(where+': '+(e&&e.message||e));if(ERRLOG.length>8)ERRLOG.shift();}catch(_){}}
function guard(f){try{f();}catch(e){logErr('tick',e);}}
/* The skill or job the player is doing, by action.type ('k...' kitchen steps are handled by kTick first). */
const ACT_TICK=Object.assign(Object.create(null),{fish:()=>fishTick(),cook:()=>cookTick(),fight:()=>fightTick(),gather:()=>gatherTick(),make:()=>makeTick(),approach:()=>approachTick(),lsearch:()=>larcTick(),lpick:()=>lpickTick(),lsrch:()=>lsrchTick()});
function gameTick(){ticks++;if(eatCd>0)eatCd--;if(drinkCd>0)drinkCd--;while(invQ.length)guard(invQ.shift());guard(roadTick);
 guard(()=>{if(action&&action.type&&action.type[0]==='k'&&action.type!=='kitchen')kTick();});
 guard(()=>{const f=action&&ACT_TICK[action.type];if(f)f();});
 for(const f of[osrTick,npcTick,perkTick,storyTick,ybTick,fenceTick,campTick])guard(f);
 for(const o of objs)if(o.dep>0)o.dep--;if(ticks%100===0&&hp<lvl('health')){hp++;renderSkills();}if(interact&&!player.path.length)guard(doInteract);if(ticks%50===0)guard(restock);if(ticks%10===0)save();"""
rep(OLD_TICK, NEW_TICK)

# background clock: use the same logging
rep("while(tickAcc>=TICK&&n<600){tickAcc-=TICK;try{gameTick();}catch(e){console.error(e);}n++;}", "while(tickAcc>=TICK&&n<600){tickAcc-=TICK;try{gameTick();}catch(e){logErr('tick',e);}n++;}")

# ---- frame: always ask for the next frame, even after an error
rep("function frame(now){dlgFrame(now);", "function frame(now){try{frameBody(now);}catch(e){if(!frame.err||now-frame.err>5000){frame.err=now;logErr('frame',e);}}requestAnimationFrame(frame);}\nfunction frameBody(now){dlgFrame(now);")
rep("drawMini();requestAnimationFrame(frame);}", "drawMini();}")

# ---- save when the page is hidden or closed (phones close tabs without warning)
rep("document.addEventListener('visibilitychange',()=>{if(document.hidden)bgLast=performance.now();", "addEventListener('pagehide',()=>save());\n document.addEventListener('visibilitychange',()=>{if(document.hidden){bgLast=performance.now();save();}")

open(P, 'w', encoding='utf-8').write(s)
print('patched')
