import base64, os, shutil, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); TD = '/tmp/bld'
shutil.copy(os.path.join(here, 'main.js'), os.path.join(TD, 'av_main.js'))
subprocess.check_call(['npx', 'esbuild', 'av_main.js', '--bundle', '--minify', '--format=iife', '--outfile=av_bundle.js'], cwd=TD)
h = open(os.path.join(here, 'head.html')).read(); b = open(os.path.join(TD, 'av_bundle.js')).read()
g = base64.b64encode(open(os.path.join(here, 'anim.glb'), 'rb').read()).decode()
open(os.path.join(here, 'index.html'), 'w').write(h + '<script>const GLB="' + g + '";</script>\n<script>' + b + '</script>\n</body></html>\n')
print('ok', os.path.getsize(os.path.join(here, 'index.html')) // 1024, 'KB')
