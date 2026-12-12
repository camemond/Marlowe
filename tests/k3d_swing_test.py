"""Melee swing and idle holds in the 3D test (12 Dec 2026, Cam approved): armed Pound/Pummel with a bat, pipe or rebar plays
the Swing (splat at contact), Block keeps the Punch (the weapon eases to its old grip there), standing still with an item
plays its Hold_<item> (slingshot + washers/nuts and wrist-rocket + bearings use the ammo's hold, ammo shown), nothing in
hand stays Relaxed. Run: python3 -I tests/k3d_swing_test.py [index.html] [chromium]   (pictures go to /tmp/k3d_swing)
Needs playwright (pip) and a Chromium; three.js 0.170.0 unpacked in /tmp/three/package (npm pack three@0.170.0)."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
H.SRC = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'index.html'))
EXE = sys.argv[2] if len(sys.argv) > 2 else None
THREE = '/tmp/three/package'; OUT = '/tmp/k3d_swing'; os.makedirs(OUT, exist_ok=True)
fails = []
def check(n, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + n + (' ' + str(info) if info else '')); (None if ok else fails.append(n))
def route(r):
    p = r.request.url.split('three@0.170.0/', 1)[1]; r.fulfill(path=os.path.join(THREE, p), content_type='application/javascript')
qa = H.make_qa_copy()
with sync_playwright() as pw:
    if EXE:
        _l = pw.chromium.launch
        pw.chromium.launch = lambda **k: _l(executable_path=EXE, **k)
    g = H.Game(pw, qa); g.page.route('https://cdn.jsdelivr.net/npm/three@0.170.0/**', route)
    errs = []; g.page.on('pageerror', lambda e: errs.append(str(e)))
    g.q("tutDone=true;save();")
    g.q("open3d()")
    fr = None
    PUMP = "(()=>{const q=window.__raf||[];window.__raf=[];const t=performance.now();for(const cb of q)cb(t);return q.length})()"
    log = []
    def wait(sec, until=None):
        t = time.time()
        while time.time() - t < sec:
            g.page.evaluate(PUMP); fr.evaluate(PUMP); time.sleep(.03)
            if until and fr.evaluate(until): return True
        return False
    for _ in range(160):
        time.sleep(.5); g.page.evaluate(PUMP); fr = next((f for f in g.page.frames if f != g.page.main_frame), None)
        if fr and fr.evaluate("!!(window.__k3d&&window.__k3d.model)"): break
    D = "window.__dbg"
    def near(x, y):   # a tile 3 away that you can walk to the enemy from (one search out from it)
        p = fr.evaluate(f"(()=>{{const p={D}.findPath({x},{y},(a,b)=>Math.max(Math.abs(a-{x}),Math.abs(b-{y}))>=3,0);return p&&p.length?p[p.length-1]:null}})()")
        return [p[0], p[1]]
    wait(2)
    def near(x, y):
        p = fr.evaluate(f"(()=>{{const p={D}.findPath({x},{y},(a,b)=>Math.max(Math.abs(a-{x}),Math.abs(b-{y}))>=3,0);return p&&p.length?p[p.length-1]:null}})()")
        return [p[0], p[1]]
    def fight(setup, shot, n=1):
        i = g.q("npcs.findIndex((n,i)=>(n.type==='rat'||n.type==='srat')&&k3dFoe(i)&&!n.dead)")
        x, y = g.q(f"[npcs[{i}].tx,npcs[{i}].ty]"); s = near(x, y); fr.evaluate(f"{D}.tp({s[0]},{s[1]})"); wait(1)
        g.q(setup); fr.evaluate(f"{D}.ftAttack({D}.FT.foes.get({i}).q)")
        seen = set(); hold = 0; t = time.time(); shotT = 0; order = []
        while time.time() - t < 25:
            wait(.08); c = fr.evaluate("window.__k3d.clip"); seen.add(c)
            if not order or order[-1][0] != c: order.append((c, round(time.time() - t, 2)))
            if c in ('Swing', 'Punch') and not shotT: shotT = time.time()
            if shotT and time.time() - shotT > .5 and shot: g.page.screenshot(path=OUT + '/' + shot); shot = None
            if g.q(f"!!npcs[{i}].dead") and not hold: hold = time.time()
            if hold and time.time() - hold > 2: break
        print('clips', order)
        return i, seen
    g.q("cstM=0;equip.weapon={id:'bat',n:1};equip.ammo=null;renderGear();")
    wait(1.5)
    check('idle with a bat plays its hold', fr.evaluate("window.__k3d.clip") == 'Hold_bat', fr.evaluate("window.__k3d.clip"))
    g.page.screenshot(path=OUT + '/hold_bat.png')
    i, seen = fight("cstM=0;", 'swing_bat.png')
    print('events', fr.evaluate(f"{D}.FT.log.slice(-4)"))
    check('bat Pound kills it', g.q(f"!!npcs[{i}].dead"))
    check('swing played (not the punch)', 'Swing' in seen and 'Punch' not in seen, sorted(x for x in seen if x))
    check('back to the bat hold after', wait(3, "window.__k3d.clip==='Hold_bat'"), fr.evaluate("window.__k3d.clip"))
    for w in ('pipe', 'rebar'):
        i, seen = fight(f"cstM=1;equip.weapon={{id:'{w}',n:1}};renderGear();", f'swing_{w}.png')
        check(w + ' Pummel swings', 'Swing' in seen and 'Punch' not in seen, sorted(x for x in seen if x))
    i, seen = fight("cstM=2;equip.weapon={id:'bat',n:1};renderGear();", 'block_bat.png')
    print('block events', i, fr.evaluate(f"{D}.FT.log.slice(-4)"))
    check('bat Block keeps the punch', 'Punch' in seen and 'Swing' not in seen, sorted(x for x in seen if x))
    check('bat has its punch grip', fr.evaluate("!!window.__k3d.model.getObjectByName('Held_bat').userData.m1"))
    for setup, want, shown in [("equip.weapon={id:'slingshot',n:1};equip.ammo={id:'washers',n:50};", 'Hold_washers', ['slingshot', 'washers']),
                               ("equip.weapon={id:'slingshot',n:1};equip.ammo=null;", 'Hold_slingshot', ['slingshot']),
                               ("equip.weapon={id:'rocket',n:1};equip.ammo={id:'bearings',n:50};", 'Hold_bearings', ['rocket', 'bearings']),
                               ("equip.weapon={id:'rocket',n:1};equip.ammo={id:'washers',n:50};", 'Hold_rocket', ['rocket']),
                               ("equip.weapon={id:'bottle',n:5};equip.ammo=null;", 'Hold_bottle', ['bottle']),
                               ("equip.weapon={id:'tknife',n:5};", 'Hold_tknife', ['tknife']),
                               ("equip.weapon={id:'wraps',n:1};", 'Hold_wraps', []),
                               ("equip.weapon=null;equip.ammo=null;", 'Relaxed', [])]:
        g.q(setup + "renderGear();"); wait(1.2)
        c = fr.evaluate("window.__k3d.clip")
        vis = fr.evaluate("(()=>{const r=[];window.__k3d.model.traverse(o=>{if(/^Held_(bat|pipe|rebar|slingshot|rocket|washers|nuts|bearings|bottle|brick|rspike|tknife)$/.test(o.name)&&o.visible)r.push(o.name.slice(5));});return r.sort()})()")
        check('idle ' + want, c == want and vis == sorted(shown), (c, vis))
        g.page.screenshot(path=OUT + '/idle_' + want + '.png')
    check('no page errors', not errs, errs[:3])
print('FAILS:', fails or 'none')
