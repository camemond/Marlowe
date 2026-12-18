# Innolugu look viewer (18 Dec 2026). python3 build.py <glasses.glb> <out dir>  (THREE_DIR: three + esbuild, default /tmp/bld)
import base64, os, shutil, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); TD = os.environ.get('THREE_DIR') or (r'C:\tmp\bld' if os.name == 'nt' else '/tmp/bld')
G, O = sys.argv[1:3]; os.makedirs(O, exist_ok=True)
shutil.copy(os.path.join(here, 'main.js'), os.path.join(TD, 'gl_main.js'))
npx = 'npx.cmd' if os.name == 'nt' else 'npx'
subprocess.check_call([npx, 'esbuild', 'gl_main.js', '--bundle', '--minify', '--format=iife', '--outfile=gl_bundle.js'], cwd=TD)
open(os.path.join(O, 'index.html'), 'w', encoding='utf-8').write(open(os.path.join(here, 'head.html'), encoding='utf-8').read() + '<script>' + open(os.path.join(TD, 'gl_bundle.js'), encoding='utf-8').read() + '</script>\n')
open(os.path.join(O, 'innolugu.txt'), 'w').write(base64.b64encode(open(G, 'rb').read()).decode())
print('ok')
