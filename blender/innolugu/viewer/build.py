# Innolugu server rack viewer (18 Dec 2026). python3 build.py <rack glb dir> <hair glb> <out dir>  (THREE_DIR: three + esbuild, default /tmp/bld)
import base64, os, shutil, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); TD = os.environ.get('THREE_DIR') or (r'C:\tmp\bld' if os.name == 'nt' else '/tmp/bld')
G, HAIR, O = sys.argv[1:4]; os.makedirs(O, exist_ok=True)
shutil.copy(os.path.join(here, 'main.js'), os.path.join(TD, 'rk_main.js'))
npx = 'npx.cmd' if os.name == 'nt' else 'npx'
subprocess.check_call([npx, 'esbuild', 'rk_main.js', '--bundle', '--minify', '--format=iife', '--outfile=rk_bundle.js'], cwd=TD)
open(os.path.join(O, 'index.html'), 'w', encoding='utf-8').write(open(os.path.join(here, 'head.html'), encoding='utf-8').read() + '<script>' + open(os.path.join(TD, 'rk_bundle.js'), encoding='utf-8').read() + '</script>\n')
for f in os.listdir(G):
    if f.endswith('.glb'): open(os.path.join(O, f[:-4] + '.txt'), 'w').write(base64.b64encode(open(os.path.join(G, f), 'rb').read()).decode())
open(os.path.join(O, 'inno_hair.txt'), 'w').write(base64.b64encode(open(HAIR, 'rb').read()).decode())
print('ok')
