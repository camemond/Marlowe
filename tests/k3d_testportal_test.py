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
with sync_playwright() as pw:
    g = H.Game(pw, qa); g.page.route('https://cdn.jsdelivr.net/npm/three@0.170.0/**', route)
    errs = []; g.page.on('pageerror', lambda e: errs.append(str(e)))
    # a real character to protect
    g.q("tutDone=true;xp.fishing=XPT[12];addItem('cash',77);bankAdd('bread',3);save();")
    real0 = g.page.evaluate("localStorage.getItem('marlowe-save-0.22')")
    check('settings has the Test Portal button', g.page.evaluate("document.getElementById('settp').textContent") == 'Test Portal')
    g.page.evaluate("document.getElementById('settp').click()")
    check('password box opens', g.page.evaluate("!!document.getElementById('tpin')") is True)
    g.page.fill('#tpin', 'wrong'); g.page.evaluate("document.getElementById('tpok').click()")
    check('wrong password refused', g.page.evaluate("document.getElementById('tperr').textContent") == 'Wrong password.' and g.q("TESTM") is False)
    g.page.fill('#tpin', 'innocent')
    with g.page.expect_navigation(timeout=60000):
        g.page.evaluate("document.getElementById('tpok').click()")
    g.page.wait_for_function('typeof window.__qa==="function"', timeout=60000); time.sleep(3.2)
    check('in the test portal after the reload', g.q("TESTM") is True)
    check('every skill level 70', g.q("SKILLS.every(([k])=>lvl(k)===70)") is True, g.q("JSON.stringify(SKILLS.map(([k])=>lvl(k)))"))
    check('health and nerve full', g.q("[hp,nv].join()") == '70,70', g.q("[hp,nv].join()"))
    eq = g.q("JSON.stringify(Object.fromEntries(Object.entries(equip).map(([k,v])=>[k,v&&v.id])))")
    check('titanium gear and the machete on', json.loads(eq) == {'head': 'mh_ti', 'body': 'pc_ti', 'legs': 'lg_ti', 'hands': None, 'weapon': 'machete', 'ammo': None}, eq)
    bk = json.loads(g.q("JSON.stringify(bank.map(b=>[b.id,b.n]))"))
    want = [['c_catfish', 10000], ['energy', 1000], ['coy_cap', 1], ['coy_jacket', 1], ['coy_pants', 1], ['coy_guard', 1], ['cbow', 1], ['garrows', 100000], ['wcbow', 1], ['wmachete', 1]]
    check('test bank', bk == want, bk)
    check('empty pack', g.q("inv.every(s=>!s)") is True, g.q("JSON.stringify(inv.filter(Boolean))"))
    check('outside the cave', g.q("[scene,player.tx,player.ty].join()") == 'world,21,87', g.q("[scene,player.tx,player.ty].join()"))
    check('story kept (no tutorial)', g.q("!tutActive") is True)
    check('banner shown', g.page.evaluate("document.getElementById('testban')&&document.getElementById('testban').textContent") == 'TEST PORTAL')
    check('settings button says leave', g.page.evaluate("document.getElementById('settp').textContent") == 'Leave Test Portal')
    check('crate in the world', g.q("objs.some(o=>o.tbank)&&SC.world.objs.some(o=>o.tbank)") is True)
    check('crate clickable (objk)', g.q("k3dOK=null;'tbank,23,87' in k3dObjKeys()") is True, g.q("k3dObjKeys()['tbank,23,87']"))
    # 3D: the crate is drawn and a click opens the bank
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
    check('crate drawn in 3D', fr.evaluate("!!(__k3dtb.g&&__k3dtb.g.visible)") is True)
    check('crate pickable in 3D', fr.evaluate("__dbg.PICK.some(p=>p.t==='tbank')") is True)
    check('3D player outside the cave', fr.evaluate("Math.hypot(__dbg.player.x-__k3dtb.p.x1,__dbg.player.y-__k3dtb.p.y1)<4") is True, fr.evaluate("[__dbg.player.x,__dbg.player.y,__k3dtb.p.x1,__k3dtb.p.y1].join()"))
    fr.evaluate("__dbg.walkToObj(__dbg.PICK.find(p=>p.t==='tbank'))")
    t = time.time()
    while time.time() - t < 15 and not g.q("bankOpen"): wait(.3)
    check('clicking the crate opens the bank', g.q("bankOpen") is True)
    g.page.screenshot(path=os.path.join(os.path.dirname(qa), 'portal.png'))
    print('picture', os.path.join(os.path.dirname(qa), 'portal.png'))
    # the real save is never written while in the portal
    g.q("addXp('attack',5000);save();")
    check('real save untouched', g.page.evaluate("localStorage.getItem('marlowe-save-0.22')") == real0)
    check('test save written', g.page.evaluate("!!localStorage.getItem('marlowe-save-0.22-test')") is True)
    # the cave is reachable from here
    g.q("closeBank();const o=objs.find(q=>q.type==='crag');goTo(o);")
    t = time.time()
    while time.time() - t < 20 and g.q("scene") != 'cave': wait(.3)
    check('walks into the cave from the spawn', g.q("scene") == 'cave')
    # leave
    with g.page.expect_navigation(timeout=60000):
        g.q("testLeave()")
    g.page.wait_for_function('typeof window.__qa==="function"', timeout=60000); time.sleep(3.2)
    check('back to the real character', g.q("TESTM") is False and g.q("lvl('fishing')") == 12 and g.q("lvl('attack')") < 70, g.q("[lvl('fishing'),lvl('attack')].join()"))
    check('real bank back', g.q("bank.some(b=>b.id==='bread')&&!bank.some(b=>b.id==='c_catfish')") is True)
    check('no page errors', not [e for e in errs + g.errors if 'font' not in e.lower()], errs + g.errors)
    g.close()
print('ALL PASS' if not fails else 'FAILED: ' + ', '.join(fails))
