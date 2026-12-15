# Viewer for the redesigned yard boss and scrappers (15 Dec 2026). python3 build.py <glb dir> <old enemies dir> <out dir>
# Writes index.html and one base64 .txt per model (the artifact host won't serve .glb).
import base64, os, shutil, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); TD = '/tmp/bld'; G, OLD, O = sys.argv[1:4]; MORE = sys.argv[4:]  # more glb dirs (the brute); os.makedirs(O, exist_ok=True)
shutil.copy(os.path.join(here, 'main.js'), os.path.join(TD, 'yb_main.js'))
subprocess.check_call(['npx', 'esbuild', 'yb_main.js', '--bundle', '--minify', '--format=iife', '--outfile=yb_bundle.js'], cwd=TD)
open(os.path.join(O, 'index.html'), 'w').write(open(os.path.join(here, 'head.html')).read() + '<script>' + open(os.path.join(TD, 'yb_bundle.js')).read() + '</script>\n</body></html>\n')
for g in [G] + MORE:
    for f in os.listdir(g):
        if f.endswith('.glb'): open(os.path.join(O, f[:-4] + '.txt'), 'w').write(base64.b64encode(open(os.path.join(g, f), 'rb').read()).decode())
for k in ('vet', 'scrap', 'punk'): open(os.path.join(O, 'npc_%s_old.txt' % k), 'w').write(base64.b64encode(open(os.path.join(OLD, 'npc_%s.glb' % k), 'rb').read()).decode())
print('ok', sorted(os.listdir(O)))
