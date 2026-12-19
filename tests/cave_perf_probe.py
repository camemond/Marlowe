"""Diagnosis probe (Marlowe 25): runs an Innolugu fight in the cave and times every 3D frame and every game tick,
and logs shader programs, lights, scene objects and GPU memory as it goes. Long frames are tagged with what changed.
python -I tests/cave_perf_probe.py [index.html]"""
import os, sys, time, json
os.environ.setdefault('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
if len(sys.argv) > 1: H.SRC = os.path.abspath(sys.argv[1])
THREE = os.environ.get('THREE_PKG', '/tmp/three/package')
def route(r):
    p = r.request.url.split('three@0.170.0/', 1)[1]; r.fulfill(path=os.path.join(THREE, p), content_type='application/javascript')
qa = H.make_qa_copy()
# in-page: time each pumped frame and record renderer state before/after
PUMP = """(()=>{const q=window.__raf||[];window.__raf=[];const t=performance.now();
 const D=window.__dbg,R=D&&D.renderer;let s0=null;
 const st=()=>{if(!R)return null;let L=0,V=0;D.scene.traverse(o=>{if(o.isLight){L++;}});const vis=[];D.scene.traverseVisible(o=>{if(o.isLight)V++;});
   return {p:R.info.programs?R.info.programs.length:0,g:R.info.memory.geometries,x:R.info.memory.textures,L,V,n:D.scene.children.length,calls:R.info.render.calls,tri:R.info.render.triangles};};
 if(window.__perf){s0=st();}
 for(const cb of q)cb(t);
 const ms=performance.now()-t;
 if(window.__perf){const s1=st();window.__perf.push([+ms.toFixed(1),s1,s0&&s1&&(s1.p!==s0.p||s1.V!==s0.V)?[s0.p,s1.p,s0.V,s1.V]:null]);}
 return q.length})()"""
with sync_playwright() as pw:
    g = H.Game(pw, qa); g.page.route('https://cdn.jsdelivr.net/npm/three@0.170.0/**', route)
    errs = []; g.page.on('pageerror', lambda e: errs.append(str(e)))
    g.q("tutDone=true;save();"); g.q("open3d()")
    fr = None
    for _ in range(160):
        time.sleep(.5); g.page.evaluate(PUMP); fr = next((f for f in g.page.frames if f != g.page.main_frame), None)
        if fr and fr.evaluate("!!(window.__k3d&&window.__k3d.model)"): break
    g.q("tutActive=false;cine=null;dlgClose();")
    # game-side tick timing
    g.q("window.__tk=[];if(!window.__tkw){window.__tkw=1;const o=window.gameTick||null;}")
    TICKS = "(()=>{const a=window.__tk||[];window.__tk=[];return a})()"
    def wait(sec):
        t = time.time()
        while time.time() - t < sec:
            g.page.evaluate(PUMP); fr.evaluate(PUMP); g.q("if(scene==='cave')hp=Math.max(hp,90);"); time.sleep(.03)
    wait(2); D = "window.__dbg"
    g.q("if(scene!=='world')leaveInst();"); wait(2)
    fr.evaluate(f"{D}.tp(24,88)"); g.q("player.tx=player.px=24;player.ty=player.py=88;player.x=24.5;player.y=88.5;player.path=[];action=null;interact=null;")
    wait(1.5); fr.evaluate(f"{D}.walkToObj({D}.PICK.find(p=>p.t==='crag'))")
    t = time.time()
    while time.time() - t < 25 and g.q("scene") != 'cave': wait(.3)
    print('in cave:', g.q("scene") == 'cave')
    wait(3)
    log = []
    def seg(name, sec, setup=None):
        if setup: g.q(setup)
        fr.evaluate("window.__perf=[]"); t0 = time.time(); wait(sec)
        P = fr.evaluate("window.__perf"); fr.evaluate("window.__perf=null")
        ms = sorted(p[0] for p in P) or [0]
        spikes = [p for p in P if p[0] > 50]
        last = P[-1][1] if P else None
        print(f"\n== {name}: {len(P)} frames, median {ms[len(ms)//2]} ms, p95 {ms[int(len(ms)*.95)]} ms, max {ms[-1]} ms, frames>50ms {len(spikes)}")
        print('   state at end:', last)
        for p in P:
            if p[2]: print('   CHANGE programs/visible lights', p[2], 'frame ms', p[0])
        for p in spikes[:8]: print('   spike', p[0], 'ms', p[1])
        log.append((name, P))
    HIST = """(()=>{const h={};for(const o of __dbg.scene.children){const k=(o.type)+':'+(o.name||(o.material&&o.material.type)||'');h[k]=(h[k]||0)+1;}
      let vm=0,vs=0;const I=__k3dug.t.CV.inno;if(I)I.traverseVisible(o=>{if(o.isMesh){vm++;if(o.castShadow)vs++;}});
      let cm=0;for(const f of __k3dug.t.FT.foes.values())if(f.type==='innoclone'&&f.g)f.g.traverseVisible(o=>{if(o.isMesh)cm++;});
      return {h,innoVisibleMeshes:vm,innoShadowMeshes:vs,copyVisibleMeshes:cm,foes:[...__k3dug.t.FT.foes.values()].map(f=>f.type).join()}})()"""
    H0 = fr.evaluate(HIST)
    seg('cave idle (no fight)', 6)
    PX, PY = 21, 17
    fr.evaluate(f"{D}.tp({PX},{PY}+200)")
    g.q(f"player.tx=player.px={PX};player.ty=player.py={PY};player.x={PX}+.5;player.y={PY}+.5;player.path=[];action=null;")
    seg('phase 1 fight (melee, rocks, copies)', 25, "const n=innoN();n.target=true;INNO.ct=3;INNO.rt=2;")
    seg('phase 2 (walks to rack, rack shots)', 25, "const n=innoN();n.hp=Math.floor(n.hpMax*.79);")
    seg('phase 3 (glasses off, eyes glow)', 25, "const n=innoN();n.hp=Math.floor(n.hpMax*.29);")
    seg('phase 3 again (warmed up)', 15)
    H1 = fr.evaluate(HIST)
    print('\nbefore fight:', {k: v for k, v in H0.items() if k != 'h'})
    print('after fight :', {k: v for k, v in H1.items() if k != 'h'})
    for k in sorted(set(H0['h']) | set(H1['h'])):
        a, b = H0['h'].get(k, 0), H1['h'].get(k, 0)
        if a != b: print('   scene child', k, a, '->', b)
    print('p98 hooks:', fr.evaluate("window.__k3dperf?{warm:__k3dperf.CW.ok,merged:__k3dperf.ICP.merged,eyes:__k3dperf.LB.eyes.map(l=>l.intensity.toFixed(2)),inScene:!!__k3dperf.LB.g.parent}:'none'"))
    print('\npage errors:', errs[:5])
    out = os.environ.get('PERF_OUT')
    if out: open(out, 'w').write(json.dumps(log))
