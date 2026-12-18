"""p71 cave fixes in 3D: a left click on the rock outcrop goes in from the south and from the north; inside, the hover label and
tile, the destination tile (gone on arrival), and the camera turns. python3 -I tests/k3d_cave_test.py [index.html]"""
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
    for name, (x, y) in [('south', (24, 88)), ('north', (21, 79))]:
        g.q("if(scene!=='world')leaveInst();"); wait(2)
        fr.evaluate(f"{D}.tp({x},{y})"); g.q(f"player.tx=player.px={x};player.ty=player.py={y};player.x={x}+.5;player.y={y}+.5;player.path=[];action=null;interact=null;")
        wait(1.5); fr.evaluate(f"{D}.walkToObj({D}.PICK.find(p=>p.t==='crag'))")
        t = time.time()
        while time.time() - t < 25 and g.q("scene") != 'cave': wait(.3)
        check('left click on the rock goes in (from the ' + name + ')', g.q("scene") == 'cave', g.q("[scene,player.tx,player.ty].join()"))
        wait(3)
    W, Hh = g.page.viewport_size['width'], g.page.viewport_size['height']
    # p75: the cave is underground (page tile y+200) and keeps the outside camera, so aim at an open floor tile
    mx, my = fr.evaluate("(()=>{for(const [x,y] of [[21,24],[21,22],[20,20],[22,19],[18,18],[24,18]]){const v=new (__dbg.camera.position.constructor)((x+.5)*1.15,0,(y+200.5)*1.15);v.project(__dbg.camera);const X=(v.x+1)/2*innerWidth,Y=(1-v.y)/2*innerHeight;if(X>40&&Y>40&&X<innerWidth-40&&Y<innerHeight-40)return [X,Y];}return [innerWidth/2,innerHeight/2]})()")
    g.page.mouse.move(mx, my); wait(.6)
    hv = fr.evaluate("document.getElementById('hover').textContent"); check('hover says Walk here', hv == 'Walk here', (hv, mx, my, W, Hh))
    check('hover tile shows', fr.evaluate("(()=>{let h=null;__dbg.scene.traverse(o=>{if(o.isMesh&&o.renderOrder===5&&o.geometry.type==='PlaneGeometry')h=o;});return !!(h&&h.visible)})()"))
    fr.evaluate(f"{D}.onTap({mx},{my})"); wait(.3)
    check('destination tile shows', fr.evaluate(f"{D}.marker.visible") is True)
    x0 = fr.evaluate("__dbg.camera.position.x")
    g.page.keyboard.down('ArrowLeft'); wait(1.0); g.page.keyboard.up('ArrowLeft'); wait(.3)
    check('camera turns in the cave', abs(fr.evaluate("__dbg.camera.position.x") - x0) > .5)
    wait(5)
    check('destination tile goes on arrival', fr.evaluate(f"{D}.marker.visible") is False)
    check('cave is brighter', fr.evaluate("__caveB.sun>1&&__caveB.amb>1") is True)
    check('no page errors', not errs, errs[:3])
    g.close()
print('FAILED:', fails) if fails else print('all passed')
