"""p79: the Nerve shields show an icon above your head in 3D (melee fist, ranged arrow, cybernetics eye chip), gone when
off, follows you. python3 -I tests/k3d_ovh_test.py [index.html]   SHOTS=<dir> saves a picture per shield and style."""
import os, sys, time
os.environ.setdefault('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
if len(sys.argv) > 1: H.SRC = os.path.abspath(sys.argv[1])
THREE = os.environ.get('THREE_PKG', '/tmp/three/package')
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
            g.page.evaluate(PUMP); fr.evaluate(PUMP); g.q("nv=99;"); time.sleep(.03)
    wait(2); O = "window.__k3dovh"
    check('nothing above your head with no shield', not fr.evaluate(f"!!({O}.spr&&{O}.spr.visible)"))
    fr.evaluate("window.__dbg.cam.dist=5;window.__dbg.cam.pitch=.35")
    g.q("perkOn.clear();for(const id of ['thick','grit','wind'])perkOn.add(id);"); wait(1)
    check('other perks show nothing above your head', not fr.evaluate(f"!!({O}.spr&&{O}.spr.visible)") and fr.evaluate(f"{O}.k") is None)
    g.q("perkOn.add('smel');"); wait(1)
    check('a shield shows with other perks on too', fr.evaluate(f"{O}.k==='smel'&&{O}.spr.visible") is True)
    for k in ['smel', 'srng', 'scyb']:
        g.q(f"perkOn.clear();perkOn.add('{k}');"); wait(1)
        st = fr.evaluate(f"[{O}.k,!!({O}.spr&&{O}.spr.visible),{O}.drawn]")
        check(k + ' icon above your head', st[0] == k and st[1] and st[2].startswith(k), st)
        hy = fr.evaluate(f"{O}.spr.position.y-window.__k3d.model.position.y")
        check(k + ' sits above the head', 1.9 < hy < 2.8, round(hy, 2))
        check(k + ' sits above the health bar (p100, like OSRS)', hy - .21 > 2.28 + .06, round(hy, 2))
        if os.environ.get('SHOTS'):
            for s in 'ABC':
                fr.evaluate(f"{O}.style='{s}'"); wait(.4); g.page.screenshot(path=os.path.join(os.environ['SHOTS'], f'ovh_{k}_{s}.png'))
            fr.evaluate(f"{O}.style='A'")
    if os.environ.get('SHOTS'):   # p100: with your health bar showing, as in a fight
        g.q("perkOn.clear();perkOn.add('smel');"); fr.evaluate("const T=window.__k3dug.t.FT;T.pbarT=performance.now();"); wait(.5)
        fr.evaluate("window.__dbg.cam.dist=3.2;window.__dbg.cam.pitch=.15"); wait(.5)
        fr.evaluate("const T=window.__k3dug.t.FT;T.pbarT=performance.now();"); wait(.3)
        g.page.screenshot(path=os.path.join(os.environ['SHOTS'], 'ovh_above_bar.png'))
        fr.evaluate("window.__dbg.cam.dist=5;window.__dbg.cam.pitch=.35"); g.q("perkOn.clear();perkOn.add('scyb');"); wait(.5)
    g.q("togglePerk('scyb');")   # same group: turns the cybernetics shield off
    wait(1)
    check('turned off: gone', not fr.evaluate(f"{O}.spr.visible"))
    g.q("perkOn.clear();perkOn.add('srng');"); wait(.6)
    x0 = fr.evaluate(f"{O}.spr.position.x-window.__k3d.model.position.x")
    g.q("player.path=[];"); fr.evaluate("window.__dbg.tp(window.__dbg.player.x+2,window.__dbg.player.y)"); wait(1)
    x1 = fr.evaluate(f"{O}.spr.position.x-window.__k3d.model.position.x")
    check('follows you', abs(x0 - x1) < .15, (round(x0, 2), round(x1, 2)))
    g.q("nv=0;perkTick();"); wait(.6)
    check('out of nerve: gone', not fr.evaluate(f"{O}.spr.visible"))
    check('no page errors', not errs, errs[:3])
    g.close()
print('FAILED:', fails) if fails else print('all passed')
