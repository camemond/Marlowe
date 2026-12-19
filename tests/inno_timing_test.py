"""p87 check: Innolugu on Scurrius's timings. Boulders land 7 ticks after the shadows; rack shots land 4 ticks after he
starts; his attacks are 4 ticks apart at the rack and when a shot turns into a swing.
python3 -I tests/inno_timing_test.py [index.html]"""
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
# one log line per tick: [tick, cast id started this tick (0 = none), kind, hits on you this tick, rock ids alive]
LOG = r"""(k=>{const out=[];for(let i=0;i<k;i++){const h0=hits.length,w0=INNO.wind&&INNO.wind.id;hp=99;nv=99;gameTick();
 const w=INNO.wind;out.push([ticks,w&&w.id!==w0?w.id:0,w?w.k:'',hits.slice(h0).filter(h=>h.e===player).length,INNO.rock.map(r=>r.id)]);}return JSON.stringify(out);})(%d)"""
with sync_playwright() as pw:
    g = harness.Game(pw, qa)
    g.q("tutActive=false;cine=null;dlgClose();")
    g.q("for(const s of ['attack','strength','defence','health','nerve','marks'])xp[s]=XPT[99];LVC&&Object.keys(LVC).forEach(k=>delete LVC[k]);nv=99;hp=99;SETS.ar=false;")
    g.q("""setScene('cave');window.IN=innoN();IN.hp=IN.hpMax;IN.dead=0;innoReset();player.tx=player.px=21;player.ty=player.py=16;player.x=21.5;player.y=16.5;
      IN.tx=IN.px=22;IN.ty=IN.py=16;IN.x=22.5;IN.y=16.5;player.path=[];perkOn.clear();IN.target=true;INNO.ct=1e9;""")
    # 1. boulders: shadows to landing
    g.q("INNO.rt=1;")
    r = json.loads(g.q(LOG % 12)); first = next(i for i, t in enumerate(r) if t[4]); rid = r[first][4][0]
    gone = next(i for i, t in enumerate(r) if i > first and rid not in t[4])
    check('boulders land 7 ticks after the shadows show', gone - first == 7, gone - first)
    # 2. at the rack (phase 2): shots start every 4 ticks and each lands 4 ticks after it starts
    g.q("INNO.rt=1e9;INNO.rock=[];action=null;IN.hp=Math.floor(IN.hpMax*.7);player.tx=player.px=24;player.ty=player.py=14;player.route=[[24.5,14.5]];")
    r = json.loads(g.q(LOG % 40))
    starts = [i for i, t in enumerate(r) if t[1]]
    gaps = [b - a for a, b in zip(starts, starts[1:])]
    check('at the rack: in phase 2', g.q("INNO.ph") == 2)
    check('at the rack: shots start on the 4-tick beat (a stomp or copies can take a turn, p99)', len(gaps) >= 3 and all(x % 4 == 0 for x in gaps), gaps)
    perkoff = g.q("perkOn.size")
    hitt = [i for i, t in enumerate(r) if t[3]]
    check('at the rack: each shot lands 4 ticks after it starts', all((s + 4) in hitt for s in starts if s + 4 < len(r)), [starts, hitt])
    # 3. phase 1 (p99, Scurrius): out of reach he walks in and stomps, never a shot; beside you his attacks are 4 ticks apart
    g.q("innoReset();IN.hp=IN.hpMax;IN.tx=IN.px=22;IN.ty=IN.py=16;IN.target=true;IN.cd=0;INNO.rock=[];player.tx=player.px=16;player.ty=player.py=16;")
    r = json.loads(g.q(LOG % 8))
    check('phase 1 out of reach: no shot', all(t[1] == 0 for t in r), r)
    g.q("innoReset();IN.hp=IN.hpMax;IN.tx=IN.px=22;IN.ty=IN.py=16;IN.target=true;IN.cd=0;INNO.rock=[];player.tx=player.px=21;player.ty=player.py=16;")
    at = json.loads(g.q("(()=>{const o=[];for(let i=0;i<40;i++){hp=99;IN.atk=0;const q=INNO.seq;gameTick();if(IN.atk||INNO.seq!==q)o.push(ticks);}return JSON.stringify(o)})()"))
    check('phase 1 beside: an attack every 4 ticks', len(at) >= 9 and all(b - a == 4 for a, b in zip(at, at[1:])), at)
    check('no script errors', not g.errors, g.errors[:3])
    g.close()
print(f'{ok} passed, {bad} failed')
