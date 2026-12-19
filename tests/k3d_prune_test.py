"""p105 test: for every look in LOOKS, a person with the hidden spare parts taken out shows exactly the same pieces as one
dressed the old way; town people were pruned at load; no page errors. python -X utf8 tests/k3d_prune_test.py [index.html]"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
H.SRC = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else 'index.html')
THREE = os.environ.get('THREE_PKG', '/tmp/three/package')
def route(r):
    p = r.request.url.split('three@0.170.0/', 1)[1]; r.fulfill(path=os.path.join(THREE, p), content_type='application/javascript')
fails = []
def check(name, ok, info=''):
    print('PASS' if ok else 'FAIL', name, '' if ok else info); (None if ok else fails.append(name))
with sync_playwright() as pw:
    qa = H.make_qa_copy(); g = H.Game(pw, qa); g.page.route('https://cdn.jsdelivr.net/npm/three@0.170.0/**', route)
    errs = []; g.page.on('pageerror', lambda e: errs.append(str(e)))
    g.q("tutDone=true;save();"); g.q("open3d()")
    PUMP = "(()=>{const q=window.__raf||[];window.__raf=[];for(const cb of q)cb(performance.now());return q.length})()"
    for _ in range(200):
        time.sleep(.5); g.page.evaluate(PUMP)
        fr = next((f for f in g.page.frames if f != g.page.main_frame), None)
        if fr and fr.evaluate("!!(window.__k3d&&window.__k3d.model&&window.__k3dprune&&window.__dbg)"): break
    fr.on('pageerror', lambda e: errs.append(str(e)))
    for _ in range(60): g.page.evaluate(PUMP); fr.evaluate(PUMP)
    check('town people pruned at load', fr.evaluate("__k3dprune.n") > 1000, fr.evaluate("__k3dprune.n"))
    keys = fr.evaluate("Object.keys(__dbg.LOOKS)")
    bad = []
    for k in keys:
        r = fr.evaluate(f"__k3dprune.cmp({k!r})")
        if not r['same']: bad.append(k)
        print(f'   {k:10s} shown {r["shown"]:3d} parts left {r["left"]:4d} (of 727)')
    check(f'all {len(keys)} looks show the same pieces', not bad, bad)
    n = fr.evaluate("(()=>{let n=0;__dbg.scene.traverse(()=>n++);return n})()"); print('   objects in the scene', n)
    check('no page errors', not errs, errs[:3])
print('FAILS:', fails or 'none')
