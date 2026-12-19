"""Probe for the Innolugu facing flip (p103). NORTH=1 makes the player face north while the cave builds him (the bug case).
REAL=1 DIST=1 NORTH=1 SHOTS=<dir> python tests/inno_face_north_probe.py index.html; prints his rotation and the DRAWN angle off you."""
"""Probe (Cam, 18 Dec): portal kit, 5 energy + food, Iron Jaw, Bad Intent, Shield Cybernetics, machete on Slash.
The first attack of the fight, clicked from behind him: does he turn round? Logs his facing each 0.3 s.
python tests/inno_face_first_probe.py [index.html]   (DIST=tiles behind him to start from, default 3)"""
import os, sys, time, math
os.environ.setdefault('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
if len(sys.argv) > 1: H.SRC = os.path.abspath(sys.argv[1])
THREE = os.environ.get('THREE_PKG', '/tmp/three/package')
DIST = int(os.environ.get('DIST', '3'))
def route(r):
    p = r.request.url.split('three@0.170.0/', 1)[1]; r.fulfill(path=os.path.join(THREE, p), content_type='application/javascript')
REAL = os.environ.get('REAL') == '1'   # real requestAnimationFrame (frames run at the browser's own pace, as in play)
if REAL: H.INIT = H.INIT.replace("window.__raf=[];window.requestAnimationFrame=cb=>{window.__raf.push(cb);return window.__raf.length;};", "window.__raf=[];")
qa = H.make_qa_copy()
PUMP = "(()=>{const q=window.__raf||[];window.__raf=[];const t=performance.now();for(const cb of q)cb(t);return q.length})()"
res = []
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
    g.q("for(let i=0;i<28;i++)inv[i]={id:i<5?'energy':'c_catfish'};cstM=1;")
    g.q("goTo(objs.find(q=>q.type==='crag'))")
    t = time.time()
    NORTH = os.environ.get('NORTH') == '1'   # the player faces north (away from the camera) while the cave builds him
    while time.time() - t < 40 and not fr.evaluate("!![...((window.__k3dug&&__k3dug.t&&__k3dug.t.FT.foes)||new Map()).values()].find(q=>q.type==='innocent'&&q.g)"):
        if NORTH: fr.evaluate("__k3d.model.rotation.y=Math.PI*.9")
        wait(.05)
    print('player rotY at his build', fr.evaluate("+__k3d.model.rotation.y.toFixed(2)"), ' his rotation x,y,z', fr.evaluate("(()=>{const r=[...__k3dug.t.FT.foes.values()].find(q=>q.type==='innocent').g.rotation;return [r.x,r.y,r.z].map(v=>+v.toFixed(2))})()"))
    wait(3)
    g.q("perkOn.clear();for(const k of ['iron','bad','scyb'])if(!perk(k))togglePerk(k);cstM=1;")
    HOOK = "(()=>{const f=[...__k3dug.t.FT.foes.values()].find(q=>q.type==='innocent');if(!f||!f.g)return 'none';const g=f.g;if(g.__hk)return 'old';g.__hk=1;window.__flip=window.__flip||[];const r=g.rotation,o=r.setFromQuaternion.bind(r);const rec=w=>{if(Math.abs(r._x)>1e-3||Math.abs(r._z)>1e-3)window.__flip.push(w+' x='+r._x.toFixed(2)+' y='+r._y.toFixed(2)+' z='+r._z.toFixed(2)+' :: '+new Error().stack.split('\\n').slice(2,9).map(l=>l.trim().replace(/\\(.*?:(\\d+:\\d+)\\)/,'@$1').replace(/at /,'')).join(' < '));};r.setFromQuaternion=function(q,ord,u){const v=o(q,ord,u);rec('fromQuat');return v;};const os=r.set.bind(r);r.set=function(a,b,c,d){const v=os(a,b,c,d);rec('set');return v;};const oc=r.copy.bind(r);r.copy=function(e){const v=oc(e);rec('copy');return v;};return 'hooked '+g.uuid})()"
    F = "[...__k3dug.t.FT.foes.values()].find(q=>q.type==='innocent')"
    BODY = f"(()=>{{const f={F};let h=null,c=null;f.g.traverse(o=>{{if(o.isBone&&o.name==='hips')h=o;if(o.isBone&&o.name==='chest')c=o;}});const r=[];for(const b of [h,c]){{if(!b){{r.push(null);continue;}}b.updateWorldMatrix(true,false);const e=b.matrixWorld.elements;const fx=e[8],fz=e[10];let d=Math.atan2(fx,fz)-f.g.rotation.y;d=Math.atan2(Math.sin(d),Math.cos(d));r.push(Math.round(d*57.3));}}return r}})()"
    ST = f"(()=>{{const f={F};const m=__k3d.model.position;const w=Math.atan2(m.x-f.g.position.x,m.z-f.g.position.z);let d=w-f.g.rotation.y;d=Math.atan2(Math.sin(d),Math.cos(d));return [+f.face.toFixed(2),+f.g.rotation.y.toFixed(2),+w.toFixed(2),Math.round(Math.abs(d)*57.3),f.tgt,f.busy,f.rack?1:0,f.cur&&f.cur.getClip().name,!!f.moveT0]}})()"
    GS = "JSON.stringify([innoN().tx,innoN().ty,player.tx,player.ty,innoN().target,INNO.ph,action&&action.type,cstM,innoN().face])"
    print('hook', fr.evaluate(HOOK))
    for trial in range(int(os.environ.get('TRIALS','4'))):
        if trial and os.environ.get('LEAVE'):
            g.q("leaveCave&&leaveCave()") if False else None

        g.q("const n=innoN();innoReset();n.hp=n.hpMax;n.target=false;n.dead=0;action=null;player.retal=0;")
        wait(5)
        f = fr.evaluate(f"(()=>{{const f={F};return [f.x,f.y-200,f.g.rotation.y]}})()")
        a = f[2]; dx, dy = -round(math.sin(a)), -round(math.cos(a))
        if dx and dy: dy = 0
        x, y = f[0] + dx * DIST, f[1] + dy * DIST
        if os.environ.get('DIAG'):   # behind and one to the side (Cam's screenshot)
            sd = int(os.environ['DIAG'])
            if dx: y += sd
            else: x += sd
        fr.evaluate(f"__dbg.tp({x},{y}+200)"); g.q(f"player.tx=player.px={x};player.ty=player.py={y};player.x={x}+.5;player.y={y}+.5;player.path=[];action=null;hp=70;")
        wait(1.5)
        print(f"\n== trial {trial}: he at {f[:2]} facing {a:.2f}; you {DIST} behind at {x},{y}")
        fr.evaluate(f"__dbg.ftAttack({F}.q)")
        worst = 0
        for k in range(30):
            wait(.3); s = fr.evaluate(ST)
            if k >= 12: worst = max(worst, s[3])
            if k % 2 == 0 or (s[7] or '').startswith('Inno'): print('  [face,rotY,want,off deg,tgt,busy,rack,clip,moving]', s, ' body turn [hips,chest] deg', fr.evaluate(BODY))
        if os.environ.get('SHOTS'): g.page.screenshot(path=os.path.join(os.environ['SHOTS'], f'first_{trial}.png'))
        print('  hook', fr.evaluate(HOOK), 'flips', fr.evaluate('(window.__flip||[]).length'), fr.evaluate('(window.__flip||[]).slice(0,3)'))
        dr = fr.evaluate(f"(()=>{{const f={F},g=f.g;g.updateMatrixWorld(true);const e=g.matrixWorld.elements,m=__k3d.model.position,want=Math.atan2(m.x-g.position.x,m.z-g.position.z);let d=Math.atan2(e[8],e[10])-want;d=Math.atan2(Math.sin(d),Math.cos(d));return Math.round(Math.abs(d)*57.3)}})()")
        print('  DRAWN angle off you (what the screen shows):', dr)
        res.append(worst); print('  worst angle off you after 3.6 s:', worst)
    print('\nRESULT worst per trial', res, 'errors', errs[:3])
