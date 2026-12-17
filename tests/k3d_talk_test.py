"""p52 talking face (Cam picked option B, 17 Dec 2026): the dialogue box shows the speaker's 3D head, drawn by the 3D page.
Checks: each speaker with a 3D look gets 3D pictures (FACE3D.w), the mouth key follows the typing, the blink key closes the eyes,
a speaker without a look (the scrapper) and narration keep the old drawn face, closing the dialogue tells the page to stop.
Pictures of each portrait go to OUT. Run: python3 -I tests/k3d_talk_test.py [index.html]   (THREE_PKG = three@0.170.0 package dir)"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
H.SRC = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'index.html'))
THREE = os.environ.get('THREE_PKG', '/tmp/three/package'); OUT = os.environ.get('OUT', '/tmp/k3d_talk'); os.makedirs(OUT, exist_ok=True)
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
    g.q("dialog([{who:'you',text:'Warm-up.'}])"); wait(3); g.q("dlgClose()"); wait(.3)   # the first portrait builds the second renderer (slow in software GL)
    LINE = "Thirty years I walked this route. Every porch, every dog, every name on every box."
    for w in ['you', 'ray', 'manny', 'lin', 'wen', 'dale', 'dee', 'ruth', 'june', 'lenny', 'gus', 'sal', 'ellis', 'keeper', 'augie', 'scrapper']:
        g.q(f"dialog([{{who:'{w}',text:{LINE!r}}}])")
        ms = set()
        t = time.time()
        while time.time() - t < 2.2:
            g.page.evaluate(PUMP); fr.evaluate(PUMP); time.sleep(.03)
            v = fr.evaluate("__k3dtalk.on&&__k3dtalk.on.m"); ms.add(v)
        got = g.q(f"FACE3D.w==='{w}'&&performance.now()-FACE3D.t<1000")
        if w == 'scrapper': check('scrapper keeps the drawn face', not got)
        else:
            check(f'{w}: 3D face shows', got)
            check(f'{w}: the mouth moves while typing', len([m for m in ms if m and m > .3]) > 0 and len(ms - {None}) >= 3, sorted(x for x in ms if x is not None)[:6])
        import base64; open(f'{OUT}/{w}.png','wb').write(base64.b64decode(g.q("dlgCv.toDataURL()").split(',')[1]))
        g.q("dlgClose()"); wait(.3)
    # blink and mouth shapes: hold them through the page's own state
    g.q("dialog([{who:'ray',text:'Hm.'}])"); wait(1.5)
    g.q("window.__kt=k3dTalk;k3dTalk=()=>{}"); fr.evaluate("__k3dtalk.on={w:'ray',m:1,b:1}")
    fr.evaluate("__k3dtalk.t=0"); wait(.4)
    P = "(()=>{const P=__k3dtalk.m.ray;let t=0,b=0;for(const o of P.ms){const d=o.morphTargetDictionary;if(d.Talk!==undefined)t=Math.max(t,o.morphTargetInfluences[d.Talk]);if(d.Blink!==undefined)b=Math.max(b,o.morphTargetInfluences[d.Blink]);}return [t,b]})()"
    check('Talk and Blink keys are set on the portrait', fr.evaluate(P) == [1, 1], fr.evaluate(P))
    # p62: the head stays within a few degrees of its rest pose however long he talks (it used to pile up and spin round)
    fr.evaluate("__k3dtalk.on={w:'ray',m:.6,b:0}"); mx = 0
    for _ in range(40):
        wait(.5); mx = max(mx, fr.evaluate("(()=>{const P=__k3dtalk.m.ray;return P.hq?P.head.quaternion.angleTo(P.hq)*180/Math.PI:0})()"))
    check('head stays steady over 20 s of talking (under 6 degrees)', mx < 6, round(mx, 2))
    fr.evaluate("__k3dtalk.on={w:'ray',m:1,b:1}"); wait(.4)
    open(f'{OUT}/ray_open_shut.png','wb').write(base64.b64decode(g.q("dlgCv.toDataURL()").split(',')[1]))
    g.q("k3dTalk=window.__kt;dlgClose()"); wait(.4)
    check('closing the dialogue stops the portrait', fr.evaluate("__k3dtalk.on===null"))
    g.q("dialog([{who:'narr',text:'The wind picks up.'}])"); wait(.6)
    check('narration sends no face', fr.evaluate("__k3dtalk.on===null"))
    g.q("dlgClose()")
    check('no page errors', not errs, errs[:3])
    g.close() if hasattr(g, 'close') else None
print('FAILS:', fails if fails else 'none')
