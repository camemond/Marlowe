"""Titanium armor viewer: py -X utf8 build.py <ti_view.glb> <out.html> (three 0.170 from THREE_DIR, default C:/tmp/bld)."""
import base64, os, shutil, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); TD = os.environ.get('THREE_DIR', 'C:/tmp/bld')
shutil.copy(os.path.join(here, 'main.js'), os.path.join(TD, 'ti_main.js'))
subprocess.check_call([shutil.which('npx') or 'npx', 'esbuild', 'ti_main.js', '--bundle', '--minify', '--format=iife', '--outfile=ti_bundle.js'], cwd=TD, shell=os.name == 'nt')
h = open(os.path.join(here, 'head.html'), encoding='utf-8').read(); b = open(os.path.join(TD, 'ti_bundle.js'), encoding='utf-8').read()
g = base64.b64encode(open(sys.argv[1], 'rb').read()).decode()
open(sys.argv[2], 'w', encoding='utf-8').write(h + '<script>const GLB="' + g + '";</script>\n<script>' + b + '</script>\n</body></html>\n')
print('ok', os.path.getsize(sys.argv[2]) // 1024, 'KB')
