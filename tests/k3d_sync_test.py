"""p92: one tick clock for the rules and the 3D view, OSRS reach and facing, checked in the real 3D page.
py -X utf8 tests/k3d_sync_test.py [index.html]   (THREE_PKG = three@0.170.0 package dir)"""
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
H.SRC = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'index.html'))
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
    def pump(n=1):
        for _ in range(n): g.page.evaluate(PUMP); fr.evaluate(PUMP); time.sleep(.02)
    def wait(sec):
        t = time.time()
        while time.time() - t < sec: pump()
    def tick():
        """run until the game's next tick, then let the messages land"""
        t0 = g.q("ticks")
        for _ in range(200):
            pump()
            if g.q("ticks") > t0: break
        pump(4); return g.q("ticks")
    P = lambda: fr.evaluate("[__dbg.player.x,__dbg.player.y]")
    PG = lambda: fr.evaluate("[__dbg.K3T.iX(__dbg.player.x),__dbg.K3T.iY(__dbg.player.y)]")   # the page's tile on the game's grid
    def put(gx, gy):   # stand on a game tile, in both
        g.q(f"action=null;interact=null;player.tx={gx};player.ty={gy};player.x={gx}+.5;player.y={gy}+.5;player.path=[];player.route=[[player.x,player.y]];")
        fr.evaluate(f"__dbg.tp(__dbg.K3T.tX({gx}),__dbg.K3T.tY({gy}),0)"); pump(6)
    G = lambda: json.loads(g.q("JSON.stringify([player.tx,player.ty])"))
    wait(2)
    # 1. the page ticks when the game ticks, and only then
    a = [g.q("ticks"), fr.evaluate("__k3dtick()")]; wait(4.3); b = [g.q("ticks"), fr.evaluate("__k3dtick()")]
    check('the 3D page ticks once per game tick', b[0] - a[0] >= 5 and abs((b[0] - a[0]) - (b[1] - a[1])) <= 1, [a, b])
    # an open strip to work on: the stray dogs' field
    g.q("for(const s of ['attack','strength','defence','health'])xp[s]=XPT[99];hp=99;SETS.ar=false;for(const n of npcs)if(n.type!=='sdog')n.passive=1;")
    idx = g.q("(()=>{const n=npcs.find(q=>q.type==='sdog'&&q.sx===10&&q.sy===62);for(const o of npcs)if(o!==n){o.passive=1;o.target=false;}n.tx=n.px=10;n.ty=n.py=62;n.hpMax=n.hp=9999;n.ar={x1:10,x2:10,y1:62,y2:62};n.passive=1;window.TQ=n;player.tx=5;player.ty=62;player.x=5.5;player.y=62.5;player.path=[];player.route=[[5.5,62.5]];return npcs.indexOf(n)})()")
    put(5, 62); wait(1)
    check('page and game agree on your tile to start', PG() == G(), [PG(), G()])
    # 2. a ground walk: one tile per tick walking, two running; the game hears your tile the same tick
    for run, per in ((False, 1), (True, 2)):
        g.q(f"setRun({'true' if run else 'false'})"); pump(3)
        p0 = P(); fr.evaluate(f"__dbg.walkTo({p0[0]},{p0[1]}{'+' if not run else '-'}7)")
        rows = []
        for _ in range(3): tick(); rows.append([P(), PG(), G()])
        dy = [abs(rows[i][0][1] - (rows[i - 1][0][1] if i else p0[1])) for i in range(3)]
        check(f"{'running' if run else 'walking'}: {per} tile(s) a tick in 3D", dy == [per] * 3, dy)
        check(f"{'running' if run else 'walking'}: the game has the same tile on the same tick", all(r[1] == r[2] for r in rows), rows)
        wait(3)
    g.q("setRun(false)"); pump(3)
    # 3. a fight: click the dog from 4 tiles; each tick the page's step and the game's step match, and the swing comes on the arrival tick
    put(6, 62); wait(1); g.q("window.TQ.passive=0;"); pump(8)
    fr.evaluate("__dbg.ftAttack(__dbg.FT.foes.get(%d).q)" % idx)
    rows = []
    for _ in range(6):
        pu0 = g.q("player.punch"); tick(); rows.append([PG(), G(), 1 if g.q("player.punch") != pu0 else 0])
    for r in rows: print('   fight tick', r)
    check('fight: the 3D tile and the rules tile are the same every tick', all(r[0] == r[1] for r in rows), rows)
    arr = next((i for i, r in enumerate(rows) if r[1] == [9, 62]), -1)
    check('fight: you walk 3 tiles in 3 ticks and swing on the tick you arrive', arr == 2 and rows[arr][2] == 1, rows)
    g.q("action=null;window.TQ.target=false;window.TQ.passive=1;"); wait(1)
    # 3b. p94: auto-retaliate from a walk, in 3D: bitten while walking away, you turn round and fight
    put(9, 62); wait(1); g.q("SETS.ar=true;window.TQ.passive=0;window.TQ.target=true;window.TQ.cd=0;")
    p0 = P(); fr.evaluate(f"__dbg.walkTo({p0[0]},{p0[1]}+8)")
    rows = []
    for _ in range(7):
        pu0 = g.q("player.punch"); tick(); rows.append([PG(), G(), 1 if g.q("action&&action.type==='fight'") else 0, 1 if g.q("player.punch") != pu0 else 0])
    for r in rows: print('   retaliate tick', r)
    check('3D: bitten while walking off, you end up fighting and swinging', any(r[2] for r in rows) and any(r[3] for r in rows), rows)
    check('3D: the view and the rules agree on your tile once the fight has started', all(r[0] == r[1] for r in rows if r[2]), rows)
    g.q("SETS.ar=false;action=null;player.retal=null;window.TQ.target=false;window.TQ.passive=1;"); wait(1)
    # 4. the page's path search matches the game's (W, E, S, N, SW, SE, NW, NE)
    same = fr.evaluate("""(()=>{const P=__dbg.player,o=[];for(const [dx,dy] of [[3,1],[1,3],[-3,-1],[-2,2],[4,0]]){const p=__dbg.findPath(P.x,P.y,(x,y)=>x===P.x+dx&&y===P.y+dy,0);o.push(p.map(s=>[s[0]-P.x,s[1]-P.y]));}return JSON.stringify(o)})()""")
    gp = g.q("""(()=>{const o=[];for(const [dx,dy] of [[3,1],[1,3],[-3,-1],[-2,2],[4,0]]){const p=findPath(player.tx,player.ty,player.tx+dx,player.ty+dy);o.push(p.map(s=>[s[0]-player.tx,s[1]-player.ty]));}return JSON.stringify(o)})()""")
    check('the 3D path search takes the same tiles as the game', same == gp, [same, gp])
    # 5. reach: walking up to a person ends on a side tile (W, E, S, N), never a corner (counters aside)
    t = json.loads(fr.evaluate("""(()=>{const P=__dbg.player,o={side:0,corner:[],counter:0,none:0};const x0=P.x,y0=P.y;
      for(const q of __dbg.PICK){if(!q.npc||q.act||q.building)continue;P.path=[];P.target=null;__dbg.walkToObj(q);if(P.target!==q){o.none++;continue;}
        const e=P.path.length?P.path[P.path.length-1]:[P.x,P.y],dx=Math.abs(e[0]-q.x1),dy=Math.abs(e[1]-q.y1);if(dx+dy===1)o.side++;else if(dx===1&&dy===1)o.corner.push(q.name);else o.counter++;}
      P.path=[];P.target=null;return JSON.stringify(o)})()"""))
    check('walking up to people ends on a side tile, never a corner', t['side'] >= 5 and not t['corner'], t)
    # 6. a click with nothing reachable within 10 tiles goes nowhere
    fr.evaluate("__dbg.player.path=[];__dbg.player.target=null;")
    far = fr.evaluate("(()=>{const P=__dbg.player;const r=__dbg.walkTo(P.x,P.y-400);return [r,P.path.length]})()")
    check('a click far off the map goes nowhere', far == [False, 0], far)
    check('no page errors', not [e for e in errs if 'font' not in e.lower()], errs)
    g.close()
print('ALL PASS' if not fails else 'FAILED: ' + ', '.join(fails))
