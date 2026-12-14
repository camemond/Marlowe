import base64, os, shutil, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); TD = '/tmp/bld'
shutil.copy(os.path.join(here, 'main.js'), os.path.join(TD, 'hv_main.js'))
subprocess.check_call(['npx', 'esbuild', 'hv_main.js', '--bundle', '--minify', '--format=iife', '--outfile=hv_bundle.js'], cwd=TD)
h = open(os.path.join(here, 'head.html')).read(); b = open(os.path.join(TD, 'hv_bundle.js')).read()
e = lambda p: base64.b64encode(open(p, 'rb').read()).decode()
open(os.path.join(here, 'index.html'), 'w').write(h + '<script>const GLB_NEW="' + e(sys.argv[1]) + '",GLB_OLD="' + e(sys.argv[2]) + ('",GLB_ALT="' + e(sys.argv[3]) if len(sys.argv) > 3 else '') + '";</script>\n<script>' + b + '</script>\n</body></html>\n')
print('ok', os.path.getsize(os.path.join(here, 'index.html')) // 1024, 'KB')
