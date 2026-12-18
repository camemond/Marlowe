"""p65 coyote set in 3D: in the real game page, wearing the four pieces shows the coyote jacket, brush pants, arm guard and
trapper cap on the player (cap hides the hair), and taking them off brings the look back. Pictures go to OUT.
py -X utf8 tests/k3d_coyote_test.py [index.html]   (THREE_PKG = three@0.170.0 package dir)"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
H.SRC = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'index.html'))
THREE = os.environ.get('THREE_PKG', '/tmp/three/package'); OUT = os.environ.get('OUT', '/tmp/k3d_coy'); os.makedirs(OUT, exist_ok=True)
fails = []
def check(n, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + n + (' ' + str(info) if info else '')); (None if ok else fails.append(n))
def route(r):
    p = r.request.url.split('three@0.170.0/', 1)[1]; r.fulfill(path=os.path.join(THREE, p), content_type='application/javascript')
IDS = "['coy_jacket','coy_pants','coy_guard','coy_cap']"
MESH = ['Top_coyote_jacket', 'Pants_coyote', 'Gloves_coyote', 'Cap_coyote']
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
    wait(2)
    VIS = "(()=>{const r={};__k3d.model.traverse(o=>{if(" + str(MESH) + ".includes(o.name))r[o.name]=o.visible;if(/^Hair_/.test(o.name)&&o.visible)r.hair=1;if(o.name==='Hands')r.hands=o.visible;});return r})()"
    g.q("xp.defence=XPT[40];xp.marks=XPT[40];inv.fill(null);for(const id of " + IDS + "){addItem(id,1);equipItem(inv.findIndex(s=>s&&s.id===id));}")
    wait(1.5); v = fr.evaluate(VIS)
    check('all four pieces show', all(v.get(k) for k in MESH), v)
    check('cap hides the hair', not v.get('hair'), v)
    check('bare hands hidden', not v.get('hands'), v)
    for yaw, nm in ((0.6, 'front'), (3.6, 'back')):
        fr.evaluate(f"__dbg.cam&&(__dbg.cam.yaw={yaw},__dbg.cam.dist=4.5,__dbg.cam.pitch=.35)"); wait(1); g.page.screenshot(path=f'{OUT}/coyote_{nm}.png')
    g.q("for(const s of ['head','body','legs','hands'])unequip(s);")
    wait(1.5); v = fr.evaluate(VIS)
    check('taken off: pieces hidden', not any(v.get(k) for k in MESH), v)
    check('no page errors', not errs, errs[:3])
    g.close()
print('FAILED:', fails) if fails else print('all passed')
