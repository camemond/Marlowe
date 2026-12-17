"""p59 titanium in 3D: the two wrecked pickups are built and clickable by the scrappers' camp, the titanium armor shows when worn
(helmet hides hair), and the angle grinder is in the hand while salvaging. Pictures go to OUT.
py -X utf8 tests/k3d_titanium_test.py [index.html]   (THREE_PKG = three@0.170.0 package dir)"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
H.SRC = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'index.html'))
THREE = os.environ.get('THREE_PKG', '/tmp/three/package'); OUT = os.environ.get('OUT', '/tmp/k3d_ti'); os.makedirs(OUT, exist_ok=True)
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
    wait(3)
    W = fr.evaluate("__dbg.PICK.filter(p=>p.name==='Wrecked pickup').map(p=>[p.box.min.x,p.box.min.z,p.box.max.x,p.box.max.z])")
    check('two clickable pickups', len(W) == 2, W)
    n = fr.evaluate("(()=>{let n=0;__k3d.scene?0:0;__dbg.scene.traverse(o=>{if(o.isMesh&&o.material&&o.material.name&&/ti_tint|tool_pk|tool_cab2/.test(o.material.name))n++;});return n})()")
    check('pickup meshes in the scene', n > 0, n)
    # wear the set, Defence 40
    g.q("xp.defence=XPT[40];xp.salvage=XPT[40];inv.fill(null);for(const id of ['pc_ti','lg_ti','mh_ti']){addItem(id,1);equipItem(inv.findIndex(s=>s&&s.id===id));}addItem('grinder',1);")
    wait(1.5)
    vis = fr.evaluate("(()=>{const r={};__k3d.model.traverse(o=>{if(/^Titanium_/.test(o.name))r[o.name]=o.visible;if(/^Hair_/.test(o.name)&&o.visible)r.hair=1;});return r})()")
    check('titanium armor shows', all(vis.get(k) for k in ('Titanium_plate_carrier', 'Titanium_leg_guards', 'Titanium_plated_helmet')), vis)
    check('helmet hides the hair', not vis.get('hair'), vis)
    # stand by the upright pickup (game tile 98,79.5) and salvage
    g.q("const o=SC.world.objs.find(o=>o.type==='tiwreck'&&o.v===0);player.x=player.tx=player.px=105;player.y=player.ty=player.py=80;player.path=[];")
    a = W[0]; fr.evaluate(f"__dbg.tp({round(a[2] / 1.15 + .5)},{round(a[3] / 1.15)})"); wait(2)
    g.page.screenshot(path=f'{OUT}/wrecks.png')
    g.q("startGather(SC.world.objs.find(o=>o.type==='tiwreck'&&o.v===0));")
    held = False
    for _ in range(40):
        g.q("gameTick();"); wait(.3)
        if fr.evaluate("!!(window.__k3d&&(()=>{let v=false;__k3d.model.traverse(o=>{if(o.name==='Held_grinder'&&o.visible)v=true;});return v})())"): held = True; break
    wait(1); g.page.screenshot(path=f'{OUT}/grinding.png')
    check('grinder in the hand while salvaging', held)
    check('no page errors', not errs, errs[:3])
    g.close()
print('FAILED:', fails) if fails else print('all passed')
