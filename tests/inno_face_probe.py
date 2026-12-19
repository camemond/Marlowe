"""Probe: attack Innolugu from behind, front and each side in the cave and log his facing every 0.3 s.
python tests/inno_face_probe.py [index.html]"""
import os, sys, time, math
os.environ.setdefault('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
if len(sys.argv) > 1: H.SRC = os.path.abspath(sys.argv[1])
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
    F = "[...__k3dug.t.FT.foes.values()].find(q=>q.type==='innocent')"
    ST = f"(()=>{{const f={F};return [f.x,f.y-200,+f.face.toFixed(2),+f.g.rotation.y.toFixed(2),f.tgt,f.busy,f.cur&&f.cur.getClip().name,!!f.rack]}})()"
    GS = "(()=>{const n=innoN();return [n.tx,n.ty,n.target,n.face,INNO.ph,n.cd,!!INNO.wind,action&&action.type]})()"
    # natural facing: find where he looks in the page, stand on the tile behind him (or 3 tiles back with ranged)
    def run(name, setup, ranged=False):
        g.q("innoReset();const n=innoN();n.hp=n.hpMax;n.target=false;n.tx=n.px=21;n.ty=n.py=14;n.x=21.5;n.y=14.5;n.cd=2;action=null;" + setup)
        wait(6)
        f = fr.evaluate(f"(()=>{{const f={F};return [f.x,f.y-200,f.g.rotation.y]}})()")
        a = f[2]; dx, dy = -round(math.sin(a)), -round(math.cos(a)); k = 3 if ranged else 1
        x, y = f[0] + dx*k, f[1] + dy*k
        if ranged: g.q("equip.weapon={id:'cbow'};invent=invent||[];")
        fr.evaluate(f"{D}.tp({x},{y}+200)"); g.q(f"player.tx=player.px={x};player.ty=player.py={y};player.x={x}+.5;player.y={y}+.5;player.path=[];action=null;")
        wait(.6); fr.evaluate(f"{D}.ftAttack({F}.q)")
        print(f"\n== {name}: he is at {f[:2]} looking {a:.2f}, you at {x},{y}")
        for k2 in range(16):
            wait(.3)
            if k2 % 2 == 0: print('  page', fr.evaluate(ST), ' game', g.q(GS))
    run('phase 1 behind', "")
    run('phase 2 behind (at the rack)', "n.target=true;n.hp=Math.floor(n.hpMax*.79);")
    run('phase 3 behind', "n.target=true;n.hp=Math.floor(n.hpMax*.29);")
