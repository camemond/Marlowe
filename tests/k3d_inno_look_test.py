"""p74 Innolugu dressed in the cave: hair C, tie and square on his bones, sunglasses on; at 30% the glasses drop to the floor and
his eyes glow cyan (right) and purple (left). python3 -I tests/k3d_inno_look_test.py [index.html]  (SHOTS=dir for pictures)"""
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
    V = "window.__k3dinno"
    wait(3)
    check('his pieces loaded', fr.evaluate(f"!!({V}&&{V}.g&&{V}.floor)") is True)
    check('eyes split in two', fr.evaluate(f"{V}.eyes.length") == 2)
    check('sunglasses found on him', fr.evaluate(f"{V}.shades.length") > 0, fr.evaluate(f"{V}.shades.length"))
    hung = fr.evaluate("(()=>{let h=0;__dbg.scene.traverse(o=>{if(o.name==='Inno_hair'||o.name==='Inno_tie'||o.name==='Inno_square'){let p=o.parent;if(p&&p.isBone)h++;}});return h})()")
    check('hair, tie and square hang on his bones', hung == 3, hung)
    check('glasses on, eyes dark', fr.evaluate(f"{V}.shades.every(s=>s.visible)&&!{V}.floor.visible&&{V}.eyes[0].emissiveIntensity===0") is True)
    hp = fr.evaluate("(()=>{let p=null;__dbg.scene.traverse(o=>{if(o.name==='Inno_hair')p=o;});if(!p)return null;const v=new THREE.Vector3();p.getWorldPosition(v);return [v.x,v.y,v.z]})()") if fr.evaluate("typeof THREE!=='undefined'") else None
    PX, PY = os.environ.get('PPOS', '21,17').split(',')
    g.q("const n=innoN();n.ownAtk=1;n.cd=99;player.tx=player.px=PX;player.ty=player.py=PY;player.x=PX+.5;player.y=PY+.5;player.path=[];action=null;".replace('PX', PX).replace('PY', PY))
    wait(2.5)
    def shots(tag):
        if not os.environ.get('SHOTS'): return
        os.makedirs(os.environ['SHOTS'], exist_ok=True)
        for i, yaw in enumerate([float(v) for v in os.environ.get('YAWS', '3.14').split(',')]):
            fr.evaluate("if(window.__k3d&&__k3d.model)__k3d.model.visible=!os_hide".replace('os_hide', '1' if os.environ.get('HIDEME') else '0'))
            fr.evaluate(f"(()=>{{const c=__dbg.cam;c.pitch={float(os.environ.get('PITCH','.12'))};c.dist={float(os.environ.get('DIST','3'))};c.yaw={yaw};}})()"); wait(1.0)
            g.page.screenshot(path=os.path.join(os.environ['SHOTS'], '%s_%d.png' % (tag, i)))
    shots('on')
    g.q("const n=innoN();INNO.ph=3;n.glass=1;n.cd=99;"); wait(1.5)
    check('below 30%: glasses off him', fr.evaluate(f"{V}.shades.every(s=>!s.visible)") is True)
    check('glasses lie on the floor', fr.evaluate(f"{V}.floor.visible&&Math.abs({V}.floor.position.y)<.01") is True)
    e = fr.evaluate(f"[{V}.eyes[0].emissive.getHexString(),{V}.eyes[1].emissive.getHexString()]")
    check('eyes cyan right and purple left', e == ['38e8ff', 'b24bff'], e)
    vals = [fr.evaluate(f"{V}.eyes[0].emissiveIntensity") for _ in range(1)]; wait(.3); vals.append(fr.evaluate(f"{V}.eyes[0].emissiveIntensity"))
    check('eyes glow and flicker', max(vals) > 0 and vals[0] != vals[1], vals)
    if os.environ.get('EGS'):
        import json as _j
        for k, eg in enumerate(_j.loads(os.environ['EGS'])):
            fr.evaluate("e=>Object.assign(window.__innoEG,e)", eg); wait(.6); shots('off%d' % k)
    else: shots('off')
    g.q("innoReset();"); wait(1)
    check('reset puts the glasses back', fr.evaluate(f"{V}.shades.every(s=>s.visible)&&!{V}.floor.visible") is True)
    check('no page errors', not errs, errs[:3])
    g.close()
print('FAILED:', fails) if fails else print('all passed')
