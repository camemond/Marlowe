"""3D: an enemy fighting you turns to face you as you move round it; and standing on its tile.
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
    g.q("for(const s of ['attack','strength','defence','health'])xp[s]=XPT[99];LVC&&Object.keys(LVC).forEach(k=>delete LVC[k]);hp=99;SETS.ar=false;")
    d = json.loads(g.q("""(()=>{const n=npcs.find(q=>q.type==='sdog'&&q.sx===10&&q.sy===62);n.tx=n.px=10;n.ty=n.py=62;n.hpMax=n.hp=9999;n.ar={x1:10,x2:10,y1:62,y2:62};n.sx=10;n.sy=62;window.TQ=n;
      player.tx=8;player.ty=62;player.x=8.5;player.y=62.5;player.path=[];player.route=[[8.5,62.5]];return JSON.stringify([n.tx,n.ty,npcs.indexOf(n)])})()"""))
    wait(4)
    fr.evaluate("__dbg.cam&&(__dbg.cam.dist=6,__dbg.cam.pitch=.55)")
    idx = d[2]
    FACE = f"""(()=>{{const f=__dbg.FT.foes.get({idx}),P=__dbg.player;if(!f||!f.g)return null;const M=__k3d.model.position,want=Math.atan2(M.x-f.g.position.x,M.z-f.g.position.z);   /* p92: it faces where you are, not your tile */let e=want-f.g.rotation.y;e=Math.atan2(Math.sin(e),Math.cos(e));
      return JSON.stringify({{err:+(e*180/Math.PI).toFixed(0),foe:[f.x,f.y],me:[+P.x.toFixed(2),+P.y.toFixed(2)],tgt:f.tgt,mv:!!f.moveT0,busy:f.busy,clip:f.cur&&f.cur.getClip().name}})}})()"""
    # start the fight, then step round the dog: west, north, east, south (hold it to its tile so it can't follow)
    g.q("window.TQ.target=true;attackNpc(window.TQ);")
    worst = 0; rows = []
    for k, (dx, dy) in enumerate(((-1, 0), (0, -1), (1, 0), (0, 1), (-1, 0))):
        g.q(f"(()=>{{const n=window.TQ;n.tx=n.sx;n.ty=n.sy;action=null;player.tx=n.tx+({dx});player.ty=n.ty+({dy});player.path=[];player.route=[[player.tx+.5,player.ty+.5]];attackNpc(n);}})()")
        for t in range(6):
            wait(.3); r = json.loads(fr.evaluate(FACE) or 'null'); rows.append((k, t, r))
            if t >= 3 and r: worst = max(worst, abs(r['err']))
        g.page.screenshot(path=os.path.join(OUT, f'face_{k}.png'))
    for row in rows: print('  ', row)
    check('the dog turns to face you within a second as you move round it', worst <= 20, worst)
    # standing on its tile: what does the game do
    g.q("(()=>{const n=window.TQ;action=null;n.tx=n.sx;n.ty=n.sy;player.tx=n.tx;player.ty=n.ty;player.path=[];player.route=[[player.tx+.5,player.ty+.5]];n.ar={x1:0,x2:40,y1:50,y2:75};n.target=true;n.cd=0;})()")
    log = json.loads(g.q("(()=>{const n=window.TQ,o=[];for(let i=0;i<4;i++){const h0=hits.length;hp=99;gameTick();o.push({me:[player.tx,player.ty],dog:[n.tx,n.ty],bit:hits.slice(h0).filter(q=>q.e===player).length});}return JSON.stringify(o)})()"))
    for r in log: print('   under:', r)
    check('standing on its tile: it never bites while sharing your tile (p89 steps off first)', all(r['bit'] == 0 or r['dog'] != r['me'] for r in log), log)
    check('standing on its tile: it steps off', any(r['dog'] != r['me'] for r in log[:2]), log[:2])
    check('no page errors', not [e for e in errs if 'font' not in e.lower()], errs)
    g.close()
print('pictures in', OUT)
print('ALL PASS' if not fails else 'FAILED: ' + ', '.join(fails))
