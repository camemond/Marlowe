"""p73 Innolugu's server racks in the cave: drawn behind his 80% spot, facing the middle, lights blinking, the floor under them
blocked, his spot still reachable. python3 -I tests/k3d_rack_test.py [index.html]  (SHOTS=dir for pictures)"""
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
            g.page.evaluate(PUMP); fr.evaluate(PUMP); time.sleep(.03)
    wait(2); D = "window.__dbg"
    for name, (x, y) in [('south', (24, 88))]:
        g.q("if(scene!=='world')leaveInst();"); wait(2)
        fr.evaluate(f"{D}.tp({x},{y})"); g.q(f"player.tx=player.px={x};player.ty=player.py={y};player.x={x}+.5;player.y={y}+.5;player.path=[];action=null;interact=null;")
        wait(1.5); fr.evaluate(f"{D}.walkToObj({D}.PICK.find(p=>p.t==='crag'))")
        t = time.time()
        while time.time() - t < 25 and g.q("scene") != 'cave': wait(.3)
        check('left click on the rock goes in (from the ' + name + ')', g.q("scene") == 'cave', g.q("[scene,player.tx,player.ty].join()"))
        wait(3)
    R = "window.__k3drack"
    wait(2)
    check('racks loaded in the cave', fr.evaluate(f"!!({R}&&{R}.o&&{R}.o.visible)") is True)
    check('rack lights found', fr.evaluate(f"{R}.leds.length") > 0, fr.evaluate(f"{R}.leds.length"))
    a = fr.evaluate(f"{R}.leds[0].emissiveIntensity"); wait(.7); b = fr.evaluate(f"{R}.leds[0].emissiveIntensity")
    check('lights blink', abs(a - b) > .01, (a, b))
    tris = fr.evaluate(f"(()=>{{let n=0;{R}.o.traverse(m=>{{if(m.isMesh&&m.material.blending!==2)n+=(m.geometry.index?m.geometry.index.count:m.geometry.attributes.position.count)/3}});return n}})()")
    check('rack B is 230 tris', tris == 230, tris)
    fp = fr.evaluate(f"(()=>{{const o={R}.o,v=new THREE.Vector3(0,0,1).applyQuaternion(o.quaternion);return [{R}.at.x,{R}.at.y,v.x,v.z]}})()") if fr.evaluate("typeof THREE!=='undefined'") else None
    rot = fr.evaluate(f"(()=>{{const r={R}.o.rotation.y;return [Math.sin(r),Math.cos(r)]}})()")
    at = fr.evaluate(f"[{R}.at.x,{R}.at.y]")
    to = (21.5 - at[0], 16.5 - at[1]); l = (to[0] ** 2 + to[1] ** 2) ** .5
    check('fronts face the middle of the cave', rot[0] * to[0] / l + rot[1] * to[1] / l > .95, (rot, at))
    bl = g.q("[[28,12],[28,13],[29,12],[29,13]].every(([x,y])=>block[y*N+XO+x])")
    check('floor under the racks is blocked', bl is True)
    p = g.q("(()=>{const p=findPath(21,16,27,13);return p?p.length:-1})()")
    check('his 80% spot is still reachable', p and p > 0, p)
    if os.environ.get('SHOTS'):
        os.makedirs(os.environ['SHOTS'], exist_ok=True)
        g.q("player.tx=player.px=25;player.ty=player.py=15;player.x=25.5;player.y=15.5;player.path=[];"); wait(3)
        for i, yaw in enumerate([float(v) for v in os.environ.get('YAWS', '0,1.57,3.14,-1.57').split(',')]):
            fr.evaluate(f"(()=>{{const c=__dbg.cam;c.pitch=.32;c.dist={float(os.environ.get('DIST','8'))};c.yaw={yaw};}})()"); wait(1.2)
            g.page.screenshot(path=os.path.join(os.environ['SHOTS'], 'rack_%d.png' % i))
    check('no page errors', not errs, errs[:3])
    g.close()
print('FAILED:', fails) if fails else print('all passed')
