"""Remove the unseen 2D pigeons (17 Dec 2026, Cam: step 4 of the 2D removal plan, "yes").
The seven pigeons in the square are the 3D page's own since 0.201 (PGN in template.html). The game still moved seven
2D pigeons every frame that nobody could see; the minimap already skipped them in 3D (`if(!k3m)`), so nothing visible
changes. Removes: the pigeons array, updatePigeons and its call, the minimap dots, the 'pg' cases in tileOf / markObj /
clickObj, and freeTile (only updatePigeons used it).
Needs node with acorn and acorn-walk in /tmp/bld and tests/deadall.js copied there (see p41). Run from the repo root."""
P = 'index.html'
h = open(P, encoding='utf-8').read()
def rep(a, b):
    global h
    assert h.count(a) == 1, (a[:80], h.count(a)); h = h.replace(a, b)
import re
m = re.search(r"\nconst pigeons=\[\.\.\.Array\(7\)\]\.map\(\(_,i\)=>\(\{kind:'pg',[^\n]*?\}\)\);", h)
assert m and h.count("const pigeons=") == 1
rep(m.group(0), "")
rep(" if(scene==='world'){updatePigeons(dt);updateSpots(dt);}", " if(scene==='world'){updateSpots(dt);}")
rep("\n if(!k3m)for(const p of pigeons){const m=toM(p.x,p.y);mctx.fillStyle='#e8e05a';mctx.fillRect(m[0]-1,m[1]-1,2,2);}", "")
rep("if(o.kind==='pg')return[Math.floor(o.x),Math.floor(o.y)];", "")
rep("else if(o.kind==='pg'){x1=x2=Math.floor(o.x);y1=y2=Math.floor(o.y);}", "")
rep("if(o&&o.kind==='pg'){walkTo(Math.floor(o.x),Math.floor(o.y));markObj(o);return true;}", "")
# updatePigeons and freeTile: cut at the spans the parser gives, once nothing uses them (as in p41)
import json, subprocess
open('/tmp/bld/_p42.html', 'w', encoding='utf-8').write(h)
r = json.loads(subprocess.check_output(['node', '/tmp/bld/deadall.js', '/tmp/bld/_p42.html', '[]', json.dumps(['k3dKit', 'give3d'])]))
d = {x['name']: x for x in r['dead']}
cuts = []
for n in ['updatePigeons', 'freeTile']:
    assert n in d and d[n]['kind'] == 'fn', n + ' is still used'
    cuts.append((r['open'] + d[n]['s'], r['open'] + d[n]['e']))
for s0, e0 in sorted(cuts, reverse=True):
    if h[s0 - 1:s0] == '\n' and h[e0:e0 + 1] == '\n': e0 += 1
    h = h[:s0] + h[e0:]
assert 'pigeons' not in h.split('const K3D_B64=')[0] + h.split('const K3D_B64=')[1].split('";', 1)[1], 'a pigeons reference is left'
open(P, 'w', encoding='utf-8').write(h)
print('p42 ok')
