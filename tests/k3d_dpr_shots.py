"""Before/after pictures for drawing the 3D view at a lower sharpness on phones (FPS option: pixel ratio).
Phone size (390x844 at devicePixelRatio 3, as an iPhone); the same frame drawn at pixel ratio 2 (now), 1.5 and 1.25.
python -X utf8 tests/k3d_dpr_shots.py <index.html> <out dir>"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
H.SRC = os.path.abspath(sys.argv[1]); OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
THREE = os.environ.get('THREE_PKG', '/tmp/three/package')
def route(r):
    p = r.request.url.split('three@0.170.0/', 1)[1]; r.fulfill(path=os.path.join(THREE, p), content_type='application/javascript')
_launch = None
def patched(self_, **kw):
    kw['args'] = ['--use-angle=d3d11', '--ignore-gpu-blocklist']; b = _launch(self_, **kw); nc = b.new_context
    b.new_context = lambda **k: nc(**{**k, 'viewport': {'width': 390, 'height': 844}, 'device_scale_factor': 3, 'is_mobile': True, 'has_touch': True}); return b
with sync_playwright() as pw:
    _launch = type(pw.chromium).launch; type(pw.chromium).launch = patched
    qa = H.make_qa_copy(); g = H.Game(pw, qa); g.page.route('https://cdn.jsdelivr.net/npm/three@0.170.0/**', route)
    g.q("tutDone=true;save();"); g.q("open3d()")
    PUMP = "(()=>{const q=window.__raf||[];window.__raf=[];for(const cb of q)cb(performance.now());return q.length})()"
    for _ in range(200):
        time.sleep(.5); g.page.evaluate(PUMP)
        fr = next((f for f in g.page.frames if f != g.page.main_frame), None)
        if fr and fr.evaluate("!!(window.__k3d&&window.__k3d.model&&window.__dbg)"): break
    g.q("tutActive=false;cine=null;dlgClose();")
    def pump(n):
        for _ in range(n): g.page.evaluate(PUMP); fr.evaluate(PUMP); time.sleep(.03)
    pump(150)
    print('dpr', fr.evaluate("devicePixelRatio"), 'now', fr.evaluate("__dbg.renderer.getPixelRatio()"))
    for view, cam in (('start', "__dbg.cam.dist=12"), ('close', "__dbg.cam.dist=6;__dbg.cam.pitch=.45"), ('far', "__dbg.cam.dist=30")):
        fr.evaluate(cam); pump(40)
        for r in (2, 1.5, 1.25):
            fr.evaluate(f"__dbg.renderer.setPixelRatio({r});__dbg.renderer.setSize(innerWidth,innerHeight);__dbg.renderer.render(__dbg.scene,__dbg.camera)")
            g.page.screenshot(path=os.path.join(OUT, f'{view}_{r}.png'))
        fr.evaluate("__dbg.renderer.setPixelRatio(2);__dbg.renderer.setSize(innerWidth,innerHeight)")
    print('done')
