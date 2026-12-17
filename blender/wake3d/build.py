"""Marlowe wake-up scene in 3D, preview of options A, B and C (17 Dec 2026, Cam: "lets see all 3").
python3 build.py [out_dir] -> out_dir/index.html + out_dir/player.txt (the packed player model as base64 text).
Pastes the game's own look code from 3d-test/template.html (as blender/viewer3d/build.py does) so Gus Marsh and the
player are dressed exactly as in the game; bundles three 0.170 from THREE_DIR (default /tmp/bld) with esbuild.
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
NL = {k: v for k, v in re.findall(r"\n  (\w+):\{[^\n]*?look:(\{[^}]*\})", T)}
looks = 'window.WAKE_LOOKS={augie:%s};' % NL['augie']
open(os.path.join(TD, 'wake_main.js'), 'w').write(m)
subprocess.check_call([shutil.which('npx') or 'npx', 'esbuild', 'wake_main.js', '--bundle', '--minify', '--format=iife', '--outfile=wake_bundle.js'], cwd=TD)
h = open(os.path.join(here, 'head.html')).read(); b = open(os.path.join(TD, 'wake_bundle.js')).read()
glb = open(os.path.join(repo, '3d-test', 'packed', 'player.glb'), 'rb').read()
emb = ''
os.makedirs(out, exist_ok=True)
if '--embed' in sys.argv: emb = '<script>window.GLB_B64="' + base64.b64encode(glb).decode() + '";</script>\n'
else: open(os.path.join(out, 'player.txt'), 'w').write(base64.b64encode(glb).decode())
open(os.path.join(out, 'index.html'), 'w').write(h + emb + '<script>' + looks + '</script>\n<script>{' + b + '}</script>\n</body></html>\n')
print('ok', out, os.path.getsize(os.path.join(out, 'index.html')) // 1024, 'KB')
