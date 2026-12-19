"""Pictures: the BowShot draw with the coyote set on (Cam, 18 Dec: skin shows through the coyote jacket when drawing the bow).
Freezes BowShot at several frames and shoots from several sides.  python tests/k3d_bow_coyote_shot.py [index.html]  (OUT=dir)"""
import os, sys, time
os.environ.setdefault('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
if len(sys.argv) > 1: H.SRC = os.path.abspath(sys.argv[1])
THREE = os.environ.get('THREE_PKG', '/tmp/three/package')
OUT = os.environ.get('OUT', '/tmp/bow_coy'); os.makedirs(OUT, exist_ok=True)
def route(r):
    p = r.request.url.split('three@0.170.0/', 1)[1]; r.fulfill(path=os.path.join(THREE, p), content_type='application/javascript')
qa = H.make_qa_copy()
PUMP = "(()=>{const q=window.__raf||[];window.__raf=[];const t=performance.now();for(const cb of q)cb(t);return q.length})()"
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
    print('equip', g.q("JSON.stringify(Object.fromEntries(Object.entries(equip).map(([k,v])=>[k,v&&v.id])))"))
    if os.environ.get('PINK'):   # paint the body's skin bright pink so any poke-through shows
        print('pink', fr.evaluate("(()=>{const out=[];__k3d.model.traverse(o=>{if(!o.isMesh)return;const p=o.parent&&o.parent.name;const nm=o.name+'|'+p;if(!/^Head/.test(o.name)&&p!=='Head')return;for(const m of [].concat(o.material)){out.push(nm+':'+m.name);if(/skin|body/i.test(m.name)){m.color.set('#ff00ff');m.map=null;m.needsUpdate=true;}}});return out.join(' ')})()"))
    if os.environ.get('JDS'):   # draw both sides of the jacket: shows whether the strip is the jacket folding inside out
        print('jds', fr.evaluate("(()=>{let n=0;__k3d.model.traverse(o=>{if(o.isMesh&&(o.name.startsWith('Top_coyote')||(o.parent&&o.parent.name.startsWith('Top_coyote')))){for(const m of [].concat(o.material)){m.side=2;m.needsUpdate=true;n++;}}});return n})()"))
    if os.environ.get('NOKEY'):
        fr.evaluate("__k3d.model.traverse(o=>{if(o.morphTargetDictionary&&o.morphTargetDictionary.Coy_back!==undefined)o.userData.nokey=1})")
    print('coy key', fr.evaluate("(()=>{const r=[];__k3d.model.traverse(o=>{if(o.morphTargetDictionary&&o.morphTargetDictionary.Coy_back!==undefined)r.push(o.name+'|'+(o.parent&&o.parent.name)+':'+o.morphTargetInfluences[o.morphTargetDictionary.Coy_back]+' fit:'+Object.entries(o.morphTargetDictionary).filter(([k,i])=>o.morphTargetInfluences[i]>0).map(([k])=>k).join(','))});return r.join(' ; ')})()"))
    fr.evaluate("__k3d.act('bow')")
    wait(.3)
    dur = fr.evaluate("(()=>{let c=null;__k3d.model.traverse(o=>{});return __k3d.clip})()")
    print('clip', dur)
    CD = os.environ.get('CDIST', '2.4')
    for fi in (11, 16, 20, 24):
        for yaw in (0, 1.57, 3.14, 4.71, 0.8, 2.4):
            fr.evaluate(f"(()=>{{const m=__k3d.model;const mx=m.userData.mixer||null;}})()")
            fr.evaluate(f"window.__frz={fi/24}")
            fr.evaluate(f"__dbg.cam&&(__dbg.cam.yaw={yaw},__dbg.cam.dist={CD},__dbg.cam.pitch=.25)")
            fr.evaluate("__k3d.act('bow')"); t = time.time()
            while fr.evaluate("__k3d.clip") == 'BowShot' and fr.evaluate("__k3d.clipTime") < fi / 24 and time.time() - t < 4:
                g.page.evaluate(PUMP); fr.evaluate(PUMP); time.sleep(.005)
            g.page.screenshot(path=f'{OUT}/f{fi}_y{yaw}.png')
    print('done', OUT)
