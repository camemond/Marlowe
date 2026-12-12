"""Fighting in the 3D test (12 Dec 2026): the page side. Inserts the fighting block (fight_page_block.js) before the
camera controls and hooks it into clicks, the menu, hover, walking, the tick, the game's state and the frame loop.
Run: python3 -I patch_fight_page.py 3d-test/template.html fight_page_block.js"""
import sys
p, blk = sys.argv[1], sys.argv[2]
s = open(p, encoding='utf-8').read(); B = open(blk, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:80], s.count(a))
    s = s.replace(a, b)
rep("/* ------------------------------------------------------------------ camera controls */", B + "\n/* ------------------------------------------------------------------ camera controls */")
# verbs, menu options and arrival
rep("function skVerb(q){if(q.act==='fish')return 'Catch ';", "function skVerb(q){if(q.act==='fish')return 'Catch ';if(q.act==='foe')return 'Attack ';if(q.act==='take')return 'Take ';")
rep("  if(q.act==='fish')o.push(['Catch ',q.fish,'cy',()=>skGo(q,null)]);",
    "  if(q.act==='foe'){if(!q.foe.dead)o.push(['Attack ',q.name,'ye',()=>ftAttack(q)]);}\n  else if(q.act==='take')o.push(['Take ',q.name,'or',()=>ftTake(q)]);\n  else if(q.act==='fish')o.push(['Catch ',q.fish,'cy',()=>skGo(q,null)]);")
rep("  if(!t.act)return false;const pend=skPend;skPend=null;",
    "  if(!t.act)return false;const pend=skPend;skPend=null;\n  if(t.act==='take'){skPost({marlowe3dDo:{k:'take',id:t.id,x:t.x1,y:t.y1,pos}});return true;}")
rep("function walkToObj(o){\n", "function walkToObj(o){\n  if(o.act==='foe'){ftAttack(o);return;}if(o.act==='take'){ftTake(o);return;}\n")
rep("function skWalk(){SK.door=null;", "function skWalk(){ftWalk();SK.door=null;")
# no clicks while you're down
rep("function onTap(cx,cy){if(!model)return;", "function onTap(cx,cy){if(!model||FT.dead)return;")
rep("function openMenu(cx,cy){if(!model)return;", "function openMenu(cx,cy){if(!model||FT.dead)return;")
# examine says the game's line; menu colours for loot (orange, like 2D ground items)
rep("  for(const p of hits)opts.push(['Examine ',p.name,p.npc?'ye':'cy',()=>chat(p.ex||p.name,'ex')]);",
    "  for(const p of hits)opts.push(['Examine ',p.name,p.npc||p.act==='foe'?'ye':p.act==='take'?'or':'cy',()=>chat(p.ex||p.name,'ex')]);")
# tick, state, frame
rep("  updateInside();\n}\nsetInterval(gameTick,TICK);", "  updateInside();ftTick();\n}\nsetInterval(gameTick,TICK);")
rep("  skAnim(st.act||null);}", "  skAnim(st.act||null);ftState(st);}")
rep("enemiesFrame(dt,now);skFrame(dt,now);", "enemiesFrame(dt,now);skFrame(dt,now);ftFrame(dt,now);")
rep("window.__dbg={SK,", "window.__dbg={FT,SK,")
open(p, 'w', encoding='utf-8').write(s); print('ok')
