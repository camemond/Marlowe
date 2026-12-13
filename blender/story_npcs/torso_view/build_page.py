"""Builds the torso viewer page (13 Dec 2026): bundles main.js with three.js 0.170 (esbuild, npm install in THREE_DIR,
default /tmp/bld) and puts head.html + the glb from export_manny.py into one file.
Usage: python3 -I build_page.py <manny.glb> <out.html>"""
import base64, os, shutil, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); TD = os.environ.get('THREE_DIR', '/tmp/bld')
shutil.copy(os.path.join(here, 'main.js'), os.path.join(TD, 'tv_main.js'))
subprocess.check_call(['npx', 'esbuild', 'tv_main.js', '--bundle', '--minify', '--format=iife', '--outfile=tv_bundle.js'], cwd=TD)
h = open(os.path.join(here, 'head.html')).read(); b = open(os.path.join(TD, 'tv_bundle.js')).read()
g = base64.b64encode(open(sys.argv[1], 'rb').read()).decode()
open(sys.argv[2], 'w').write(h + '<script>const GLB="' + g + '";</script>\n<script>' + b + '</script>\n</body></html>\n')
print('ok', os.path.getsize(sys.argv[2]) // 1024, 'KB')
