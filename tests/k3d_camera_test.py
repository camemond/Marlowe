"""3D camera controls (Cam, 12 Dec 2026): with a mouse only a middle-button drag turns the camera; a left or right drag does
not (left click still walks, right click still opens the menu); the arrow keys turn it, also while the game window has
focus; a one-finger touch drag still turns it and a long press still opens the menu.
Run: python3 -I tests/k3d_camera_test.py [index.html] [chromium]"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
H.SRC = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'index.html'))
EXE = sys.argv[2] if len(sys.argv) > 2 else None
THREE = '/tmp/three/package'; OUT = '/tmp/k3d_cam'; os.makedirs(OUT, exist_ok=True)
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
    C = f"{D}.cam"
    def yaw(): return fr.evaluate(f"{C}.yaw+','+{C}.pitch")
    box = g.page.evaluate("(()=>{const r=document.querySelector('#k3dw iframe').getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()")
    cx, cy = box[0] + box[2] * .45, box[1] + box[3] * .55
    m = g.page.mouse
    def drag(button):
        m.move(cx, cy); wait(.1); m.down(button=button)
        for i in range(1, 11): m.move(cx + i * 15, cy + i * 4); wait(.03)
        m.up(button=button); wait(.4)
    y0 = yaw(); drag('left'); y1 = yaw()
    check('left drag does not turn the camera', y0 == y1, (y0, y1))
    fr.evaluate(f"{D}.menuEl.style.display='none'")
    y0 = yaw(); drag('right'); y1 = yaw()
    check('right drag does not turn the camera', y0 == y1, (y0, y1))
    check('right click still opens the menu', fr.evaluate(f"{D}.menuEl.style.display") == 'block')
    fr.evaluate(f"{D}.menuEl.style.display='none'")
    y0 = yaw(); drag('middle'); y1 = yaw()
    check('middle drag turns the camera', y0 != y1, (y0, y1))
    # left click walks
    p0 = fr.evaluate(f"[{D}.player.x,{D}.player.y]")
    m.click(cx + 120, cy + 60); wait(3)
    p1 = fr.evaluate(f"[{D}.player.x,{D}.player.y]")
    check('left click still walks', p0 != p1, (p0, p1))
    # arrow keys with the 3D page focused, then with the game window focused
    fr.evaluate("document.body.focus()"); y0 = yaw()
    m.click(cx, cy, button='middle'); g.page.keyboard.down('ArrowLeft'); wait(.6); g.page.keyboard.up('ArrowLeft'); wait(.3); y1 = yaw()
    check('arrow key turns it (3D focused)', y0 != y1, (y0, y1))
    g.page.evaluate("document.querySelector('#k3dw iframe').blur();window.focus();document.body.focus()")
    g.page.evaluate("dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowRight'}))"); y0 = yaw(); wait(.6)
    g.page.evaluate("dispatchEvent(new KeyboardEvent('keyup',{key:'ArrowRight'}))"); wait(.3); y1 = yaw()
    check('arrow key turns it (game window focused)', y0 != y1, (y0, y1))
    y2 = yaw(); wait(.5); check('and stops on key up', y2 == yaw(), (y2, yaw()))
    # touch: one-finger drag turns, long press opens the menu (pointer events with pointerType touch)
    T = "(t,x,y)=>{const cv={D}.renderer.domElement;cv.dispatchEvent(new PointerEvent(t,{pointerId:7,pointerType:'touch',clientX:x,clientY:y,button:0,bubbles:true,isPrimary:true}))}"
    fr.evaluate(f"window.__T={T.replace('{D}', D)};{D}.renderer.domElement.setPointerCapture=()=>{{}}")   # synthetic pointers can't be captured
    y0 = yaw()
    fr.evaluate("(()=>{__T('pointerdown',300,300);for(let i=1;i<=10;i++)__T('pointermove',300+i*15,300);__T('pointerup',450,300);})()"); wait(.3)
    check('touch drag still turns the camera', y0 != yaw(), (y0, yaw()))
    fr.evaluate("__T('pointerdown',300,300)"); wait(.8); fr.evaluate("__T('pointerup',300,300)")
    check('touch long press still opens the menu', fr.evaluate(f"{D}.menuEl.style.display") == 'block')
    check('no page errors', not errs, errs[:3])
print('FAILS:', fails or 'none')
