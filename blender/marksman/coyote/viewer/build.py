import base64, os, shutil, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); TD = os.environ.get('THREE_DIR', '/tmp/bld')
shutil.copy(os.path.join(here, 'main.js'), os.path.join(TD, 'vv_main.js'))
subprocess.check_call('npx esbuild vv_main.js --bundle --minify --format=iife --outfile=vv_bundle.js', cwd=TD, shell=True)
h = open(os.path.join(here, 'head.html'), encoding='utf-8').read(); b = open(os.path.join(TD, 'vv_bundle.js'), encoding='utf-8').read()
g = base64.b64encode(open(sys.argv[1], 'rb').read()).decode()
open(os.path.join(here, 'index.html'), 'w', encoding='utf-8').write(h + '<script>const GLB="' + g + '";</script>\n<script>' + b + '</script>\n</body></html>\n')
print('ok', os.path.getsize(os.path.join(here, 'index.html')) // 1024, 'KB')
