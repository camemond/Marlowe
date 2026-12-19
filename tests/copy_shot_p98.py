"""p98 picture: Innolugu's copies up close in the cave (for the before/after of the merged copies).
python tests/copy_shot_p98.py <index.html> <out.png>"""
import os, sys, time
os.environ.setdefault('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
H.SRC = os.path.abspath(sys.argv[1]); OUT = sys.argv[2]
THREE = os.environ.get('THREE_PKG', '/tmp/three/package')
def route(r):
    p = r.request.url.split('three@0.170.0/', 1)[1]; r.fulfill(path=os.path.join(THREE, p), content_type='application/javascript')
qa = H.make_qa_copy()
PUMP = "(()=>{const q=window.__raf||[];window.__raf=[];const t=performance.now();for(const cb of q)cb(t);return q.length})()"
with sync_playwright() as pw:
    g = H.Game(pw, qa); g.page.route('https://cdn.jsdelivr.net/npm/three@0.170.0/**', route)
    g.q("tutDone=true;save();"); g.q("open3d()")
    fr = None
    for _ in range(160):
        time.sleep(.5); g.page.evaluate(PUMP); fr = next((f for f in g.page.frames if f != g.page.main_frame), None)
        if fr and fr.evaluate("!!(window.__k3d&&window.__k3d.model)"): break
    g.q("tutActive=false;cine=null;dlgClose();")
    def wait(sec):
        t = time.time()
        while time.time() - t < sec:
            g.page.evaluate(PUMP); fr.evaluate(PUMP); g.q("if(scene==='cave')hp=99;"); time.sleep(.03)
    D = "window.__dbg"; wait(2)
    fr.evaluate(f"{D}.tp(24,88)"); g.q("player.tx=player.px=24;player.ty=player.py=88;player.x=24.5;player.y=88.5;player.path=[];action=null;interact=null;")
    wait(1.5); fr.evaluate(f"{D}.walkToObj({D}.PICK.find(p=>p.t==='crag'))")
    t = time.time()
    while time.time() - t < 25 and g.q("scene") != 'cave': wait(.3)
    wait(2)
    fr.evaluate(f"{D}.tp(21,17+200)"); g.q("player.tx=player.px=21;player.ty=player.py=17;player.x=21.5;player.y=17.5;player.path=[];action=null;")
    wait(1)
    # copies out, nobody moves or swings: he stays put, the copies stand still
    g.q("const n=innoN();n.tx=n.px=21;n.ty=n.py=12;for(let k=0;k<20&&npcs.filter(q=>q.innoClone).length<6;k++)innoClones(n);n.tx=n.px=12;n.ty=n.py=8;n.x=12.5;n.y=8.5;let i=0;for(const q of npcs)if(q.innoClone){q.target=false;q.cd=999;q.tx=q.px=19+i%3;q.ty=q.py=19+(i>2?1:0);q.x=q.tx+.5;q.y=q.ty+.5;i++;}n.target=false;")
    wait(4)
    fr.evaluate(f"(()=>{{const c={D}.cam;c.pitch=.22;c.dist=4.6;c.yaw=3.14;}})()"); wait(1.5)
    print(g.q("npcs.filter(q=>q.innoClone).map(q=>[q.tx,q.ty,q.dead]).join('|')"), fr.evaluate("[...__k3dug.t.FT.foes.values()].filter(f=>f.type==='innoclone').map(f=>[f.x,f.y,f.g&&f.g.visible,f.g&&f.g.position.toArray().map(v=>v.toFixed(1)).join()]).join('|')"), fr.evaluate("__k3d.model.position.toArray().map(v=>v.toFixed(1)).join()"))
    g.page.screenshot(path=OUT); print('saved', OUT)
