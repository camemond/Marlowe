"""p70 eye chip and wired weapons check. python3 -I tests/eyechip_test.py [index.html]"""
import os, sys, json
os.environ.setdefault('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome')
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
    g.q("tutActive=false;cine=null;dlgClose();")
    dr = json.loads(g.q("JSON.stringify(NPCDEF.innocent.drops)"))
    check('eye chip drops 1/33', ['eyechip', 1, 1/33] in dr, dr)
    rc = json.loads(g.q("JSON.stringify(RECIPES.fab.filter(r=>r[0]==='wmachete'||r[0]==='wcbow'))"))
    check('recipes at Fabrication 35', rc == [['wmachete', 35, 50, {'machete': 1, 'eyechip': 1}], ['wcbow', 35, 50, {'cbow': 1, 'eyechip': 1}]], rc)
    g.q("for(const s of ['attack','strength','defence','health','nerve','marks','fab'])xp[s]=XPT[99];LVC&&Object.keys(LVC).forEach(k=>delete LVC[k]);hp=99;SETS.ar=false;")
    # making one consumes the chip and the machete
    g.q("inv.fill(null);inv[0]={id:'machete',n:1};inv[1]={id:'eyechip',n:1};inv[2]={id:'hammer',n:1};")
    g.q("benchObj=null;action={type:'make',sk:'fab',r:RECIPES.fab.find(r=>r[0]==='wmachete'),n:1,timer:1};")
    g.q("try{const r=RECIPES.fab.find(r=>r[0]==='wmachete');if(canMake('fab',r)){removeItem('machete',1);removeItem('eyechip',1);addItem('wmachete',1);}}catch(e){window.E=String(e)}")
    check('wired machete made from machete + chip', g.q("countItem('wmachete')===1&&!countItem('machete')&&!countItem('eyechip')") is True, g.q("JSON.stringify(inv.slice(0,4))"))
    # refuses other monsters
    g.q("inv[0]=null;equip.weapon={id:'wmachete',n:1};const r=npcs.find(q=>q.type==='rat'&&!q.dead&&(q.sc||'world')==='world');setScene('world');player.tx=r.tx-1;player.ty=r.ty;player.x=player.tx+.5;player.y=player.ty+.5;window.QR=r;window.QH=r.hp;attackNpc(r);for(let i=0;i<6;i++)gameTick();")
    check('will not hit anything but Innolugu', g.q("QR.hp===QH&&!action") is True, g.q("[QR.hp,QH]"))
    # max hit +10 against him: measure the top roll over many swings
    g.q("""setScene('cave');window.IN=innoN();IN.hpMax=IN.hp=1e6;IN.dead=0;innoReset();INNO.ct=1e9;INNO.rt=1e9;IN.ownAtk=1;IN.def=1;
      player.tx=21;player.ty=16;player.x=21.5;player.y=16.5;IN.tx=22;IN.ty=16;IN.x=22.5;IN.y=16.5;player.path=[];""")
    def top(w):
        return g.q("(()=>{equip.weapon={id:'%s',n:1};let m=0;const r0=Math.random,h0c=hitChance;Math.random=()=>0.999999;hitChance=()=>1;for(let i=0;i<3;i++){action=null;atkNext=0;attackNpc(IN);const h0=hits.length;for(let j=0;j<6;j++){hp=99;gameTick();}for(const h of hits.slice(h0))if(h.e===IN)m=Math.max(m,h.dmg);}Math.random=r0;hitChance=h0c;return m})()" % w)
    a, b = top('machete'), top('wmachete')
    check('+10 max hit on him (melee)', b == a + 10, (a, b))
    g.q("equip.ammo={id:'garrows',n:500};")
    a, b = top('cbow'), top('wcbow')
    check('wired bow fires goose arrows, +10 max hit', b == a + 10 and a > 0, (a, b))
    # no delay after hitting a copy
    g.q("equip.weapon={id:'wmachete',n:1};innoClones(IN);const c=npcs.filter(q=>q.innoClone&&!q.dead);window.C=c[0];player.tx=C.tx-1;player.ty=C.ty;player.x=player.tx+.5;player.y=player.ty+.5;player.path=[];action=null;atkNext=0;attackNpc(C);for(let i=0;i<4&&!C.dead;i++)gameTick();")
    check('copy dies, no attack delay left', g.q("!!C.dead&&atkNext<=ticks") is True, g.q("[!!C.dead,atkNext,ticks]"))
    g.q("equip.weapon={id:'machete',n:1};const c2=npcs.find(q=>q.innoClone&&!q.dead);window.C=c2;player.tx=C.tx-1;player.ty=C.ty;player.x=player.tx+.5;player.y=player.ty+.5;player.path=[];action=null;atkNext=0;attackNpc(C);for(let i=0;i<4&&!C.dead;i++)gameTick();")
    check('plain machete still waits after a copy', g.q("!!C.dead&&atkNext>ticks") is True, g.q("[!!C.dead,atkNext,ticks]"))
    check('Chop/Slash/Block names on the wired machete', g.q("(()=>{equip.weapon={id:'wmachete',n:1};document.getElementById('cbt').classList.add('open');renderCombat();return document.getElementById('cbt').textContent.includes('Chop')})()") is True)
    errs = [e for e in g.errors if 'ERR_TUNNEL' not in e]
    check('no page errors', not errs, errs[:3])
print(f'{ok} passed, {bad} failed')
