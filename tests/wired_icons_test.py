"""p72b: the eye chip and wired weapons use their 3D icons in the inventory. python3 -I tests/wired_icons_test.py [index.html]"""
import os, sys
os.environ.setdefault('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness
from playwright.sync_api import sync_playwright
bad = 0
qa = harness.make_qa_copy()
with sync_playwright() as pw:
    g = harness.Game(pw, qa)
    g.q("tutActive=false;cine=null;dlgClose();")
    for k in ('eyechip', 'wmachete', 'wcbow'):
        r = g.q("!!(ICON3D['%s']&&ICON3D['%s'].startsWith('data:image/png'))" % (k, k))
        print(('PASS ' if r else 'FAIL ') + k + ' has a 3D icon'); bad += not r
    g.q("inv.fill(null);inv[0]={id:'eyechip',n:1};inv[1]={id:'machete',n:1};inv[2]={id:'wmachete',n:1};inv[3]={id:'cbow',n:1};inv[4]={id:'wcbow',n:1};renderInv();")
    n = g.q("(()=>{let c=0;document.querySelectorAll('.slot img').forEach(i=>{if(i.complete&&i.naturalWidth===64)c++});return c})()")
    print(('PASS ' if n >= 5 else 'FAIL ') + 'inventory shows the icons', n); bad += n < 5
    e = g.q("ERRLOG.length")
    print(('PASS ' if not e else 'FAIL ') + 'no errors', e); bad += bool(e)
    g.page.screenshot(path=os.environ.get('SHOT', '/tmp/wired_inv.png'))
print('ALL PASS' if not bad else '%d FAILED' % bad)
