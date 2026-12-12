"""Checks Cam's six approved actions (punch, throw, fishing, welding, lockpicking, death fall) play on the 3D player
inside the game (Settings -> 3D test). Same setup as k3d_test.py.
Run: python3 -I tests/k3d_anim_test.py [index.html]   (pictures go to /tmp/k3d_anim)"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
H.SRC = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'index.html'))
THREE = '/tmp/three/package'; OUT = '/tmp/k3d_anim'; os.makedirs(OUT, exist_ok=True)
fails = []
def check(n, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + n + (' ' + str(info) if info else '')); (None if ok else fails.append(n))
def route(r):
    p = r.request.url.split('three@0.170.0/', 1)[1]; r.fulfill(path=os.path.join(THREE, p), content_type='application/javascript')
qa = H.make_qa_copy()
with sync_playwright() as pw:
    g = H.Game(pw, qa); g.page.route('https://cdn.jsdelivr.net/npm/three@0.170.0/**', route)
    errs = []; g.page.on('pageerror', lambda e: errs.append(str(e)))
    g.q("tutDone=true;save();"); real = g.page.evaluate("localStorage.getItem('marlowe-save-0.22')")
    g.q("open3d()")
    fr = None
    PUMP = "(()=>{const q=window.__raf||[];window.__raf=[];const t=performance.now();for(const cb of q)cb(t);return q.length})()"
    def wait(sec):
        t = time.time()
        while time.time() - t < sec: fr.evaluate(PUMP); time.sleep(.03)
    for _ in range(120):
        time.sleep(.5); fr = next((f for f in g.page.frames if f != g.page.main_frame), None)
        if fr and fr.evaluate("!!(window.__k3d&&window.__k3d.model)"): break
    names = fr.evaluate("(()=>{const s=new Set();window.__k3d.model.traverse(o=>{if(o.animations)o.animations.forEach(a=>s.add(a.name))});return [...s]})()")
    hand = "(()=>{let b;window.__k3d.model.traverse(o=>{if(o.isBone&&/^handR$/.test(o.name))b=o});const v=b.getWorldPosition(new b.position.constructor());return [v.x,v.y,v.z]})()"
    wait(1); rest = fr.evaluate(hand)
    seqs = [('punch', ['Punch'], 'Relaxed', .35), ('throw', ['Throw'], 'Relaxed', .5),
            ('fish', ['FishCastRod', 'FishWaitRod'], 'FishWaitRod', .55), ('fishline', ['FishCastLine', 'FishWaitLine'], 'FishWaitLine', 1.2),
            ('weld', ['WeldStart', 'WeldLoop'], 'WeldLoop', .6), ('pick', ['PickStart', 'PickLoop'], 'PickLoop', 1.1),
            ('pickend', ['PickEnd'], 'Relaxed', .6),
            ('kick', ['Kick'], 'Relaxed', .6), ('sling', ['Slingshot'], 'Relaxed', 1.1), ('die', ['Die'], 'Die', 2.0)]
    for k, clips, end, shot_t in seqs:
        ok = fr.evaluate(f"window.__k3d.act('{k}')")
        seen = []; t0 = time.time(); moved = 0; shot = False
        while time.time() - t0 < 6:
            c = fr.evaluate("window.__k3d.clip")
            if not seen or seen[-1] != c: seen.append(c)
            h = fr.evaluate(hand); moved = max(moved, sum((a - b) ** 2 for a, b in zip(h, rest)) ** .5)
            if not shot and time.time() - t0 > shot_t:
                g.page.screenshot(path=f'{OUT}/{k}.png'); shot = True
            fr.evaluate(PUMP); time.sleep(.03)
        check(f'{k}: plays {clips} then {end}', ok and all(c in seen for c in clips) and seen[-1] == end, seen)
        check(f'{k}: the right hand moves', moved > .05, round(moved, 3))
    check('death fall: he stays down', fr.evaluate("window.__k3d.clip") == 'Die' and fr.evaluate("window.__k3d.clipTime") > 2.4, fr.evaluate("window.__k3d.clipTime"))
    fr.evaluate("window.__k3d.stopAct()"); wait(.5)
    check('stopAct brings him back to standing', fr.evaluate("window.__k3d.clip") == 'Relaxed')
    g.q("document.querySelector('#k3dw iframe').contentWindow.postMessage({marlowe3dAct:'weld'},'*')"); wait(1.5)
    check('the game can start an action by message', fr.evaluate("window.__k3d.clip") in ('WeldStart', 'WeldLoop'))
    g.q("document.querySelector('#k3dw iframe').contentWindow.postMessage({marlowe3dAct:'stop'},'*')"); wait(.4)
    check('and stop it', fr.evaluate("window.__k3d.clip") == 'Relaxed')
    g.q("save()")
    check('real save untouched', g.page.evaluate("localStorage.getItem('marlowe-save-0.22')") == real)
    check('no page errors', not errs, errs[:3])
print('ALL PASSED' if not fails else 'FAILED: ' + ', '.join(fails))
