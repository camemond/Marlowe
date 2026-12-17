"""Python version of shot.js (17 Dec 2026, Windows desktop without node playwright).
py -X utf8 shot_py.py <list.json> <outdir> [url]   (render.html served with player.glb, items.glb and ./three, default http://localhost:8765/render.html)"""
import base64, json, os, sys
from playwright.sync_api import sync_playwright
J = json.load(open(sys.argv[1])); O = sys.argv[2]; URL = sys.argv[3] if len(sys.argv) > 3 else 'http://localhost:8765/render.html'
os.makedirs(O, exist_ok=True)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.environ.get('CHROME') or r'C:\Program Files\Google\Chrome\Application\chrome.exe', args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    p = b.new_page(); p.on('pageerror', lambda e: print('ERR', e))
    p.goto(URL); p.wait_for_function('window.ready', timeout=120000)
    for it in J:
        try:
            u = p.evaluate('o=>window.shot(o)', it); open(os.path.join(O, it['id'] + '.png'), 'wb').write(base64.b64decode(u.split(',')[1])); print('ok', it['id'])
        except Exception as e: print('FAIL', it['id'], str(e)[:200])
    b.close()
