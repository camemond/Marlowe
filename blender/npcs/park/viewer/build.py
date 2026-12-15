# Park preview viewer (15 Dec 2026). py -X utf8 build.py <glb dir> <out dir>
# Writes index.html and one base64 .txt per glb (the artifact host won't serve .glb). three + esbuild in C:\tmp\bld.
import base64, os, shutil, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); TD = r'C:\tmp\bld' if os.name == 'nt' else '/tmp/bld'
G, O = sys.argv[1:3]; os.makedirs(O, exist_ok=True)
shutil.copy(os.path.join(here, 'main.js'), os.path.join(TD, 'park_main.js'))
npx = 'npx.cmd' if os.name == 'nt' else 'npx'
subprocess.check_call([npx, 'esbuild', 'park_main.js', '--bundle', '--minify', '--format=iife', '--outfile=park_bundle.js'], cwd=TD)
open(os.path.join(O, 'index.html'), 'w', encoding='utf-8').write(open(os.path.join(here, 'head.html'), encoding='utf-8').read() + '<script>' + open(os.path.join(TD, 'park_bundle.js'), encoding='utf-8').read() + '</script>\n</body></html>\n')
for f in os.listdir(G):
    if f.endswith('.glb'): open(os.path.join(O, f[:-4] + '.txt'), 'w').write(base64.b64encode(open(os.path.join(G, f), 'rb').read()).decode())
print('ok', sorted(os.listdir(O)))
