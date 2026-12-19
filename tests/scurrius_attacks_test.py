"""p99 check: Innolugu picks his attacks like Scurrius. Phase 1 melee and stomps only (3 in 10 beside you, mostly stomps out of
reach), no copies; phase 2 ranged:cyber:stomp:copies 4:4:2:1; phase 3 no melee, 2:2:3:1; attacks 4 ticks apart; copies 41+ ticks
apart, never while any live, 12 waves at most, out 2 ticks after the call; rubble 15-22.
python3 -I tests/scurrius_attacks_test.py [index.html]"""
import os, sys, json
os.environ.setdefault('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness
from playwright.sync_api import sync_playwright
if len(sys.argv) > 1: harness.SRC = os.path.abspath(sys.argv[1])
ok = 0; bad = 0
def check(name, cond, extra=''):
    global ok, bad
    print(('PASS ' if cond else 'FAIL ') + name + (' ' + str(extra) if extra else '')); ok += bool(cond); bad += (not cond)
qa = harness.make_qa_copy()
# run k ticks; kill=1 kills copies as soon as they show; far=1 keeps you out of his reach
RUN = r"""((k,kill,far,ph)=>{const EV=[];const out={kinds:{},calls:[],out:[],alive:[],hp:[],ph:[]};
 for(let i=0;i<k;i++){hp=99;nv=99;action=null;const IN=innoN();if(ph==1&&IN.hp<IN.hpMax*.85)IN.hp=IN.hpMax;
  if(ph==2)IN.hp=Math.max(IN.hp,Math.floor(IN.hpMax*.5));
  if(far){player.tx=player.px=IN.tx-6<8?IN.tx+6:IN.tx-6;player.ty=player.py=IN.ty;player.path=[];}
  const h0=hits.length,c0=npcs.filter(q=>q.innoClone&&!q.dead).length,a0=(IN.atk=0),s0=INNO.seq,w0=INNO.waves,k0=INNO.cid;gameTick();
  if(INNO.cid!==k0)EV.push([ticks,'cast']);else if(IN.atk!==a0)EV.push([ticks,'swing']);if(INNO.seq!==s0)EV.push([ticks,'stomp']);if(INNO.waves!==w0)EV.push([ticks,'copies']);
  const c1=npcs.filter(q=>q.innoClone&&!q.dead).length;if(c1>c0)out.out.push(ticks);
  for(const h of hits.slice(h0))if(h.e===player)out.hp.push(h.dmg);
  if(kill)for(const q of npcs)if(q.innoClone&&!q.dead){q.dead=1e9;q.hp=0;q.dying=performance.now();}
  out.ph.push(INNO.ph);}
 out.ev=EV.slice();for(const [t,k] of EV)out.kinds[k]=(out.kinds[k]||0)+1;
 out.wk=EV.filter(e=>e[1]==='cast').map(e=>e[0]);return JSON.stringify(out);})(%d,%d,%d,%d)"""
with sync_playwright() as pw:
    g = harness.Game(pw, qa)
    g.q("tutActive=false;cine=null;dlgClose();")
    g.q("for(const s of ['attack','strength','defence','health','nerve','marks'])xp[s]=XPT[99];LVC&&Object.keys(LVC).forEach(k=>delete LVC[k]);nv=99;hp=99;SETS.ar=false;")
    def start(hpf, px, py):
        g.q(f"""setScene('cave');window.IN=innoN();IN.dead=0;innoReset();IN.hp=Math.floor(IN.hpMax*{hpf});IN.glass=0;
          IN.tx=IN.px=22;IN.ty=IN.py=16;IN.x=22.5;IN.y=16.5;player.tx=player.px={px};player.ty=player.py={py};player.x={px}+.5;player.y={py}+.5;
          player.path=[];perkOn.clear();IN.target=true;IN.cd=0;""")
    # phase 1 beside you
    start(1, 21, 16)
    r = json.loads(g.q(RUN % (800, 1, 0, 1))); k = r['kinds']
    att = k.get('swing', 0) + k.get('stomp', 0)
    check('phase 1 beside: still phase 1', set(r['ph']) == {1}, set(r['ph']))
    check('phase 1 beside: no shots from the rack', k.get('cast', 0) == 0, k)
    check('phase 1 beside: no copies', k.get('copies', 0) == 0 and not r['out'], k)
    gp = [b[0] - a[0] for a, b in zip(r['ev'], r['ev'][1:])]; check('phase 1 beside: attacks 4 ticks apart', att >= 190 and all(x == 4 for x in gp), (att, [x for x in gp if x != 4][:20], r['ev'][:12]))
    check('phase 1 beside: about 3 in 10 are stomps', .22 < k.get('stomp', 0) / att < .38, k)
    dm = [d for d in r['hp'] if d > 13]
    check('rubble does 15-22', dm and min(dm) >= 15 and max(dm) <= 22, (min(dm) if dm else None, max(dm) if dm else None))
    # phase 1 out of reach
    start(1, 15, 16)
    r = json.loads(g.q(RUN % (400, 1, 1, 1))); k = r['kinds']
    check('phase 1 out of reach: no shots from the rack', k.get('cast', 0) == 0, k)
    check('phase 1 out of reach: he stomps from range', k.get('stomp', 0) >= 20 and k.get('swing', 0) == 0, k)
    # phase 2 at the rack
    start(.79, 24, 14)
    r = json.loads(g.q(RUN % (1500, 1, 0, 2))); k = r['kinds']
    casts = k.get('cast', 0); st = k.get('stomp', 0); cp = k.get('copies', 0); tot = casts + st + cp
    check('phase 2: no melee', k.get('swing', 0) == 0, k)
    check('phase 2: shots, stomps and copies about 8:2:1', tot > 200 and .64 < casts / tot < .82 and .1 < st / tot < .27 and .03 < cp / tot < .15, k)
    calls = [e[0] for e in r['ev'] if e[1] == 'copies']
    check('phase 2: copies step out 2 ticks after he calls them', all(any(o - 2 <= c <= o for c in [e[0] for e in r['ev'] if e[1] == 'copies']) for o in r['out']) and len(r['out']) == len(calls), (r['out'][:4], calls[:4]))
    check('copies at most 12 waves a fight', cp == 12, cp)
    gaps = [b - a for a, b in zip(calls, calls[1:])]
    check('copies at least 41 ticks apart', all(x >= 41 for x in gaps), gaps)
    # copies never while any live (don't kill them)
    start(.79, 24, 14)
    r = json.loads(g.q(RUN % (400, 0, 0, 2))); k = r['kinds']
    check('no new copies while any live', k.get('copies', 0) <= 1, k)
    # phase 3 in the middle
    start(.29, 21, 18)
    g.q("for(let i=0;i<30;i++){hp=99;gameTick();}")
    r = json.loads(g.q(RUN % (1500, 1, 0, 3))); k = r['kinds']
    casts = k.get('cast', 0); st = k.get('stomp', 0); cp = k.get('copies', 0); tot = casts + st + cp
    check('phase 3: in phase 3', set(r['ph']) == {3}, set(r['ph']))
    check('phase 3: no melee', k.get('swing', 0) == 0, k)
    check('phase 3: shots and stomps about 4:3', tot > 300 and .44 < casts / tot < .62 and .3 < st / tot < .48, k)
    check('phase 3: an attack every 4 ticks', all(b[0] - a[0] == 4 for a, b in zip(r['ev'], r['ev'][1:])), [b[0] - a[0] for a, b in zip(r['ev'], r['ev'][1:])][:20])
    print(f'\n{ok} passed, {bad} failed')
