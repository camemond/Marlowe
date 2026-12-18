"""p66 compound bow: recipes and stats (OSRS yew shortbow + rune arrows), making both at the bench, Marksmanship 40, the bow in the
right hand standing in Hold_bow, a shot plays BowShot and uses arrows, the bow refuses washers and a slingshot refuses arrows.
Pictures go to OUT.  py -X utf8 tests/k3d_bow_test.py [index.html]   (THREE_PKG = three@0.170.0 package dir)"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
H.SRC = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'index.html'))
THREE = os.environ.get('THREE_PKG', '/tmp/three/package'); OUT = os.environ.get('OUT', '/tmp/k3d_bow'); os.makedirs(OUT, exist_ok=True)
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
    def wait(sec, until=None):
        t = time.time()
        while time.time() - t < sec:
            g.page.evaluate(PUMP); fr.evaluate(PUMP); time.sleep(.03)
            if until and fr.evaluate(until): return True
        return False
    wait(2); D = "window.__dbg"
    # rules
    g.q("window.__pops=[];reqPop=m=>__pops.push(m);")
    rs = g.q("JSON.stringify(RECIPES.fab.filter(r=>r[0]==='cbow'||r[0]==='garrows'))")
    check('recipes', '["garrows",40,45,{"feather":5,"steel":1},10]' in rs and '["cbow",42,170,{"steel":3,"coil":1,"rubber":1}]' in rs, rs)
    st = g.q("JSON.stringify([ITEMS.cbow.eq,ITEMS.garrows.eq])")
    check('stats', st == '[{"slot":"weapon","sling":1,"bow":1,"rng":47,"speed":4,"range":8,"req":{"marks":40}},{"slot":"ammo","rstr":49,"need":"cbow","req":{"marks":40}}]', st)
    check('geese drop feathers', 'feather' in g.q("JSON.stringify(NPCDEF.goose.drops)"))
    g.q("inv.fill(null);addItem('hammer',1);addItem('feather',5);addItem('steel',4);addItem('coil',1);addItem('rubber',1);xp.fab=XPT[42];")
    bench = g.q("(()=>{setScene('world');const o=SC.world.objs.find(o=>o.make==='fab');if(!o)return null;benchObj=o;for(let dy=-2;dy<=3;dy++)for(let dx=-2;dx<=3;dx++){const x=o.x1+dx,y=o.y1+dy;if(nearRectAt(o,x,y)){player.tx=x;player.ty=y;player.x=x;player.y=y;player.path=[];return [x,y];}}return null;})()")
    check('stand at the bench', bench is not None, bench)
    for k, n in (('garrows', 10), ('cbow', 1)):
        g.q(f"action=null;startMake('fab',RECIPES.fab.find(r=>r[0]==='{k}'),1);")
        for _ in range(40):
            g.q("gameTick();")
            if g.q(f"countItem('{k}')"): break
        check(k + ' made', g.q(f"countItem('{k}')") == n, [g.q(f"countItem('{k}')"), g.q("__pops.join('|')")])
    check('materials used', g.q("countItem('feather')+countItem('coil')+countItem('rubber')") == 0 and g.q("countItem('steel')") == 0)
    g.q("__pops.length=0;xp.marks=XPT[39];equipItem(inv.findIndex(s=>s&&s.id==='cbow'));")
    check('needs Marksmanship 40', 'Marksmanship level of 40' in g.q("__pops.join('|')"), g.q("__pops.join('|')"))
    g.q("xp.marks=XPT[40];equipItem(inv.findIndex(s=>s&&s.id==='cbow'));addItem('garrows',40);equipItem(inv.findIndex(s=>s&&s.id==='garrows'));")
    check('bow and arrows equipped', g.q("equip.weapon&&equip.weapon.id") == 'cbow' and g.q("equip.ammo&&equip.ammo.id") == 'garrows')
    wait(1.5)
    check('bow in the right hand', fr.evaluate("(()=>{const o=__k3d.model.getObjectByName('Held_cbow');return !!(o&&o.visible&&o.parent&&o.parent.name==='handR')})()"))
    check('stands in the bow hold', fr.evaluate("__k3d.clip") == 'Hold_bow', fr.evaluate("__k3d.clip"))
    for yaw in (0.6, 2.2):
        fr.evaluate(f"__dbg.cam&&(__dbg.cam.yaw={yaw},__dbg.cam.dist=4.2,__dbg.cam.pitch=.3)"); wait(1); g.page.screenshot(path=f'{OUT}/hold_{yaw}.png')
    def near(x, y):
        p = fr.evaluate(f"(()=>{{const p={D}.findPath({x},{y},(a,b)=>Math.max(Math.abs(a-({x})),Math.abs(b-({y})))>=4,0);return p&&p.length?p[p.length-1]:null}})()")
        return [p[0], p[1]]
    seen = set(); nock = None; pics = 0
    for attempt in range(3):
        i = fr.evaluate(f"(()=>{{const f=[...{D}.FT.foes.values()].find(f=>!f.dead&&/rat/.test(f.type));return f?f.i:-1}})()")
        x, y = fr.evaluate(f"[{D}.FT.foes.get({i}).x,{D}.FT.foes.get({i}).y]"); s_ = near(x, y); fr.evaluate(f"{D}.tp({s_[0]},{s_[1]})"); wait(1)
        if attempt == 0: n0 = g.q("countItem('garrows')+(equip.ammo?equip.ammo.n:0)")
        fr.evaluate("__dbg.cam&&(__dbg.cam.dist=4.2,__dbg.cam.pitch=.3)")
        fr.evaluate(f"{D}.ftAttack({D}.FT.foes.get({i}).q)")
        t = time.time(); shot = None
        while time.time() - t < 20:
            wait(.04); c = fr.evaluate("__k3d.clip"); seen.add(c)
            if c == 'BowShot' and not nock: nock = fr.evaluate("!!(window.__k3dbow&&__k3dbow().arrow)")
            if c == 'BowShot' and shot is None: shot = time.time()
            if shot and pics == 0 and time.time() - shot > .5: g.page.screenshot(path=f'{OUT}/draw_a.png'); pics = 1
            if shot and pics == 1 and time.time() - shot > .9: g.page.screenshot(path=f'{OUT}/draw_b.png'); pics = 2
            if shot and pics == 2 and time.time() - shot > 1.12: g.page.screenshot(path=f'{OUT}/draw_c.png'); pics = 3
            if g.q(f"!!npcs[{i}].dead") and (shot is None or time.time() - shot > 2): break
        if 'BowShot' in seen and nock: break
    check('shoots with BowShot', 'BowShot' in seen and 'Slingshot' not in seen and 'Punch' not in seen, sorted(x for x in seen if x))
    check('arrow nocked on the drawn string', nock)
    check('the rat dies', g.q(f"!!npcs[{i}].dead"))
    n1 = g.q("countItem('garrows')+(equip.ammo?equip.ammo.n:0)")
    check('arrows used up', n1 < n0, [n0, n1])
    # washers in a bow, arrows in a slingshot
    g.q("__pops.length=0;addItem('washers',10);equipItem(inv.findIndex(s=>s&&s.id==='washers'));")
    i = fr.evaluate(f"(()=>{{const f=[...{D}.FT.foes.values()].find(f=>!f.dead&&/rat/.test(f.type));return f?f.i:-1}})()")
    g.q(f"attackNpc(npcs[{i}]);");
    for _ in range(8): g.q("gameTick();")
    check('the bow refuses washers', 'only fires arrows' in g.q("__pops.join('|')"), g.q("__pops.join('|')"))
    g.q("__pops.length=0;action=null;addItem('slingshot',1);equipItem(inv.findIndex(s=>s&&s.id==='slingshot'));equipItem(inv.findIndex(s=>s&&s.id==='garrows'));")
    g.q(f"attackNpc(npcs[{i}]);");
    for _ in range(8): g.q("gameTick();")
    check('a slingshot refuses arrows', 'need a compound bow' in g.q("__pops.join('|')"), g.q("__pops.join('|')"))
    check('guides list the bow', g.q("document.documentElement.innerHTML.split(\"'cbow',1]\").length") >= 2)
    check('icons are the 3D renders', g.q("['cbow','garrows'].every(k=>ICON[k]&&ICON[k].url===ICON3D[k])"))
    check('no page errors', not errs, errs[:3])
    g.close()
print('FAILED:', fails) if fails else print('all passed')
