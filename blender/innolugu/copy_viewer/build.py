# Innolugu's copies viewer (18 Dec 2026). python3 build.py <dir with inno_copy_{full,mid,low}.glb> <out dir>  (THREE_DIR: three + esbuild, default /tmp/bld)
import base64, os, shutil, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); TD = os.environ.get('THREE_DIR') or (r'C:\tmp\bld' if os.name == 'nt' else '/tmp/bld')
G, O = sys.argv[1:3]; os.makedirs(O, exist_ok=True)
shutil.copy(os.path.join(here, 'main.js'), os.path.join(TD, 'cv_main.js'))
npx = 'npx.cmd' if os.name == 'nt' else 'npx'
subprocess.check_call([npx, 'esbuild', 'cv_main.js', '--bundle', '--minify', '--format=iife', '--outfile=cv_bundle.js'], cwd=TD)
b = lambda s: base64.b64encode(open(os.path.join(G, 'inno_copy_%s.glb' % s), 'rb').read()).decode()
open(os.path.join(O, 'index.html'), 'w', encoding='utf-8').write(open(os.path.join(here, 'head.html'), encoding='utf-8').read()
    + '<script>const GLB={full:"' + b('full') + '",mid:"' + b('mid') + '",low:"' + b('low') + '"};</script>\n<script>'
    + open(os.path.join(TD, 'cv_bundle.js'), encoding='utf-8').read() + '</script>\n</body></html>\n')
print('ok', os.path.getsize(os.path.join(O, 'index.html')) // 1024, 'KB')
