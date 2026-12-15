"""Fabrication welding in the 3D test (15 Dec 2026, Cam: "go ahead" on the weld fixes):
- Sal's workbench can be clicked in 3D (Use), and arriving at it opens the game's own make window (k3dAct 'bench');
- while the game fabricates (action make, sk fab) it sends act {type:'weld'}, and the page plays WeldStart then WeldLoop,
  steps up to the bench, shows the torch (in its welding grip) and the hood, and turns on the hood key on the hair with
  its scalp patch (a worn hat comes off for the weld);
- walking off stops the make and the weld, and the hat comes back.
Run: python3 -I tests/k3d_weld_test.py [index.html] [chromium]   (picture in /tmp/k3d_weld)
Needs playwright (pip) and a Chromium; three.js 0.170.0 unpacked in /tmp/three/package (npm pack three@0.170.0)."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
H.SRC = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'index.html'))
EXE = sys.argv[2] if len(sys.argv) > 2 else None
THREE = '/tmp/three/package'; OUT = '/tmp/k3d_weld'; os.makedirs(OUT, exist_ok=True)
fails = []
def check(n, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + n + (' ' + str(info) if info else '')); (None if ok else fails.append(n))
def route(r):
    p = r.request.url.split('three@0.170.0/', 1)[1]; r.fulfill(path=os.path.join(THREE, p), content_type='application/javascript')
qa = H.make_qa_copy()
with sync_playwright() as pw:
    if EXE:
        _l = pw.chromium.launch
        pw.chromium.launch = lambda **k: _l(executable_path=EXE, **k)
    g = H.Game(pw, qa); g.page.route('https://cdn.jsdelivr.net/npm/three@0.170.0/**', route)
    errs = []; g.page.on('pageerror', lambda e: errs.append(str(e)))
    g.q("tutDone=true;save();")
    g.q("open3d()")
    fr = None
    PUMP = "(()=>{const q=window.__raf||[];window.__raf=[];const t=performance.now();for(const cb of q)cb(t);return q.length})()"
    def wait(sec, until=None):
        t = time.time()
        while time.time() - t < sec:
            g.page.evaluate(PUMP); fr.evaluate(PUMP); time.sleep(.03)
            if until and fr.evaluate(until): return True
        return False
    for _ in range(160):
        time.sleep(.5); g.page.evaluate(PUMP); fr = next((f for f in g.page.frames if f != g.page.main_frame), None)
        if fr and fr.evaluate("!!(window.__k3d&&window.__k3d.model)"): break
    D = "window.__dbg"; K = "window.__k3d"
    wait(2)
    q = fr.evaluate(f"(()=>{{const q={D}.PICK.find(p=>p.t==='workbench');return q?[q.act,q.x1,q.y1,{D}.skVerb(q),{D}.skOpts(q).map(o=>o[0]+o[1])]:null}})()")
    check('workbench is clickable with Use', bool(q) and q[0] == 'bench' and q[3] == 'Use ' and q[4] == ['Use Workbench'], q)
    # a hat on, so we can see it come off for the weld
    g.q("look.hat='snap';look.hair='crop';save();if(!countItem('hammer'))addItem('hammer',1);addItem('tin',20);renderInv();")
    wait(1)
    # walk to the bench through the page (as a click would)
    fr.evaluate(f"(()=>{{const q={D}.PICK.find(p=>p.t==='workbench');{D}.walkToObj(q);}})()")
    ok = wait(25, f"!{D}.player.moving&&!{D}.player.path.length")
    wait(1.5)
    check('make window opens at the bench', g.q("document.getElementById('makew').classList.contains('open')"), g.q("[player.tx,player.ty]"))
    g.q("startMake('fab',RECIPES.fab.find(r=>r[0]==='washers'),20)")
    ok = wait(8, f"{K}.clip==='WeldLoop'")
    check('weld plays (WeldStart then WeldLoop)', ok, fr.evaluate(f"{K}.clip"))
    vis = fr.evaluate("""(()=>{const m=window.__k3d.model,out={};m.traverse(o=>{let v=true,y=o;while(y){if(!y.visible)v=false;y=y.parent;}
        if(v&&(o.name==='Held_torch'||o.name==='Held_hood'||o.name.startsWith('Hat_')||o.name.startsWith('Scalp_')))out[o.name]=1;
        if(o.name.startsWith('Hair_crop')&&o.morphTargetDictionary){const i=o.morphTargetDictionary.Hat_hood;out.hoodkey=i!==undefined?o.morphTargetInfluences[i]:-1;}});return out})()""")
    check('torch and hood show', vis.get('Held_torch') and vis.get('Held_hood'), vis)
    check('hat off, hood key and scalp patch on', not any(k.startswith('Hat_') for k in vis) and vis.get('Scalp_hood_crop') and vis.get('hoodkey') == 1, vis)
    off = fr.evaluate(f"(()=>{{const p={D}.player,m={K}.model;return Math.hypot(m.position.x-(p.x+.5)*1.15,m.position.z-(p.y+.5)*1.15)}})()")
    check('he steps up to the bench', .2 < off < .8, round(off, 3))
    for k, (yaw, pit) in enumerate([(0.0, .55), (1.6, .55), (3.14, .9)]):
        fr.evaluate(f"{D}.cam.yaw={yaw};{D}.cam.pitch={pit};{D}.cam.dist=6;"); wait(.6)
        g.page.screenshot(path=os.path.join(OUT, 'weld%d.png' % k))
    n0 = g.q("countItem('washers')"); wait(6); n1 = g.q("countItem('washers')")
    check('the game makes washers while he welds', n1 > n0, (n0, n1))
    # walk off
    fr.evaluate(f"(()=>{{const p={D}.player;{D}.walkTo(p.x,p.y+3)}})()")
    wait(6, f"!{D}.player.moving&&!{D}.player.path.length")
    wait(1.5)
    check('walking off stops the make', g.q("!action||action.type!=='make'"), g.q("action&&action.type"))
    vis2 = fr.evaluate("""(()=>{const m=window.__k3d.model,out={};m.traverse(o=>{let v=true,y=o;while(y){if(!y.visible)v=false;y=y.parent;}
        if(v&&(o.name==='Held_torch'||o.name==='Held_hood'||o.name.startsWith('Hat_')||o.name.startsWith('Scalp_')))out[o.name]=1;});return out})()""")
    check('torch and hood away, hat back', not vis2.get('Held_torch') and not vis2.get('Held_hood') and vis2.get('Hat_snap'), vis2)
    check('no page errors', not errs, errs[:3])
    g.close() if hasattr(g, 'close') else None
print('FAILS', len(fails), fails)
