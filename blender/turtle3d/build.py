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
m = open(os.path.join(here, 'main.js')).read().replace('/*__GAME_CODE__*/', code)
TDIR = os.environ.get('TURTLE_DIR', '/tmp/turtle_glb')
import glob
looks = 'window.TURTLES=' + json.dumps({os.path.basename(p)[8:-4]: base64.b64encode(open(p, 'rb').read()).decode() for p in sorted(glob.glob(os.path.join(TDIR, 'snapper_*.glb')))}) + ';window.TURTLE_TRIS=' + open(os.path.join(TDIR, 'tris.json')).read() + ';'
open(os.path.join(TD, 'turtle_main.js'), 'w').write(m)
subprocess.check_call([shutil.which('npx') or 'npx', 'esbuild', 'turtle_main.js', '--bundle', '--minify', '--format=iife', '--outfile=turtle_bundle.js'], cwd=TD)
h = open(os.path.join(here, 'head.html')).read(); b = open(os.path.join(TD, 'turtle_bundle.js')).read()
glb = open(os.path.join(repo, '3d-test', 'packed', 'player.glb'), 'rb').read()
emb = ''
os.makedirs(out, exist_ok=True)
if '--embed' in sys.argv: emb = '<script>window.GLB_B64="' + base64.b64encode(glb).decode() + '";</script>\n'
else: open(os.path.join(out, 'player.txt'), 'w').write(base64.b64encode(glb).decode())
open(os.path.join(out, 'index.html'), 'w').write(h + emb + '<script>' + looks + '</script>\n<script>{' + b + '}</script>\n</body></html>\n')
print('ok', out, os.path.getsize(os.path.join(out, 'index.html')) // 1024, 'KB')
