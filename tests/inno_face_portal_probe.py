"""Probe: Cam's way. Test portal kit, into the cave, Shield Melee on, eat now and then, attack Innolugu from behind; log his facing.
python tests/inno_face_portal_probe.py [index.html]"""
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
    errs = []; g.page.on('pageerror', lambda e: errs.append(str(e)))
    g.q("tutDone=true;save();")
    g.page.evaluate("document.getElementById('settp').click()"); g.page.fill('#tpin', 'innocent')
    with g.page.expect_navigation(timeout=60000):
        g.page.evaluate("document.getElementById('tpok').click()")
    g.page.wait_for_function('typeof window.__qa==="function"', timeout=60000); time.sleep(3.2)
    g.q("tutActive=false;cine=null;dlgClose();")
    fr = None
    for _ in range(160):
        time.sleep(.5); g.page.evaluate(PUMP); fr = next((f for f in g.page.frames if f != g.page.main_frame), None)
        if fr and fr.evaluate("!!(window.__k3d&&window.__k3d.model)"): break
    def wait(sec):
        t = time.time()
        while time.time() - t < sec:
            g.page.evaluate(PUMP); fr.evaluate(PUMP); time.sleep(.03)
    wait(3)
    print('kit:', g.q("JSON.stringify({eq:Object.fromEntries(Object.entries(equip).map(([k,v])=>[k,v&&v.id])),inv:inv.filter(Boolean).map(x=>x.id).slice(0,28),nv,hp})"))
    g.q("for(let i=0;i<28;i++)inv[i]={id:i<5?'energy':'c_catfish'};renderInv&&renderInv();")   # Cam: 5 energy drinks, the rest food
    print('bag:', g.q("inv.map(x=>x&&x.id).join()"))
    g.q("goTo(objs.find(q=>q.type==='crag'))")
    t = time.time()
    while time.time() - t < 30 and g.q("scene") != 'cave': wait(.3)
    wait(3); print('in cave', g.q("scene"))
    F = "[...__k3dug.t.FT.foes.values()].find(q=>q.type==='innocent')"
    ST = f"(()=>{{const f={F};const m=__k3d.model.position;return [f.x,f.y-200,+f.face.toFixed(2),+f.g.rotation.y.toFixed(2),+Math.atan2(m.x-f.g.position.x,m.z-f.g.position.z).toFixed(2),f.tgt,f.busy,f.cur&&f.cur.getClip().name]}})()"
    GS = "(()=>{const n=innoN();return JSON.stringify([n.tx,n.ty,player.tx,player.ty,n.target,INNO.ph,n.cd,action&&action.type,hp,nv,[...perkOn].join()])})()"
    PH = os.environ.get('PH', '1')
    for trial in range(3):
        g.q("const n=innoN();innoReset();n.hp=n.hpMax;n.target=false;action=null;")
        if PH == '2': g.q("const n=innoN();n.hp=Math.floor(n.hpMax*.6);INNO.ph=2;INNO.mv=null;")   # phase 2, stuck away from the rack (video: ~60%)
        if PH == '3': g.q("const n=innoN();n.hp=Math.floor(n.hpMax*.25);INNO.ph=3;INNO.mv=null;n.glass=1;")
        wait(4)
        f = fr.evaluate(f"(()=>{{const f={F};return [f.x,f.y-200,f.g.rotation.y]}})()")
        a = f[2]; dx, dy = -round(math.sin(a)), -round(math.cos(a))
        if dx and dy: dy = 0
        x, y = f[0] + dx, f[1] + dy
        g.q(f"goTo&&0;player.path=[];walkTo?0:0;")
        fr.evaluate(f"__dbg.tp({x},{y}+200)"); g.q(f"player.tx=player.px={x};player.ty=player.py={y};player.x={x}+.5;player.y={y}+.5;player.path=[];action=null;")
        wait(.8)
        g.q("innoN().target=true;" if PH!="1" else "0");g.q("perkOn.clear();for(const k of ['iron','bad','scyb'])if(!perk(k))togglePerk(k);")   # Cam: Iron Jaw, Bad Intent, Shield Cybernetics
        fr.evaluate(f"__dbg.ftAttack({F}.q)")
        print(f"\n== trial {trial}: he at {f[:2]} looking {a:.2f}; you behind at {x},{y}")
        g.q("hp=Math.max(hp,50)")
        for k in range(24):
            wait(.3)
            if k in (6, 14):
                i = g.q("inv.findIndex(x=>x&&ITEMS[x.id]&&ITEMS[x.id].heal)"); g.q(f"eat({i})"); print('   eat slot', i)
            if k % 3 == 0: print('  page[x,y,face,rotY,want,tgt,busy,clip]', fr.evaluate(ST), ' game', g.q(GS))
    print('errors', errs[:3])
