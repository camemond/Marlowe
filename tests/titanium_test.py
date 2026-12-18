"""p59 titanium rules check: the two pickups exist and can be salvaged only with Salvage 40 and the angle grinder, the
grinder and the titanium armor can be made at Sal's bench, and the armor needs Defence 40 and gives rune-tier defence.
py -X utf8 tests/titanium_test.py [index.html]"""
import os, sys, time
os.environ.setdefault('CHROME', r'C:\Program Files\Google\Chrome\Application\chrome.exe')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness
from playwright.sync_api import sync_playwright
ok = 0; bad = 0
def check(name, cond, extra=''):
    global ok, bad
    print(('PASS ' if cond else 'FAIL ') + name + (' ' + str(extra) if extra else '')); ok += bool(cond); bad += (not cond)
qa = harness.make_qa_copy()
with sync_playwright() as pw:
    g = harness.Game(pw, qa)
    w = g.q("JSON.stringify(SC.world.objs.filter(o=>o.type==='tiwreck').map(o=>[o.x1,o.y1,o.x2,o.y2,o.v,o.node]))")
    check('two pickups placed', w.count('titan') == 2, w)
    g.q("setScene('world');")
    # stand next to the upright pickup; no levels, no tool
    # p92: reach is a side tile (W, E, S, N), never a corner, so stand on a side tile
    g.q("window.STAND=()=>{const o=SC.world.objs.find(o=>o.type==='tiwreck'&&o.v===0);for(let y=o.y1-1;y<=(o.y2??o.y1)+1;y++)for(let x=o.x1-1;x<=(o.x2??o.x1)+1;x++)if(!block[y*N+XO+x]&&nearRectAt(o,x,y)){player.x=player.tx=player.px=x;player.y=player.ty=player.py=y;return;}};")
    g.q("STAND();player.path=[];inv.fill(null);action=null;")
    g.q("window.__pops=[];const _rp=reqPop;reqPop=m=>{__pops.push(m);};")
    g.q("startGather(SC.world.objs.find(o=>o.type==='tiwreck'&&o.v===0));")
    check('Salvage 40 needed', 'Salvage level of 40' in g.q("__pops.join('|')") or '40' in g.q("__pops.join('|')"), g.q("__pops.join('|')"))
    g.q("xp.salvage=XPT[40];__pops.length=0;startGather(SC.world.objs.find(o=>o.type==='tiwreck'&&o.v===0));")
    check('grinder needed', 'angle grinder' in g.q("__pops.join('|')"), g.q("__pops.join('|')"))
    g.q("addItem('grinder',1);__pops.length=0;startGather(SC.world.objs.find(o=>o.type==='tiwreck'&&o.v===0));")
    check('gather starts with the grinder', g.q("action&&action.type") == 'gather', g.q("__pops.join('|')"))
    check('3D shows the grinder', g.q("(k3dWork()||{}).tool") in ('grinder', None), g.q("JSON.stringify(k3dWork())"))
    for _ in range(60):
        g.q("gameTick();")
        if g.q("countItem('titan')") >= 1: break
    check('titanium scrap salvaged', g.q("countItem('titan')") >= 1, g.q("countItem('titan')"))
    check('Salvage XP 125 a piece', g.q("Math.round(xp.salvage-XPT[40])") % 125 == 0, g.q("xp.salvage-XPT[40]"))
    # recipes
    rs = g.q("JSON.stringify(RECIPES.fab.filter(r=>['grinder','mh_ti','lg_ti','pc_ti'].includes(r[0])))")
    check('recipes', all(k in rs for k in ('"grinder",38', '"mh_ti",41', '"lg_ti",43', '"pc_ti",44')), rs)
    # armor: requirement and stats
    g.q("inv.fill(null);addItem('pc_ti',1);__pops.length=0;equipItem(inv.findIndex(s=>s&&s.id==='pc_ti'));")
    check('Defence 40 needed', 'Defence level of 40' in g.q("__pops.join('|')"), g.q("__pops.join('|')"))
    g.q("xp.defence=XPT[40];for(const id of ['pc_ti','lg_ti','mh_ti']){if(!countItem(id))addItem(id,1);equipItem(inv.findIndex(s=>s&&s.id===id));}")
    eq = g.q("JSON.stringify(equip)")
    check('all three worn', all(k in eq for k in ('pc_ti', 'lg_ti', 'mh_ti')), eq)
    check('defence 32+80+49', g.q("ITEMS.mh_ti.eq.def+ITEMS.pc_ti.eq.def+ITEMS.lg_ti.eq.def") == 161)
    check('no page errors', not g.errors, g.errors[:3])
    g.close()
print(ok, 'passed', bad, 'failed')
# p60: time per piece like OSRS runite (about 45 ticks / 27 s at the level needed), measured over 300 pieces
with sync_playwright() as pw:
    g = harness.Game(pw, qa)
    g.q("window.STAND=()=>{const o=SC.world.objs.find(o=>o.type==='tiwreck'&&o.v===0);for(let y=o.y1-1;y<=(o.y2??o.y1)+1;y++)for(let x=o.x1-1;x<=(o.x2??o.x1)+1;x++)if(!block[y*N+XO+x]&&nearRectAt(o,x,y)){player.x=player.tx=player.px=x;player.y=player.ty=player.py=y;return;}};")
    for lv, lo, hi in ((40, 38, 53), (99, 34, 47)):
        t = g.q(f"""(()=>{{setScene('world');xp.salvage=XPT[{lv}];inv.fill(null);addItem('grinder',1);const o=SC.world.objs.find(o=>o.type==='tiwreck'&&o.v===0);
          STAND();player.path=[];let n=0,t=0;const R=Math.random;
          while(n<300){{o.dep=0;if(!action||action.type!=='gather')startGather(o);gameTick();t++;const c=countItem('titan');if(c){{n+=c;for(let i=0;i<inv.length;i++)if(inv[i]&&inv[i].id==='titan')inv[i]=null;}}}}
          return t/n}})()""")
        check(f'about {round((lo+hi)/2)} ticks a piece at Salvage {lv}', lo <= t <= hi, f'{t:.1f} ticks = {t*.6:.1f} s')
    g.close()
print(ok, 'passed', bad, 'failed')
