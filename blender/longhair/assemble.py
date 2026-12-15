"""Long hair preview: python3 -I assemble.py <work folder with b/<style>_<level>.pkl> <models dir>
Makes <work>/p/long.blend (Hair_<style> = level a, Hair_<style>B / C = the lower-triangle versions), the preview player glb
<work>/p/preview.glb, writes the cuts into blender/viewer3d/npc_preview.json (_hairs) and builds the viewer (local.html)."""
import sys, os, json, pickle, subprocess
W, M = sys.argv[-2:]; here = os.path.dirname(os.path.abspath(__file__)); repo = os.path.dirname(os.path.dirname(here))
NAMES = dict(shoulder='shoulder length', swept='swept back', pony='ponytail', bun='low bun', dreads='dreads')
args = []; hairs = {}
os.makedirs(os.path.join(W, 'p'), exist_ok=True)
for st in NAMES:
    for lv in 'abc':
        f = os.path.join(W, 'b', '%s_%s.pkl' % (st, lv))
        if not os.path.exists(f): continue
        H = pickle.load(open(f, 'rb')); n = 'Hair_' + st + ('' if lv == 'a' else lv.upper())
        args.append(n + '=' + f); hairs['l_%s_%s' % (st, lv)] = [n, 'Long: %s, %d triangles' % (NAMES[st], H['tris'])]
subprocess.check_call(['python3', '-I', os.path.join(here, 'long_blend.py'), M, os.path.join(W, 'p', 'long.blend')] + args)
subprocess.check_call(['python3', '-I', os.path.join(here, 'export_preview.py'), os.path.join(W, 'p', 'long.blend'), os.path.join(W, 'p', 'preview.glb')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
pj = os.path.join(repo, 'blender', 'viewer3d', 'npc_preview.json'); j = json.load(open(pj)); j['_hairs'] = hairs; json.dump(j, open(pj, 'w'), indent=1)
subprocess.check_call(['python3', os.path.join(repo, 'blender', 'viewer3d', 'build.py'), '--embed', '--glb', os.path.join(W, 'p', 'preview.glb')])
print('ASSEMBLED', len(hairs), os.path.getsize(os.path.join(W, 'p', 'preview.glb')) // 1024, 'KB')
