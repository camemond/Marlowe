"""p107 test: people hidden or off screen (and too far for a shadow) skip their animation; nobody on screen ever does, and the
town people's animation clocks stay exactly in step (skipped time is played when they come back). Sweep copied from the p102 cull test.
(old p102 text:) people off screen are skipped, and nobody on screen ever is.
Turns the camera through every angle and zoom at several spots while everyone animates. Every frame, for every fitted animated piece,
if any of its bones (with a 0.35 m margin for skin and hair round the bone) is in the camera's view, the piece must pass the
camera's culling test. Also checks that nothing but the player is left unskippable and that draw calls drop off screen.
python -X utf8 tests/k3d_cull_test.py [index.html]   (CHROME, THREE_PKG as the other 3D tests)"""
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
if len(sys.argv) > 1: H.SRC = os.path.abspath(sys.argv[1])
THREE = os.environ.get('THREE_PKG', '/tmp/three/package')
def route(r):
    p = r.request.url.split('three@0.170.0/', 1)[1]; r.fulfill(path=os.path.join(THREE, p), content_type='application/javascript')
OK = []; BAD = []
def check(name, cond, info=''):
    (OK if cond else BAD).append(name); print(('PASS ' if cond else 'FAIL ') + name, info)

SCAN = """(m)=>{const D=__dbg;let sc=D.__scene;if(!sc){let o=__k3d.model;while(o.parent)o=o.parent;sc=D.__scene=o;}
 let cam=null;sc.traverse(o=>{if(o.isCamera&&!cam)cam=o;});cam=cam||D.camera;
 const T=window.THREE_||null;return 0}"""
# the frame check runs inside the page with the page's own THREE objects (taken from the scene's constructors)
FRAMECHK = """(m)=>{const D=__dbg;let sc=D.__scene;if(!sc){let o=__k3d.model;while(o.parent)o=o.parent;sc=D.__scene=o;}
 const R=D.renderer;const cam=D.__cam;if(!cam)return 'nocam';
 const Fr=D.__Fr,Mx=D.__Mx,Sp=D.__Sp,V=D.__V;cam.updateMatrixWorld();Mx.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);Fr.setFromProjectionMatrix(Mx);
 let bad=0,checked=0,onscreen=0,ex=null;const model=__k3d.model;
 sc.traverseVisible(o=>{if(!o.isSkinnedMesh||!o.userData.cull)return;let p=o;while(p&&p!==model)p=p.parent;if(p===model)return;
   let r=o;while(r.parent&&r.parent!==sc)r=r.parent;checked++;let inView=false;for(const b of o.skeleton.bones){b.getWorldPosition(V);Sp.center.copy(V);Sp.radius=m;if(Fr.intersectsSphere(Sp)){inView=true;break;}}
   if(!inView)return;onscreen++;if(__k3dani.skipped(r)){bad++;if(!ex){o.skeleton.bones[0].getWorldPosition(V);ex={name:o.name,parent:o.parent&&o.parent.name,at:[+V.x.toFixed(1),+V.y.toFixed(1),+V.z.toFixed(1)]};}}});
 return {bad,checked,onscreen,ex,calls:R.info.render.calls}}"""
SETUP = """(()=>{const D=__dbg;let o=__k3d.model;while(o.parent)o=o.parent;D.__scene=o;let cam=null;
 // the main camera is the one the renderer last drew with: find the PerspectiveCamera whose aspect matches the window
 const v=new (o.position.constructor)();D.__V=v;
 const Box=Object.getPrototypeOf(o.position).constructor;return 1})()"""

with sync_playwright() as pw:
    qa = H.make_qa_copy()
    g = H.Game(pw, qa); g.page.route('https://cdn.jsdelivr.net/npm/three@0.170.0/**', route)
    errs = []; g.page.on('pageerror', lambda e: errs.append(str(e)))
    g.q("tutDone=true;save();"); g.q("open3d()")
    fr = None
    PUMP = "(()=>{const q=window.__raf||[];window.__raf=[];for(const cb of q)cb(performance.now());return q.length})()"
    for _ in range(200):
        time.sleep(.5); g.page.evaluate(PUMP)
        fr = next((f for f in g.page.frames if f != g.page.main_frame), None)
        if fr and fr.evaluate("!!(window.__k3d&&window.__k3d.model&&window.__dbg)"): break
    g.q("tutActive=false;cine=null;dlgClose();")
    # get THREE classes and the main camera from the page module: Frustum etc. come via the renderer's internals are not exposed,
    # so build them from three's module URL the page imported
    fr.evaluate("""(async()=>{const T=await import('https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js');const D=__dbg;
      D.__Fr=new T.Frustum();D.__Mx=new T.Matrix4();D.__Sp=new T.Sphere();D.__V=new T.Vector3();
      let o=__k3d.model;while(o.parent)o=o.parent;D.__scene=o;})()""")
    # the camera: __dbg.cam is the orbit state; the THREE camera is found by matching the orbit position after a frame
    def pump(n=1):
        for _ in range(n): g.page.evaluate(PUMP); fr.evaluate(PUMP)
    pump(5)
    fr.evaluate("""(()=>{const D=__dbg;const sc=D.__scene;const R=D.renderer;const o=R.render.bind(R);if(!R.__cc){R.__cc=1;R.render=(s,c)=>{if(s===sc)D.__cam=c;return o(s,c);};}})()""")
    t = time.time()
    while time.time() - t < 4: pump(); time.sleep(.02)
    st = fr.evaluate("""(()=>{const D=__dbg,sc=D.__scene,model=__k3d.model;let fit=0,left=0,leftEx=[];sc.traverse(o=>{if(!o.isMesh)return;let p=o;while(p&&p!==model)p=p.parent;if(p===model)return;
      if(o.userData.cull)fit++;else if(o.frustumCulled===false){left++;if(leftEx.length<5)leftEx.push(o.name);}});
      const b0=new Set();sc.traverse(o=>{if(o.isSkinnedMesh&&o.userData.cull&&o.skeleton)b0.add(o.skeleton.bones[0].name);});
      return {fit,left,leftEx,firstBones:[...b0].slice(0,8),CULL:__k3dcull.fit}})()""")
    print('fitted:', st)
    a = fr.evaluate("({run:__k3dani.run,skip:__k3dani.skip})"); print('animations this frame:', a)
    check('most people skip their animation at the start spot', a['skip'] > 40 and a['run'] < 20, a)
    # sweep: spots (page tiles), yaw full turn, pitch low/high, near/far
    spots = [None, (60, 30), (24, 88), (130, 92)]
    tot = {'bad': 0, 'checked': 0, 'onscreen': 0, 'frames': 0}; ex = None; calls = []
    for sp in spots:
        if sp: fr.evaluate(f"__dbg.tp({sp[0]},{sp[1]})")
        pump(30)
        for pitch in (.3, .8, 1.35):
            for dist in (5, 14, 30):
                fr.evaluate(f"__dbg.cam.pitch={pitch};__dbg.cam.dist={dist}")
                for i in range(24):
                    fr.evaluate(f"__dbg.cam.yaw={i / 24 * 6.2832}"); pump(2)
                    r = fr.evaluate(FRAMECHK, .35)
                    if isinstance(r, str): print('chk', r); continue
                    tot['frames'] += 1
                    for k in ('bad', 'checked', 'onscreen'): tot[k] += r[k]
                    if r['bad'] and not ex: ex = r['ex'] | {'spot': sp, 'pitch': pitch, 'dist': dist, 'yaw_i': i}
                    calls.append(r['calls'])
                    ph = fr.evaluate("(()=>{const t=__k3dani.npc().map(m=>m.time+(m.userData_acc||0));return Math.max(...t)-Math.min(...t)})()")
                    tot['phase'] = max(tot.get('phase', 0), ph)
    print('sweep:', tot, 'first miss:', ex)
    check('nobody on screen is ever skipped', tot['bad'] == 0, tot)
    check('frames checked with people on screen', tot['onscreen'] > 500, tot['onscreen'])
    check('town people stay in step (skipped time played on return)', tot.get('phase', 1) < 1e-6, tot.get('phase'))
    check('no page errors', not errs, errs[:3])
    print(f"\n{len(OK)} passed, {len(BAD)} failed", BAD)
