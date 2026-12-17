"""p55 pet turtle in 3D (Cam approved the Canal Snapper, 17 Dec 2026).
Checks: the turtle shows beside you once it is out; it follows your path and waddles while it moves; it keeps up after a long
jump; Pick-up walks to it and puts it in your bag (the game's own pick-up); dropping it brings it back; it hides when it isn't out.
Pictures go to OUT. Run: python3 -I tests/k3d_pet_test.py [index.html]   (THREE_PKG = three@0.170.0 package dir)"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
H.SRC = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'index.html'))
THREE = os.environ.get('THREE_PKG', '/tmp/three/package'); OUT = os.environ.get('OUT', '/tmp/k3d_pet'); os.makedirs(OUT, exist_ok=True)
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
    check('3D page loaded', bool(fr and fr.evaluate("!!(window.__k3d&&window.__k3d.model)")))
    g.q("tutActive=false;cine=null;dlgClose();")
    def wait(sec):
        t = time.time()
        while time.time() - t < sec:
            g.page.evaluate(PUMP); fr.evaluate(PUMP); time.sleep(.03)
    PP = "(()=>{const P=__dbg.PICK.find(p=>p.act==='pet');const m=__dbg.player;return P?{on:__k3dpet.o.visible&&__k3dpet.on,x:(P.box.min.x+P.box.max.x)/2,z:(P.box.min.z+P.box.max.z)/2,name:P.name,inPick:true}:null})()"
    DIST = "(()=>{const P=__dbg.PICK.find(p=>p.act==='pet');if(!P)return 99;const m=__k3d.model.position;return Math.hypot((P.box.min.x+P.box.max.x)/2-m.x,(P.box.min.z+P.box.max.z)/2-m.z)})()"
    wait(1); check('no turtle while it is not out', fr.evaluate(PP) is None)
    g.q("PET.own=1;PET.out=1;PET.form=0;"); wait(1.2)
    p = fr.evaluate(PP); check('turtle shows when it is out', bool(p and p['on']), p)
    check('named as the game names it', p and p['name'] == 'Canal Snapper', p and p['name'])
    d = fr.evaluate(DIST); check('turtle starts beside you', .6 < d < 1.6, round(d, 2))
    import base64
    # walk a few tiles: it follows and waddles
    x0, y0 = fr.evaluate("[__dbg.player.x,__dbg.player.y]")
    fr.evaluate(f"__dbg.walkTo({x0}+5,{y0})"); mv = 0
    for _ in range(25):
        wait(.2); mv = max(mv, fr.evaluate("Math.abs(__k3dpet.o.rotation.z)"))
    g.page.screenshot(path=f'{OUT}/follow.png')
    check('it waddles while it walks', mv > .01, round(mv, 3))
    wait(2); d = fr.evaluate(DIST); check('it keeps up, about a metre behind', .5 < d < 2.2, round(d, 2))
    # jump far: it comes to your side
    fr.evaluate(f"__dbg.tp({x0}-12,{y0})"); wait(1); d = fr.evaluate(DIST); check('after a long jump it is at your side again', .6 < d < 2, round(d, 2))
    # Pick-up from the 3D menu: walks there, the game picks it up
    opts = fr.evaluate("(()=>{const P=__dbg.PICK.find(p=>p.act==='pet');return __dbg.skOpts(P).map(o=>o[0]+o[1])})()")
    check('menu offers Pick-up', opts == ['Pick-up Canal Snapper'], opts)
    fr.evaluate("(()=>{const P=__dbg.PICK.find(p=>p.act==='pet');__dbg.skOpts(P)[0][3]();})()"); 
    for _ in range(40):
        wait(.25)
        if g.q("PET.out") == 0: break
    check('Pick-up puts it in your bag', g.q("PET.out") == 0 and g.q("inv.some(s=>s&&s.id==='turtpet')"))
    wait(1); check('the turtle is gone from the street', fr.evaluate(PP) is None)
    g.q("petRelease(inv.findIndex(s=>s&&s.id==='turtpet'))"); wait(1.2)
    p = fr.evaluate(PP); check('dropping it brings it back', bool(p and p['on']))
    g.q("PET.form=9;"); wait(.8); check('another form keeps its own name', fr.evaluate(PP)['name'] == 'Hardhat')
    # p56: each form has its own model (loaded the first time it is needed)
    seen = []
    for i in range(10):
        g.q(f"PET.form={i};"); wait(.8)
        seen.append(fr.evaluate("[__k3dpet.f,__k3dpet.o&&__k3dpet.o.uuid,__k3dpet.o&&__k3dpet.o.visible,__k3dpet.m.filter(Boolean).filter(M=>M.o.visible).length]"))
        g.page.screenshot(path=f'{OUT}/form_{i}.png')
    check('every form shows its own model', [x[0] for x in seen] == list(range(10)) and len({x[1] for x in seen}) == 10 and all(x[2] and x[3] == 1 for x in seen), seen)
    g.q("PET.form=0;"); wait(.8); check('back to the first form reuses its model', fr.evaluate("__k3dpet.o.uuid") == seen[0][1])
    check('no page errors', not errs, errs[:3])
print('FAILS:', fails if fails else 'none')
