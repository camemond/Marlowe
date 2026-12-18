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
# wider streets in 3D (17 Dec 2026): the 3D map is the game's map with extra road rows/columns (widen.json, widen.py); the page
# translates positions between the two (K3W, p35) and the game's minimap draws the same (K3W in index.html, p36)
import sys as _sys; _sys.path.insert(0, here); import widen as _widen
K3W = json.load(open(os.path.join(here, 'widen.json'))); K3W.pop('note', None)
_m0 = m; m, _ = _widen.widen(_m0, K3W); print('widen: %d props kept, %d fence tiles added; nothing lost or resized' % _widen.check(_m0, m, K3W))
t = t.replace('__K3W__', json.dumps(K3W, separators=(',', ':')))
# Smaller model files (17 Dec 2026, Cam: "Looks the same, put them in the game"): the game embeds PACKED copies of
# player.glb and the enemies (3d-test/packed/, made by pack_glb.mjs: WebP textures, meshopt; same parts and names, about a
# third of the size). player.glb and enemies/*.glb stay the exported originals (Blender, the viewer and the node tests
# read those). packed/manifest.json holds the SHA-256 of the original each packed copy was made from: when an original
# changes, the copy is packed again here. That needs node and, in PACK_DIR (default THREE_DIR or /tmp/bld):
#   npm i @gltf-transform/core @gltf-transform/extensions @gltf-transform/functions meshoptimizer sharp
import hashlib, shutil, subprocess
PK = os.path.join(here, 'packed'); os.makedirs(PK, exist_ok=True)
MF = os.path.join(PK, 'manifest.json'); man = json.load(open(MF)) if os.path.exists(MF) else {}
def packed(rel):
    src = os.path.join(here, rel); name = os.path.basename(rel); dst = os.path.join(PK, name)
    h = hashlib.sha256(open(src, 'rb').read()).hexdigest()
    if man.get(name) != h or not os.path.exists(dst):
        pd = os.environ.get('PACK_DIR') or os.environ.get('THREE_DIR') or '/tmp/bld'
        if not os.path.isdir(os.path.join(pd, 'node_modules', '@gltf-transform')):
            raise SystemExit('%s changed and has to be packed again: install the packing tools in %s (see the top of 3d-test/build.py), or set PACK_DIR' % (rel, pd))
        shutil.copy(os.path.join(here, 'pack_glb.mjs'), os.path.join(pd, 'pack_glb.mjs'))
        subprocess.check_call(['node', 'pack_glb.mjs', src, dst, '85'], cwd=pd)
        man[name] = h; json.dump(man, open(MF, 'w'), indent=0, sort_keys=True)
    return open(dst, 'rb').read()
g = base64.b64encode(packed('player.glb')).decode()
# the six town enemies (12 Dec 2026): blender/npcs/ -> 3d-test/enemies/npc_*.glb; yard boss, yard scrapper and the camp
# scrappers (cscrap) rebuilt on the new bases 15 Dec 2026 by blender/npcs/v2/
eg = {k: base64.b64encode(packed(os.path.join('enemies', 'npc_%s.glb' % k))).decode() for k in ('rat', 'srat', 'coon', 'punk', 'scrap', 'vet', 'cscrap', 'cbrute', 'goose', 'sdog', 'coyote')}
page = t.replace('__MAP__', json.dumps(m, separators=(',', ':'))).replace('__GLB__', g).replace('__ENEMY_GLB__', json.dumps(eg)).replace('__SETS_DATA__', open(os.path.join(here, 'scenes.json'), encoding='utf-8').read()).replace('/* __SETS_JS__ */', open(os.path.join(here, 'sets.js'), encoding='utf-8').read().replace('export function buildSet', 'function buildSet')).replace('__CRUISER_GLB__', base64.b64encode(open(os.path.join(here, 'cruiser', 'cruiser.glb'), 'rb').read()).decode()).replace('__PIGEON_GLB__', base64.b64encode(open(os.path.join(here, 'pigeon', 'pigeon.glb'), 'rb').read()).decode()).replace('__PET_GLBS__', json.dumps([base64.b64encode(open(os.path.join(here, 'pet', k + '.glb'), 'rb').read()).decode() for k in ('canal_snapper', 'capshell', 'puddler', 'hoodlum', 'glassback', 'treadle', 'lanternback', 'flapjack', 'gilly', 'hardhat')])).replace('__CRAG_GLB__', base64.b64encode(open(os.path.join(here, 'park', 'crag.glb'), 'rb').read()).decode()).replace('__INNO_GLB__', base64.b64encode(open(os.path.join(here, 'innolugu', 'inno.glb'), 'rb').read()).decode()).replace('__RACK_GLB__', base64.b64encode(open(os.path.join(here, 'innolugu', 'rack_B.glb'), 'rb').read()).decode()).replace('__INNO_ANIM_GLB__', base64.b64encode(open(os.path.join(here, 'innolugu', 'inno_anims.glb'), 'rb').read()).decode()).replace('__INNO_COPY_GLB__', base64.b64encode(open(os.path.join(here, 'innolugu', 'inno_copy.glb'), 'rb').read()).decode()).replace('__WIRED_GLB__', base64.b64encode(open(os.path.join(here, 'innolugu', 'wired.glb'), 'rb').read()).decode()).replace('__TIWRECK_GLBS__', json.dumps([base64.b64encode(open(os.path.join(here, 'tiwreck', k + '.glb'), 'rb').read()).decode() for k in ('pickup_a', 'pickup_b')]))
open(os.path.join(here, 'kwik3d.html'), 'w').write(page)
b64 = base64.b64encode(page.encode()).decode()
idx = os.path.join(root, 'index.html')
s = open(idx).read()
assert len(re.findall(r'const K3W=\{[^;]*\};', s)) == 1
s = re.sub(r'const K3W=\{[^;]*\};', lambda _q: 'const K3W=' + json.dumps(K3W, separators=(',', ':')) + ';', s)
n = len(re.findall(r'const K3D_B64="[A-Za-z0-9+/=]*";', s))
assert n == 1, n
s = re.sub(r'const K3D_B64="[A-Za-z0-9+/=]*";', 'const K3D_B64="' + b64 + '";', s)
open(idx, 'w').write(s)
print('kwik3d.html', len(page) // 1024, 'KB; embedded', len(b64) // 1024, 'KB')
