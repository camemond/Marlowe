# Innolugu animation viewer (18 Dec 2026). python3 build.py <inno_anims_preview.glb> <rack glb> <out dir>  (THREE_DIR: three + esbuild, default /tmp/bld)
import base64, os, shutil, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); TD = os.environ.get('THREE_DIR') or (r'C:\tmp\bld' if os.name == 'nt' else '/tmp/bld')
G, R, O = sys.argv[1:4]; os.makedirs(O, exist_ok=True)
shutil.copy(os.path.join(here, 'main.js'), os.path.join(TD, 'ia_main.js'))
npx = 'npx.cmd' if os.name == 'nt' else 'npx'
subprocess.check_call([npx, 'esbuild', 'ia_main.js', '--bundle', '--minify', '--format=iife', '--outfile=ia_bundle.js'], cwd=TD)
b = lambda f: base64.b64encode(open(f, 'rb').read()).decode()
open(os.path.join(O, 'index.html'), 'w', encoding='utf-8').write(open(os.path.join(here, 'head.html'), encoding='utf-8').read()
    + '<script>const INNO="' + b(G) + '",RACK="' + b(R) + '";</script>\n<script>' + open(os.path.join(TD, 'ia_bundle.js'), encoding='utf-8').read() + '</script>\n</body></html>\n')
print('ok', os.path.getsize(os.path.join(O, 'index.html')) // 1024, 'KB')
