# Police cruiser preview viewer (17 Dec 2026). python3 build.py <glb dir> <out dir>  (env THREE_DIR = folder with three + esbuild, default /tmp/bld)
# Writes index.html and one base64 .txt per glb (the artifact host won't serve .glb).
import base64, os, shutil, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); TD = os.environ.get('THREE_DIR') or (r'C:\tmp\bld' if os.name == 'nt' else '/tmp/bld')
G, O = sys.argv[1:3]; os.makedirs(O, exist_ok=True)
shutil.copy(os.path.join(here, 'main.js'), os.path.join(TD, 'cruiser_main.js'))
npx = 'npx.cmd' if os.name == 'nt' else 'npx'
subprocess.check_call([npx, 'esbuild', 'cruiser_main.js', '--bundle', '--minify', '--format=iife', '--outfile=cruiser_bundle.js'], cwd=TD)
open(os.path.join(O, 'index.html'), 'w', encoding='utf-8').write(open(os.path.join(here, 'head.html'), encoding='utf-8').read() + '<script>' + open(os.path.join(TD, 'cruiser_bundle.js'), encoding='utf-8').read() + '</script>\n')
for f in os.listdir(G):
    if f.endswith('.glb') and not f.endswith('_hi_old.glb'): open(os.path.join(O, f[:-4] + '.txt'), 'w').write(base64.b64encode(open(os.path.join(G, f), 'rb').read()).decode())
print('ok', len(os.listdir(O)), 'files')
