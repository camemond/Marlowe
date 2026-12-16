# Marlowe work motions viewer (15 Dec 2026). py -X utf8 blender/anims/work_viewer/build.py <work glb> <out dir>
import base64, os, shutil, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); TD = r'C:\tmp\bld' if os.name == 'nt' else '/tmp/bld'
G, O = sys.argv[1], sys.argv[2]; os.makedirs(O, exist_ok=True)
shutil.copy(os.path.join(here, 'main.js'), os.path.join(TD, 'wv_main.js'))
subprocess.check_call(['npx.cmd' if os.name == 'nt' else 'npx', 'esbuild', 'wv_main.js', '--bundle', '--minify', '--format=iife', '--outfile=wv_bundle.js'], cwd=TD)
h = open(os.path.join(here, 'head.html'), encoding='utf-8').read(); b = open(os.path.join(TD, 'wv_bundle.js'), encoding='utf-8').read()
g = base64.b64encode(open(G, 'rb').read()).decode()
open(os.path.join(O, 'index.html'), 'w', encoding='utf-8').write(h + '<script>const GLB="' + g + '";</script>\n<script>' + b + '</script>\n</body></html>\n')
print('ok', os.path.getsize(os.path.join(O, 'index.html')) // 1024, 'KB')
