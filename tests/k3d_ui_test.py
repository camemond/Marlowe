"""3D interface (Cam, 12 Dec 2026): the browser's own right-click menu never opens (game window and 3D view); the
interface's Run button and R key drive running in 3D and the 3D page's own Run button is gone; a click on the minimap walks
the 3D player there; the Map button opens the world map over the 3D view.
Run: python3 -I tests/k3d_ui_test.py [index.html] [chromium]"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
H.SRC = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'index.html'))
EXE = sys.argv[2] if len(sys.argv) > 2 else None
THREE = '/tmp/three/package'; OUT = '/tmp/k3d_ui'; os.makedirs(OUT, exist_ok=True)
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
    CM = "(el=>{const e=new MouseEvent('contextmenu',{bubbles:true,cancelable:true,button:2,clientX:200,clientY:200});el.dispatchEvent(e);return e.defaultPrevented})"
    check('no browser menu on the game window', g.page.evaluate(CM + "(document.getElementById('hud'))") and g.page.evaluate(CM + "(document.body)"))
    check('no browser menu in the 3D view', fr.evaluate(CM + "(document.body)") and fr.evaluate(CM + f"({D}.renderer.domElement)"))
    check('the 3D page has no Run button of its own', fr.evaluate("!document.getElementById('run')"))
    r0 = g.q("player.run")
    check('3D starts with the game\'s run setting', fr.evaluate(f"{D}.player.run") == r0, (r0, fr.evaluate(f"{D}.player.run")))
    g.page.click('#run'); wait(.5)
    check('the game\'s Run button turns 3D running off/on', fr.evaluate(f"{D}.player.run") == (not r0) and g.q("player.run") == (not r0))
    g.page.click('#run'); wait(.5)
    check('and back', fr.evaluate(f"{D}.player.run") == r0)
    fr.evaluate("dispatchEvent(new KeyboardEvent('keydown',{key:'r'}))"); wait(.5)
    check('R in the 3D view toggles the game\'s button too', g.q("player.run") == (not r0) and g.page.evaluate("document.getElementById('run').classList.contains('on')") == (not r0))
    fr.evaluate("dispatchEvent(new KeyboardEvent('keydown',{key:'r'}))"); wait(.5)
    p0 = fr.evaluate(f"[{D}.player.x,{D}.player.y]")
    b = g.page.evaluate("(()=>{const r=document.getElementById('mini').getBoundingClientRect();return [r.x+r.width*.62,r.y+r.height*.5]})()")
    g.page.mouse.click(*b); wait(4)
    p1 = fr.evaluate(f"[{D}.player.x,{D}.player.y]")
    check('a minimap click walks the 3D player', p0 != p1, (p0, p1))
    g.page.click('#wmb'); wait(.5)
    check('the Map button opens the world map', g.page.evaluate("getComputedStyle(document.getElementById('wmw')).display") == 'block')
    g.page.screenshot(path=OUT + '/map.png')
    check('no page errors', not errs, errs[:3])
print('FAILS:', fails or 'none')
