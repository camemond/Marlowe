"""p65 coyote set rules check: each piece is sewn from coyote pelts at its Crafting level (40/41/42/44), needs Marksmanship 40
(jacket and pants also Defence 40), has the OSRS green d'hide numbers, all four can be worn together, coyotes still drop pelts,
and the skill guides list the set.
py -X utf8 tests/coyote_test.py [index.html]"""
import os, sys
os.environ.setdefault('CHROME', r'C:\Program Files\Google\Chrome\Application\chrome.exe')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness
from playwright.sync_api import sync_playwright
ok = 0; bad = 0
def check(name, cond, extra=''):
    global ok, bad
    print(('PASS ' if cond else 'FAIL ') + name + (' ' + str(extra) if extra else '')); ok += bool(cond); bad += (not cond)
qa = harness.make_qa_copy()
IDS = ['coy_cap', 'coy_guard', 'coy_pants', 'coy_jacket']
with sync_playwright() as pw:
    g = harness.Game(pw, qa)
    g.q("tutActive=false;cine=null;dlgClose();setScene('world');player.path=[];action=null;")
    g.q("window.__pops=[];reqPop=m=>{__pops.push(m);};")
    rs = g.q("JSON.stringify(RECIPES.craft.filter(r=>r[0].startsWith('coy_')))")
    check('recipes at 40/41/42/44', all(s in rs for s in ('"coy_cap",40', '"coy_guard",41', '"coy_pants",42', '"coy_jacket",44')), rs)
    check('coyotes drop pelts', g.q("JSON.stringify(NPCDEF.coyote.drops)").count('pelt') == 1)
    st = g.q("JSON.stringify(['coy_jacket','coy_pants','coy_guard','coy_cap'].map(k=>[ITEMS[k].eq.slot,ITEMS[k].eq.rng,ITEMS[k].eq.def,ITEMS[k].eq.req]))")
    check('stats', st == '[["body",15,32,{"marks":40,"defence":40}],["legs",8,14,{"marks":40,"defence":40}],["hands",8,3,{"marks":40}],["head",4,8,{"marks":40}]]', st)
    # too low a level
    g.q("inv.fill(null);addItem('needle',1);addItem('thread',20);addItem('pelt',8);addItem('canvas',4);addItem('lscrap',2);xp.craft=XPT[39];")
    g.q("startMake('craft',RECIPES.craft.find(r=>r[0]==='coy_cap'),1);")
    check('Crafting 40 needed', 'Crafting level of 40' in g.q("__pops.join('|')"), g.q("__pops.join('|')"))
    # sew each at Crafting 44
    g.q("xp.craft=XPT[44];__pops.length=0;")
    for k in IDS:
        g.q(f"action=null;startMake('craft',RECIPES.craft.find(r=>r[0]==='{k}'),1);")
        for _ in range(30):
            g.q("gameTick();")
            if g.q(f"countItem('{k}')"): break
        check(k + ' sewn', g.q(f"countItem('{k}')") == 1, g.q("__pops.join('|')"))
    check('all 8 pelts used', g.q("countItem('pelt')") == 0, g.q("countItem('pelt')"))
    check('canvas and scraps used', g.q("countItem('canvas')+countItem('lscrap')") == 0)
    # wearing
    g.q("__pops.length=0;xp.marks=XPT[39];equipItem(inv.findIndex(s=>s&&s.id==='coy_cap'));")
    check('Marksmanship 40 needed', 'Marksmanship level of 40' in g.q("__pops.join('|')"), g.q("__pops.join('|')"))
    g.q("__pops.length=0;xp.marks=XPT[40];xp.defence=XPT[39];equipItem(inv.findIndex(s=>s&&s.id==='coy_jacket'));")
    check('jacket needs Defence 40', 'Defence level of 40' in g.q("__pops.join('|')"), g.q("__pops.join('|')"))
    g.q("xp.defence=XPT[40];for(const k of " + str(IDS) + ")equipItem(inv.findIndex(s=>s&&s.id===k));")
    eq = g.q("JSON.stringify(equip)")
    check('all four worn', all(k in eq for k in IDS), eq)
    gd = g.q("JSON.stringify(GUIDE)") if g.q("typeof GUIDE") != 'undefined' else ''
    check('guides list the set', gd.count('coy_') >= 3 or g.q("document.documentElement.innerHTML.split('coy_jacket').length") > 3)
    check('icons are the 3D renders', g.q("['coy_jacket','coy_pants','coy_guard','coy_cap'].every(k=>ICON[k]&&ICON[k].url===ICON3D[k])"))
    check('no page errors', not g.errors, g.errors[:3])
    g.close()
print(ok, 'passed', bad, 'failed')
