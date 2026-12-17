"""p48 (17 Dec 2026, Cam): "make it so when a player disposes of evidence that the action continues until their
inventory no longer contains evidence. This should be at the same rate bones are consumed when used on an altar in
osrs. this should be the same for any method of disposing of evidence".

Every way of getting rid of evidence goes through ditch() (the inventory Ditch option, Use on a dumpster / trash can /
fire / the canal, a fishing spot in 3D), so the change is made there: the first piece goes at once, then one more
every 4 ticks (2.4 s: OSRS bones used once on an altar and left to carry on; the OSRS wiki's 1,070 bones an hour
without re-clicking fits 4 ticks plus banking) until no evidence is left. Moving, or starting something else, stops it.
"""
import sys
P=sys.argv[1] if len(sys.argv)>1 else 'index.html'
h=open(P,encoding='utf-8').read()
def rep(a,b):
    global h
    n=h.count(a);assert n==1,(n,a[:90]);h=h.replace(a,b)
rep("function ditch(i,where){const s=inv[i];if(!s||!ITEMS[s.id].ev)return;const w=where||nearDitch();if(!w){chat('Find somewhere to get rid of this: the canal, a dumpster, a trash can or a fire.');return;}inv[i]=null;if(s.id==='srag')storyRag(w);else chat('You get rid of the '+ITEMS[s.id].name.toLowerCase()+(DITCHMSG[w]||'.'));addXp('nerve',ITEMS[s.id].ev);renderInv();save();}",
    "function ditch(i,where){const s=inv[i];if(!s||!ITEMS[s.id].ev)return;const w=where||nearDitch();if(!w){chat('Find somewhere to get rid of this: the canal, a dumpster, a trash can or a fire.');return;}ditchOne(i,w);\n"
    " /* p48 (Cam): keep going, one piece every 4 ticks (OSRS bones on an altar), until no evidence is left */\n"
    " if(inv.some(x=>x&&ITEMS[x.id].ev))action={type:'ditch',w,timer:4,at:[player.tx,player.ty,scene]};}\n"
    "function ditchOne(i,w){const s=inv[i];inv[i]=null;if(s.id==='srag')storyRag(w);else chat('You get rid of the '+ITEMS[s.id].name.toLowerCase()+(DITCHMSG[w]||'.'));addXp('nerve',ITEMS[s.id].ev);renderInv();save();}\n"
    "function ditchTick(){const a=action;if(player.path.length||player.tx!==a.at[0]||player.ty!==a.at[1]||scene!==a.at[2]){action=null;return;}   /* moving stops it */\n"
    " if(--a.timer>0)return;a.timer=4;const k=inv.findIndex(x=>x&&ITEMS[x.id].ev);if(k<0){action=null;return;}ditchOne(k,a.w);\n"
    " if(!inv.some(x=>x&&ITEMS[x.id].ev))action=null;}")
rep("const ACT_TICK=Object.assign(Object.create(null),{fish:()=>fishTick(),",
    "const ACT_TICK=Object.assign(Object.create(null),{ditch:()=>ditchTick(),fish:()=>fishTick(),")
open(P,'w',encoding='utf-8').write(h);print('p48 ok')
