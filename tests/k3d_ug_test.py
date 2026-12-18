"""p75: Innolugu's cave as its own underground area (OSRS-style), walked by the normal 3D player.
Goes in by the rock, checks the page is underground, the compass/minimap get the heading there, walking turns you the way
you walk, the game follows the page's tile, minimap clicks, loot on the cave floor, attacking Innolugu, and leaving.
python3 -I tests/k3d_ug_test.py [index.html]"""
import os, sys, time, math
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
def adiff(a, b): d = (a - b + math.pi) % (2 * math.pi) - math.pi; return abs(d)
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
    # in by the rock, as a player would
    fr.evaluate(f"{D}.tp(24,88)"); g.q("player.tx=player.px=24;player.ty=player.py=88;player.x=24.5;player.y=88.5;player.path=[];action=null;interact=null;")
    wait(1.5); fr.evaluate(f"{D}.walkToObj({D}.PICK.find(p=>p.t==='crag'))")
    t = time.time()
    while time.time() - t < 25 and g.q("scene") != 'cave': wait(.3)
    wait(3)
    check('in the cave', g.q("scene") == 'cave')
    check('page is underground (not a story room)', fr.evaluate("__k3dug.on&&!__ch.on") is True)
    py = fr.evaluate(f"[{D}.player.x,{D}.player.y]"); gt = g.q("[player.tx,player.ty]")
    check('page tile = cave tile + UGY', py[1] - 200 == gt[1] and py[0] == gt[0], (py, gt))
    check('model stands on its tile', fr.evaluate(f"Math.abs(__k3d.model.position.z-({D}.player.y+.5)*1.15)<.3") is True)
    check('cave set drawn', fr.evaluate("!!(__k3dug.st&&__k3dug.st.group.visible)") is True)
    # compass and minimap
    check('game gets the heading underground', g.q("!!(K3V&&K3V.ug)") is True, g.q("JSON.stringify(K3V)"))
    check('minimap turns with the camera in the cave', g.q("k3dMini()") is True)
    y0 = g.q("K3V.yaw"); g.page.keyboard.down('ArrowLeft'); wait(1.0); g.page.keyboard.up('ArrowLeft'); wait(.4)
    check('compass heading follows the camera', abs(g.q("K3V.yaw") - y0) > .3, (y0, g.q("K3V.yaw")))
    # walking: you face the way you walk; the game follows the page's tile
    fr.evaluate("__k3dug.t.ugWalk(16,16)"); wait(6)
    check('walked to 16,16', fr.evaluate(f"[{D}.player.x,{D}.player.y-200].join()") == '16,16', fr.evaluate(f"[{D}.player.x,{D}.player.y].join()"))
    check('game tile follows', g.q("[player.tx,player.ty].join()") == '16,16', g.q("[player.tx,player.ty].join()"))
    fr.evaluate("__k3dug.t.ugWalk(25,16)"); wait(1.2)
    r = fr.evaluate("__k3d.model.rotation.y"); check('faces east while walking east', adiff(r, math.pi / 2) < .35, r)
    wait(5)
    fr.evaluate("__k3dug.t.ugWalk(18,16)"); wait(1.2)
    r = fr.evaluate("__k3d.model.rotation.y"); check('faces west while walking west', adiff(r, -math.pi / 2) < .35, r)
    wait(5)
    # minimap click (the game posts cave tiles)
    g.q("document.querySelector('#k3dw iframe').contentWindow.postMessage({marlowe3dWalk:{x:20,y:20}},'*')"); wait(5)
    check('minimap click walks in the cave', fr.evaluate(f"[{D}.player.x,{D}.player.y-200].join()") == '20,20', fr.evaluate(f"[{D}.player.x,{D}.player.y].join()"))
    # loot on the cave floor
    g.q("ground.push({id:'eyechip',n:1,x:22,y:21,sc:'cave',t:performance.now()})"); wait(1)
    check('cave loot shows in 3D', fr.evaluate("__k3dug.t.FT.gnd.has('eyechip,22,221')") is True)
    n0 = g.q("countItem('eyechip')"); fr.evaluate("__k3dug.t.ftTake(__k3dug.t.FT.gnd.get('eyechip,22,221').q)"); wait(5)
    check('cave loot can be taken', g.q("countItem('eyechip')") == n0 + 1)
    # hover and attack Innolugu
    xy = fr.evaluate("(()=>{const v=__k3dug.t.CV.inno.position.clone();v.y+=1.2;v.project(__dbg.camera);return [(v.x+1)/2*innerWidth,(1-v.y)/2*innerHeight]})()")
    fr.evaluate(f"__k3dug.t.ugHover({xy[0]},{xy[1]})")
    check('Innolugu is a normal 3D foe (p76)', fr.evaluate("[...__k3dug.t.FT.foes.values()].some(f=>f.type==='innocent'&&f.g===__k3dug.t.CV.inno)") is True)
    check('hover says Attack Innolugu', fr.evaluate("document.getElementById('hover').textContent").startswith('Attack Innolugu'), fr.evaluate("document.getElementById('hover').textContent"))
    g.q("hp=99");
    hp0 = g.q("innoN().hp"); fr.evaluate(f"__k3dug.t.ugTap({xy[0]},{xy[1]})"); wait(12)
    check('attack starts a fight', g.q("!!(action&&action.type==='fight')") is True)
    check('Innolugu takes damage or you swing', g.q("innoN().hp") < hp0 or g.q("player.punch>0") is True, (hp0, g.q("innoN().hp")))
    fa = fr.evaluate("(()=>{const m=__k3d.model,I=__k3dug.t.CV.inno.position;const w=Math.atan2(I.x-m.position.x,I.z-m.position.z);let d=w-m.rotation.y;d=Math.atan2(Math.sin(d),Math.cos(d));return Math.abs(d)})()")
    check('you face Innolugu in the fight', fa < .4, fa)
    check('his health bar shows in the fight', fr.evaluate("[...__k3dug.t.FT.foes.values()].some(f=>f.type==='innocent'&&f.bar.s.visible)") is True)
    check('page player stays underground in the fight', fr.evaluate(f"{D}.player.y") >= 200)
    # leave
    fr.evaluate("__k3dug.t.caveSend({a:'leave'})")
    t = time.time()
    while time.time() - t < 25 and g.q("scene") != 'world': wait(.3)
    wait(2)
    check('leaving goes back up', g.q("scene") == 'world')
    check('page back in town', fr.evaluate(f"!__k3dug.on&&{D}.player.y<100") is True, fr.evaluate(f"[{D}.player.x,{D}.player.y]"))
    check('cave hidden', fr.evaluate("!__k3dug.st.group.visible") is True)
    check('minimap back on the town', g.q("!!(K3V&&!K3V.ug&&k3dMini())") is True)
    check('no page errors', not errs, errs[:3])
    g.close()
print('FAILED:', fails) if fails else print('all passed')
