"""Fighting in the 3D test (12 Dec 2026): checks the page shows the enemies where the game has them and that a fight
runs through the game's own code: melee with the punch, a thrown bottle with the throw, hit splats, health bars,
loot you can Take, an enemy chasing and hitting you, your death fall and the walk back, and walking off stops a fight.
Run: python3 -I tests/k3d_fight_test.py [index.html] [chromium]   (pictures go to /tmp/k3d_fight)
Needs playwright (pip) and a Chromium; three.js 0.170.0 unpacked in /tmp/three/package (npm pack three@0.170.0)."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
H.SRC = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'index.html'))
EXE = sys.argv[2] if len(sys.argv) > 2 else None
THREE = '/tmp/three/package'; OUT = '/tmp/k3d_fight'; os.makedirs(OUT, exist_ok=True)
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
    g.q("for(const k in xp)xp[k]=XPT[MAXLV];for(const k in LVC)delete LVC[k];for(const k in STFIN)if(story[k])story[k].st=STFIN[k];try{applyStoryVis();}catch(e){}k3dKit();for(const id of K3D_ITEMS){if(!ITEMS[id]||countItem(id)||bank.some(b=>b.id===id)||Object.values(equip).some(e=>e&&e.id===id))continue;if(freeSlots()<=8||!addItem(id,1))bankAdd(id,1);}hp=lvl('health');nv=lvl('nerve');renderInv();renderBars();renderSkillsNow();renderGear();")   # test setup (p28): the old test character's levels and kit
    fr = None
    PUMP = "(()=>{const q=window.__raf||[];window.__raf=[];const t=performance.now();for(const cb of q)cb(t);return q.length})()"
    log = []
    def wait(sec, until=None):
        t = time.time()
        while time.time() - t < sec:
            g.page.evaluate(PUMP); fr.evaluate(PUMP); time.sleep(.03)
            if until and fr.evaluate(until): return True
        return False
    for _ in range(160):
        time.sleep(.5); g.page.evaluate(PUMP); fr = next((f for f in g.page.frames if f != g.page.main_frame), None)
        if fr and fr.evaluate("!!(window.__k3d&&window.__k3d.model)"): break
    D = "window.__dbg"
    # p35: the 3D map is the game's map drawn wider (K3W); page tiles and game tiles differ north of Main Street, west of the
    # north-south street and east of the Kwik Stop lane
    K3W = g.q("K3W")
    def _off(v, cuts): return v + sum((-n if s < 0 and v < L else n if s > 0 and v >= L else 0) for L, n, s in cuts)
    def tw(x, y): return [_off(x, K3W['cols']), _off(y, K3W['rows'])]
    def tg(X, Y):
        def inv(V, cuts):
            for v in range(V - 8, V + 9):
                if _off(v, cuts) == V: return v
            for L, n, s in cuts:
                a = _off(L - 1, cuts)
                if a < V <= a + n: return L - 1
            return V
        return [inv(X, K3W['cols']), inv(Y, K3W['rows'])]
    def near(x, y):   # a tile 3 away that you can walk to the enemy from (one search out from it)
        p = fr.evaluate(f"(()=>{{const p={D}.findPath({x},{y},(a,b)=>Math.max(Math.abs(a-{x}),Math.abs(b-{y}))>=3,0);return p&&p.length?p[p.length-1]:null}})()")
        return [p[0], p[1]]
    wait(2)
    n = fr.evaluate(f"{D}.FT.foes.size"); ng = g.q("npcs.filter((n,i)=>k3dFoe(i)&&!(n.gate&&!n.gate())).length")
    check('enemies shown', n == ng and n >= 16, f'{n} on the page, {ng} in the game')
    built = fr.evaluate(f"[...{D}.FT.foes.values()].filter(f=>f.g).length")
    check('enemy models built', built == n, built)
    same = fr.evaluate(f"[...{D}.FT.foes.values()].map(f=>[f.i,f.x,f.y])")
    gpos = g.q("npcs.map((n,i)=>[i,n.tx,n.ty])")
    gp = {a: (b, c) for a, b, c in gpos}
    check('enemies on the game tiles', all(tuple(tw(*gp[i])) == (x, y) for i, x, y in same))
    check('each enemy shows once (the wandering copies are hidden)', fr.evaluate(f'{D}.ftOnce()') == 0)
    # find a rat and stand near it
    ri = g.q("npcs.findIndex((n,i)=>n.type==='rat'&&k3dFoe(i)&&!n.dead)")
    rx, ry = g.q(f"[npcs[{ri}].tx,npcs[{ri}].ty]")
    start = near(*tw(rx, ry))
    fr.evaluate(f"{D}.tp({start[0]},{start[1]})"); wait(1)
    check('your tile goes to the game', wait(2, f"false") or g.q("[player.tx,player.ty]") == tg(*start), (g.q("[player.tx,player.ty]"), start))
    # melee: punch the rat
    g.q("equip.weapon=null;renderGear();cstM=0;")
    xp0 = g.q("xp.attack")
    fr.evaluate(f"{D}.ftAttack({D}.FT.foes.get({ri}).q)")
    seen = set(); hold = 0
    t = time.time()
    while time.time() - t < 25:
        wait(.15)
        c = fr.evaluate("window.__k3d.clip"); seen.add(c)
        if 'Punch' in seen and not os.path.exists(OUT + '/punch.png'):
            wait(.2); g.page.screenshot(path=OUT + '/punch.png')
        if g.q(f"!!npcs[{ri}].dead") and not hold: hold = time.time()
        if hold and time.time() - hold > 1.6: break
    print('events', fr.evaluate(f"{D}.FT.log"))
    check('melee kills the rat in the game', g.q(f"!!npcs[{ri}].dead"))
    check('punch animation played', 'Punch' in seen, sorted(x for x in seen if x))
    check('attack XP', g.q("xp.attack") > xp0)
    wait(.6)
    check('rat plays its death', fr.evaluate(f"(()=>{{const f={D}.FT.foes.get({ri});return f.dead&&f.cur===f.acts.Die}})()"))
    check('hit splats shown', fr.evaluate(f"{D}.FT.n.splat") > 0, fr.evaluate(f"{D}.FT.n.splat"))
    g.page.screenshot(path=OUT + '/rat_down.png')
    wait(1.5)
    gnd = fr.evaluate(f"[...{D}.FT.gnd.values()].map(g=>[g.q.id,g.q.x1,g.q.y1])")
    check('loot on the ground (rat bones)', any(a == 'rbones' for a, _, _ in gnd), gnd)
    b0 = g.q("countItem('rbones')")
    fr.evaluate(f"{D}.ftTake([...{D}.FT.gnd.values()].find(g=>g.q.id==='rbones').q)")
    wait(4, f"![...{D}.FT.gnd.values()].some(g=>g.q.id==='rbones')")
    check('Take picks it up', g.q("countItem('rbones')") == b0 + 1, (b0, g.q("countItem('rbones')")))
    # thrown bottle at another rat
    r2 = g.q("npcs.findIndex((n,i)=>(n.type==='rat'||n.type==='srat')&&k3dFoe(i)&&!n.dead)")
    g.q("equip.weapon={id:'bottle',n:50};renderGear();cstR=0;")
    mk0 = g.q("xp.marks")
    fr.evaluate(f"{D}.ftAttack({D}.FT.foes.get({r2}).q)")
    seen = set(); proj = 0; hold = 0; t = time.time()
    while time.time() - t < 25:
        wait(.1); seen.add(fr.evaluate("window.__k3d.clip"))
        pj = fr.evaluate(f"{D}.FT.fx.filter(x=>x.k==='proj'&&x.m).length")
        if pj and not proj: g.page.screenshot(path=OUT + '/throw.png')
        proj = max(proj, pj)
        if g.q(f"!!npcs[{r2}].dead") and not hold: hold = time.time()
        if hold and time.time() - hold > 1.6: break
    print('events', fr.evaluate(f"{D}.FT.log.slice(-8)"), fr.evaluate(f"{D}.FT.n"))
    check('thrown bottle kills it', g.q(f"!!npcs[{r2}].dead"))
    check('throw animation played', 'Throw' in seen, sorted(x for x in seen if x))
    check('bottle in flight', fr.evaluate(f"{D}.FT.n.proj") > 0, fr.evaluate(f"{D}.FT.n.proj"))
    check('bottles used up', g.q("equip.weapon?equip.weapon.n:0") < 50)
    check('marksmanship XP', g.q("xp.marks") > mk0)
    # kick (unarmed Kick style) and slingshot (slingshot + washers) play their own approved clips (12 Dec 2026)
    def fight_one(setup, shot):
        i = g.q("npcs.findIndex((n,i)=>(n.type==='rat'||n.type==='srat')&&k3dFoe(i)&&!n.dead)")
        g.q(setup)
        fr.evaluate(f"{D}.ftAttack({D}.FT.foes.get({i}).q)")
        seen = set(); hold = 0; t = time.time(); shotT = 0
        while time.time() - t < 25:
            wait(.1); c = fr.evaluate("window.__k3d.clip"); seen.add(c)
            if c in ('Kick', 'Slingshot') and not shotT: shotT = time.time()
            if shotT and time.time() - shotT > .55 and shot: g.page.screenshot(path=OUT + '/' + shot); shot = None
            if g.q(f"!!npcs[{i}].dead") and not hold: hold = time.time()
            if hold and time.time() - hold > 1.8: break
        return i, seen
    ki, seen = fight_one("equip.weapon=null;equip.ammo=null;renderGear();cstM=1;", 'kick.png')
    check('kick kills it', g.q(f"!!npcs[{ki}].dead"))
    check('kick animation played (not the punch)', 'Kick' in seen and 'Punch' not in seen, sorted(x for x in seen if x))
    si, seen = fight_one("cstM=0;equip.weapon={id:'slingshot',n:1};equip.ammo={id:'washers',n:50};renderGear();cstR=0;", 'sling.png')
    print('events', fr.evaluate(f"{D}.FT.log.slice(-6)"))
    check('slingshot kills it', g.q(f"!!npcs[{si}].dead"))
    check('slingshot animation played (not the throw)', 'Slingshot' in seen and 'Throw' not in seen, sorted(x for x in seen if x))
    check('washers used up', g.q("equip.ammo?equip.ammo.n:0") < 50)
    g.q("equip.weapon=null;equip.ammo=null;renderGear();")
    # an enemy that is after you: walk off, it follows; walking off stops your fight
    g.q("equip.weapon=null;renderGear();")
    pi = g.q("npcs.findIndex((n,i)=>n.type==='punk'&&k3dFoe(i)&&!n.dead)")
    px, py = g.q(f"[npcs[{pi}].tx,npcs[{pi}].ty]")
    st2 = near(*tw(px, py))
    fr.evaluate(f"{D}.tp({st2[0]},{st2[1]})"); wait(1.5)
    g.q(f"npcs[{pi}].sure=2;npcs[{pi}].hpMax=npcs[{pi}].hp=900;")   # always hits, can't die: so the test can see you go down
    fr.evaluate(f"{D}.ftAttack({D}.FT.foes.get({pi}).q)")
    wait(6, f"{D}.FT.fight>=0&&!{D}.player.path.length")
    hit_seen = wait(8, f"{D}.FT.fx.some(x=>x.k==='splat'&&x.who==='p'&&x.s)")
    check('the punk hits you (splat over you)', hit_seen)
    g.page.screenshot(path=OUT + '/fight_punk.png')
    na = fr.evaluate(f"(()=>{{const f={D}.FT.foes.get({pi});return f.cur?f.cur.getClip().name:null}})()")
    # walk off: the fight stops, the punk keeps coming
    fr.evaluate(f"{D}.walkTo({st2[0]},{st2[1]})")
    wait(1.5)
    check('walking off stops your fight', g.q("!action||action.type!=='fight'"))
    check('the punk is still after you', g.q(f"!!npcs[{pi}].target"))
    wait(4)
    d = g.q(f"Math.max(Math.abs(npcs[{pi}].tx-player.tx),Math.abs(npcs[{pi}].ty-player.ty))")
    check('it chases you', d <= 2, d)
    # down you go
    g.q("hp=2;renderSkills();")
    died = wait(15, f"{D}.FT.dead===1")
    check('you fall when your health runs out', died)
    wait(1.2); g.page.screenshot(path=OUT + '/you_down.png')
    check('death fall animation', fr.evaluate("window.__k3d.clip") == 'Die')
    back = wait(8, f"{D}.FT.dead===0")
    wait(1)
    pos = fr.evaluate(f"[{D}.player.x,{D}.player.y]")
    check('you come to in the town square', back and pos == tw(21, 19), pos)
    check('no page errors', not errs and not g.errors, (errs + g.errors)[:5])
    g.close()
print('FAILS:', fails if fails else 'none')
