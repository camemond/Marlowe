"""Pictures of townsfolk up close in the 3D game, for before/after checks of a model change (Marlowe 26, lighter haircuts).
Walks the camera to each NPC with a look (close, from the front-left) and saves a screenshot per NPC.
python -X utf8 tests/k3d_hair_shots.py <index.html> <out dir> [names, comma separated]"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
H.SRC = os.path.abspath(sys.argv[1]); OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
WANT = sys.argv[3].split(',') if len(sys.argv) > 3 else None
THREE = os.environ.get('THREE_PKG', '/tmp/three/package')
def route(r):
    p = r.request.url.split('three@0.170.0/', 1)[1]; r.fulfill(path=os.path.join(THREE, p), content_type='application/javascript')
_launch = None
def patched(self_, **kw):
    kw['args'] = ['--use-angle=d3d11', '--ignore-gpu-blocklist']; b = _launch(self_, **kw); nc = b.new_context
    b.new_context = lambda **k: nc(**{**k, 'viewport': {'width': 900, 'height': 700}}); return b
with sync_playwright() as pw:
    _launch = type(pw.chromium).launch; type(pw.chromium).launch = patched
    qa = H.make_qa_copy(); g = H.Game(pw, qa); g.page.route('https://cdn.jsdelivr.net/npm/three@0.170.0/**', route)
    g.q("tutDone=true;save();"); g.q("open3d()")
    PUMP = "(()=>{const q=window.__raf||[];window.__raf=[];for(const cb of q)cb(performance.now());return q.length})()"
    for _ in range(200):
        time.sleep(.5); g.page.evaluate(PUMP)
        fr = next((f for f in g.page.frames if f != g.page.main_frame), None)
        if fr and fr.evaluate("!!(window.__k3d&&window.__k3d.model&&window.__dbg)"): break
    g.q("tutActive=false;cine=null;dlgClose();")
    def pump(n):
        for _ in range(n): g.page.evaluate(PUMP); fr.evaluate(PUMP)
    pump(60)
    # NPCs with a look: scene children that are people (have a skinned Head) and are not the player or an enemy
    people = fr.evaluate("""(()=>{let sc=__k3d.model;while(sc.parent)sc=sc.parent;const out=[];
      for(const c of sc.children){if(c===__k3d.model)continue;let head=null,hair=null;c.traverse(o=>{if(o.isSkinnedMesh)head=o;if(o.isMesh&&o.visible&&/^Hair_/.test(o.name))hair=o.name;});
        if(head&&hair)out.push({x:c.position.x,z:c.position.z,hair,i:sc.children.indexOf(c)});}
      return out})()""")
    print(len(people), 'people with short or long hair')
    S = 1.15
    for k, p in enumerate(people):
        tag = f"{k:02d}_{p['hair']}"
        if WANT and not any(w in tag for w in WANT): continue
        tx, ty = int(p['x'] / S), int(p['z'] / S)
        fr.evaluate(f"__dbg.tp({tx},{ty + 2})"); pump(20)
        p = {**p, **fr.evaluate(f"(()=>{{let sc=__k3d.model;while(sc.parent)sc=sc.parent;return {{i:{p['i']}}}}})()")}
        # draw one frame with the camera 0.9 m in front-left of the head bone (the game camera won't come this close)
        fr.evaluate(f"""(()=>{{const D=__dbg;let sc=__k3d.model;while(sc.parent)sc=sc.parent;const o=sc.children[{p['i']}];
          __k3d.model.visible=false;let hb=null;o.traverse(b=>{{if(b.isBone&&b.name==='head')hb=b;}});
          const h=new THREE_V();hb.getWorldPosition(h);h.y+=.08;const a=o.rotation.y+.6;
          D.camera.position.set(h.x+Math.sin(a)*.9,h.y+.12,h.z+Math.cos(a)*.9);D.camera.lookAt(h);D.camera.updateMatrixWorld();
          D.renderer.render(D.scene,D.camera);}})()""".replace('new THREE_V()','D.camera.position.clone()'))
        g.page.screenshot(path=os.path.join(OUT, tag + '.png'))
    print('done')
