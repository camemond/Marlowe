"""p82: the Innolugu test portal. Settings button, password, the test kit, the bank crate in 3D, the real save left alone,
and leaving. python3 -I tests/k3d_testportal_test.py [index.html]"""
import os, sys, time, json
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
PUMP = "(()=>{const q=window.__raf||[];window.__raf=[];const t=performance.now();for(const cb of q)cb(t);return q.length})()"
qa = H.make_qa_copy()
OUT='/tmp/inno_fix'
fails = []
def check(n, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + n + (' ' + str(info) if info else '')); (None if ok else fails.append(n))
OUT = os.environ.get('OUT', '/tmp/inno_rocks'); os.makedirs(OUT, exist_ok=True)
with sync_playwright() as pw:
    g = H.Game(pw, qa); g.page.route('https://cdn.jsdelivr.net/npm/three@0.170.0/**', route)
    errs = []; g.page.on('pageerror', lambda e: errs.append(str(e)))
    g.q("tutDone=true;save();")
    # into the test portal, the way Cam tests
    g.page.evaluate("document.getElementById('settp').click()"); g.page.fill('#tpin', 'innocent')
    with g.page.expect_navigation(timeout=60000):
        g.page.evaluate("document.getElementById('tpok').click()")
    g.page.wait_for_function('typeof window.__qa==="function"', timeout=60000); time.sleep(3.2)
    g.q("tutActive=false;cine=null;dlgClose();")
    fr = None
    for _ in range(160):
        time.sleep(.5); g.page.evaluate(PUMP); fr = next((f for f in g.page.frames if f != g.page.main_frame), None)
        if fr and fr.evaluate("!!(window.__k3d&&window.__k3d.model)"): break
    def wait(sec):
        t = time.time()
        while time.time() - t < sec:
            g.page.evaluate(PUMP); fr.evaluate(PUMP); time.sleep(.03)
    wait(3)
    g.q("goTo(objs.find(q=>q.type==='crag'))")
    t = time.time()
    while time.time() - t < 30 and g.q("scene") != 'cave': wait(.3)
    wait(3); check('in the cave through the test portal', g.q("TESTM") is True and g.q("scene") == 'cave')
    g.q("attackNpc(innoN())"); wait(2)
    # watch a volley: first sight, the fall, the landing, the clean-up
    g.q("innoRocks();"); seen = None; fell = False; shots = 0; landed = False; tiles_ok = False
    for i in range(140):
        wait(.05); g.q("hp=70")
        r = fr.evaluate("(()=>{const R=__k3drk;let vis=0,sh=0,n=0;for(const r of R.live.values())for(const d of r.d){n++;if(d.b.visible)vis++;if(d.sh.material.opacity>.2)sh++;}return [R.live.size,n,vis,sh,R.fx.length]})()")
        if r[0] and not seen:
            seen = r; gt = g.q("INNO.rock.length?INNO.rock[0].tiles.length:0"); tiles_ok = r[1] == gt
            check('boulder warning shows a shadow on every tile', r[1] >= 2 and r[3] == r[1] and r[2] == 0 and tiles_ok, [r, gt])
            g.page.screenshot(path=os.path.join(OUT, 'rocks_warning.png'))
        if r[2] and not fell:
            fell = True; g.page.screenshot(path=os.path.join(OUT, 'rocks_falling.png'))
        if seen and r[4] and not landed:
            landed = True; wait(.15); g.page.screenshot(path=os.path.join(OUT, 'rocks_landing.png'))
            check('lands when the rules land it (rock gone from the rules)', g.q("INNO.rock.length") == 0 or fr.evaluate("__k3drk.live.size") < seen[0])
        if landed and fell: break
    check('the boulder drops out of the roof before it lands', fell)
    check('breaks up on landing', landed)
    g.q("action=null;innoN().target=false;INNO.wind=null")   # p99: rocks come from his stomps; stop the fight so they stop
    t = time.time()
    OFF = "hp=70;action=null;innoN().target=false;INNO.wind=null"   # p99: keep the fight off (he stomps while it's on)
    while time.time() - t < 8 and g.q("INNO.rock.length"): wait(.2); g.q(OFF)
    for _ in range(15): wait(.2); g.q(OFF)
    t = time.time()
    while time.time() - t < 8 and fr.evaluate("__k3drk.fx.length"): wait(.2)
    check('pieces and dust cleared afterwards', fr.evaluate("__k3drk.fx.length") == 0 and fr.evaluate("__k3drk.live.size") == 0, [fr.evaluate("[__k3drk.fx.length,__k3drk.live.size,[...__k3drk.live.keys()].join()]"), g.q("JSON.stringify([INNO.rock.map(r=>[r.id,r.t]),innoN().target,action&&action.type,player.retal?1:0,INNO.ph,scene])")])
    check('80 triangles per boulder, smooth', fr.evaluate("(__k3drk.geo.index?__k3drk.geo.index.count:__k3drk.geo.attributes.position.count)/3") == 80 and fr.evaluate("!!__k3drk.geo.index"))
    # phase 2: none
    g.q("innoN().target=true;innoN().hp=Math.floor(innoN().hpMax*.7)"); wait(8)
    check('phase 2 (p99: he can stomp here too)', g.q("INNO.ph") == 2)
    # leaving clears everything
    g.q("innoN().hp=Math.floor(innoN().hpMax*.2)"); wait(6); g.q("innoRocks()"); wait(1.2)
    n3 = fr.evaluate("__k3drk.live.size"); check('boulders in phase 3', g.q("INNO.ph") == 3 and n3 >= 1, [g.q("INNO.ph"), n3])
    g.page.screenshot(path=os.path.join(OUT, 'rocks_phase3.png'))
    check('no page errors', not [e for e in errs if 'font' not in e.lower()], errs)
    g.page.evaluate("sessionStorage.removeItem('marlowe-test')")
    g.close()
print('pictures in', OUT)
print('ALL PASS' if not fails else 'FAILED: ' + ', '.join(fails))
