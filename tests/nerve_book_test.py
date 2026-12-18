"""p80: the Nerve book: an icon for every perk in a grid that fits without scrolling, hover (or hold on a phone) shows what
it does, a click turns it on and off. python3 -I tests/nerve_book_test.py [index.html]   SHOTS=<dir> saves pictures."""
import os, sys
os.environ.setdefault('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness
from playwright.sync_api import sync_playwright
fails = []
def check(n, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + n + (' ' + str(info) if info else '')); (None if ok else fails.append(n))
if len(sys.argv) > 1: harness.SRC = os.path.abspath(sys.argv[1])
SH = os.environ.get('SHOTS')
qa = harness.make_qa_copy()
with sync_playwright() as pw:
    g = harness.Game(pw, qa); P = g.page
    errs = []; P.on('pageerror', lambda e: errs.append(str(e)))
    g.q("tutActive=false;cine=null;dlgClose();xp.nerve=XPT[36];Object.keys(LVC).forEach(k=>delete LVC[k]);nv=36;setTab('perks');")
    n = g.q("document.querySelectorAll('#perks .pk canvas').length")
    check('an icon for each of the 10 perks', n == 10, n)
    fit = g.q("(()=>{const e=document.getElementById('perks');return [e.scrollHeight,e.clientHeight]})()")
    check('fits without scrolling', fit[0] <= fit[1], fit)
    locked = g.q("[...document.querySelectorAll('#perks .pk.lock')].map(d=>d.dataset.id).join()")
    check('levels above yours are dimmed', locked == 'srng,smel', locked)
    P.hover("#perks .pk[data-id=dead]")
    tip = g.q("document.querySelector('#perks .pktip').innerText")
    check('hover shows what it does', 'Dead Eye (level 30)' in tip and 'Ranged accuracy and max hit up.' in tip and 'nerve every 7 seconds' in tip, tip)
    if SH: P.screenshot(path=os.path.join(SH, 'book_hover.png'))
    P.hover("#perks .pk[data-id=smel]")
    tip = g.q("document.querySelector('#perks .pktip').innerText")
    check('locked one says the level it needs', 'Needs Nerve level 40.' in tip, tip)
    P.click("#perks .pk[data-id=grit]")
    check('click turns it on', g.q("perk('grit')&&document.querySelector('#perks .pk[data-id=grit]').classList.contains('on')") is True)
    P.click("#perks .pk[data-id=bad]")
    check('same kind: the other turns off', g.q("perk('bad')&&!perk('grit')&&!document.querySelector('#perks .pk[data-id=grit]').classList.contains('on')") is True)
    P.click("#perks .pk[data-id=scyb]"); P.click("#perks .pk[data-id=steady]")
    if SH: P.mouse.move(5, 5); g.q("nvTip(null)"); P.screenshot(path=os.path.join(SH, 'book_on.png'))
    P.mouse.move(5, 5)
    check('tip clears when the mouse leaves', 'Hover over an icon' in g.q("document.querySelector('#perks .pktip').innerText"))
    # a phone: hold shows the tip and does not toggle
    g.q("""(()=>{const d=document.querySelector('#perks .pk[data-id=wind]');d.dispatchEvent(new PointerEvent('pointerdown',{pointerType:'touch',bubbles:true}));})()""")
    P.wait_for_timeout(600)
    g.q("""(()=>{const d=document.querySelector('#perks .pk[data-id=wind]');d.dispatchEvent(new PointerEvent('pointerup',{pointerType:'touch',bubbles:true}));d.click();})()""")
    tip = g.q("document.querySelector('#perks .pktip').innerText")
    check('hold on a phone shows the tip without turning it on', 'Second Wind' in tip and g.q("perk('wind')") is False, tip)
    g.q("""(()=>{const d=document.querySelector('#perks .pk[data-id=wind]');d.dispatchEvent(new PointerEvent('pointerdown',{pointerType:'touch',bubbles:true}));d.dispatchEvent(new PointerEvent('pointerup',{pointerType:'touch',bubbles:true}));d.click();})()""")
    check('a tap on a phone turns it on', g.q("perk('wind')") is True)
    # the panel survives the ticks redrawing it, hover state kept
    P.hover("#perks .pk[data-id=thick]"); g.q("for(let i=0;i<5;i++){perkTick();renderPerks();}")
    check('ticks keep the tip', 'Thick Skin' in g.q("document.querySelector('#perks .pktip').innerText"))
    # small screens
    P.set_viewport_size({'width': 390, 'height': 700}); P.wait_for_timeout(300); g.q("renderPerks()")
    fit = g.q("(()=>{const e=document.getElementById('perks');return [e.scrollHeight,e.clientHeight]})()")
    check('fits without scrolling on a phone-size screen', fit[0] <= fit[1], fit)
    if SH: P.hover("#perks .pk[data-id=iron]"); P.screenshot(path=os.path.join(SH, 'book_phone.png'))
    check('no page errors', not errs, errs[:3])
    g.close()
print('FAILED:', fails) if fails else print('all passed')
