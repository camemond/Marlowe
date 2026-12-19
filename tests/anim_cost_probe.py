"""FPS fix 6 probe (animation cost): merges every person's shown pieces in place (3d-test/person_merge.js, before it is in the page) and times
the town before and after, like tests/town_perf_probe.py. python -X utf8 -I tests/person_merge_probe.py [index.html]
env: PERF_SIZE=desktop|phone, PERF_CPU=4 (processor slowed like a phone), PERF_GPU=1 (real GPU), PM_WHO=town|all."""
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
if len(sys.argv) > 1: H.SRC = os.path.abspath(sys.argv[1])
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THREE = os.environ.get('THREE_PKG', '/tmp/three/package')
GPU = os.environ.get('PERF_GPU', '1') == '1'
SIZE = os.environ.get('PERF_SIZE', 'phone')
WHO = os.environ.get('PM_WHO', 'all')
PM_JS = open(os.path.join(ROOT, '3d-test', 'person_merge.js'), encoding='utf8').read()
def route(r):
    p = r.request.url.split('three@0.170.0/', 1)[1]; r.fulfill(path=os.path.join(THREE, p), content_type='application/javascript')
_launch = None
def patched_launch(self_, **kw):
    if GPU: kw['args'] = ['--use-angle=d3d11', '--ignore-gpu-blocklist', '--enable-gpu-rasterization', '--disable-gpu-vsync', '--disable-frame-rate-limit']
    b = _launch(self_, **kw); nc = b.new_context
    def ctx(**k):
        if SIZE == 'phone': k.update(viewport={'width': 390, 'height': 844}, device_scale_factor=3, is_mobile=True, has_touch=True)
        else: k.update(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
        return nc(**k)
    b.new_context = ctx; return b
INSTR = """(()=>{const R=__dbg.renderer;if(R.__wrapped)return;R.__wrapped=1;const gl=R.getContext(),o=R.render.bind(R);
 window.__rt=0;R.render=(s,c)=>{const t=performance.now();o(s,c);gl.finish();window.__rt+=performance.now()-t;};})()"""
PUMP = """(yaw)=>{const D=window.__dbg,R=D.renderer;if(yaw!=null)D.cam.yaw=yaw;const q=window.__raf||[];window.__raf=[];window.__rt=0;
 const t=performance.now();for(const cb of q)cb(t);const ms=performance.now()-t;
 if(window.__perf&&q.length)window.__perf.push([+ms.toFixed(2),+window.__rt.toFixed(2),R.info.render.calls,R.info.render.triangles]);return q.length}"""
PEOPLE = """(()=>{const sc=__dbg.scene,out=[];for(const c of sc.children){if(c===__k3d.model)continue;let sk=0;c.traverseVisible(o=>{if(o.isSkinnedMesh)sk++;});if(sk)out.push(c);}return out})()"""
COUNT = """(()=>{const L=%s;let m=0,t=0;for(const c of L)c.traverseVisible(o=>{if(o.isMesh){m++;const g=o.geometry;t+=(g.index?g.index.count:g.attributes.position.count)/3;}});return {people:L.length,pieces:m,tris:Math.round(t)}})()""" % PEOPLE
with sync_playwright() as pw:
    _launch = type(pw.chromium).launch; type(pw.chromium).launch = patched_launch
    qa = H.make_qa_copy(); g = H.Game(pw, qa); g.page.route('https://cdn.jsdelivr.net/npm/three@0.170.0/**', route)
    errs = []; g.page.on('pageerror', lambda e: errs.append(str(e)))
    g.q("tutDone=true;save();"); g.q("open3d()")
    for _ in range(200):
        time.sleep(.5); g.page.evaluate("(()=>{const q=window.__raf||[];window.__raf=[];for(const cb of q)cb(performance.now());})()")
        fr = next((f for f in g.page.frames if f != g.page.main_frame), None)
        if fr and fr.evaluate("!!(window.__k3d&&window.__k3d.model&&window.__dbg)"): break
    fr.on('pageerror', lambda e: errs.append(str(e)))
    g.q("tutActive=false;cine=null;dlgClose();"); fr.evaluate(INSTR)
    fr.evaluate("async()=>{window.THREE=await import('three');}")
    fr.evaluate("(code)=>{(0,eval)(code);window.personMerge=personMerge;}", PM_JS)
    def pump(sec, sweep=False):
        t = time.time()
        while time.time() - t < sec:
            yaw = (time.time() - t) / sec * 6.2832 if sweep else None
            g.page.evaluate("(()=>{const q=window.__raf||[];window.__raf=[];for(const cb of q)cb(performance.now());})()"); fr.evaluate(PUMP, yaw)
    pump(5)
    if os.environ.get('PERF_CPU'):
        g.page.context.new_cdp_session(g.page).send('Emulation.setCPUThrottlingRate', {'rate': float(os.environ['PERF_CPU'])}); print('cpu slowed x', os.environ['PERF_CPU'])
    def seg(name, sec=8, dist=None):
        if dist: fr.evaluate(f"__dbg.cam.dist={dist}")
        pump(1.2); fr.evaluate("window.__perf=[]"); pump(sec, sweep=True)
        P = fr.evaluate("window.__perf"); fr.evaluate("window.__perf=null")
        if dist: fr.evaluate("__dbg.cam.dist=12")
        tot = sorted(p[0] for p in P); rnd = sorted(p[1] for p in P); med = lambda a: a[len(a) // 2] if a else 0
        print(f"== {name:30s} frame med {med(tot):6.2f} ms (render {med(rnd):6.2f})  p95 {tot[int(len(tot)*.95)] if tot else 0:6.2f}  calls {max(p[2] for p in P)}  tris {max(p[3] for p in P)}  frames {len(P)}", flush=True)
    print('size', SIZE, 'gpu', GPU, 'who', WHO)
    print('before:', fr.evaluate(COUNT))
    fr.evaluate("""(()=>{const M=THREE.AnimationMixer.prototype,u=M.update;window.__mx=0;window.__mxn=0;M.update=function(d){const t=performance.now();const r=u.call(this,d);window.__mx+=performance.now()-t;window.__mxn++;return r;};
      const sc=__dbg.scene,f=sc.updateMatrixWorld;window.__umw=0;sc.updateMatrixWorld=function(x){const t=performance.now();f.call(this,x);window.__umw+=performance.now()-t;};
      const R=__dbg.renderer,o2=R.render;})()""")
    for dist in (12,30):
        fr.evaluate(f"__dbg.cam.dist={dist}");pump(1.2);fr.evaluate("window.__perf=[];window.__mx=0;window.__mxn=0;window.__umw=0");pump(8,sweep=True)
        P=fr.evaluate("window.__perf");n=len(P);tot=sorted(p[0] for p in P);rnd=sorted(p[1] for p in P)
        print(f"dist {dist}: frames {n} frame med {tot[n//2]} render med {rnd[n//2]}  mixers/frame {fr.evaluate('window.__mxn')/n:.0f}  mixer ms/frame {fr.evaluate('window.__mx')/n:.2f}  world update ms/frame {fr.evaluate('window.__umw')/n:.2f}")
        fr.evaluate("window.__perf=null")
    print("people far (>15 m) at start:",fr.evaluate("(()=>{const p=__k3d.model.position;let a=0,b=0;for(const c of __dbg.scene.children){let sk=0;c.traverse(o=>{if(o.isSkinnedMesh)sk=1;});if(!sk||c===__k3d.model)continue;a++;if(c.position.distanceTo(p)>15)b++;}return [a,b]})()"))
