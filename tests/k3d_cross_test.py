"""p90: click crosses in 3D: yellow on a walk, red on an attack, at the click or the menu option; none without a click.
Pictures to OUT.  py -X utf8 tests/k3d_face_test.py [index.html]   (THREE_PKG = three@0.170.0 package dir)"""
import os, sys, time, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
H.SRC = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'index.html'))
THREE = os.environ.get('THREE_PKG', '/tmp/three/package'); OUT = os.environ.get('OUT', '/tmp/k3d_face'); os.makedirs(OUT, exist_ok=True)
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
    wait(2)
    g.q("for(const s of ['attack','strength','defence','health'])xp[s]=XPT[99];hp=99;SETS.ar=false;")
    idx = g.q("(()=>{const n=npcs.find(q=>q.type==='sdog'&&q.sx===10&&q.sy===62);n.tx=n.px=10;n.ty=n.py=62;n.hpMax=n.hp=9999;n.ar={x1:10,x2:10,y1:62,y2:62};player.tx=7;player.ty=62;player.x=7.5;player.y=62.5;player.path=[];player.route=[[7.5,62.5]];return npcs.indexOf(n)})()")
    wait(4); fr.evaluate("__dbg.cam&&(__dbg.cam.dist=7,__dbg.cam.pitch=.6)"); wait(1.5)
    XS = "JSON.stringify(__k3dxc.list())"
    # ground: a spot away from the dog
    W = fr.evaluate("[innerWidth,innerHeight]")
    fr.evaluate(f"__dbg.onTap({W[0]//4},{W[1]*3//4})"); wait(.1)
    l = json.loads(fr.evaluate(XS)); g.page.screenshot(path=os.path.join(OUT, 'cross_walk.png'))
    check('a ground click shows one yellow cross at the click', len(l) == 1 and 'rgb(242, 210, 27)' in l[0][2] and l[0][0] == f"{W[0]//4}px", l)
    wait(.7); check('it is gone after half a second', json.loads(fr.evaluate(XS)) == [])
    # the dog
    print('   dog', fr.evaluate(f"(()=>{{const f=__dbg.FT.foes.get({idx});return f&&[f.x,f.y,!!f.g]}})()"), 'me', fr.evaluate("[__dbg.player.x,__dbg.player.y]"))
    fr.evaluate(f"(()=>{{const f=__dbg.FT.foes.get({idx}),P=__dbg.player;P.x=f.x-2;P.y=f.y;P.path=[];}})()"); wait(2.5)
    sp = fr.evaluate("(()=>{__dbg.camera.updateMatrixWorld();for(const f of __dbg.FT.foes.values()){if(!f.g||!f.g.visible||f.dead)continue;const v=f.g.position.clone();v.y+=.25;v.project(__dbg.camera);const x=(v.x+1)/2*innerWidth,y=(1-v.y)/2*innerHeight;if(x>60&&x<innerWidth-260&&y>60&&y<innerHeight-160)return [Math.round(x),Math.round(y),f.name];}return null})()")
    print('   clicking', sp)
    fr.evaluate(f"__dbg.onTap({sp[0]},{sp[1]})"); wait(.1)
    l = json.loads(fr.evaluate(XS)); g.page.screenshot(path=os.path.join(OUT, 'cross_attack.png'))
    check('clicking an enemy shows one red cross at the click', sp and len(l) == 1 and 'rgb(232, 48, 42)' in l[0][2] and l[0][0] == f'{sp[0]}px', [sp, l])
    wait(.7)
    # a menu option: Walk here from the right-click menu, cross at the option
    fr.evaluate(f"__dbg.openMenu({W[0]*0.3},{W[1]*0.8})"); wait(.2)
    b = fr.evaluate("(()=>{const d=[...__dbg.menuEl.children].find(c=>/Walk here/.test(c.textContent));if(!d)return null;const r=d.getBoundingClientRect();d.dispatchEvent(new PointerEvent('pointerup',{clientX:r.x+5,clientY:r.y+5,bubbles:true}));return [r.x+5,r.y+5]})()")
    wait(.1); l = json.loads(fr.evaluate(XS))
    check('Walk here from the menu: yellow cross at the option', b is not None and len(l) == 1 and 'rgb(242, 210, 27)' in l[0][2] and l[0][0] == f"{b[0]}px", [b, l])
    wait(.7)
    # the game walking you (no click) shows nothing
    fr.evaluate("__dbg.walkTo(9,60)"); wait(.1)
    check('a walk with no click shows no cross', json.loads(fr.evaluate(XS)) == [])
    check('no page errors', not [e for e in errs if 'font' not in e.lower()], errs)
    g.close()
print('pictures in', OUT)
print('ALL PASS' if not fails else 'FAILED: ' + ', '.join(fails))
