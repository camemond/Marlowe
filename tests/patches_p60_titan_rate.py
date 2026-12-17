"""p60 (17 Dec 2026, Cam: "we should make titanium about as long to get 1 of as mining rune ore"). OSRS runite rocks: a roll
every 3 ticks with a rune pickaxe, 17/256 at level 85 rising to 19/256 from 97 (oldschool.runescape.wiki/w/Runite_rocks),
so about 45 ticks (27 s) per ore. Titanium copies that: the grinder rolls every 3 ticks, 17/256 at Salvage 40 rising to
19/256 at 52. A node can now carry odds:[low,high,levels] (out of 256) and every:<ticks>; other nodes are unchanged."""
P = 'index.html'; h = open(P, encoding='utf-8').read()
def rep(s, a, b):
    assert s.count(a) == 1, a[:90]; return s.replace(a, b)
h = rep(h, "titan:{skill:'salvage',lvl:40,xp:80,tool:4,verb:'Salvage',loot:[['titan',1]]}};",
        "titan:{skill:'salvage',lvl:40,xp:80,tool:4,verb:'Salvage',loot:[['titan',1]],odds:[17,19,12],every:3}};")
h = rep(h, " if(--a.timer>0)return;a.timer=4;if(freeSlots()<1)", " if(--a.timer>0)return;a.timer=d.every||4;if(freeSlots()<1)")
h = rep(h, " if(Math.random()<Math.min(.85,.35+(lvl(d.skill)-d.lvl)*.03)){let tot=0;",
        " if(Math.random()<(d.odds?(d.odds[0]+Math.min(d.odds[1]-d.odds[0],Math.floor((lvl(d.skill)-d.lvl)*(d.odds[1]-d.odds[0])/d.odds[2])))/256:Math.min(.85,.35+(lvl(d.skill)-d.lvl)*.03))){let tot=0;")
open(P, 'w', encoding='utf-8').write(h); print('p60 ok')
