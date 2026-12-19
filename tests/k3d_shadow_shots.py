"""Before/after pictures for the shadow FPS options (Marlowe 26, FPS fix 3).
1) far: the town zoomed out, as now and with people over 12 m from you casting no shadow.
2) lag: the player moved by hand frame by frame at jogging speed (2 tiles a tick, 3.8 m/s); the shadow is redrawn every frame (now),
   every 2nd or every 4th frame; the picture is the worst frame (3 frames after a redraw), at 60 and 30 frames a second.
python -X utf8 tests/k3d_shadow_shots.py <index.html> <out dir>"""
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
    b.new_context = lambda **k: nc(**{**k, 'viewport': {'width': 1000, 'height': 700}}); return b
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
    shot = lambda n: g.page.screenshot(path=os.path.join(OUT, n + '.png'))
    # 1) far people
    fr.evaluate("__dbg.cam.dist=30"); pump(40)
    best = (-1, 0)
    for k in range(16):   # face the most people 12-30 m away
        fr.evaluate(f"__dbg.cam.yaw={k*0.3927}"); pump(6)
        n = fr.evaluate("""(()=>{const sc=__dbg.scene,m=__k3d.model.position,c=__dbg.camera;let n=0;for(const o of sc.children){if(o===__k3d.model)continue;let sk=0;o.traverse(q=>{if(q.isSkinnedMesh)sk=1;});
          if(!sk)continue;const d=o.position.distanceTo(m);if(d<=12||d>30)continue;const v=o.position.clone().project(c);if(Math.abs(v.x)<.75&&Math.abs(v.y)<.75&&v.z<1)n++;}return n})()""")
        if n > best[0]: best = (n, k * 0.3927)
    if os.environ.get('YAW'): best = (best[0], float(os.environ['YAW']))
    print('far people in view', best); fr.evaluate(f"__dbg.cam.yaw={best[1]}"); pump(40)
    fr.evaluate("__dbg.renderer.render(__dbg.scene,__dbg.camera)"); shot('far_before')
    fr.evaluate("""(()=>{const sc=__dbg.scene,m=__k3d.model.position;let n=0;for(const c of sc.children){if(c===__k3d.model)continue;let sk=0;c.traverse(o=>{if(o.isSkinnedMesh)sk=1;});
      if(!sk||c.position.lengthSq()<.01||c.position.distanceTo(m)<=12)continue;n++;c.traverse(o=>{if(o.isMesh){o.__cf=o.castShadow;o.castShadow=false;}});}
      __dbg.renderer.render(__dbg.scene,__dbg.camera);return n})()""")
    shot('far_after')
    fr.evaluate("__dbg.scene.traverse(o=>{if(o.__cf!==undefined){o.castShadow=o.__cf;delete o.__cf;}});__dbg.cam.dist=12"); pump(40)
    if os.environ.get('FAR_ONLY'): raise SystemExit
    # 2) lag: fixed camera, player slid along x by hand, the frame loop not run
    for fps in (60, 30):
        d = 3.83 / fps
        for N in (1, 2, 4):
            fr.evaluate(f"""(()=>{{const D=__dbg,R=D.renderer,m=__k3d.model;if(D.__x0===undefined){{D.__x0=m.position.x;D.__z0=m.position.z;}}
              const x0=D.__x0,z0=D.__z0,y=m.position.y;R.shadowMap.autoUpdate=false;
              D.camera.position.set(x0+.2,y+1.9,z0+3.1);D.camera.lookAt(x0+.3,y+.35,z0+.2);D.camera.updateMatrixWorld();
              for(let f=0;f<4;f++){{m.position.set(x0+f*{d},y,z0);m.updateMatrixWorld(true);if(f%{N}==0)R.shadowMap.needsUpdate=true;R.render(D.scene,D.camera);}}
              R.shadowMap.autoUpdate=true;}})()""")
            shot(f'lag_{fps}_{N}')
    print('done')
