"""p106 test: every look and every enemy rendered dressed the p105 way (left) and merged (right) in the same pose, pixels
compared; town people and enemies were merged at load; the walking/idle clips still bind (no PropertyBinding warnings);
no page errors. Pictures to models/preview/merge/. python -X utf8 tests/k3d_merge_test.py [index.html]"""
import os, sys, time, base64
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
H.SRC = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else 'index.html')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'models', 'preview', 'merge'); os.makedirs(OUT, exist_ok=True)
THREE = os.environ.get('THREE_PKG', '/tmp/three/package')
def route(r):
    p = r.request.url.split('three@0.170.0/', 1)[1]; r.fulfill(path=os.path.join(THREE, p), content_type='application/javascript')
fails = []
def check(name, ok, info=''):
    print('PASS' if ok else 'FAIL', name, '' if ok else info); (None if ok else fails.append(name))
def save(name, url):
    open(os.path.join(OUT, name + '.png'), 'wb').write(base64.b64decode(url.split(',', 1)[1]))
with sync_playwright() as pw:
    qa = H.make_qa_copy(); g = H.Game(pw, qa); g.page.route('https://cdn.jsdelivr.net/npm/three@0.170.0/**', route)
    errs, warns = [], []; g.page.on('pageerror', lambda e: errs.append(str(e)))
    g.page.on('console', lambda m: warns.append(m.text) if 'PropertyBinding' in m.text or 'personMerge' in m.text else None)
    g.q("tutDone=true;save();"); g.q("open3d()")
    PUMP = "(()=>{const q=window.__raf||[];window.__raf=[];for(const cb of q)cb(performance.now());return q.length})()"
    for _ in range(200):
        time.sleep(.5); g.page.evaluate(PUMP)
        fr = next((f for f in g.page.frames if f != g.page.main_frame), None)
        if fr and fr.evaluate("!!(window.__k3d&&window.__k3d.model&&window.__k3dpm&&window.__dbg)"): break
    fr.on('pageerror', lambda e: errs.append(str(e)))
    for _ in range(80): g.page.evaluate(PUMP); fr.evaluate(PUMP); time.sleep(.05)
    pm = fr.evaluate("({n:__k3dpm.n,made:__k3dpm.made,skip:__k3dpm.skip})"); print('  ', pm)
    check('town people and enemies merged at load', pm['n'] > 300 and pm['made'] >= 30, pm)
    check('no piece skipped', not pm['skip'], pm['skip'])
    per = fr.evaluate("""(()=>{const out=[];for(const c of __dbg.scene.children){if(c===__k3d.model)continue;let sk=0,m=0;c.traverseVisible(o=>{if(o.isSkinnedMesh)sk++;if(o.isMesh)m++;});if(sk)out.push(m);}return out})()""")
    print(f'   people/enemies in the scene {len(per)}, pieces {sum(per)}, most on one {max(per)}')
    check('people in town are a few pieces each', len(per) > 30 and sum(per) / len(per) < 5, (len(per), sum(per)))
    bad = []
    for k in fr.evaluate("Object.keys(__dbg.LOOKS)"):
        for t, yaw in ((.37, .6), (.9, -2.4)):
            r = fr.evaluate(f"__k3dpm.cmp({k!r},{t},{yaw})")
            pct = r['diff'] / max(1, r['body']) * 100
            print(f"   {k:10s} t {t} pieces {r['pieces'][0]:2d} -> {r['pieces'][1]:2d}  differing pixels {r['diff']:4d} ({pct:.2f}%)  max {r['maxd']}")
            if pct > .5: bad.append((k, t, round(pct, 2)))
            if t == .37: save('look_' + k, r['png'])
    check('every look looks the same merged', not bad, bad)
    bad = []
    for k in fr.evaluate("Object.keys(__dbg.ENEMY_GLB||{})") or ['rat', 'srat', 'coon', 'punk', 'scrap', 'vet', 'cscrap', 'cbrute', 'goose', 'sdog', 'coyote']:
        r = fr.evaluate(f"__k3dpm.cmpE({k!r})")
        if 'err' in r: bad.append((k, r['err'])); continue
        pct = r['diff'] / max(1, r['body']) * 100
        print(f"   enemy {k:8s} pieces {r['pieces'][0]:2d} -> {r['pieces'][1]:2d}  differing pixels {r['diff']:4d} ({pct:.2f}%)  max {r['maxd']}")
        if pct > .5: bad.append((k, round(pct, 2)))
        save('enemy_' + k, r['png'])
    check('every enemy looks the same merged', not bad, bad)
    check('clips still bind (no PropertyBinding warnings)', not warns, warns[:3])
    check('no page errors', not errs, errs[:3])
print('FAILS:', fails or 'none')
