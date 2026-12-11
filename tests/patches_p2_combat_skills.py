"""Code review batch 2: combat and skills. Run: python3 -I p2_combat_skills.py path/to/index.html"""
import sys
P = sys.argv[1]
s = open(P, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (n, old[:120]); s = s.replace(old, new)

# ---- max level 99 (was 100 at 14.39M XP); levels cached per skill until its XP changes
rep("function lvl(k){let l=1;while(l<100&&xp[k]>=XPT[l+1])l++;return l;}",
    "const MAXLV=99,LVC=Object.create(null);/* level cache: recomputed only when that skill's XP changes */\nfunction lvl(k){const x=xp[k],c=LVC[k];if(c&&c[0]===x)return c[1];let l=1;while(l<MAXLV&&x>=XPT[l+1])l++;LVC[k]=[x,l];return l;}")
rep("(l<100?' Next level at '+XPT[l+1]", "(l<MAXLV?' Next level at '+XPT[l+1]")
rep("f.style.width=(l>=100?100:Math.round(", "f.style.width=(l>=MAXLV?100:Math.round(")

# ---- skills panel and saving: redraw/save at most once per tick or frame instead of on every XP drop or hit
rep("function renderSkills(){", "/* Skills panel and XP saves are batched (code review, Dec 2026): callers mark them, flushUI() does the work once per tick/frame. */\nlet skDirty=0,svDirty=0;function renderSkills(){skDirty=1;}function saveSoon(){svDirty=1;}\nfunction flushUI(){if(skDirty){skDirty=0;renderSkillsNow();}if(svDirty){svDirty=0;save();}}\nfunction renderSkillsNow(){")
rep("if(q)q.n=n;else lvQ.push({k,n});setTimeout(lvPump,60);}\n renderSkills();save();}",
    "if(q)q.n=n;else lvQ.push({k,n});setTimeout(lvPump,60);}\n renderSkills();saveSoon();}")
# flush points: end of every game tick, start of every frame
rep("if(ticks%10===0)save();const n=player.run?2:1;", "if(ticks%10===0)save();guard(flushUI);const n=player.run?2:1;")
rep("function frameBody(now){dlgFrame(now);", "function frameBody(now){flushUI();dlgFrame(now);")

# ---- dead code
rep("dmul=1-Math.min(.6,eqStat('def')*.025),", "")   # pre-0.131 defence formula, never used
rep("return isRanged()&&typeof cstR!=='undefined'&&cstR===2?", "return isRanged()&&cstR===2?")

# ---- hover/left-click verbs: job stations by type in tables (same order as before); drop an unreachable second ho.wi check
rep("function actOf(ho){return ho.lsp?",
    "/* Left-click verbs for job stations, by prop type (a value can be a function of the prop). */\n"
    "const VERB_KITCHEN=Object.assign(Object.create(null),{tub:'Take-fish ',board:'Gut-fish ',fbox:'Box-fish ',kdoor:'Leave '});\n"
    "const VERB_JOBS=Object.assign(Object.create(null),{rpile:'Take-returns ',mbot:'Feed-bottles ',mcan:'Feed-cans ',spile:'Gather-scrap ',stable:'Sort-scrap ',fcrate:'Hand-in ',xdoor:o=>o.to?'Open ':'Leave ',cooler:'Search ',rcrate:'Take-broken ',dshelf:'Shelve ',dbag:'Take-clothes ',sewm:'Mend ',mrack:'Hang-up ',mdrawers:'Take-body ',retort:'Cremate ',urnshelf:'Shelve-urn '});\n"
    "const verbIn=(T,o)=>{const v=T[o.type];return typeof v==='function'?v(o):v;};\n"
    "function actOf(ho){let v;return ho.lsp?")
rep("ho.type==='tub'?'Take-fish ':ho.type==='board'?'Gut-fish ':ho.type==='fbox'?'Box-fish ':ho.type==='kdoor'?'Leave ':ho.kitchen?",
    "(v=verbIn(VERB_KITCHEN,ho))?v:ho.kitchen?")
rep("ho.inst?'Enter ':ho.type==='rpile'?'Take-returns ':ho.type==='mbot'?'Feed-bottles ':ho.type==='mcan'?'Feed-cans ':ho.type==='spile'?'Gather-scrap ':ho.type==='stable'?'Sort-scrap ':ho.type==='fcrate'?'Hand-in ':ho.type==='xdoor'?(ho.to?'Open ':'Leave '):ho.type==='cooler'?'Search ':ho.type==='rcrate'?'Take-broken ':ho.type==='dshelf'?'Shelve ':ho.type==='dbag'?'Take-clothes ':ho.type==='sewm'?'Mend ':ho.type==='mrack'?'Hang-up ':ho.type==='mdrawers'?'Take-body ':ho.type==='retort'?'Cremate ':ho.type==='urnshelf'?'Shelve-urn ':ho.type==='dgrave'?",
    "ho.inst?'Enter ':(v=verbIn(VERB_JOBS,ho))?v:ho.type==='dgrave'?")
rep("(ho.type==='workbench'&&!ho.make&&hasBroken())?'Repair ':ho.wi?'Enter ':ho.type==='stair2'?",
    "(ho.type==='workbench'&&!ho.make&&hasBroken())?'Repair ':ho.type==='stair2'?")

open(P, 'w', encoding='utf-8').write(s); print('patched')
