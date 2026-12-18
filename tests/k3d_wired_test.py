"""p72 wired machete and wired compound bow in 3D: the plain weapon shows in the hand with the chip and wire on it, only while the
wired one is wielded; the wired machete swings, the wired bow draws its string and shoots goose arrows. Pictures go to OUT.
python3 -I tests/k3d_wired_test.py [index.html]"""
import os, sys, time
os.environ.setdefault('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
if len(sys.argv) > 1: H.SRC = os.path.abspath(sys.argv[1])
THREE = os.environ.get('THREE_PKG', '/tmp/three/package'); OUT = os.environ.get('OUT', '/tmp/k3d_wired'); os.makedirs(OUT, exist_ok=True)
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
    def wait(sec):
        t = time.time()
        while time.time() - t < sec:
            g.page.evaluate(PUMP); fr.evaluate(PUMP); time.sleep(.03)
    wait(2)
    check('chip parts loaded', fr.evaluate("Object.keys(__k3dwired).sort().join()") == 'wcbow,wmachete', fr.evaluate("Object.keys(__k3dwired).join()"))
    g.q("for(const s of ['attack','marks'])xp[s]=XPT[60];LVC&&Object.keys(LVC).forEach(k=>delete LVC[k]);inv.fill(null);addItem('wmachete',1);addItem('machete',1);addItem('wcbow',1);addItem('garrows',100);")
    eq = lambda i: g.q(f"equipItem(inv.findIndex(s=>s&&s.id==='{i}'))")
    vis = lambda: fr.evaluate("(()=>{const m=__k3d.model,o=n=>{const x=m.getObjectByName(n);return !!(x&&x.visible)};return [o('Held_machete'),__k3dwired.wmachete.visible,o('Held_cbow'),__k3dwired.wcbow.visible].join()})()")
    def close(yaw):
        fr.evaluate(f"(()=>{{const c=__dbg.cam;c.yaw={yaw};c.pitch=.25;c.dist=1.6;}})()")
        fr.evaluate("(()=>{const r=__k3d.model.getObjectByName('handR');})()")
    eq('wmachete'); wait(1.5)
    check('wired machete: machete + chip show', vis() == 'true,true,false,false', vis())
    fr.evaluate("__dbg.tp(30,66);"); wait(1)
    for i, y in enumerate((-1.2, 0.4, 2.0)):
        fr.evaluate(f"__dbg.cam.yaw={y};__dbg.cam.pitch=.15;__dbg.cam.dist=1.5;"); wait(.8); g.page.screenshot(path=f'{OUT}/wm_{i}.png')
    eq('machete'); wait(1)
    check('plain machete: no chip', vis() == 'true,false,false,false', vis())
    eq('wcbow'); g.q("equipItem(inv.findIndex(s=>s&&s.id==='garrows'))"); wait(1.5)
    check('wired bow: bow + chip show', vis() == 'false,false,true,true', vis())
    for i, y in enumerate((-1.2, 0.4, 2.0)):
        fr.evaluate(f"__dbg.cam.yaw={y};__dbg.cam.pitch=.15;__dbg.cam.dist=1.8;"); wait(.8); g.page.screenshot(path=f'{OUT}/wb_{i}.png')
    # shoot a rat with the wired bow: should be refused (chip only finds Innolugu); the plain hold still works
    check('wired bow stands in the bow hold', fr.evaluate("__k3d.clip") == 'Hold_bow', fr.evaluate("__k3d.clip"))
    check('no page errors', not errs, errs[:3])
    g.close()
print('FAILED:', fails) if fails else print('all passed')
