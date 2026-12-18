"""p95: Escape closes windows, F-key hotkeys, OSRS tab order, bank menus on top, Deposit-1/5/10/All. Real 3D page.
py -X utf8 tests/k3d_ui_keys_test.py [index.html]   (THREE_PKG = three@0.170.0 package dir; OUT = picture dir)"""
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
H.SRC = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'index.html'))
THREE = os.environ.get('THREE_PKG', '/tmp/three/package'); OUT = os.environ.get('OUT', '.')
fails = []
def check(n, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + n + (' ' + str(info) if info else '')); (None if ok else fails.append(n))
def route(r):
    p = r.request.url.split('three@0.170.0/', 1)[1]; r.fulfill(path=os.path.join(THREE, p), content_type='application/javascript')
qa = H.make_qa_copy()
with sync_playwright() as pw:
    g = H.Game(pw, qa); pg = g.page; pg.route('https://cdn.jsdelivr.net/npm/three@0.170.0/**', route)
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    g.q("tutDone=true;save();"); g.q("open3d()")
    PUMP = "(()=>{const q=window.__raf||[];window.__raf=[];const t=performance.now();for(const cb of q)cb(t);return q.length})()"
    fr = None
    for _ in range(160):
        time.sleep(.5); pg.evaluate(PUMP); fr = next((f for f in pg.frames if f != pg.main_frame), None)
        if fr and fr.evaluate("!!(window.__k3d&&window.__k3d.model)"): break
    g.q("tutActive=false;cine=null;dlgClose();document.body.classList.remove('tut','cut');document.querySelectorAll('#tabs .btn').forEach(b=>b.classList.add('show'));")
    def pump(n=3):
        for _ in range(n): pg.evaluate(PUMP); fr.evaluate(PUMP); time.sleep(.03)
    # 4. order
    ids = g.q("JSON.stringify([...document.querySelectorAll('#tabs .btn')].map(b=>b.id))")
    check('tabs in the OSRS order: Combat, Skills, Story, Bag, Gear, Nerve, then the chip tab (p97)', json.loads(ids) == ['cbb', 'skb', 'stb', 'bag', 'gearb', 'nvb', 'chipb'], ids)
    # bank: fill some items
    g.q("inv.fill(null);addItem('bpins',20);addItem('c_catfish',1);addItem('c_catfish',1);addItem('c_catfish',1);addItem('c_catfish',1);addItem('c_catfish',1);addItem('c_catfish',1);bank.length=0;bankAdd('c_catfish',30);renderInv();openBank('test');")
    pump()
    # 2. bank item menu on top
    box = pg.locator('#bankgrid .slot').first.bounding_box()
    pg.mouse.click(box['x'] + 10, box['y'] + 10, button='right'); pump()
    top = g.q("(()=>{const r=menuEl.getBoundingClientRect();const e=document.elementFromPoint(r.left+r.width/2,r.top+30);return !!e&&menuEl.contains(e)})()")
    check('bank item right-click menu is on top of the bank window', top is True)
    pg.screenshot(path=os.path.join(OUT, 'ui_bank_menu.png'))
    g.q("closeMenu()")
    # 3. deposit menu
    sl = g.q("inv.findIndex(s=>s&&s.id==='bpins')")
    box = pg.locator(f'#inv .slot[data-i="{sl}"]').bounding_box()
    pg.mouse.click(box['x'] + 10, box['y'] + 10, button='right'); pump()
    labels = g.q("JSON.stringify([...menuEl.querySelectorAll('div')].map(d=>d.textContent).filter(t=>/Deposit|Examine/.test(t)))")
    check('inventory item in the bank: Deposit-1/5/10/All/Examine', [l.split(' ')[0] for l in json.loads(labels)] == ['Deposit-1', 'Deposit-5', 'Deposit-10', 'Deposit-All', 'Examine'], labels)
    pg.screenshot(path=os.path.join(OUT, 'ui_deposit_menu.png'))
    hit = pg.locator('#menu div', has_text='Deposit-5').first; hit.click(); pump()
    check('Deposit-5 moves 5 bobby pins', g.q("countItem('bpins')") == 15 and g.q("bank.find(b=>b.id==='bpins').n") == 5)
    sl = g.q("inv.findIndex(s=>s&&s.id==='c_catfish')")
    box = pg.locator(f'#inv .slot[data-i="{sl}"]').bounding_box()
    pg.mouse.click(box['x'] + 10, box['y'] + 10, button='right'); pump(); pg.locator('#menu div', has_text='Deposit-All').first.click(); pump()
    check('Deposit-All moves every cooked catfish', g.q("countItem('c_catfish')") == 0 and g.q("bank.find(b=>b.id==='c_catfish').n") == 36)
    g.q("bankQty=1;"); sl = g.q("inv.findIndex(s=>s&&s.id==='bpins')")
    pg.locator(f'#inv .slot[data-i="{sl}"]').click(); pump()
    check('a left click still deposits the chosen amount (1)', g.q("countItem('bpins')") == 14)
    # 1. Escape closes the bank, with the game focused and with the 3D view focused
    pg.keyboard.press('Escape'); pump()
    check('Escape closes the bank', g.q("bankOpen") is False)
    g.q("openBank('test')"); pump()
    fr.evaluate("document.body.focus()"); pg.locator('#k3dw iframe').focus(); fr.locator('body').press('Escape'); pump(6)
    check('Escape closes the bank with the 3D view focused', g.q("bankOpen") is False)
    g.q("document.getElementById('setb').click()"); pump()
    pg.keyboard.press('Escape'); pump()
    check('Escape closes Settings', g.q("document.getElementById('setw').style.display") == 'none')
    # 5. hotkeys
    g.q("delete SETS.fk;setTab('inv');")
    pg.keyboard.press('F2'); pump(); a = g.q("tab")
    fr.locator('body').press('F1'); pump(6); b = g.q("tab")
    pg.keyboard.press('F6'); pump(); c = g.q("tab")
    check('default hotkeys: F2 Skills, F1 Combat (from the 3D view), F6 Nerve', [a, b, c] == ['skills', 'combat', 'perks'], [a, b, c])
    pg.keyboard.press('F6'); pump()
    pg.keyboard.press('F7'); pump()
    check('F7 opens the chip tab: a blank panel (p97)', g.q("tab") == 'chip' and g.q("document.getElementById('chipt').classList.contains('open')") and g.q("document.getElementById('chipt').children.length") == 0)
    pg.screenshot(path=os.path.join(OUT, 'ui_chip_tab.png'))
    pg.locator('#chipb').click(); pump()
    check('clicking the chip tab again closes it', g.q("tab") is None and not g.q("document.getElementById('chipt').classList.contains('open')"))
    pg.keyboard.press('F6'); pump()
    check('a hotkey opens its tab and does not close it', g.q("tab") == 'perks')
    g.q("document.getElementById('setb').click()"); pump()
    pg.screenshot(path=os.path.join(OUT, 'ui_settings_hotkeys.png'))
    sel = pg.locator('#setfk select').nth(1)   # Skills
    sel.select_option('F4'); pump()
    fk = json.loads(g.q("JSON.stringify(SETS.fk)"))
    check('setting Skills to F4 swaps it with the Bag (F4 -> F2)', fk['skills'] == 'F4' and fk['inv'] == 'F2', fk)
    pg.keyboard.press('Escape'); pump(); g.q("setTab('gear')")
    pg.keyboard.press('F4'); pump()
    check('F4 now opens Skills', g.q("tab") == 'skills')
    pg.locator('#setb').click(); pump(); pg.locator('#setfk select').nth(1).select_option(''); pump(); pg.keyboard.press('Escape'); pump()
    g.q("setTab('gear')"); pg.keyboard.press('F4'); pump()
    check('a tab set to None has no key', g.q("tab") == 'gear' and g.q("JSON.stringify(SETS.fk.skills)") == '""')
    saved = g.q("localStorage.getItem('marlowe-settings')")
    check('hotkeys saved in settings', '"fk"' in saved, saved[:200])
    g.q("delete SETS.fk;setSave();")
    check('no page errors', not [e for e in errs if 'font' not in e.lower()], errs)
    g.close()
print('ALL PASS' if not fails else 'FAILED: ' + ', '.join(fails))
