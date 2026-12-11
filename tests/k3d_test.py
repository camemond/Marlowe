"""3D test checks (11 Dec 2026): the game's interface over the 3D view, equipment shown in 3D, Remove roofs,
the one-time gift of every 3D item. three.js comes from a local npm pack (the CDN is blocked here):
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
    g.q("tutDone=true;glovesGiven=1;for(const k in xp)xp[k]=XPT[50];for(const k in LVC)delete LVC[k];for(let i=0;i<inv.length;i++)inv[i]=i<10?{id:Object.keys(ITEMS).find(k=>!ITEMS[k].stack&&!ITEMS[k].eq&&!ITEMS[k].story),n:1}:null;inv[0]={id:'cash',n:50};bank.length=0;gift3d=0;save();")
    # real rAF for the 3D page: the harness only fakes it in the top page, the iframe has its own window
    g.q("open3d()")
    filler = g.q("Object.keys(ITEMS).find(k=>!ITEMS[k].stack&&!ITEMS[k].eq&&!ITEMS[k].story)")
    inv_ids = g.q("inv.filter(Boolean).map(s=>s.id)"); bank_ids = g.q("bank.map(s=>s.id)")
    n3 = g.q("K3D_ITEMS.length")
    check('every 3D item given once (pack + bank)', len([i for i in inv_ids if i not in ('cash',filler)]) + len(bank_ids) == n3, (len(inv_ids), len(bank_ids), n3))
    check('pack filled first, rest in the bank', len(inv_ids) == 28 and len(bank_ids) == n3 - 18, (len(inv_ids), len(bank_ids)))
    fr = None
    for _ in range(120):
        time.sleep(0.5)
        fr = next((f for f in g.page.frames if f != g.page.main_frame), None)
        if fr and fr.evaluate("!!(window.__k3d&&window.__k3d.model)"): break
    check('3D page loaded the new model', fr is not None and fr.evaluate("!!(window.__k3d&&window.__k3d.model)"))
    vis = lambda n: fr.evaluate("n=>{let v=null;window.__k3d.model.traverse(o=>{if(o.name===n)v=o.visible;});return v}", n)
    check('nothing extra worn at start', vis('Brass_plated_helmet') is False and vis('Top_hoodie') is True and vis('Pants_dk') is False)
    # equip from the game's own inventory: brass helmet, canvas jacket, double-knee pants, gloves
    for iid in ('mh_brass', 'cjacket', 'mlg_dk', 'lgloves'):
        g.q(f"(()=>{{const i=inv.findIndex(s=>s&&s.id==='{iid}');if(i<0){{const b=bank.findIndex(s=>s.id==='{iid}');bank.splice(b,1);const j=inv.indexOf(null);inv[j]={{id:'{iid}',n:1}};equipItem(j);}}else equipItem(i);}})()")
    time.sleep(0.6)
    check('equipped items show in 3D', all(vis(n) for n in ('Brass_plated_helmet', 'Top_canvas_jacket', 'Pants_dk', 'Gloves_marksman')))
    check('replaced body parts hide', vis('Top_hoodie') is False and vis('Bottom_jeans') is False and vis('Hands') is False)
    g.q("unequip('body')"); time.sleep(0.5)
    check('taking the jacket off shows the sweatshirt again', vis('Top_canvas_jacket') is False and vis('Top_hoodie') is True)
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
    shot = '/home/claude/work/k3d_ui.png'; g.page.screenshot(path=shot)
    # leave, reload: the gift is not repeated
    fr.evaluate("parent.postMessage({marlowe3d:'leave'},'*')"); time.sleep(0.3)
    check('Leave closes the 3D view and shows the 2D world', g.q("!document.getElementById('k3dw')&&document.getElementById('c').style.visibility===''"))
    g.q("save()"); n_before = g.q("[...inv,...bank].filter(s=>s&&K3D_ITEMS.includes(s.id)).length+Object.values(equip).filter(e=>e&&K3D_ITEMS.includes(e.id)).length")
    g.reload(); g.q("open3d()")
    n_after = g.q("[...inv,...bank].filter(s=>s&&K3D_ITEMS.includes(s.id)).length+Object.values(equip).filter(e=>e&&K3D_ITEMS.includes(e.id)).length")
    check('gift is given only once (kept in the save)', n_before == n_after == n3 and g.q("gift3d") == 1, (n_before, n_after))
    errs = [e for e in g.errors if 'favicon' not in e]
    check('no page errors', not errs, errs[:3])
    g.close()
print('FAILED: ' + ', '.join(fails) if fails else 'ALL PASSED')
