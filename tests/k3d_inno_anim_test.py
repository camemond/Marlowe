"""p78: Innolugu's own animations in the 3D page: backhand as his Attack, typing at his racks with the head turn, the scalp patch,
the racks' bolt (ranged) and data burst (cybernetics), also under 30%, and no swing for those. python3 -I tests/k3d_inno_anim_test.py [index.html]
SHOTS=<dir> saves pictures."""
import os, sys, time, math
os.environ.setdefault('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
if len(sys.argv) > 1: H.SRC = os.path.abspath(sys.argv[1])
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
    def wait(sec):
        t = time.time()
        while time.time() - t < sec:
            g.page.evaluate(PUMP); fr.evaluate(PUMP); g.q("if(scene==='cave')hp=Math.max(hp,90);"); time.sleep(.03)
    wait(2); D = "window.__dbg"
    for name, (x, y) in [('south', (24, 88))]:
        g.q("if(scene!=='world')leaveInst();"); wait(2)
        fr.evaluate(f"{D}.tp({x},{y})"); g.q(f"player.tx=player.px={x};player.ty=player.py={y};player.x={x}+.5;player.y={y}+.5;player.path=[];action=null;interact=null;")
        wait(1.5); fr.evaluate(f"{D}.walkToObj({D}.PICK.find(p=>p.t==='crag'))")
        t = time.time()
        while time.time() - t < 25 and g.q("scene") != 'cave': wait(.3)
        check('left click on the rock goes in (from the ' + name + ')', g.q("scene") == 'cave', g.q("[scene,player.tx,player.ty].join()"))
        wait(3)
    A = "window.__k3dia"
    wait(3)
    PX, PY = [int(v) for v in os.environ.get('PPOS', '21,17').split(',')]
    fr.evaluate(f"{D}.tp({PX},{PY}+200)")
    g.q(f"const n=innoN();n.ownAtk=1;n.cd=99;player.tx=player.px={PX};player.ty=player.py={PY};player.x={PX}+.5;player.y={PY}+.5;player.path=[];action=null;")
    wait(2.5)
    check('clips loaded', fr.evaluate(f"!!({A}.IA.g&&{A}.IA.g.animations)") is True)
    F = "[...__k3dug.t.FT.foes.values()].find(q=>q.type==='innocent')"
    check('his Attack is the backhand', fr.evaluate(f"{F}.acts.Attack.getClip().name") == 'Inno_MeleeA')
    check('scalp patch on him, skinned', fr.evaluate(f"!!({A}.IA.scalp&&{A}.IA.scalp.isSkinnedMesh&&{A}.IA.scalp.skeleton.bones.length>=19)") is True)
    def shots(tag, yaws=(3.14,), pitch=.12, dist=3.2):
        if not os.environ.get('SHOTS'): return
        os.makedirs(os.environ['SHOTS'], exist_ok=True)
        for i, yaw in enumerate(yaws):
            fr.evaluate(f"(()=>{{const c=__dbg.cam;c.pitch={pitch};c.dist={dist};c.yaw={yaw};}})()"); wait(.8)
            g.page.screenshot(path=os.path.join(os.environ['SHOTS'], '%s_%d.png' % (tag, i)))
    # phase 2 at his rack: walk him there the game's way
    g.q("const n=innoN();n.target=true;n.hp=Math.floor(n.hpMax*.79);")
    t = time.time()
    while time.time() - t < 25 and not fr.evaluate(f"!!({F}||{{}}).rack"):
        wait(.3)
        if g.q("scene")!='cave': break
    check('at the rack he types (Rack clip)', fr.evaluate(f"{F}.rack&&{F}.cur&&{F}.cur.getClip().name") == 'Inno_RackLoop', g.q("[INNO.ph,innoN().tx,innoN().ty].join()"))
    wait(1.5)
    d = fr.evaluate(f"(()=>{{const f={F},r=__k3dug.t.CV.rack;const a=f.g.position,b=r.position;return [Math.hypot(a.x-b.x,a.z-b.z)]}})()")[0]
    t2 = time.time()
    while time.time() - t2 < 8 and fr.evaluate(f"{A}.IA.rk") < .97: wait(.2)
    d = fr.evaluate(f"(()=>{{const f={F},r=__k3dug.t.CV.rack;const a=f.g.position,b=r.position;return [Math.hypot(a.x-b.x,a.z-b.z)]}})()")[0]
    check('stands at the rack (reach)', .4 < d < .75, d)
    ry = fr.evaluate(f"{F}.g.rotation.y"); want = fr.evaluate("Math.atan2(__k3dug.t.CV.rack.position.x-" + F + ".g.position.x,__k3dug.t.CV.rack.position.z-" + F + ".g.position.z)")
    check('faces the rack', abs((ry - want + math.pi) % (2 * math.pi) - math.pi) < .3, (ry, want))
    # a wind-up: the game alternates c/r every 4 ticks; watch both
    seen = {}
    t = time.time()
    while time.time() - t < 24 and not ('r' in seen and 'c' in seen):
        wait(.1); st = fr.evaluate(f"[{A}.RF.t,{A}.RF.k,{A}.RF.st,{A}.RF.glow&&{A}.RF.glow.material.opacity]")
        if 0 <= st[0] < .4 and st[1] and st[1] not in seen:   # p99: only a wind-up seen from its start
            seen[st[1]] = st[2]
            t2 = time.time(); gl = 0; vis = False
            while time.time() - t2 < 5 and fr.evaluate(f"{A}.RF.t>=0&&{A}.RF.t<{A}.RF.dur+.1&&{A}.RF.k==='{st[1]}'"):
                wait(.03); gl = max(gl, fr.evaluate(f"{A}.RF.glow.material.opacity")); vis = vis or fr.evaluate(f"{A}.RF.grp.children.some(o=>o.visible)")
            seen[st[1] + '_glow'] = gl
            shots('fly_' + st[1], yaws=(float(os.environ.get('YAW', '2.4')),), pitch=.3, dist=float(os.environ.get('DIST', '6')))
            seen[st[1] + '_proj'] = vis
    check('ranged = bolt', seen.get('r') == 'bolt', seen)
    check('cybernetics = data burst', seen.get('c') == 'data', seen)
    check('racks glow over the wind-up', (seen.get('r_glow') or 0) > .05 and (seen.get('c_glow') or 0) > .05, seen)
    check('projectile in the air', bool(seen.get('r_proj')) or bool(seen.get('c_proj')), seen)
    check('no backhand at the rack', fr.evaluate(f"{F}.cur.getClip().name") != 'Inno_MeleeA')
    lk = []
    for _ in range(60): wait(.15); lk.append(fr.evaluate(f"{A}.IA.look"))
    check('turns his head to look at you', max(lk) > .5, max(lk))
    shots('rack', yaws=(float(os.environ.get('YAW', '2.4')), 0.6), pitch=.2, dist=float(os.environ.get('DIST', '4')))
    # under 30%: shots still from the racks
    g.q("const n=innoN();n.hp=Math.floor(n.hpMax*.25);")
    t = time.time(); got = None
    while time.time() - t < 30 and not got:
        wait(.1); k = fr.evaluate(f"{A}.RF.t>=0&&" + F + ".x!==27?{A}.RF.k:''".replace('{A}', A))
        if k and g.q("INNO.ph") == 3: got = k
    check('under 30% the racks still fire', bool(got), (got, g.q("[INNO.ph,innoN().tx,innoN().ty].join()")))
    if got: wait(.4); shots('ph3', yaws=(2.4,), pitch=.3, dist=9)
    check('not typing away from the rack', not fr.evaluate(f"{F}.rack"))
    g.q("innoReset();innoN().target=false;"); wait(1)
    check('no page errors', not errs, errs[:3])
    g.close()
print('FAILED:', fails) if fails else print('all passed')
