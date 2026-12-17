"""Remove the dead 2D mouse and touch handling (17 Dec 2026, Cam: step 5 of the 2D removal plan, "Start step 5").
The 2D canvas sits hidden under the 3D view, so its click, right-click, long-press, pinch, wheel and middle-drag
handlers never fire; the 3D page sends clicks and menus to the game itself (marlowe3dClick / marlowe3dMenu ->
k3dClick / k3dMenu, which stay). Removes those handlers and the functions only they used: leftClick, openMenu, pickAt,
pickAll, screenToWorld, wsToWorld, inPoly, and mdrag. The game's top-left hover label no longer asks the 2D picture
what is under the mouse (it never could in 3D, so it reads the same as before).
Kept on purpose: useOn (using an inventory item on something in the world; only the 2D click could start it, and the
3D view doesn't offer it yet: kept so it can be wired up), the inventory's own menus (showMenu / closeMenu).
Needs node with acorn and acorn-walk in /tmp/bld and tests/deadall.js copied there (see p41). Run from the repo root."""
import json, subprocess
P = 'index.html'
h = open(P, encoding='utf-8').read()
def rep(a, b):
    global h
    assert h.count(a) == 1, (a[:80], h.count(a)); h = h.replace(a, b)
a = h.index("cv.addEventListener('contextmenu',e=>{e.preventDefault();if(tutActive||cine)return;")
b = h.index("document.addEventListener('pointerdown',e=>{if(!menuEl.contains(e.target)&&e.target!==cv)closeMenu();});")
blk = h[a:b]
assert blk.count('{') == blk.count('}') and blk.rstrip().endswith("{passive:false});"), 'handler block'
h = h[:a] + h[b:]
rep("const ho=mouse.in&&!mouse.touch?pickAt(mouse.x,mouse.y,useSel===null):null,", "const ho=null,")
rep(" {pick=[];if(marker&&", " {if(marker&&")
open('/tmp/bld/_p43.html', 'w', encoding='utf-8').write(h)
r = json.loads(subprocess.check_output(['node', '/tmp/bld/deadall.js', '/tmp/bld/_p43.html', '[]', json.dumps(['k3dKit', 'give3d', 'useOn'])]))
o = r['open']; d = {x['name']: x for x in r['dead']}
cuts = []
for n in ['leftClick', 'openMenu', 'pickAt', 'pickAll', 'screenToWorld', 'wsToWorld', 'inPoly']:
    assert n in d and d[n]['kind'] == 'fn', n + ' is still used'
    cuts.append((o + d[n]['s'], o + d[n]['e']))
x = d['mdrag']; assert x['kind'] == 'var' and x['nDecl'] > 1
s0, e0 = o + x['s'], o + x['e']; assert h[s0 - 1] == ',', 'mdrag is last in its let'
cuts.append((s0 - 1, e0))
for s0, e0 in sorted(cuts, reverse=True):
    if h[s0 - 1:s0] == '\n' and h[e0:e0 + 1] == '\n': e0 += 1
    h = h[:s0] + h[e0:]
open(P, 'w', encoding='utf-8').write(h)
print('p43 ok')
