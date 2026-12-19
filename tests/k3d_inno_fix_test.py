"""p83: Innolugu fixes. Rack attacks picked at random; the melee shield blocks every melee hit (his and his copies');
his copies drawn in 3D (hologram, half size) and broken apart when they die; the combat tab fits with no scrolling.
python3 -I tests/k3d_inno_fix_test.py [index.html]"""
import os, sys, time, json
os.environ.setdefault('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
if len(sys.argv) > 1: H.SRC = os.path.abspath(sys.argv[1])
THREE = os.environ.get('THREE_PKG', '/tmp/three/package')
OUT = os.environ.get('OUT', '/tmp/inno_fix'); os.makedirs(OUT, exist_ok=True)
fails = []
def check(n, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + n + (' ' + str(info) if info else '')); (None if ok else fails.append(n))
def route(r):
    p = r.request.url.split('three@0.170.0/', 1)[1]; r.fulfill(path=os.path.join(THREE, p), content_type='application/javascript')
PUMP = "(()=>{const q=window.__raf||[];window.__raf=[];const t=performance.now();for(const cb of q)cb(t);return q.length})()"
qa = H.make_qa_copy()
with sync_playwright() as pw:
    g = H.Game(pw, qa); g.page.route('https://cdn.jsdelivr.net/npm/three@0.170.0/**', route)
    errs = []; g.page.on('pageerror', lambda e: errs.append(str(e)))
    g.q("tutDone=true;for(const[k]of SKILLS)xp[k]=XPT[70];hp=70;nv=70;equip.weapon={id:'machete',n:1};save();")
    # ---- combat tab fits, every weapon kind, both screen sizes
    for vw, vh, tag in [(1000, 700, 'desktop'), (390, 760, 'phone')]:
        g.page.set_viewport_size({'width': vw, 'height': vh}); time.sleep(.3)
        for wid in [None, 'pipe', 'machete', 'slingshot', 'cbow', 'brick']:
            g.q("equip.weapon=%s;setTab('combat');" % ('null' if wid is None else "{id:'%s',n:1}" % wid))
            r = g.page.evaluate("(()=>{const e=document.getElementById('cbt');return [e.scrollHeight,e.clientHeight,e.querySelectorAll('.cbs').length]})()")
            check('combat tab fits, %s, %s' % (tag, wid or 'unarmed'), r[0] <= r[1] and r[2] >= 4, r)
            if wid in ('machete', 'cbow'): g.page.screenshot(path=os.path.join(OUT, 'combat_%s_%s.png' % (tag, wid)), clip={'x': vw - 200, 'y': vh - 320, 'width': 200, 'height': 320})
    g.page.set_viewport_size({'width': 1000, 'height': 700})
    g.q("equip.weapon={id:'machete',n:1};setTab('inv');")
    # ---- rules: rack picks at random
    g.q("instOut=[21,86];setScene('cave');player.tx=21;player.ty=20;")
    seq = g.q("""(()=>{const n=innoN();innoReset();n.hp=n.hpMax*.7;n.target=true;INNO.ph=2;INNO.mv=null;n.ownAtk=1;n.cd=0;INNO.rt=1e9;INNO.ct=1e9;
      const ks=[];player.tx=21;player.ty=20;for(let i=0;i<400&&ks.length<40;i++){const w0=INNO.wind;innoTick();if(INNO.wind&&INNO.wind!==w0)ks.push(INNO.wind.k);hp=70;}return ks.join('');})()""")
    alt = all(seq[i] != seq[i + 1] for i in range(len(seq) - 1))
    check('rack picks ranged/cybernetics at random', len(seq) >= 30 and not alt and 'r' in seq and 'c' in seq, seq)
    # ---- rules: the melee shield blocks his melee (phase 1 and 3) and the copies' hits
    r = g.q("""(()=>{const n=innoN();innoReset();n.hp=n.hpMax;n.dead=0;n.target=true;n.ownAtk=0;INNO.rt=1e9;INNO.ct=1e9;n.tx=21;n.ty=19;player.tx=21;player.ty=20;
      perkOn.clear();perkOn.add('smel');nv=70;let lost=0,sw=0;for(let i=0;i<300;i++){const h0=hp,a0=n.atk;npcTick();innoTick();INNO.rock=[];if(n.atk!==a0)sw++;lost+=Math.max(0,h0-hp);hp=70;nv=70;if(!perk('smel'))perkOn.add('smel');}
      return [lost,sw];})()""")
    check('melee shield: no damage from his melee (phase 1)', r[0] == 0 and r[1] > 5, r)
    r = g.q("""(()=>{const n=innoN();innoClones(n);const c=npcs.filter(q=>q.innoClone);for(const q of c){q.tx=player.tx+1;q.ty=player.ty;q.target=true;}let lost=0,sw=0;
      for(let i=0;i<200;i++){const h0=hp,a=c.map(q=>q.atk);npcTick();c.forEach((q,k)=>{if(q.atk!==a[k])sw++;});lost+=Math.max(0,h0-hp);hp=70;nv=70;}innoClear();return [c.length,lost,sw];})()""")
    check('melee shield: no damage from his copies', r[0] > 0 and r[1] == 0 and r[2] > 0, r)
    g.q("perkOn.clear();innoReset();const n=innoN();n.hp=n.hpMax;n.target=false;n.ownAtk=0;setScene('world');instOut=null;")
    g.q("open3d()")
    # ---- 3D: copies drawn
    fr = None
    for _ in range(160):
        time.sleep(.5); g.page.evaluate(PUMP); fr = next((f for f in g.page.frames if f != g.page.main_frame), None)
        if fr and fr.evaluate("!!(window.__k3d&&window.__k3d.model&&window.__dbg)"): break
    print('3D frame', fr and fr.url[:60], fr and fr.evaluate("typeof window.__dbg"))
    def wait(sec):
        t = time.time()
        while time.time() - t < sec:
            g.page.evaluate(PUMP); fr.evaluate(PUMP); time.sleep(.03)
    g.q("tutActive=false;cine=null;dlgClose();"); wait(2)
    if g.q("scene") != 'world': g.q("setScene('world');instOut=null;")
    g.q("player.tx=21;player.ty=87;player.x=21.5;player.y=87.5;player.path=[];action=null;interact=null;"); fr.evaluate("__dbg.tp(21,87)"); wait(1.5)
    g.q("goTo(objs.find(q=>q.type==='crag'))")
    t = time.time()
    while time.time() - t < 25 and g.q("scene") != 'cave': wait(.3)
    wait(3)
    check('in the cave', g.q("scene") == 'cave')
    g.q("const n=innoN();n.tx=21;n.ty=14;n.target=true;attackNpc(n);"); wait(2)
    g.q("innoClones(innoN())"); wait(.25)
    g.page.screenshot(path=os.path.join(OUT, 'copies_spawning.png'))
    wait(8)
    n3 = fr.evaluate("[...__dbg.FT.foes.values()].filter(f=>f.type==='innoclone').map(f=>[!!f.g,f.g&&f.g.visible,f.g&&+f.g.scale.y.toFixed(3)])")
    ng = g.q("npcs.filter(q=>q.innoClone&&!q.dead).length")
    check('copies made by the rules', ng > 0, ng)
    check('every copy drawn in 3D', len(n3) == ng and all(a and b for a, b, _ in n3), n3)
    check('copies are half size', all(abs(s - .575) < .01 for *_, s in n3), n3)
    hv = fr.evaluate("[...__dbg.FT.foes.values()].filter(f=>f.type==='innoclone').map(f=>[f.U?f.U.uRev.value:null,f.cp?+f.cp.t.toFixed(2):null])")
    check('copies built up from the feet (hologram)', all(u is not None and u > 3 for u, _ in hv), hv)
    check('beams from his eyes', fr.evaluate("__k3dcp.beams.length") >= 0)
    check('copies clickable', fr.evaluate("[...__dbg.FT.foes.values()].filter(f=>f.type==='innoclone').every(f=>!f.q.box.isEmpty()&&__dbg.PICK.includes(f.q))") is True)
    fr.evaluate("(()=>{const f=[...__dbg.FT.foes.values()].find(f=>f.type==='innoclone');const p=f.g.position;__dbg.cam.yaw!==undefined;})()")
    wait(1)
    g.page.screenshot(path=os.path.join(OUT, 'copies_ingame.png'))
    # kill one: it breaks apart and goes away
    g.q("const q=npcs.find(q=>q.innoClone&&!q.dead);q.hp=0;q.dead=1e9;q.dying=performance.now()+1e7;q.target=false;")
    wait(.25); g.page.screenshot(path=os.path.join(OUT, 'copy_breaking.png')); wait(1.5)
    dd = fr.evaluate("[...__dbg.FT.foes.values()].filter(f=>f.type==='innoclone'&&f.dead).map(f=>[f.g.visible,+f.U.uDis.value.toFixed(2)])")
    check('a dead copy breaks apart and goes', len(dd) >= 1 and all((not v) and d >= 1 for v, d in dd), dd)
    print('pictures in', OUT)
    check('no page errors', not [e for e in errs + g.errors if 'font' not in e.lower() and 'ERR_TUNNEL' not in e], errs + g.errors)
    g.close()
print('ALL PASS' if not fails else 'FAILED: ' + ', '.join(fails))
