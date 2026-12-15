# Church interiors preview viewer (15 Dec 2026). py -X utf8 3d-test/sets_viewer/build.py <out dir>
import os, shutil, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); TD = r'C:\tmp\bld' if os.name == 'nt' else '/tmp/bld'
O = sys.argv[1]; os.makedirs(O, exist_ok=True); PL = sys.argv[2] if len(sys.argv) > 2 else None   # optional: the sit preview glb (blender/anims/sit.py glb)
import base64
shutil.copy(os.path.join(here, 'main.js'), os.path.join(TD, 'sets_main.js')); shutil.copy(os.path.join(up, 'sets.js'), os.path.join(TD, 'sets.js'))
subprocess.check_call(['npx.cmd' if os.name == 'nt' else 'npx', 'esbuild', 'sets_main.js', '--bundle', '--minify', '--format=iife', '--outfile=sets_bundle.js'], cwd=TD)
sc = open(os.path.join(up, 'scenes.json'), encoding='utf-8').read()
open(os.path.join(O, 'index.html'), 'w', encoding='utf-8').write(open(os.path.join(here, 'head.html'), encoding='utf-8').read()
    + '<script>window.SCENES=' + sc + ';' + ('window.PLAYER="' + base64.b64encode(open(PL, 'rb').read()).decode() + '";' if PL else '') + '</script><script>' + open(os.path.join(TD, 'sets_bundle.js'), encoding='utf-8').read() + '</script>\n</body></html>\n')
print('ok', O)
