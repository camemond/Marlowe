"""Python version of dump.js for machines without node playwright (17 Dec 2026, Cam's Windows desktop).
py -X utf8 3d-test/dump_region.py [index.html] [X0 Y0 X1 Y1]   -> 3d-test/region.json   (default region -40 0 129 90, as the last dump)
Runs the same page code as dump.js through the test harness's __qa copy."""
import json, os, re, sys
here = os.path.dirname(os.path.abspath(__file__))
src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, '..', 'index.html')
X0, Y0, X1, Y1 = (map(int, sys.argv[2:6]) if len(sys.argv) > 5 else (-40, 0, 129, 90))
os.environ.setdefault('CHROME', r'C:\Program Files\Google\Chrome\Application\chrome.exe')
sys.argv = ['harness', src]; sys.path.insert(0, os.path.join(here, '..', 'tests'))
import harness
from playwright.sync_api import sync_playwright
js = open(os.path.join(here, 'dump.js'), encoding='utf-8').read()
body = js[js.index('__qa(`') + 6:js.index('`),[X0,Y0,X1,Y1]')]
for k, v in (('X0', X0), ('X1', X1), ('Y0', Y0), ('Y1', Y1)): body = body.replace('${%s}' % k, str(v))
qa = harness.make_qa_copy()
with sync_playwright() as pw:
    g = harness.Game(pw, qa)
    d = g.q(body)
    g.close()
open(os.path.join(here, 'region.json'), 'w').write(d)
print('region.json', len(d) // 1024, 'KB', len(json.loads(d)['objs']), 'objs')
