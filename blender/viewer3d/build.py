"""Marlowe 3D viewer: python3 build.py [--embed] -> index.html here (player.glb goes beside it when published).
Pastes the game's own 3D code from 3d-test/template.html (look/equipment tables, applyLook/applyEquip, the arm set,
held items) into main.js, bundles three 0.170 from /tmp/bld with esbuild. --embed puts player.glb inside (local tests)."""
import base64, os, re, shutil, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); repo = os.path.dirname(os.path.dirname(here)); TD = os.environ.get('THREE_DIR', '/tmp/bld')
T = open(os.path.join(repo, '3d-test', 'template.html')).read()
def cut(a, b):
    i = T.index(a); j = T.index(b, i); return T[i:j]
code = cut('/* game item id -> the meshes', 'new GLTFLoader().parse(b64buf(GLB_B64)')
code += cut('const ARMSET=', 'function enemiesFrame')
code += cut('/* ------------------------------------------------------------------ held items', '/* ------------------------------------------------------------------ camera controls')
m = open(os.path.join(here, 'main.js')).read().replace('/*__GAME_CODE__*/', code)
# storyline NPCs (15 Dec 2026): every LOOKS entry with a look object, and looks waiting on Cam's OK from npc_preview.json; --start <key> opens on one
import json
NL = {k: v for k, v in re.findall(r"\n  (\w+):\{[^\n]*?look:(\{[^}]*\})", T)}
NAMES = {k: v.get('name', k) for k, v in json.load(open(os.path.join(repo, 'blender', 'story_npcs', 'npcs.json'))).items() if isinstance(v, dict)}
PV = json.load(open(os.path.join(here, 'npc_preview.json'))) if os.path.exists(os.path.join(here, 'npc_preview.json')) else {}
PH = PV.pop('_hats', {}); PS = PV.pop('_shoes', {}); PHR = PV.pop('_hairs', {}); PBR = PV.pop('_beards', {}); PT = PV.pop('_tops', {}); PCH = PV.pop('_chains', {}); PSG = PV.pop('_shades', {})  # hats waiting on Cam's OK: key -> [mesh, label] (the glb must have the mesh: --glb <file>)
st = sys.argv[sys.argv.index('--start') + 1] if '--start' in sys.argv else ''
npcjs = 'window.NPC_LOOKS={%s};window.NPC_PREVIEW=%s;window.NPC_NAMES=%s;window.START_NPC=%s;window.PREVIEW_HATS=%s;window.PREVIEW_SHOES=%s;window.PREVIEW_HAIRS=%s;window.PREVIEW_BEARDS=%s;window.PREVIEW_TOPS=%s;window.PREVIEW_CHAINS=%s;window.PREVIEW_SHADES=%s;' % (','.join('%s:%s' % kv for kv in NL.items()), json.dumps(PV), json.dumps(NAMES), json.dumps(st), json.dumps(PH), json.dumps(PS), json.dumps(PHR), json.dumps(PBR), json.dumps(PT), json.dumps(PCH), json.dumps(PSG))
open(os.path.join(TD, 'v3_main.js'), 'w').write(m)
subprocess.check_call([shutil.which('npx') or 'npx', 'esbuild', 'v3_main.js', '--bundle', '--minify', '--format=iife', '--outfile=v3_bundle.js'], cwd=TD)
h = open(os.path.join(here, 'head.html')).read(); b = open(os.path.join(TD, 'v3_bundle.js')).read()
emb = ''
if '--embed' in sys.argv:
    emb = '<script>window.GLB_B64="' + base64.b64encode(open(sys.argv[sys.argv.index('--glb') + 1] if '--glb' in sys.argv else os.path.join(repo, '3d-test', 'player.glb'), 'rb').read()).decode() + '";</script>\n'
# --txt <dir>: the model as base64 text pieces for publishing (player.txt, player2.txt ...; each under the host's 32 MiB file limit)
if '--txt' in sys.argv:
    td = sys.argv[sys.argv.index('--txt') + 1]; os.makedirs(td, exist_ok=True)
    raw = open(sys.argv[sys.argv.index('--glb') + 1] if '--glb' in sys.argv else os.path.join(repo, '3d-test', 'player.glb'), 'rb').read(); CH = 16 * 1024 * 1024
    chunks = [raw[i:i + CH] for i in range(0, len(raw), CH)]
    for k, c in enumerate(chunks): open(os.path.join(td, 'player.txt' if k == 0 else 'player%d.txt' % (k + 1)), 'w').write(base64.b64encode(c).decode())
    npcjs += 'window.GLB_PARTS=%d;' % len(chunks); print('model pieces', len(chunks))
out = os.path.join(here, 'index.html' if not emb else 'local.html')
open(out, 'w').write(h + emb + '<script>' + npcjs + '</script>\n<script>{' + b + '}</script>\n</body></html>\n')
print('ok', out, os.path.getsize(out) // 1024, 'KB')
