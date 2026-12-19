"""p108 test: phones draw the 3D view at 1.5x, desktops at up to 2x; the hover label and tap targets still line up.
python -X utf8 tests/k3d_pxr_test.py [index.html]"""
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
    print('PASS' if ok else 'FAIL', name, info); (None if ok else fails.append(name))
SIZES = {'phone': dict(viewport={'width': 390, 'height': 844}, device_scale_factor=3, is_mobile=True, has_touch=True),
         'desktop': dict(viewport={'width': 1280, 'height': 720}, device_scale_factor=2)}
_launch = None; CUR = {}
def patched(self_, **kw):
    b = _launch(self_, **kw); nc = b.new_context; b.new_context = lambda **k: nc(**{**k, **CUR}); return b
with sync_playwright() as pw:
    _launch = type(pw.chromium).launch; type(pw.chromium).launch = patched
    for name, want in (('phone', 1.5), ('desktop', 2)):
        CUR.clear(); CUR.update(SIZES[name])
        qa = H.make_qa_copy(); g = H.Game(pw, qa); g.page.route('https://cdn.jsdelivr.net/npm/three@0.170.0/**', route)
        errs = []; g.page.on('pageerror', lambda e: errs.append(str(e)))
        g.q("tutDone=true;save();"); g.q("open3d()")
        PUMP = "(()=>{const q=window.__raf||[];window.__raf=[];for(const cb of q)cb(performance.now());return q.length})()"
        for _ in range(200):
            time.sleep(.5); g.page.evaluate(PUMP)
            fr = next((f for f in g.page.frames if f != g.page.main_frame), None)
            if fr and fr.evaluate("!!(window.__k3d&&window.__k3d.model&&window.__dbg)"): break
        g.q("tutActive=false;cine=null;dlgClose();")
        for _ in range(60): g.page.evaluate(PUMP); fr.evaluate(PUMP); time.sleep(.03)
        r = fr.evaluate("({pr:__dbg.renderer.getPixelRatio(),pxr:window.__k3dpxr,w:__dbg.renderer.domElement.width,cw:innerWidth,dpr:devicePixelRatio})")
        check(f'{name}: draws at {want}x', abs(r['pr'] - want) < 1e-6 and r['w'] == round(r['cw'] * want), r)
        # a person on screen: project their chest to the screen and hover there; the label must name something other than Walk here
        pt = fr.evaluate("""(()=>{const c=__dbg.camera,m=__k3d.model.position;let best=null;for(const o of __dbg.scene.children){if(o===__k3d.model||!o.visible)continue;let sk=0;o.traverse(q=>{if(q.isSkinnedMesh)sk=1;});if(!sk)continue;
           const v=o.position.clone();v.y+=1.1;v.project(c);if(Math.abs(v.x)>.6||Math.abs(v.y)>.6||v.z>1)continue;const d=o.position.distanceTo(m);if(!best||d<best.d)best={d,x:(v.x+1)/2*innerWidth,y:(1-v.y)/2*innerHeight};}return best})()""")
        if pt:
            box = g.page.query_selector('#k3dw').bounding_box()
            g.page.mouse.move(box['x'] + pt['x'], box['y'] + pt['y']); time.sleep(.2)
            for _ in range(10): g.page.evaluate(PUMP); fr.evaluate(PUMP); time.sleep(.03)
            lab = fr.evaluate("(document.getElementById('hover')||{}).textContent||''")
            check(f'{name}: hovering a person names them', lab and 'Walk here' not in lab, (pt, lab))
        else: check(f'{name}: a person on screen to hover', False)
        check(f'{name}: no page errors', not errs, errs[:3])
        g.close() if hasattr(g, 'close') else None
print('FAILS:', fails or 'none')
