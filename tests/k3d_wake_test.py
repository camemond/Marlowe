"""p54 blackout wake-up in 3D (Cam picked option B, 17 Dec 2026).
Checks: povPlay raises the 3D view over the black screen and asks the page to play; the page builds the room, forces shadows on
(even with Lighting off), blurs and opens the eyelids, Gus's shadow copy has the 45% shorter head; at the end the page throws the
room away, puts Lighting back, answers, and the game lowers the 3D view and calls done; it plays to the end on its own; without a
ready 3D view the old 2D drawing plays. Pictures at a few moments go to OUT.
Run: python3 -I tests/k3d_wake_test.py [index.html]   (THREE_PKG = three@0.170.0 package dir)"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
H.SRC = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'index.html'))
THREE = os.environ.get('THREE_PKG', '/tmp/three/package'); OUT = os.environ.get('OUT', '/tmp/k3d_wake'); os.makedirs(OUT, exist_ok=True)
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
    wait(1); check('game knows the 3D view is ready', g.q("!!k3dReadyAt"))
    fr.evaluate("__dbg.renderer.shadowMap.enabled=false")   # as with Lighting off
    g.q("window.__wd=0;povPlay(()=>{window.__wd=1})"); wait(1.5)
    check('3D view raised over the black screen', g.q("document.getElementById('k3dw').style.zIndex") == '60')
    check('page plays the scene', fr.evaluate("__k3dwake.on&&!!__k3dwake.s"))
    check('no 2D wake canvas', g.q("![...document.querySelectorAll('canvas')].some(c=>c.style.zIndex==='59')"))
    check('shadows on while it plays', fr.evaluate("__dbg.renderer.shadowMap.enabled"))
    check("Gus's shadow head 45% shorter", fr.evaluate("__k3dwake.s.P.gus.sh.getObjectByName('head').scale.y") == .55)
    check('blurred as your eyes open', 'blur' in fr.evaluate("__dbg.renderer.domElement.style.filter"))
    import base64
    for T in [2.5, 4.5, 6.5, 9.5, 11.5]:
        fr.evaluate(f"__k3dwake.seek({T})"); wait(.6)
        g.page.screenshot(path=f'{OUT}/wake_{T}.png')
    check('blur gone once your eyes are open', fr.evaluate("__dbg.renderer.domElement.style.filter") == '')
    fr.evaluate("__k3dwake.seek(12.8)"); wait(1.5)
    check('scene ended', not fr.evaluate("__k3dwake.on") and fr.evaluate("__k3dwake.s===null") and fr.evaluate("!__k3dwake.el"))
    check('Lighting put back', fr.evaluate("__dbg.renderer.shadowMap.enabled") is False)
    check('done called', g.q("window.__wd") == 1)
    check('3D view lowered again', g.q("document.getElementById('k3dw').style.zIndex") == '0')
    fr.evaluate("__dbg.renderer.shadowMap.enabled=true")
    # plays to the end by itself (built again from nothing)
    g.q("window.__wd=0;povPlay(()=>{window.__wd=1})"); t0 = time.time()
    while time.time() - t0 < 40 and g.q("window.__wd") != 1: wait(.5)
    check('plays to the end on its own', g.q("window.__wd") == 1, round(time.time() - t0, 1))
    check('the town shows again after', fr.evaluate("!__k3dwake.on"))
    check('takes about 13 s', 12 < time.time() - t0 < 20, round(time.time() - t0, 1))
    # the game stops waiting: the page stops too
    fr.evaluate("window.__wk0=0;window.postMessage({marlowe3dWake:1},'*')"); wait(1); on = fr.evaluate("__k3dwake.on")
    fr.evaluate("window.postMessage({marlowe3dWake:0},'*')"); wait(1)
    check('a stop message ends it', on and not fr.evaluate("__k3dwake.on") and fr.evaluate("__k3dwake.s===null"))
    # no ready 3D view: the old 2D drawing
    g.q("window.__rd=k3dReadyAt;k3dReadyAt=0;window.__wd=0;povPlay(()=>{window.__wd=1})"); wait(.5)
    check('without the 3D view the 2D wake-up plays', g.q("[...document.querySelectorAll('canvas')].some(c=>c.style.zIndex==='59')") and not fr.evaluate("__k3dwake.on"))
    g.q("k3dReadyAt=window.__rd")
    check('no page errors', not errs, errs[:3])
print('FAILS:', fails if fails else 'none')
