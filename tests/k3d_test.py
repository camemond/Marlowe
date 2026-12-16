"""3D test checks (11 Dec 2026): the game's interface over the 3D view, equipment shown in 3D, Remove roofs,
the maxed test character (your own save is never touched). three.js comes from a local npm pack (the CDN is blocked here):
  cd /tmp/three && npm pack three@0.170.0 && tar xzf three-0.170.0.tgz
Run: python3 -I tests/k3d_test.py [index.html]"""
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
H.SRC = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'index.html'))
THREE = '/tmp/three/package'
fails = []
def check(name, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' ' + str(info) if info else '')); (None if ok else fails.append(name))
def route(r):
    u = r.request.url; p = u.split('three@0.170.0/', 1)[1]
    r.fulfill(path=os.path.join(THREE, p), content_type='application/javascript')
qa = H.make_qa_copy()
with sync_playwright() as pw:
    g = H.Game(pw, qa)
    g.page.route('https://cdn.jsdelivr.net/npm/three@0.170.0/**', route)
    g.q("look.hair='crop';look.hairC='#141210';look.beard='full';look.beardC='#141210';tutDone=true;glovesGiven=1;for(const k in xp)xp[k]=XPT[50];for(const k in LVC)delete LVC[k];for(let i=0;i<inv.length;i++)inv[i]=i<10?{id:Object.keys(ITEMS).find(k=>!ITEMS[k].stack&&!ITEMS[k].eq&&!ITEMS[k].story),n:1}:null;inv[0]={id:'cash',n:50};bank.length=0;gift3d=0;save();")
    # real rAF for the 3D page: the harness only fakes it in the top page, the iframe has its own window
    real_before = g.page.evaluate("localStorage.getItem('marlowe-save-0.22')")
    g.q("open3d()")
    check('3D view plays your own character (levels unchanged)', g.q("Object.keys(xp).every(k=>xp[k]===XPT[50])") and not g.q("k3dChar"))
    check('3D view remembers the 3D choice', g.page.evaluate("JSON.parse(localStorage.getItem('marlowe-settings')||'{}').v2d") == 0)
    g.q("for(const k in xp)xp[k]=XPT[MAXLV];for(const k in LVC)delete LVC[k];for(const k in STFIN)if(story[k])story[k].st=STFIN[k];try{applyStoryVis();}catch(e){}k3dKit();for(const id of K3D_ITEMS){if(!ITEMS[id]||countItem(id)||bank.some(b=>b.id===id)||Object.values(equip).some(e=>e&&e.id===id))continue;if(freeSlots()<=8||!addItem(id,1))bankAdd(id,1);}hp=lvl('health');nv=lvl('nerve');renderInv();renderBars();renderSkillsNow();renderGear();")   # test setup (p28): every skill 99, every storyline, every 3D item, as the old test character had
    n3 = g.q("K3D_ITEMS.length")
    have = g.q("K3D_ITEMS.filter(id=>countItem(id)||bank.some(b=>b.id===id)).length")
    check('test character has every 3D item (pack first, then bank, 8 pack slots left for fish)', have == n3 and g.q("freeSlots()") == 8, (have, n3, g.q("freeSlots()")))
    kit = g.q("K3D_KIT.filter(([id])=>!(countItem(id)||bank.some(b=>b.id===id))).map(k=>k[0])")
    check('test character has every held item (bat, pipe, rebar, wraps, slingshot, wrist-rocket, thrown items, ammo, rod, line, pins)', not kit and all(i in g.q("K3D_KIT.map(k=>k[0])") for i in ['bat','pipe','rebar','wraps','rocket','nuts','bearings']), kit)
    g.q("save()")
    check('saves go to your real save', g.page.evaluate("localStorage.getItem('marlowe-save-0.22')") != real_before and not g.page.evaluate("localStorage.getItem('marlowe-save-0.22-3dtest')"))
    fr = None
    for _ in range(120):
        time.sleep(0.5)
        fr = next((f for f in g.page.frames if f != g.page.main_frame), None)
        if fr and fr.evaluate("!!(window.__k3d&&window.__k3d.model)"): break
    check('3D page loaded the new model', fr is not None and fr.evaluate("!!(window.__k3d&&window.__k3d.model)"))
    vis = lambda n: fr.evaluate("n=>{let v=null;window.__k3d.model.traverse(o=>{if(o.name===n)v=o.visible;});return v}", n)
    check('your haircut and beard show (look: crop + full beard)', vis('Hair_crop') is True and vis('Beard_full') is True and vis('Hair_sidepart') is False and vis('Beard_stubble') is False)
    col = fr.evaluate("(()=>{let c=null;window.__k3d.model.traverse(o=>{if(o.isMesh&&!c)for(const m of [].concat(o.material))if(m.name==='hair')c='#'+m.color.getHexString();});return c})()")
    check('hair colour from your look', col is not None and col.lower() != '#8a6a4a', col)
    check('nothing extra worn at start', vis('Brass_plated_helmet') is False and vis('Top_hooded') is True and vis('Top_hoodie') is False and vis('Pants_dk') is False)
    # equip from the game's own inventory: brass helmet, canvas jacket, double-knee pants, gloves
    for iid in ('mh_brass', 'cjacket', 'mlg_dk', 'lgloves'):
        g.q(f"(()=>{{const i=inv.findIndex(s=>s&&s.id==='{iid}');if(i<0){{const b=bank.findIndex(s=>s.id==='{iid}');bank.splice(b,1);const j=inv.indexOf(null);inv[j]={{id:'{iid}',n:1}};equipItem(j);}}else equipItem(i);}})()")
    time.sleep(0.6)
    check('a full helmet hides hair and beard', vis('Hair_crop') is False and vis('Beard_full') is False)
    check('equipped items show in 3D', all(vis(n) for n in ('Brass_plated_helmet', 'Top_canvas_jacket', 'Pants_dk', 'Gloves_marksman')))
    check('replaced body parts hide', vis('Top_hooded') is False and vis('Bottom_jeans') is False and vis('Hands') is False)
    g.q("unequip('body')"); time.sleep(0.5)
    g.q("(()=>{let i=inv.findIndex(s=>s&&s.id==='vest');if(i<0){const b=bank.findIndex(s=>s.id==='vest');bank.splice(b,1);i=inv.indexOf(null);inv[i]={id:'vest',n:1};}equipItem(i);})()"); time.sleep(0.5)
    check('leather vest shows over your top', vis('Vest_leather') is True and vis('Top_hooded') is True)
    g.q("unequip('body')"); time.sleep(0.5)
    check('taking the jacket off shows your top again', vis('Top_canvas_jacket') is False and vis('Top_hooded') is True)
    # roofs
    roofs = lambda: fr.evaluate("window.__k3d.WI.map(w=>w.roof.every(m=>m.visible)?1:0)")
    before = roofs()
    g.q("SETS.nr=true;setSave();k3dPost();"); time.sleep(0.5)
    after = roofs()
    g.q("SETS.nr=false;setSave();k3dPost();"); time.sleep(0.5)
    back = roofs()
    check('Remove roofs hides every walk-in roof and brings them back', sum(before) >= len(before) - 1 and sum(after) == 0 and sum(back) >= len(back) - 1, (sum(before), sum(after), sum(back), len(before)))
    # the game's interface is on top of the 3D view
    g.q("setTab('inv')")
    check('2D world hidden under the 3D view', g.q("document.getElementById('c').style.visibility")=='hidden')
    top = g.page.evaluate("(()=>{const r=document.getElementById('inv').getBoundingClientRect();const e=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return e&&e.closest('#inv')?'inv':(e&&e.tagName)})()")
    check('inventory is clickable over the 3D view', top == 'inv', top)
    chat0 = g.q("document.getElementById('chat').textContent.length")
    fr.evaluate("parent.postMessage({marlowe3dChat:'Test line from 3D'},'*')"); time.sleep(0.3)
    check('3D chat lines show in the game chat', 'Test line from 3D' in g.q("document.getElementById('chat').textContent"))
    # ---- the Calloway (11 Dec): walk up the stair tower to Lou's, a cut from Lou, Ida's racks, a shop window
    def opts():
        return g.q("(()=>{let n=0;while(dlg&&!dlg.lines[dlg.i].opts&&n++<20){dlg.ch=1e9;dlgNext();}return dlg?dlg.lines[dlg.i].opts.map(o=>o[0]):null})()")
    def choose(label):
        g.q("(()=>{const o=dlg.lines[dlg.i].opts.find(o=>o[0]===%s);dlgClose();o[1]();})()" % json.dumps(label))
    def arrive(n=40):
        for _ in range(n):
            time.sleep(.6)
            if fr.evaluate("__dbg.player.path.length===0&&!__dbg.player.moving&&!__dbg.player.target"): return True
        return False
    fr.evaluate("__dbg.tp(16,37,0)"); time.sleep(.8)
    check("Lou's floor is hidden while you're in the thrift store", fr.evaluate("__dbg.f2On===false"))
    fr.evaluate("__dbg.walkTo(16,36,1)")
    steps = fr.evaluate("__dbg.player.path.map(p=>p.join(','))")
    check("a path from the thrift store up the tower stairs to Lou's", bool(steps) and '22,38,0' in steps and '22,35,0' in steps and '22,34,1' in steps and steps[-1] == '16,36,1', steps)
    arrive()
    check('you end up on the second floor', fr.evaluate("__dbg.player.fl===1&&__dbg.player.x===16&&__dbg.player.y===36"))
    check("Lou's floor shows while you're upstairs", fr.evaluate("__dbg.f2On===true"))
    check('standing at second-floor height', abs(fr.evaluate("window.__k3d.model.position.y") - 68 * .043) < .05, fr.evaluate("window.__k3d.model.position.y"))
    fr.evaluate("__dbg.walkToObj(__dbg.PICK.find(p=>p.t==='lou'))"); arrive(); time.sleep(.5)
    o = opts()
    check('talking to Lou in 3D opens his options in the game', o == ['A haircut.', 'Bobby pins.', 'Never mind.'], o)
    choose('Bobby pins.'); time.sleep(.3)
    check("Lou's pins open the game's shop window", g.q("shopOpen&&shop===SHOPS.lou"))
    g.q("closeShop()")
    fr.evaluate("__dbg.walkToObj(__dbg.PICK.find(p=>p.t==='lou'))"); arrive(); time.sleep(.5); opts(); choose('A haircut.'); time.sleep(.3)
    check("a haircut opens the barber window where you stand", g.q("document.getElementById('lookw').classList.contains('open')&&shopv&&shopv.kind==='barber'&&shopv.inplace===1"))
    g.q("equip.head=null;renderGear();look.hair='long';look.beard='stubble';"); time.sleep(.9)
    check('the 3D character changes while you choose', vis('Hair_shoulder') is True and vis('Beard_stubble') is True, (g.q("[look.hair,look.beard,equip.head&&equip.head.id,k3dLookT,k3dLookJ.slice(0,60)]"), fr.evaluate("(()=>{const v=[];window.__k3d.model.traverse(o=>{if((o.name.startsWith('Hair_')||o.name.startsWith('Beard_'))&&o.visible)v.push(o.name)});return v})()")))
    cash0 = g.q("countItem('cash')")
    g.q("closeLook(true)"); time.sleep(.4)
    check('Done keeps the cut and Lou finishes up', g.q("!shopv&&look.hair==='long'") and 'Lou finishes up' in g.q("document.getElementById('chat').textContent"))
    fr.evaluate("__dbg.walkTo(17,37,0)"); arrive()
    check('back down the stairs to the thrift store', fr.evaluate("__dbg.player.fl===0&&__dbg.player.x===17&&__dbg.player.y===37&&__dbg.f2On===false"))
    g.q("story.thread.h.jg=1")   # the maxed test character would get Ida's field-jacket scene first
    fr.evaluate("__dbg.walkToObj(__dbg.PICK.find(p=>p.t==='dee'))"); arrive(); time.sleep(.5)
    o = opts()
    check("talking to Ida in 3D opens her dialogue", bool(o) and 'I want to try on clothes.' in o and 'What do you have for sale?' in o, o)
    if o and 'I want to try on clothes.' in o: choose('I want to try on clothes.'); time.sleep(.3)
    check("Ida's racks open the clothes window where you stand", g.q("document.getElementById('lookw').classList.contains('open')&&shopv&&shopv.kind==='thrift'"))
    g.q("closeLook(false)"); time.sleep(.3)
    mn = fr.evaluate("(()=>{const p=__dbg.PICK.find(p=>p.t==='manny');return p?[p.x1,p.y1]:null})()")
    if mn:
        fr.evaluate("__dbg.tp(%d,%d,0)" % (mn[0] + 1, mn[1] + 2)); time.sleep(.6)
        g.q("dlgClose()")
        fr.evaluate("__dbg.walkToObj(__dbg.PICK.find(p=>p.t==='manny'))"); arrive(); time.sleep(.5)
        o = opts() if g.q("!!dlg") else None
        if o and 'What do you have for sale?' in o: choose('What do you have for sale?'); time.sleep(.3)
        check("Manny's shop opens from 3D", g.q("shopOpen&&shop===SHOPS.pawn"), o)
        g.q("closeShop()")
    shot = '/home/claude/work/k3d_ui.png'; g.page.screenshot(path=shot)
    # the 2D view button: same character, the 3D view closes and the choice is remembered (p28)
    fr.evaluate("parent.postMessage({marlowe3d:'leave'},'*')")
    time.sleep(1)
    check('2D view button keeps your character and remembers 2D', g.q("lvl('attack')") == 99 and g.page.evaluate("JSON.parse(localStorage.getItem('marlowe-settings')||'{}').v2d") == 1)
    check('2D world shows again', g.q("!document.getElementById('k3dw')&&document.getElementById('c').style.visibility===''"))
    errs = [e for e in g.errors if 'favicon' not in e]
    check('no page errors', not errs, errs[:3])
    g.close()
print('FAILED: ' + ', '.join(fails) if fails else 'ALL PASSED')
