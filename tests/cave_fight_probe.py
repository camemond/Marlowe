"""Cave fight FPS probe (Marlowe 27): the Innolugu fight at phone size on the real GPU (ANGLE), processor slowed like a phone,
timing every 3D frame (whole frame, the render alone, draw calls, triangles) and every game tick, phase by phase.
python -X utf8 tests/cave_fight_probe.py [index.html]   env: PERF_SIZE=phone|desktop, PERF_CPU=4, PERF_OUT=json"""
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
if len(sys.argv) > 1: H.SRC = os.path.abspath(sys.argv[1])
THREE = os.environ.get('THREE_PKG', '/tmp/three/package')
SIZE = os.environ.get('PERF_SIZE', 'phone')
def route(r):
    p = r.request.url.split('three@0.170.0/', 1)[1]; r.fulfill(path=os.path.join(THREE, p), content_type='application/javascript')
_launch = None
def patched_launch(self_, **kw):
    kw['args'] = ['--use-angle=d3d11', '--ignore-gpu-blocklist', '--enable-gpu-rasterization', '--disable-gpu-vsync', '--disable-frame-rate-limit']
    b = _launch(self_, **kw); nc = b.new_context
    def ctx(**k):
        if SIZE == 'phone': k.update(viewport={'width': 390, 'height': 844}, device_scale_factor=3, is_mobile=True, has_touch=True)
        else: k.update(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
        return nc(**k)
    b.new_context = ctx; return b
INSTR = """(()=>{const R=__dbg.renderer;if(R.__wrapped)return;R.__wrapped=1;const gl=R.getContext(),o=R.render.bind(R);
 window.__gc={};for(const f of ['compileShader','linkProgram','texImage2D','texSubImage2D','bufferData','generateMipmap','getProgramParameter']){const g0=gl[f].bind(gl);gl[f]=function(){window.__gc[f]=(window.__gc[f]||0)+1;return g0.apply(gl,arguments);};}
 window.__rt=0;window.__rn=0;R.render=(s,c)=>{const t=performance.now();o(s,c);gl.finish();window.__rt+=performance.now()-t;window.__rn++;};})()"""
PUMP = """()=>{const D=window.__dbg,R=D.renderer;const q=window.__raf||[];window.__raf=[];window.__rt=0;window.__gc={};
 const t=performance.now();for(const cb of q)cb(t);const ms=performance.now()-t;
 if(window.__perf&&q.length)window.__perf.push([+ms.toFixed(2),+window.__rt.toFixed(2),R.info.render.calls,R.info.render.triangles,R.info.programs.length,JSON.stringify(window.__gc),(window.__k3dug&&__k3dug.t.FT?[...__k3dug.t.FT.foes.values()].map(f=>f.type).join():''),performance.now()-t>40?window.__mark||'':'']);return q.length}"""
OUTER = "(()=>{const q=window.__raf||[];window.__raf=[];const t=performance.now();for(const cb of q)cb(performance.now());return performance.now()-t})()"
with sync_playwright() as pw:
    _launch = type(pw.chromium).launch; type(pw.chromium).launch = patched_launch
    qa = H.make_qa_copy(); g = H.Game(pw, qa); g.page.route('https://cdn.jsdelivr.net/npm/three@0.170.0/**', route)
    errs = []; g.page.on('pageerror', lambda e: errs.append(str(e)))
    g.q("tutDone=true;save();"); g.q("open3d()")
    for _ in range(200):
        time.sleep(.5); g.page.evaluate(OUTER)
        fr = next((f for f in g.page.frames if f != g.page.main_frame), None)
        if fr and fr.evaluate("!!(window.__k3d&&window.__k3d.model&&window.__dbg)"): break
    fr.on('pageerror', lambda e: errs.append(str(e)))
    g.q("tutActive=false;cine=null;dlgClose();"); fr.evaluate(INSTR)
    # game tick timing (outer page)
    g.q("if(!window.__gtw){window.__gtw=1;const o=gameTick;window.__gt=[];gameTick=function(){const t=performance.now();const r=o.apply(this,arguments);window.__gt.push(performance.now()-t);return r;};}")
    outer = []
    def pump(sec, hp=True):
        t = time.time()
        while time.time() - t < sec:
            outer.append(g.page.evaluate(OUTER)); fr.evaluate(PUMP)
            if hp: g.q("if(scene==='cave')hp=Math.max(hp,90);")
    pump(3); D = "window.__dbg"
    fr.evaluate(f"{D}.tp(24,88)"); g.q("player.tx=player.px=24;player.ty=player.py=88;player.x=24.5;player.y=88.5;player.path=[];action=null;interact=null;")
    pump(1.5); fr.evaluate(f"{D}.walkToObj({D}.PICK.find(p=>p.t==='crag'))")
    t = time.time()
    while time.time() - t < 30 and g.q("scene") != 'cave': pump(.3)
    print('in cave:', g.q("scene") == 'cave', 'size', SIZE)
    pump(3)
    if os.environ.get('PERF_CPU'):
        g.page.context.new_cdp_session(g.page).send('Emulation.setCPUThrottlingRate', {'rate': float(os.environ['PERF_CPU'])}); print('cpu slowed x', os.environ['PERF_CPU'])
    log = []
    def seg(name, sec, setup=None):
        if setup: g.q(setup)
        pump(1); fr.evaluate("window.__pk=new Set(__dbg.renderer.info.programs.map(p=>p.cacheKey));window.__perf=[]"); g.q("window.__gt=[]"); outer.clear(); pump(sec)
        P = fr.evaluate("window.__perf"); fr.evaluate("window.__perf=null"); GT = g.q("window.__gt")
        tot = sorted(p[0] for p in P); rnd = sorted(p[1] for p in P); n = len(P); med = lambda a: a[len(a) // 2] if a else 0
        ot = sorted(outer); gt = sorted(GT)
        st = fr.evaluate("""(()=>{let L=0;__dbg.scene.traverseVisible(o=>{if(o.isLight&&o.intensity>0)L++;});const F=__k3dug.t.FT.foes;let cp=0;for(const f of F.values())if(f.type==='innoclone')cp++;return {lights:L,copies:cp,rocks:(window.__k3drk&&__k3drk.R?__k3drk.R.length:null)}})()""")
        print(f"== {name:34s} frame med {med(tot):6.2f} p95 {tot[int(n*.95)] if n else 0:6.2f} max {tot[-1] if n else 0:6.1f} (render med {med(rnd):5.2f})  calls {max(p[2] for p in P)}  tris {max(p[3] for p in P)}  programs {P[-1][4]}  >33ms {sum(1 for x in tot if x>33)}/{n}"
              f"  | game page med {med(ot):.2f} p95 {ot[int(len(ot)*.95)] if ot else 0:.2f}  tick med {med(gt):.2f} max {gt[-1] if gt else 0:.1f}  {st}", flush=True)
        tx = fr.evaluate("""async()=>{const seen=new Map();const scan=()=>{const m=new Map();__dbg.scene.traverse(o=>{const M=o.material;if(!M)return;for(const mm of [].concat(M))for(const k in mm){const t=mm[k];if(t&&t.isTexture)m.set(t,[t.version,(o.name||o.type)+'/'+(o.parent&&o.parent.name||'')+'.'+k+(t.isCanvasTexture?' canvas':'')+(t.isVideoTexture?' video':'')]);}});return m;};
          const a=scan();for(let i=0;i<5;i++){const q=window.__raf||[];window.__raf=[];for(const cb of q)cb(performance.now());await new Promise(r=>setTimeout(r,30));}const b=scan();const out={};
          for(const [t,[v,n]] of b){const v0=a.has(t)?a.get(t)[0]:null;if(v0!==null&&v!==v0)out[n]=(out[n]||0)+1;}return out}""")
        print('   new programs:', fr.evaluate("__dbg.renderer.info.programs.filter(p=>!window.__pk.has(p.cacheKey)).map(p=>p.name+' | '+p.cacheKey.slice(0,400))"))
        print('   textures re-uploaded over 5 frames:', tx)
        for i,p in enumerate(P):
            if p[0] > 33: print('   SPIKE', p[0], 'ms render', p[1], 'gl calls', p[5], 'foes', p[6], '| prev frame', P[i-1][5] if i else '')
        log.append((name, P))
    seg('cave, no fight', 6)
    PX, PY = 21, 17
    fr.evaluate(f"{D}.tp({PX},{PY}+200)"); g.q(f"player.tx=player.px={PX};player.ty=player.py={PY};player.x={PX}+.5;player.y={PY}+.5;player.path=[];action=null;")
    seg('phase 1 (melee, rocks)', 20, "const n=innoN();n.target=true;if(typeof startFight==='function')0;")
    seg('phase 1 later (copies due)', 20, "const n=innoN();n.hp=Math.floor(n.hpMax*.82);")
    seg('phase 2 (rack shots)', 20, "const n=innoN();n.hp=Math.floor(n.hpMax*.6);")
    seg('phase 3 (eyes glow, rocks)', 20, "const n=innoN();n.hp=Math.floor(n.hpMax*.25);")
    seg('phase 3 again', 15)
    seg('second copy wave', 15, "for(let i=npcs.length-1;i>=0;i--)if(npcs[i].innoClone)npcs.splice(i,1);INNO.lastRat=-999;")
    print('warm-up:', fr.evaluate("window.__k3dperf?{ok:__k3dperf.CW.ok,up:__k3dperf.CW.up,ms:__k3dperf.CW.ms}:null"))
    print('page errors:', errs[:5])
    if os.environ.get('PERF_OUT'): open(os.environ['PERF_OUT'], 'w').write(json.dumps(log))
