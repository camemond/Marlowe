"""p83b: bank right-click Withdraw-1/5/10/All, and dying in the test portal brings you round outside the cave.
python3 -I tests/bank_portal_test.py [index.html]"""
import os, sys, time
os.environ.setdefault('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.sync_api import sync_playwright
if len(sys.argv) > 1: H.SRC = os.path.abspath(sys.argv[1])
fails = []
def check(n, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + n + (' ' + str(info) if info else '')); (None if ok else fails.append(n))
qa = H.make_qa_copy()
with sync_playwright() as pw:
    g = H.Game(pw, qa)
    g.q("tutDone=true;tutActive=false;cine=null;dlgClose();inv.fill(null);bank.length=0;bankAdd('c_catfish',100);bankAdd('energy',50);bankQty=1;openBank();renderInv();")
    def menu_labels():
        return g.page.evaluate("[...document.querySelectorAll('#menu div')].map(e=>e.textContent)")
    def right(i):
        g.page.evaluate("(i=>{const d=document.querySelectorAll('#bankgrid .slot')[i],r=d.getBoundingClientRect();d.dispatchEvent(new MouseEvent('contextmenu',{bubbles:true,cancelable:true,clientX:r.x+5,clientY:r.y+5}))})(%d)" % i); time.sleep(.2)
    right(0); labs = menu_labels()
    check('right click shows withdraw options', all(any(l.startswith(w) for l in labs) for w in ['Withdraw-1 ', 'Withdraw-5 ', 'Withdraw-10 ', 'Withdraw-All ', 'Examine ']), labs)
    def pick(w):
        g.page.evaluate("(w=>{const e=[...document.querySelectorAll('#menu div')].find(e=>e.textContent.startsWith(w));e.click()})('%s')" % w); time.sleep(.2)
    pick('Withdraw-5'); check('Withdraw-5 takes 5', g.q("countItem('c_catfish')") == 5)
    right(0); pick('Withdraw-10'); check('Withdraw-10 takes 10', g.q("countItem('c_catfish')") == 15)
    right(0); pick('Withdraw-1'); check('Withdraw-1 takes 1', g.q("countItem('c_catfish')") == 16)
    right(1); pick('Withdraw-All'); check('Withdraw-All takes as many as fit (12 free slots)', g.q("countItem('energy')") == 12 and g.q("inv.every(Boolean)") and g.q("bank.find(b=>b.id==='energy').n") == 38, g.q("[countItem('energy'),bank.find(b=>b.id==='energy')&&bank.find(b=>b.id==='energy').n]"))
    g.q("inv.fill(null);renderInv();")
    right(1); pick('Withdraw-All'); check('Withdraw-All takes the rest', g.q("countItem('energy')") == 28 and g.q("bank.find(b=>b.id==='energy').n") == 10)
    check('left click still uses the picked amount', g.q("bankQty") == 1)
    # dying: normal game -> town square; test portal -> outside the cave
    g.q("closeBank();scene!=='world'&&setScene('world');playerDie2();")
    check('normal death: town square', g.q("[player.tx,player.ty]") == [21, 19])
    g.page.evaluate("document.getElementById('settp').click()"); g.page.fill('#tpin', 'innocent')
    with g.page.expect_navigation(timeout=60000):
        g.page.evaluate("document.getElementById('tpok').click()")
    g.page.wait_for_function('typeof window.__qa==="function"', timeout=60000); time.sleep(3.2)
    g.q("tutActive=false;cine=null;dlgClose();instOut=[21,86];setScene('cave');playerDie2();")
    check('test portal death: outside the cave', g.q("[TESTM,scene,player.tx,player.ty]") == [True, 'world', 21, 87], g.q("[TESTM,scene,player.tx,player.ty]"))
    g.page.evaluate("sessionStorage.removeItem('marlowe-test')")
    check('no page errors', not [e for e in g.errors if 'font' not in e.lower() and 'ERR_TUNNEL' not in e], g.errors)
    g.close()
print('ALL PASS' if not fails else 'FAILED: ' + ', '.join(fails))
