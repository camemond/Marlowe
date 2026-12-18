# Marlowe bow animation viewer (17 Dec 2026). py -X utf8 blender/anims/bow_viewer/build.py <glb A> <glb B> <out dir>
import base64, os, shutil, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); TD = r'C:\tmp\bld' if os.name == 'nt' else '/tmp/bld'
GA, GB, O = sys.argv[1], sys.argv[2], sys.argv[3]; os.makedirs(O, exist_ok=True)
shutil.copy(os.path.join(here, 'main.js'), os.path.join(TD, 'bv_main.js'))
subprocess.check_call(['npx.cmd' if os.name == 'nt' else 'npx', 'esbuild', 'bv_main.js', '--bundle', '--minify', '--format=iife', '--outfile=bv_bundle.js'], cwd=TD)
h = open(os.path.join(here, 'head.html'), encoding='utf-8').read(); b = open(os.path.join(TD, 'bv_bundle.js'), encoding='utf-8').read()
ga, gb = (base64.b64encode(open(x, 'rb').read()).decode() for x in (GA, GB))
open(os.path.join(O, 'index.html'), 'w', encoding='utf-8').write(h + '<script>const GLB_A="' + ga + '",GLB_B="' + gb + '";</script>\n<script>' + b + '</script>\n</body></html>\n')
print('ok', os.path.getsize(os.path.join(O, 'index.html')) // 1024, 'KB')
