"""Diagnosis probe (Marlowe 26, FPS work): times the 3D town frame by frame on a real GPU (or SwiftShader), with the camera
turning a full circle, and tries settings in place (no file change) to see what each one saves.
Each frame is timed as JS work (everything in frame()) and render (renderer.render plus gl.finish, so the GPU work is counted).
python -X utf8 -I tests/town_perf_probe.py [index.html]
env: PERF_GPU=1 (default) real GPU through ANGLE/D3D11; PERF_GPU=0 SwiftShader like the harness.
     PERF_SIZE=desktop|phone (phone = 390x844 at devicePixelRatio 3, as an iPhone)."""
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
if len(sys.argv) > 1: H.SRC = os.path.abspath(sys.argv[1])
THREE = os.environ.get('THREE_PKG', '/tmp/three/package')
GPU = os.environ.get('PERF_GPU', '1') == '1'
SIZE = os.environ.get('PERF_SIZE', 'desktop')
def route(r):
    p = r.request.url.split('three@0.170.0/', 1)[1]; r.fulfill(path=os.path.join(THREE, p), content_type='application/javascript')

# the harness launches SwiftShader in a 1000x700 window; swap the launch args and the window for this probe
_launch = None
def patched_launch(self_, **kw):
    if GPU: kw['args'] = ['--use-angle=d3d11', '--ignore-gpu-blocklist', '--enable-gpu-rasterization', '--disable-gpu-vsync', '--disable-frame-rate-limit']
    b = _launch(self_, **kw); nc = b.new_context
    def ctx(**k):
        if SIZE == 'phone': k.update(viewport={'width': 390, 'height': 844}, device_scale_factor=3, is_mobile=True, has_touch=True)
        else: k.update(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
        return nc(**k)
    b.new_context = ctx; return b

INSTR = """(()=>{const D=window.__dbg,R=D.renderer;if(R.__wrapped)return 'already';R.__wrapped=1;const gl=R.getContext(),o=R.render.bind(R);
 window.__rt=0;R.render=(s,c)=>{const t=performance.now();o(s,c);gl.finish();window.__rt+=performance.now()-t;};
 return {gl:gl.getParameter(gl.VERSION),vendor:(()=>{const e=gl.getExtension('WEBGL_debug_renderer_info');return e?gl.getParameter(e.UNMASKED_RENDERER_WEBGL):'?'})(),pr:R.getPixelRatio(),size:[R.domElement.width,R.domElement.height]};})()"""
PUMP = """(yaw)=>{const D=window.__dbg,R=D.renderer;if(yaw!=null)D.cam.yaw=yaw;const q=window.__raf||[];window.__raf=[];window.__rt=0;
 const t=performance.now();for(const cb of q)cb(t);const ms=performance.now()-t;
 if(window.__perf&&q.length)window.__perf.push([+ms.toFixed(2),+window.__rt.toFixed(2),R.info.render.calls,R.info.render.triangles]);return q.length}"""
STATS = """(()=>{const D=window.__dbg,S=D.renderer;let sc=null;for(const k of Object.keys(D))if(D[k]&&D[k].isScene)sc=D[k];
 const scene=sc||(()=>{let o=D.player&&null;return null})();
 return {programs:S.info.programs.length,geos:S.info.memory.geometries,tex:S.info.memory.textures}})()"""
SCENE = """(()=>{let scene=null;const D=window.__dbg;for(const k in D)if(D[k]&&D[k].isScene){scene=D[k];break;}
 if(!scene){let o=D.renderer&&D.cam&&null;}
 if(!scene)return 'no scene on __dbg';
 let mesh=0,vis=0,skin=0,skinVis=0,cast=0,noCull=0,lights=0,shadowLights=0,mats=new Set(),inst=0;
 scene.traverse(o=>{if(o.isLight){lights++;if(o.castShadow)shadowLights++;}if(!o.isMesh)return;mesh++;if(o.isSkinnedMesh)skin++;if(o.isInstancedMesh)inst++;});
 scene.traverseVisible(o=>{if(!o.isMesh)return;vis++;if(o.isSkinnedMesh)skinVis++;if(o.castShadow)cast++;if(o.frustumCulled===false)noCull++;for(const m of [].concat(o.material))mats.add(m);});
 return {meshes:mesh,visible:vis,skinned:skin,skinnedVisible:skinVis,shadowCasters:cast,neverCulled:noCull,instanced:inst,materials:mats.size,lights,shadowLights};})()"""

with sync_playwright() as pw:
    _launch = type(pw.chromium).launch
    type(pw.chromium).launch = patched_launch
    qa = H.make_qa_copy()
    g = H.Game(pw, qa); g.page.route('https://cdn.jsdelivr.net/npm/three@0.170.0/**', route)
    errs = []; g.page.on('pageerror', lambda e: errs.append(str(e)))
    g.q("tutDone=true;save();"); g.q("open3d()")
    fr = None
    for _ in range(200):
        time.sleep(.5); g.page.evaluate("(()=>{const q=window.__raf||[];window.__raf=[];for(const cb of q)cb(performance.now());})()")
        fr = next((f for f in g.page.frames if f != g.page.main_frame), None)
        if fr and fr.evaluate("!!(window.__k3d&&window.__k3d.model&&window.__dbg)"): break
    g.q("tutActive=false;cine=null;dlgClose();")
    print('size', SIZE, 'gpu', GPU, fr.evaluate(INSTR))
    has_scene = fr.evaluate("Object.keys(__dbg).find(k=>__dbg[k]&&__dbg[k].isScene)||''")
    if not has_scene:   # scene isn't on __dbg: find it from the model
        fr.evaluate("(()=>{let o=__k3d.model;while(o.parent)o=o.parent;__dbg.__scene=o;})()")
    def pump(sec, sweep=False):
        t = time.time(); n = 0
        while time.time() - t < sec:
            yaw = None
            if sweep: yaw = (time.time() - t) / sec * 6.2832
            g.page.evaluate("(()=>{const q=window.__raf||[];window.__raf=[];for(const cb of q)cb(performance.now());})()")
            fr.evaluate(PUMP, yaw); n += 1
        return n
    pump(4)   # let the town settle, late models arrive
    res = {}
    def seg(name, sec=8, setup=None, undo=None):
        if setup: fr.evaluate(setup)
        pump(1.2)   # let shaders compile after a change
        fr.evaluate("window.__perf=[]"); pump(sec, sweep=True)
        P = fr.evaluate("window.__perf"); fr.evaluate("window.__perf=null")
        if undo: fr.evaluate(undo)
        tot = sorted(p[0] for p in P); rnd = sorted(p[1] for p in P)
        med = lambda a: a[len(a) // 2] if a else 0
        calls = max(p[2] for p in P) if P else 0; tris = max(p[3] for p in P) if P else 0
        r = dict(frames=len(P), total_med=med(tot), total_p95=tot[int(len(tot) * .95)] if tot else 0, total_max=tot[-1] if tot else 0,
                 render_med=med(rnd), js_med=round(med(tot) - med(rnd), 2), calls_max=calls, tris_max=tris)
        res[name] = r
        print(f"== {name:34s} frame med {r['total_med']:6.2f} ms (render {r['render_med']:6.2f}, other {r['js_med']:5.2f})  p95 {r['total_p95']:6.2f}  max {r['total_max']:6.2f}  calls {calls}  tris {tris}")
    print('scene:', fr.evaluate(SCENE.replace("for(const k in D)if(D[k]&&D[k].isScene){scene=D[k];break;}", "scene=D.__scene;for(const k in D)if(D[k]&&D[k].isScene){scene=D[k];break;}")))
    print('renderer:', fr.evaluate("({programs:__dbg.renderer.info.programs.length,geos:__dbg.renderer.info.memory.geometries,tex:__dbg.renderer.info.memory.textures,shadowMap:__dbg.renderer.shadowMap.type})"))
    SC = "(__dbg.__scene||Object.values(__dbg).find(v=>v&&v.isScene))"
    # who the never-culled pieces belong to: each top-level scene child with its visible meshes, triangles and whether it is on screen
    BR = """(()=>{const sc=%s,cam=__dbg.camera||null;const out=[];let camera=null;sc.traverse(o=>{if(o.isCamera)camera=o;});
     for(const c of sc.children){let m=0,t=0,nc=0;c.traverseVisible(o=>{if(!o.isMesh)return;m++;const g=o.geometry;t+=(g.index?g.index.count:g.attributes.position.count)/3;if(o.frustumCulled===false)nc++;});
      if(nc)out.push({name:c.name||c.type,meshes:m,tris:Math.round(t),pos:[+c.position.x.toFixed(1),+c.position.z.toFixed(1)]});}
     out.sort((a,b)=>b.tris-a.tris);return {people:out.length,meshes:out.reduce((a,b)=>a+b.meshes,0),tris:out.reduce((a,b)=>a+b.tris,0),top:out.slice(0,12)};})()""" % SC
    print('never-culled groups:', json.dumps(fr.evaluate(BR)))
    if os.environ.get('PERF_CPU'):   # slow the processor down, roughly a phone's (Chrome's own CPU throttling)
        g.page.context.new_cdp_session(g.page).send('Emulation.setCPUThrottlingRate', {'rate': float(os.environ['PERF_CPU'])}); print('cpu slowed x', os.environ['PERF_CPU'])
    seg('baseline (start spot)')
    if os.environ.get('PERF_HIDDEN'):   # what the hidden pieces inside every person cost (FPS fix 4)
        fr.evaluate("(()=>{const sc=" + SC + ";const f=sc.updateMatrixWorld;window.__umw=0;window.__umwn=0;sc.updateMatrixWorld=function(x){const t=performance.now();f.call(this,x);window.__umw+=performance.now()-t;window.__umwn++;};})()")
        seg('world update timed')
        print('   world update per frame ms', fr.evaluate("(window.__umw/Math.max(1,window.__umwn)).toFixed(2)"))
        BD = """(()=>{const sc=%s;const rows=[];let tot=0;for(const c of sc.children){let n=0,b=0,m=0;c.traverse(o=>{n++;if(o.isBone)b++;if(o.isMesh)m++;});
          const t=performance.now();for(let i=0;i<20;i++)c.updateMatrixWorld(true);const ms=(performance.now()-t)/20;tot+=ms;rows.push([c.name||c.type,n,b,m,+ms.toFixed(3),c===__k3d.model?'PLAYER':'']);}
          rows.sort((a,b)=>b[4]-a[4]);const kinds={};for(const r of rows){const k=r[0];kinds[k]=kinds[k]||[0,0,0];kinds[k][0]++;kinds[k][1]+=r[1];kinds[k][2]+=r[4];}
          let all=0;sc.traverse(()=>all++);return {objects:all,children:sc.children.length,forced_total_ms:+tot.toFixed(2),top:rows.slice(0,12),kinds:Object.entries(kinds).sort((a,b)=>b[1][2]-a[1][2]).slice(0,10)}})()""" % SC
        print('   breakdown', json.dumps(fr.evaluate(BD)))
        HID = "(()=>{const sc=%s;const L=[];const pl=new Set();__k3d.model.traverse(o=>pl.add(o));const walk=o=>{for(const c of [...o.children]){if(pl.has(c))continue;if(!c.visible&&c.parent!==sc){let b=false;c.traverse(q=>{if(q.isBone)b=true;});if(!b){L.push(c);continue;}}walk(c);}};walk(sc);let n=0;for(const o of L)o.traverse(()=>n++);window.__hidn=n;window.__hid=L;return L.length})()" % SC
        print('   hidden parts taken out', fr.evaluate(HID), 'objects in them', fr.evaluate('window.__hidn'))
        fr.evaluate('window.__umw=0;window.__umwn=0')
        seg('hidden pieces taken out', setup="for(const o of window.__hid){o.__p=o.parent;o.parent.remove(o);}", undo="for(const o of window.__hid)o.__p.add(o);")
        print('   world update per frame ms', fr.evaluate("(window.__umw/Math.max(1,window.__umwn)).toFixed(2)"))
        fr.evaluate("window.__umw=0;window.__umwn=0"); seg('baseline again (hidden back)')
        print('   world update per frame ms', fr.evaluate("(window.__umw/Math.max(1,window.__umwn)).toFixed(2)"))
        print('page errors:', errs[:5]); raise SystemExit
    if os.environ.get('PERF_SHADOW'):   # cheaper shadow options (FPS fix 3)
        RE = SC + ".traverse(o=>{if(o.isLight&&o.shadow&&o.shadow.map){o.shadow.map.dispose();o.shadow.map=null;}if(o.material)for(const m of [].concat(o.material))m.needsUpdate=true;})"
        for nm, ty in () and (('shadow edges PCF (one blur)', 'PCFShadowMap'), ('shadow edges basic (hard)', 'BasicShadowMap'), ('shadow edges VSM (smooth)', 'VSMShadowMap')):
            seg(nm, setup=f"__dbg.__st=__dbg.renderer.shadowMap.type;__dbg.renderer.shadowMap.type=THREE_{ty};".replace('THREE_' + ty, {'PCFShadowMap': '1', 'BasicShadowMap': '0', 'VSMShadowMap': '3'}[ty]) + RE,
                undo="__dbg.renderer.shadowMap.type=__dbg.__st;" + RE)
        for n in (2, 4):
            seg(f'shadow redrawn every {n} frames', setup=f"(()=>{{const r=__dbg.renderer;__dbg.__fc=0;r.shadowMap.autoUpdate=false;r.__or=r.render;r.render=function(s,c){{if(__dbg.__fc++%{n}==0)r.shadowMap.needsUpdate=true;return r.__or.call(this,s,c);}};}})()",
                undo="(()=>{const r=__dbg.renderer;r.render=r.__or;r.shadowMap.autoUpdate=true;})()")
        SMALL = "/^(Hair_|Beard_|Face|Hands|Scalp_|Hat_|Shades|Chain_|Gloves|Sneakers|Boots_|Shoes|Slides|HighTops|Held_|Eye)/"
        if os.environ.get('PERF_COMBO'):   # A far people, B small pieces, D every 2nd frame; each combo between two baselines
            SMALL_ = "/^(Hair_|Beard_|Face|Hands|Scalp_|Hat_|Shades|Chain_|Gloves|Sneakers|Boots_|Shoes|Slides|HighTops|Held_|Eye)/"
            FA = "(()=>{const sc=%s,m=__k3d.model.position;for(const c of sc.children){if(c===__k3d.model)continue;let sk=0;c.traverse(o=>{if(o.isSkinnedMesh)sk=1;});if(!sk||c.position.lengthSq()<.01)continue;const far=c.position.distanceTo(m)>12;c.traverse(o=>{if(o.isMesh){if(o.__cf===undefined)o.__cf=o.castShadow;o.castShadow=far?false:o.__cf;}});}})();" % SC
            FB = SC + ".traverse(o=>{if(o.isSkinnedMesh&&o.castShadow&&%s.test((o.parent&&o.parent.isGroup&&o.parent.name)||o.name)){o.__cs=1;o.castShadow=false;}});" % SMALL_
            FD = "(()=>{const r=__dbg.renderer;__dbg.__fc=0;r.shadowMap.autoUpdate=false;r.__or=r.render;r.render=function(s,c){if(__dbg.__fc++%2==0)r.shadowMap.needsUpdate=true;return r.__or.call(this,s,c);};})();"
            UN = SC + ".traverse(o=>{if(o.__cf!==undefined){o.castShadow=o.__cf;delete o.__cf;}if(o.__cs){o.castShadow=true;delete o.__cs;}});(()=>{const r=__dbg.renderer;if(r.__or){r.render=r.__or;delete r.__or;}r.shadowMap.autoUpdate=true;})()"
            for rnd in range(2):
                for nm, st in (('A', FA), ('A+B', FA + FB), ('A+D', FA + FD), ('A+B+D', FA + FB + FD)):
                    seg(f'{nm} (round {rnd + 1})', setup=st, undo=UN)
                seg(f'baseline (round {rnd + 1})')
            print('page errors:', errs[:5]); raise SystemExit
        seg('people: only body/top/pants cast', setup=SC + ".traverse(o=>{if(o.isSkinnedMesh&&o.castShadow&&%s.test((o.parent&&o.parent.isGroup&&o.parent.name)||o.name)){o.__cs=1;o.castShadow=false;}})" % SMALL,
            undo=SC + ".traverse(o=>{if(o.__cs){o.castShadow=true;delete o.__cs;}})")
        FAR = "(()=>{const sc=%s,m=__k3d.model.position;for(const c of sc.children){if(c===__k3d.model)continue;let sk=0;c.traverse(o=>{if(o.isSkinnedMesh)sk=1;});if(!sk||c.position.lengthSq()<.01)continue;const far=c.position.distanceTo(m)>%s;c.traverse(o=>{if(o.isMesh){if(o.__cf===undefined)o.__cf=o.castShadow;o.castShadow=far?false:o.__cf;}});}})()"
        seg('people over 12 m away cast no shadow', setup=FAR % (SC, 12), undo=SC + ".traverse(o=>{if(o.__cf!==undefined){o.castShadow=o.__cf;delete o.__cf;}})")
        seg('both of the above', setup=(FAR % (SC, 12)) + ";" + SC + ".traverse(o=>{if(o.isSkinnedMesh&&o.castShadow&&%s.test((o.parent&&o.parent.isGroup&&o.parent.name)||o.name)){o.__cs=1;o.castShadow=false;}})" % SMALL,
            undo=SC + ".traverse(o=>{if(o.__cf!==undefined){o.castShadow=o.__cf;delete o.__cf;}if(o.__cs){o.castShadow=true;delete o.__cs;}})")
        seg('shadow box 32 m (was 48)', setup=SC + ".traverse(o=>{if(o.isDirectionalLight&&o.castShadow){const c=o.shadow.camera;o.__sb=c.right;c.left=-16;c.right=16;c.top=16;c.bottom=-16;c.updateProjectionMatrix();}})",
            undo=SC + ".traverse(o=>{if(o.__sb){const c=o.shadow.camera;c.left=-o.__sb;c.right=o.__sb;c.top=o.__sb;c.bottom=-o.__sb;c.updateProjectionMatrix();}})")
        seg('baseline again'); print('page errors:', errs[:5]); raise SystemExit
    seg('camera zoomed out (dist 30)', setup="__dbg.cam.dist=30", undo="__dbg.cam.dist=12")
    seg('shadows off', setup="__dbg.renderer.shadowMap.enabled=false;" + SC + ".traverse(o=>{if(o.material)for(const m of [].concat(o.material))m.needsUpdate=true;})",
        undo="__dbg.renderer.shadowMap.enabled=true;" + SC + ".traverse(o=>{if(o.material)for(const m of [].concat(o.material))m.needsUpdate=true;})")
    seg('shadow map 1024', setup=SC + ".traverse(o=>{if(o.isDirectionalLight&&o.castShadow){o.__ms=o.shadow.mapSize.x;o.shadow.mapSize.set(1024,1024);o.shadow.map&&o.shadow.map.dispose();o.shadow.map=null;}})",
        undo=SC + ".traverse(o=>{if(o.__ms){o.shadow.mapSize.set(o.__ms,o.__ms);o.shadow.map&&o.shadow.map.dispose();o.shadow.map=null;}})")
    seg('pixel ratio 1', setup="__dbg.__pr=__dbg.renderer.getPixelRatio();__dbg.renderer.setPixelRatio(1);dispatchEvent(new Event('resize'))",
        undo="__dbg.renderer.setPixelRatio(__dbg.__pr);dispatchEvent(new Event('resize'))")
    if SIZE == 'phone':
        seg('pixel ratio 1.5', setup="__dbg.__pr=__dbg.renderer.getPixelRatio();__dbg.renderer.setPixelRatio(1.5);dispatchEvent(new Event('resize'))",
            undo="__dbg.renderer.setPixelRatio(__dbg.__pr);dispatchEvent(new Event('resize'))")
    seg('everything culled normally', setup=SC + ".traverse(o=>{if(o.isMesh&&o.frustumCulled===false){o.__nc=1;o.frustumCulled=true;}})",
        undo=SC + ".traverse(o=>{if(o.__nc){o.frustumCulled=false;delete o.__nc;}})")
    seg('nothing casts shadows but people', setup=SC + ".traverse(o=>{if(o.isMesh&&o.castShadow&&!o.isSkinnedMesh){o.__cs=1;o.castShadow=false;}})",
        undo=SC + ".traverse(o=>{if(o.__cs){o.castShadow=true;delete o.__cs;}})")
    seg('baseline again')
    print('page errors:', errs[:5])
    out = os.environ.get('PERF_OUT')
    if out: open(out, 'w').write(json.dumps(res, indent=1))
