"""p104 test: people and animals more than 12 m from the shadow's middle cast no shadow, nearer ones and the player do,
and it follows you when you move (two spots). python -X utf8 tests/k3d_far_shadow_test.py [index.html]"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
H.SRC = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else 'index.html')
THREE = os.environ.get('THREE_PKG', '/tmp/three/package')
def route(r):
    p = r.request.url.split('three@0.170.0/', 1)[1]; r.fulfill(path=os.path.join(THREE, p), content_type='application/javascript')
fails = []
def check(name, ok, info=''):
    print('PASS' if ok else 'FAIL', name, info if not ok else ''); (None if ok else fails.append(name))
with sync_playwright() as pw:
    qa = H.make_qa_copy(); g = H.Game(pw, qa); g.page.route('https://cdn.jsdelivr.net/npm/three@0.170.0/**', route)
    errs = []; g.page.on('pageerror', lambda e: errs.append(str(e)))
    g.q("tutDone=true;save();"); g.q("open3d()")
    PUMP = "(()=>{const q=window.__raf||[];window.__raf=[];for(const cb of q)cb(performance.now());return q.length})()"
    for _ in range(200):
        time.sleep(.5); g.page.evaluate(PUMP)
        fr = next((f for f in g.page.frames if f != g.page.main_frame), None)
        if fr and fr.evaluate("!!(window.__k3d&&window.__k3d.model&&window.__dbg&&window.__k3dshd)"): break
    fr.on('pageerror', lambda e: errs.append(str(e)))
    g.q("tutActive=false;cine=null;dlgClose();")
    def pump(n):
        for _ in range(n): g.page.evaluate(PUMP); fr.evaluate(PUMP); time.sleep(.02)
    pump(150)
    STATE = """(()=>{const S=__k3dshd,sc=__dbg.scene;let sun=null;sc.traverse(o=>{if(o.isDirectionalLight&&o.castShadow)sun=o;});const p=sun.target.position;
      const out={roots:S.roots.length,near:0,far:0,bad:[],player:true,others:0};
      for(const c of S.roots){const d=Math.hypot(c.position.x-p.x,c.position.z-p.z);let any=false,cast=false;
        c.traverse(o=>{if(o.isMesh&&o.visible){any=true;if(o.castShadow)cast=true;}});if(!any)continue;
        if(d>12){out.far++;if(cast)out.bad.push(['far casts',+d.toFixed(1)]);}else{out.near++;if(!cast)out.bad.push(['near no shadow',+d.toFixed(1)]);}}
      __k3d.model.traverse(o=>{if(o.isMesh&&!o.castShadow&&o.visible)out.player=false;});
      sc.traverse(o=>{if(o.isMesh&&o.castShadow&&!o.isSkinnedMesh)out.others++;});return out})()"""
    # spot 2: beside the person with the most others within 12 m
    crowd = fr.evaluate("""(()=>{const R=__k3dshd.roots.filter(c=>c.visible);let best=null,bn=-1;for(const a of R){let n=0;for(const b of R)if(Math.hypot(a.position.x-b.position.x,a.position.z-b.position.z)<10)n++;if(n>bn){bn=n;best=a;}}
      return [Math.floor(best.position.x/1.15),Math.floor(best.position.z/1.15)+2,bn]})()""")
    print('crowd spot', crowd)
    for k, spot in enumerate((None, crowd)):
        if spot: fr.evaluate(f"__dbg.tp({spot[0]},{spot[1]})"); pump(60)
        r = fr.evaluate(STATE); print('spot', k + 1, r)
        check(f'spot {k + 1}: people found', r['roots'] > 10, r['roots'])
        check(f'spot {k + 1}: some far, none of them casting', r['far'] > 0 and not [b for b in r['bad'] if b[0] == 'far casts'], r['bad'])
        check(f'spot {k + 1}: people within 12 m still cast', (k == 0 or r['near'] >= 2) and not [b for b in r['bad'] if b[0] == 'near no shadow'], r['bad'])
        check(f'spot {k + 1}: the player casts', r['player'])
        check(f'spot {k + 1}: buildings and props still cast', r['others'] > 20, r['others'])
    check('no page errors', not errs, errs[:3])
print('FAILS:', fails or 'none')
