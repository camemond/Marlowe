"""Marlowe pet turtle (Canal Snapper) in 3D, preview of designs A and B at three sizes (17 Dec 2026, Cam: "Start the turtle pet").
Turtle glbs come from make_snapper.py (TURTLE_DIR, default /tmp/turtle_glb).
python3 build.py [out_dir] -> out_dir/index.html + out_dir/player.txt (the packed player model as base64 text).
Pastes the game's own look code from 3d-test/template.html (as blender/viewer3d/build.py does) so the player is
dressed exactly as in the game; bundles three 0.170 from THREE_DIR (default /tmp/bld) with esbuild.
--embed: put the model inside index.html (local tests)."""
import base64, os, re, shutil, subprocess, sys, json
here = os.path.dirname(os.path.abspath(__file__)); repo = os.path.dirname(os.path.dirname(here)); TD = os.environ.get('THREE_DIR', '/tmp/bld')
out = next((a for a in sys.argv[1:] if not a.startswith('--')), here)
T = open(os.path.join(repo, '3d-test', 'template.html')).read()
def cut(a, b):
    i = T.index(a); j = T.index(b, i); return T[i:j]
code = cut('/* ------------------------------------------------------------------ helpers */', 'const BIN={}')
code += cut('/* game item id -> the meshes', 'new GLTFLoader().parse(b64buf(GLB_B64)')
code += cut('const ARMSET=', 'function enemiesFrame')
code += cut('/* ------------------------------------------------------------------ held items', '/* ------------------------------------------------------------------ camera controls')
FORMS = '--forms' in sys.argv
m = open(os.path.join(here, 'forms_main.js' if FORMS else 'main.js')).read().replace('/*__GAME_CODE__*/', code)
TDIR = os.environ.get('TURTLE_DIR', '/tmp/turtle_glb')
import glob
if FORMS:
    src = open(os.path.join(repo, 'index.html'), encoding='utf-8').read(); i = src.index('const PETF='); PETF = json.loads(src[i + 11:src.index(';\n', i)])
    keys = ['snapper', 'capshell', 'puddler', 'hoodlum', 'glassback', 'treadle', 'lanternback', 'flapjack', 'gilly', 'hardhat']
    files = {'snapper_mid': os.path.join(repo, '3d-test', 'pet', 'canal_snapper.glb'), 'snapper_low': os.path.join(repo, 'models', 'preview', 'turtle', 'snapper_B_low.glb')}
    tri = json.load(open(os.path.join(TDIR, 'forms_tris.json'))); tri.update({'snapper_mid': 628, 'snapper_low': json.load(open(os.path.join(repo, 'models', 'preview', 'turtle', 'tris.json')))['B_low']})
    NM = {k: PETF[i][0] for i, k in enumerate(keys)}; TX = {k: PETF[i][1] for i, k in enumerate(keys)}
    if os.path.exists(os.path.join(TDIR, 'form_hoodlum_down_mid.glb')):   # Hoodlum: two hood options (17 Dec)
        keys.insert(4, 'hoodlum_down'); NM['hoodlum'] = 'Hoodlum A'; NM['hoodlum_down'] = 'Hoodlum B'
        TX['hoodlum'] = TX['hoodlum'] + ' Hood up: the street punk\'s hood.'; TX['hoodlum_down'] = TX['hoodlum'].replace(" Hood up: the street punk's hood.", '') + " Hood down: the rail yard scrapper's hood."
        NM = {k: NM[k] for k in keys}; TX = {k: TX[k] for k in keys}
    TX['hoodlum'] += " Its hood is the street punk's hoodie hood from the game (Cam's pick)."
    for k in keys[1:]:
        for lv in ('mid', 'low'): files[k + '_' + lv] = os.path.join(TDIR, 'form_%s_%s.glb' % (k, lv))
    looks = 'window.TURTLES=' + json.dumps({k: base64.b64encode(open(p, 'rb').read()).decode() for k, p in files.items()}) + ';window.TURTLE_TRIS=' + json.dumps(tri) + ';window.FORM_NAMES=' + json.dumps(NM) + ';window.FORM_TEXT=' + json.dumps(TX) + ';'
else:
    looks = 'window.TURTLES=' + json.dumps({os.path.basename(p)[8:-4]: base64.b64encode(open(p, 'rb').read()).decode() for p in sorted(glob.glob(os.path.join(TDIR, 'snapper_*.glb')))}) + ';window.TURTLE_TRIS=' + open(os.path.join(TDIR, 'tris.json')).read() + ';'
open(os.path.join(TD, 'turtle_main.js'), 'w').write(m)
subprocess.check_call([shutil.which('npx') or 'npx', 'esbuild', 'turtle_main.js', '--bundle', '--minify', '--format=iife', '--outfile=turtle_bundle.js'], cwd=TD)
h = open(os.path.join(here, 'forms_head.html' if FORMS else 'head.html')).read(); b = open(os.path.join(TD, 'turtle_bundle.js')).read()
glb = open(os.path.join(repo, '3d-test', 'packed', 'player.glb'), 'rb').read()
emb = ''
os.makedirs(out, exist_ok=True)
if '--embed' in sys.argv: emb = '<script>window.GLB_B64="' + base64.b64encode(glb).decode() + '";</script>\n'
else: open(os.path.join(out, 'player.txt'), 'w').write(base64.b64encode(glb).decode())
open(os.path.join(out, 'index.html'), 'w').write(h + emb + '<script>' + looks + '</script>\n<script>{' + b + '}</script>\n</body></html>\n')
print('ok', out, os.path.getsize(os.path.join(out, 'index.html')) // 1024, 'KB')
