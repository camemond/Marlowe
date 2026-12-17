"""p63 preview pictures: tile looks (HL.tile 0-3) and the click glow (HL.glow 1-2) on a person, a prop and a building.
Run: py -X utf8 tests/k3d_hl_preview.py [index.html]   (THREE_PKG = three package dir, OUT = picture folder)"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
H.SRC = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'index.html'))
THREE = os.environ.get('THREE_PKG', '/tmp/three/package'); OUT = os.environ.get('OUT', '/tmp/k3d_hl'); os.makedirs(OUT, exist_ok=True)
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
    wait(1.5)
    fr.evaluate("__dbg.cam.dist=7;__dbg.cam.pitch=.8;__dbg.cam.yaw=0")
    # tiles: destination 3 tiles ahead, hover 2 tiles to the side
    x0, y0 = fr.evaluate("[__dbg.player.x,__dbg.player.y]")
    for k in (0, 1, 2, 3):
        fr.evaluate(f"__dbg.tp({x0},{y0})"); wait(.5)
        fr.evaluate(f"""(()=>{{__hl.tile={k};__dbg.cam.yaw=0;const p=__dbg.player,S=1.15,H=__dbg.hovTile;__dbg.walkTo(p.x+1,p.y-5);
          H.visible={k}>0;H.position.set((p.x-1.5)*S,__dbg.posH(p.x-2,p.y+1,0)+.035,(p.y-.5)*S);}})()""")
        wait(.35); g.page.screenshot(path=f'{OUT}/tile_{k}.png')
    fr.evaluate("__dbg.marker.visible=false;__dbg.hovTile.visible=false")
    # glow on the nearest person, prop and building
    pick = """(kind)=>{const p=__dbg.player,S=1.15;let best=null,bd=1e9;for(const q of __dbg.PICK){
      const ok=kind==='npc'?q.npc&&q.name==='Ray':kind==='bld'?q.building:(q.act==='obj');if(!ok)continue;
      const d=Math.hypot((q.x1+q.x2)/2-p.x,(q.y1+q.y2)/2-p.y);if(d<bd&&(d>2||kind==='npc')){bd=d;best=q;}}return best}"""
    for kind in ('obj', 'npc', 'bld'):
        info = fr.evaluate(f"(()=>{{const q=({pick})('{kind}');if(!q)return null;window.__q=q;return [q.name,q.x1,q.y1,q.x2,q.y2]}})()")
        print(kind, info)
        if not info: continue
        cx, cy = (info[1] + info[3]) / 2, (info[2] + info[4]) / 2
        fr.evaluate(f"__dbg.tp({int(cx)},{info[2]}-3);__dbg.cam.yaw=Math.PI;" if kind=="bld" else f"__dbg.tp({int(cx)},{int(cy)}+4);__dbg.cam.yaw=0;"); fr.evaluate(f"__dbg.cam.dist={kind!r}==='bld'?14:7"); wait(1.2)
        for gl in (1, 2):
            fr.evaluate(f"__hl.glow={gl};__dbg.hlGlow(window.__q)"); wait(.45)
            g.page.screenshot(path=f'{OUT}/glow_{kind}_{gl}.png')
            print(fr.evaluate("(()=>{const G=__hl.G,q=window.__q,B=q.building;return {b:B&&[B.x1,B.y1,B.x2,B.y2],box:[q.box.min.x,q.box.min.z,q.box.max.x,q.box.max.z,q.box.max.y],G:G&&[G.grp.position.x,G.grp.position.y,G.grp.position.z,G.b.min.x,G.b.max.x,G.b.min.z,G.b.max.z,G.ms[0].uniforms.uA.value]}})()"))
        if kind == 'bld':
            fr.evaluate("__hl.glow=1;__dbg.hlGlow(window.__q);__hl.G.grp.traverse(o=>{if(o.isMesh){o.material.depthTest=false;}})"); wait(.45)
            g.page.screenshot(path=f'{OUT}/glow_bld_nodepth.png')
        wait(1.5)
    print('errors:', errs[:5])
    g.close() if hasattr(g, 'close') else None
