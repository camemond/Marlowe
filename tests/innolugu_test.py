"""p69 Innolugu rules check (Scurrius copy): name and stats, the Nerve shields, phase 1 melee, rocks, copies, the 80% walk to his
spot with alternating shots, the 30% glasses-off phase, shields blocking, reset on leaving, drops.
python3 -I tests/innolugu_test.py [index.html]"""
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
    d = json.loads(g.q("JSON.stringify(NPCDEF.innocent)"))
    check('named Innolugu, level 100', d['name'] == 'Innolugu (level 100)', d['name'])
    check('500 hitpoints, defence 60, speed 4, max 13', (d['hp'], d['def'], d['speed'], d['max']) == (500, 60, 4, 13))
    check('pocket square and tie no longer drop', not any(x[0] in ('psquare', 'ltie') for x in d['drops']), d['drops'])
    check('no Lugumamu left in the game text', g.q("document.documentElement.outerHTML.includes('Lugumamu')") is False)
    pk = json.loads(g.q("JSON.stringify(PERKS.filter(p=>p[5]==='p').map(p=>[p[0],p[2],p[4]]))"))
    check('shields at 34/37/40, 5 ticks a point', pk == [['scyb', 34, 5], ['srng', 37, 5], ['smel', 40, 5]], pk)
    g.q("for(const s of ['attack','strength','defence','health','nerve','marks'])xp[s]=XPT[99];LVC&&Object.keys(LVC).forEach(k=>delete LVC[k]);nv=99;hp=99;")
    g.q("togglePerk('smel');togglePerk('srng');")
    check('one shield at a time', g.q("[perk('smel'),perk('srng')].join()") == 'false,true', g.q("[...perkOn].join()"))
    # into the cave, next to him
    g.q("""setScene('cave');window.IN=innoN();IN.hp=IN.hpMax;IN.dead=0;innoReset();player.tx=player.px=21;player.ty=player.py=16;player.x=21.5;player.y=16.5;
      IN.tx=IN.px=22;IN.ty=IN.py=16;IN.x=22.5;IN.y=16.5;player.path=[];perkOn.clear();
      window.T=(k,keep)=>{const out=[];for(let i=0;i<k;i++){const h0=hits.length;if(keep)hp=99,nv=99;gameTick();out.push(hits.slice(h0).filter(h=>h.e===player).map(h=>h.dmg));}return out;};
      attackNpc(IN);""")
    r = json.loads(g.q("JSON.stringify(T(30,1))"))
    check('he hits back in melee', sum(len(x) for x in r) >= 4, r)
    check('he stays phase 1 while healthy', g.q("INNO.ph") == 1)
    check('rocks have fallen', g.q("INNO.seq") >= 1, g.q("INNO.seq"))
    check('no copies in phase 1 (p99: Scurrius calls rats only below 80%)', g.q("npcs.filter(q=>q.innoClone).length") == 0, g.q("npcs.filter(q=>q.innoClone).length"))
    g.q("innoClones(IN);action=null;const c=npcs.find(q=>q.innoClone&&!q.dead);player.tx=c.tx-1;player.ty=c.ty;player.x=player.tx+.5;player.y=player.ty+.5;attackNpc(c);window.C=c;")
    g.q("for(let i=0;i<8&&!C.dead;i++){gameTick();}")
    check('a copy dies to one hit', g.q("!!C.dead") is True, g.q("C.hp"))
    # rocks land on you if you stay; not if you step off
    g.q("for(const q of npcs)if(q.innoClone){q.dead=1e9;}IN.target=true;INNO.rt=99;INNO.ct=99;action=null;IN.ownAtk=1;INNO.rock=[{id:900,t:2,tiles:[[player.tx,player.ty]]}];hp=99;")
    h0 = g.q("hp"); g.q("gameTick();gameTick();")
    check('a rock lands on your tile', g.q("hp") < h0, f'{h0} -> {g.q("hp")}')
    g.q("INNO.wind=null;INNO.rock=[{id:901,t:2,tiles:[[player.tx,player.ty]]}];hp=99;player.tx+=0;gameTick();player.tx=player.px=player.tx===21?20:21;gameTick();")
    check('stepping off the rock dodges it', g.q("hp") == 99, g.q("hp"))
    # 80%: walks to his spot, alternates shots
    g.q("IN.ownAtk=0;IN.hp=399;INNO.rt=99;INNO.ct=99;player.tx=player.px=21;player.ty=player.py=18;action=null;")
    g.q("T(1,1)")
    check('80%: phase 2', g.q("INNO.ph") == 2)
    g.q("T(14,1)")
    check('he reaches his spot', g.q("[IN.tx,IN.ty].join()") == '27,13', g.q("[IN.tx,IN.ty].join()"))
    ks = json.loads(g.q("(()=>{const ks=[];for(let i=0;i<40;i++){hp=99;nv=99;gameTick();if(INNO.wind&&(!ks.length||ks[ks.length-1]!==INNO.wind.k))ks.push(INNO.wind.k);}return JSON.stringify(ks)})()"))
    check('phase 2: no melee at the rack (p99)', g.q("(()=>{let m=0;for(let i=0;i<60;i++){hp=99;nv=99;const a=(IN.atk=0),c=INNO.cid;gameTick();if(IN.atk&&INNO.cid===c)m++;}return m})()") == 0)
    check('uses both cybernetics and ranged (random picks since p83)', set(ks) == {'r', 'c'} and len(ks) >= 2, ks)
    g.q("perkOn.clear();togglePerk('scyb');INNO.ct=1e9;for(const q of npcs)if(q.innoClone)q.dead=1e9;")
    blk = json.loads(g.q("(()=>{const o=[];for(let i=0;i<200;i++){for(const q of npcs)if(q.innoClone)q.dead=1e9;INNO.rock=[];const k=INNO.wind&&INNO.wind.t===1?INNO.wind.k:null;hp=99;nv=99;const h0=hits.length;gameTick();if(k)o.push([k,hits.slice(h0).filter(h=>h.e===player).reduce((a,h)=>a+h.dmg,0)]);}return JSON.stringify(o)})()"))
    check('Shield Cybernetics blocks his cybernetics', all(v == 0 for k, v in blk if k == 'c') and any(k == 'c' for k, v in blk), blk)
    check('ranged still lands sometimes', any(k == 'r' and v > 0 for k, v in blk), blk)
    # 30%: glasses off, walks to the middle, melee again
    g.q("perkOn.clear();IN.hp=149;")
    g.q("T(1,1)")
    check('30%: phase 3, glasses off', g.q("[INNO.ph,IN.glass].join()") == '3,1')
    g.q("T(16,1)")
    check('he walks to the middle', abs(g.q("IN.tx") - 21) + abs(g.q("IN.ty") - 16) <= 2, g.q("[IN.tx,IN.ty].join()"))
    g.q("SETS.ar=false;player.tx=player.px=IN.tx;player.ty=player.py=IN.ty+1;player.x=player.tx+.5;player.y=player.ty+.5;action=null;")
    st = json.loads(g.q("(()=>{const o={m:0,w:0,s:0};for(let i=0;i<120;i++){hp=99;nv=99;IN.atk=0;const c=INNO.cid,q=INNO.seq;gameTick();if(INNO.cid!==c)o.w++;else if(IN.atk)o.m++;if(INNO.seq!==q)o.s++;}return JSON.stringify(o)})()"))
    check('phase 3: no melee, shots and stomps (p99)', st['m'] == 0 and st['w'] > 0 and st['s'] > 0, st)
    check('phase 3 rocks keep falling', g.q("INNO.seq") > 3)
    # leaving resets him
    g.q("setScene('world');gameTick();")
    check('leaving the cave resets him', g.q("[INNO.ph,IN.hp,IN.glass||0,npcs.filter(q=>q.innoClone).length].join()") == '1,500,0,0', g.q("[INNO.ph,IN.hp,IN.glass,npcs.filter(q=>q.innoClone).length].join()"))
    errs = [e for e in g.errors if 'ERR_TUNNEL' not in e]   # the cloud blocks the web fonts
    check('no page errors', not errs, errs[:3])
    g.close()
print(ok, 'passed', bad, 'failed')
