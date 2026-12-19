"""Measure, in the game page itself, where the body comes out through the coyote jacket (Cam, 18 Dec: skin showed in the bow draw).
The page's own pose is used (the clips plus the page's arm set and ArmUp keys), with Coy_back off (or on with KEYON=1, to check).
For every body point within GAP of the jacket's outside or through it, writes the most it needs to go in, keyed by its rest position:
  python tests/coy_back_measure.py [index.html] [out.json]     -> blender/marksman/coyote/coy_back.json by default
Read by blender/marksman/coyote/coy_back_key.py (export3d)."""
import os, sys, time, json
os.environ.setdefault('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
if len(sys.argv) > 1: H.SRC = os.path.abspath(sys.argv[1])
OUTJ = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'blender', 'marksman', 'coyote', 'coy_back.json')
THREE = os.environ.get('THREE_PKG', '/tmp/three/package')
GAP = float(os.environ.get('GAP', '.006')); KEYON = os.environ.get('KEYON') == '1'
def route(r):
    p = r.request.url.split('three@0.170.0/', 1)[1]; r.fulfill(path=os.path.join(THREE, p), content_type='application/javascript')
qa = H.make_qa_copy()
PUMP = "(()=>{const q=window.__raf||[];window.__raf=[];const t=performance.now();for(const cb of q)cb(t);return q.length})()"
MEAS = r"""async (GAP)=>{const THREE=window.__T3||(window.__T3=await import('three'));const M=window.__k3d.model;M.updateMatrixWorld(true);
  const body=[],jak=[];M.traverse(o=>{if(!o.isSkinnedMesh)return;const p=o.parent&&o.parent.name;
    if(o.name==='Sphere002'&&p==='Head')body.push(o);if(o.name.startsWith('Top_coyote')||(p&&p.startsWith('Top_coyote')))jak.push(o);});
  if(!body.length||!jak.length)return 'missing '+body.length+' '+jak.length;
  const V=(x,y,z)=>new THREE.Vector3(x,y,z);
  const tri=[];for(const j of jak){if(!j.visible)continue;const g=j.geometry,ix=g.index,n=g.attributes.position.count,P=[];for(let i=0;i<n;i++){const v=new THREE.Vector3();j.getVertexPosition(i,v);v.applyMatrix4(j.matrixWorld);P.push(v);}
    const c=ix?ix.count:n;for(let k=0;k<c;k+=3){const a=P[ix?ix.getX(k):k],b=P[ix?ix.getX(k+1):k+1],d=P[ix?ix.getX(k+2):k+2];const T=new THREE.Triangle(a,b,d);const nn=new THREE.Vector3();T.getNormal(nn);tri.push([T,nn]);}}
  const W=window.__cbm||(window.__cbm=new Map());const q=new THREE.Vector3(),best=new THREE.Vector3();let out=0;
  for(const b of body){const g=b.geometry,n=g.attributes.position.count;for(let i=0;i<n;i++){const p=new THREE.Vector3();b.getVertexPosition(i,p);p.applyMatrix4(b.matrixWorld);
      let bd=1e9,bn=null;for(const [T,nn] of tri){T.closestPointToPoint(p,q);const d=q.distanceToSquared(p);if(d<bd){bd=d;best.copy(q);bn=nn;}}
      if(bd>.05*.05)continue;const s=p.clone().sub(best).dot(bn)+GAP;if(s<=0)continue;
      const r=g.attributes.position,key=[r.getX(i),r.getY(i),r.getZ(i)].map(x=>x.toFixed(4)).join(',');if(s>(W.get(key)||0))W.set(key,s);if(s>GAP)out++;}}
  return out;}"""
with sync_playwright() as pw:
    g = H.Game(pw, qa); g.page.route('https://cdn.jsdelivr.net/npm/three@0.170.0/**', route)
    g.q("tutDone=true;save();"); g.q("open3d()")
    fr = None
    for _ in range(160):
        time.sleep(.5); g.page.evaluate(PUMP); fr = next((f for f in g.page.frames if f != g.page.main_frame), None)
        if fr and fr.evaluate("!!(window.__k3d&&window.__k3d.model)"): break
    def wait(sec):
        t = time.time()
        while time.time() - t < sec:
            g.page.evaluate(PUMP); fr.evaluate(PUMP); time.sleep(.03)
    g.q("tutActive=false;cine=null;dlgClose();for(const k of ['marks','defence','crafting'])xp[k]=XPT[50];inv.fill(null);"
        "for(const id of ['coy_jacket','coy_pants','coy_guard','coy_cap','cbow']){addItem(id,1);equipItem(inv.findIndex(s=>s&&s.id===id));}addItem('garrows',50);equipItem(inv.findIndex(s=>s&&s.id==='garrows'));")
    wait(3)
    fr.evaluate(f"__k3d.model.traverse(o=>{{if(o.morphTargetDictionary&&o.morphTargetDictionary.Coy_back!==undefined)o.morphTargetInfluences[o.morphTargetDictionary.Coy_back]={1 if KEYON else 0}}})")
    tot = {}
    for loop in range(3):   # the bow draw, three times, sampling all through it
        fr.evaluate("__k3d.act('bow')"); t = time.time()
        while time.time() - t < 3.5:
            g.page.evaluate(PUMP); fr.evaluate(PUMP)
            c = fr.evaluate("__k3d.clip"); r = fr.evaluate(f"({MEAS})({GAP})")
            if isinstance(r, str): print(r); sys.exit(1)
            tot[c] = max(tot.get(c, 0), r)
    for _ in range(40):   # the bow hold afterwards
        wait(.05); r = fr.evaluate(f"({MEAS})({GAP})"); c = fr.evaluate("__k3d.clip"); tot[c] = max(tot.get(c, 0), r)
    W = fr.evaluate("[...window.__cbm.entries()]")
    print('most points out at once, per clip:', tot)
    print('points needing a push:', len(W), 'max mm', round(1000 * max([w for _, w in W] or [0]), 1))
    if not KEYON or len(sys.argv) > 2:
        json.dump({'gap': GAP, 'push': W}, open(OUTJ, 'w')); print('wrote', OUTJ)
