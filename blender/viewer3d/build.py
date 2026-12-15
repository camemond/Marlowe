"""Marlowe 3D viewer: python3 build.py [--embed] -> index.html here (player.glb goes beside it when published).
Pastes the game's own 3D code from 3d-test/template.html (look/equipment tables, applyLook/applyEquip, the arm set,
held items) into main.js, bundles three 0.170 from /tmp/bld with esbuild. --embed puts player.glb inside (local tests)."""
import base64, os, re, shutil, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); repo = os.path.dirname(os.path.dirname(here)); TD = '/tmp/bld'
T = open(os.path.join(repo, '3d-test', 'template.html')).read()
def cut(a, b):
    i = T.index(a); j = T.index(b, i); return T[i:j]
code = cut('/* game item id -> the meshes', 'new GLTFLoader().parse(b64buf(GLB_B64)')
code += cut('const ARMSET=', 'function enemiesFrame')
code += cut('/* ------------------------------------------------------------------ held items', '/* ------------------------------------------------------------------ camera controls')
m = open(os.path.join(here, 'main.js')).read().replace('/*__GAME_CODE__*/', code)
open(os.path.join(TD, 'v3_main.js'), 'w').write(m)
subprocess.check_call(['npx', 'esbuild', 'v3_main.js', '--bundle', '--minify', '--format=iife', '--outfile=v3_bundle.js'], cwd=TD)
h = open(os.path.join(here, 'head.html')).read(); b = open(os.path.join(TD, 'v3_bundle.js')).read()
emb = ''
if '--embed' in sys.argv:
    emb = '<script>window.GLB_B64="' + base64.b64encode(open(os.path.join(repo, '3d-test', 'player.glb'), 'rb').read()).decode() + '";</script>\n'
out = os.path.join(here, 'index.html' if not emb else 'local.html')
open(out, 'w').write(h + emb + '<script>{' + b + '}</script>\n</body></html>\n')
print('ok', out, os.path.getsize(out) // 1024, 'KB')
