"""Builds the 3D Kwik Stop test and embeds it in index.html (Settings -> 3D test: Kwik Stop).

  python3 3d-test/build.py            (run from the repo root)

template.html  the three.js page (map data and player model are filled in here)
map.json       tiles, blocking and props for x 10-35, y 20-39, dumped from the live game
player.glb     the final player and every 3D item on one rig, Relaxed/Walk/Jog (blender/export3d.py)
Writes 3d-test/kwik3d.html (standalone copy) and replaces the K3D_B64 string in index.html.
"""
import base64, json, os, re
here = os.path.dirname(os.path.abspath(__file__))
root = os.path.dirname(here)
t = open(os.path.join(here, 'template.html')).read()
m = json.load(open(os.path.join(here, 'map.json')))
g = base64.b64encode(open(os.path.join(here, 'player.glb'), 'rb').read()).decode()
# the six town enemies (12 Dec 2026): blender/npcs/ -> 3d-test/enemies/npc_*.glb; yard boss, yard scrapper and the camp
# scrappers (cscrap) rebuilt on the new bases 15 Dec 2026 by blender/npcs/v2/
eg = {k: base64.b64encode(open(os.path.join(here, 'enemies', 'npc_%s.glb' % k), 'rb').read()).decode() for k in ('rat', 'srat', 'coon', 'punk', 'scrap', 'vet', 'cscrap', 'cbrute', 'goose', 'sdog', 'coyote')}
page = t.replace('__MAP__', json.dumps(m, separators=(',', ':'))).replace('__GLB__', g).replace('__ENEMY_GLB__', json.dumps(eg)).replace('__SETS_DATA__', open(os.path.join(here, 'scenes.json'), encoding='utf-8').read()).replace('/* __SETS_JS__ */', open(os.path.join(here, 'sets.js'), encoding='utf-8').read().replace('export function buildSet', 'function buildSet')).replace('__CRUISER_GLB__', base64.b64encode(open(os.path.join(here, 'cruiser', 'cruiser.glb'), 'rb').read()).decode()).replace('__PIGEON_GLB__', base64.b64encode(open(os.path.join(here, 'pigeon', 'pigeon.glb'), 'rb').read()).decode()).replace('__CRAG_GLB__', base64.b64encode(open(os.path.join(here, 'park', 'crag.glb'), 'rb').read()).decode())
open(os.path.join(here, 'kwik3d.html'), 'w').write(page)
b64 = base64.b64encode(page.encode()).decode()
idx = os.path.join(root, 'index.html')
s = open(idx).read()
n = len(re.findall(r'const K3D_B64="[A-Za-z0-9+/=]*";', s))
assert n == 1, n
s = re.sub(r'const K3D_B64="[A-Za-z0-9+/=]*";', 'const K3D_B64="' + b64 + '";', s)
open(idx, 'w').write(s)
print('kwik3d.html', len(page) // 1024, 'KB; embedded', len(b64) // 1024, 'KB')
