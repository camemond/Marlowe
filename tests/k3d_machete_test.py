"""p63 titanium machete in 3D: it shows in the right hand, stands in the pipe's hold, swings (not the punch) on Chop and Slash,
the combat tab names Chop/Slash/Block, and it needs Attack 40. Pictures go to OUT.
py -X utf8 tests/k3d_machete_test.py [index.html]   (THREE_PKG = three@0.170.0 package dir)"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
H.SRC = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'index.html'))
THREE = os.environ.get('THREE_PKG', '/tmp/three/package'); OUT = os.environ.get('OUT', '/tmp/k3d_machete'); os.makedirs(OUT, exist_ok=True)
fails = []
def check(n, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + n + (' ' + str(info) if info else '')); (None if ok else fails.append(n))
def route(r):
    p = r.request.url.split('three@0.170.0/', 1)[1]; r.fulfill(path=os.path.join(THREE, p), content_type='application/javascript')
qa = H.make_qa_copy()
with sync_playwright() as pw:
    g = H.Game(pw, qa); g.page.route('https://cdn.jsdelivr.net/npm/three@0.170.0/**', route)
    errs = []; g.page.on('pageerror', lambda e: errs.append(str(e)))
    g.q("tutDone=true;save();"); g.q("open3d()")
    PUMP = "(()=>{const q=window.__raf||[];window.__raf=[];const t=performance.now();for(const cb of q)cb(t);return q.length})()"
    fr = None
    for _ in range(160):
        time.sleep(.5); g.page.evaluate(PUMP); fr = next((f for f in g.page.frames if f != g.page.main_frame), None)
        if fr and fr.evaluate("!!(window.__k3d&&window.__k3d.model)"): break
    g.q("tutActive=false;cine=null;dlgClose();")
    def wait(sec, until=None):
        t = time.time()
        while time.time() - t < sec:
            g.page.evaluate(PUMP); fr.evaluate(PUMP); time.sleep(.03)
            if until and fr.evaluate(until): return True
        return False
    wait(2); D = "window.__dbg"
    g.q("inv.fill(null);addItem('machete',1);window.__pops=[];reqPop=m=>__pops.push(m);equipItem(inv.findIndex(s=>s&&s.id==='machete'));")
    check('needs Attack 40', 'Attack level of 40' in g.q("__pops.join('|')"), g.q("__pops.join('|')"))
    g.q("xp.attack=XPT[40];equipItem(inv.findIndex(s=>s&&s.id==='machete'));")
    check('wielded', g.q("equip.weapon&&equip.weapon.id") == 'machete')
    wait(1.5)
    check('shows in the hand', fr.evaluate("(()=>{const o=__k3d.model.getObjectByName('Held_machete');return !!(o&&o.visible)})()"))
    check('stands in the pipe hold', fr.evaluate("__k3d.clip") == 'Hold_pipe', fr.evaluate("__k3d.clip"))
    g.q("setTab('cbt');renderCombat&&renderCombat();") if g.q("typeof renderCombat") == 'function' else None
    names = g.q("CSTY.blade.map(s=>s[0]).join(',')")
    check('styles Chop, Slash, Block', names == 'Chop,Slash,Block', names)
    g.page.screenshot(path=OUT + '/hold.png')
    def near(x, y):
        p = fr.evaluate(f"(()=>{{const p={D}.findPath({x},{y},(a,b)=>Math.max(Math.abs(a-({x})),Math.abs(b-({y})))>=3,0);return p&&p.length?p[p.length-1]:null}})()")
        return [p[0], p[1]]
    for st in (0, 1):
        i = fr.evaluate(f"(()=>{{const f=[...{D}.FT.foes.values()].find(f=>!f.dead&&/rat/.test(f.type));return f?f.i:-1}})()")
        x, y = fr.evaluate(f"[{D}.FT.foes.get({i}).x,{D}.FT.foes.get({i}).y]"); s = near(x, y); fr.evaluate(f"{D}.tp({s[0]},{s[1]})"); wait(1)
        g.q(f"cstM={st};"); fr.evaluate(f"{D}.ftAttack({D}.FT.foes.get({i}).q)")
        seen = set(); t = time.time(); shot = None
        while time.time() - t < 20:
            wait(.06); c = fr.evaluate("__k3d.clip"); seen.add(c)
            if c == 'Swing' and shot is None: shot = time.time()
            if shot and time.time() - shot > .35: g.page.screenshot(path=f'{OUT}/swing_{st}.png'); shot = 0
            if g.q(f"!!npcs[{i}].dead"): break
        check(['Chop', 'Slash'][st] + ' swings the machete', 'Swing' in seen and 'Punch' not in seen, sorted(x for x in seen if x))
    check('no page errors', not errs, errs[:3])
    g.close()
print('FAILED:', fails) if fails else print('all passed')
