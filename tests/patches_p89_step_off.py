"""p89: an enemy you are standing on steps off you (Cam: "attacking an enemy underneath you feels weird"). Before, a 1x1 enemy
with you on its tile had no direction to chase in, so it stood there, unable to bite, until you stepped off. Now, as in OSRS,
it steps to a random open tile beside it (west, east, south or north) and, from p88, can bite on that same tick.
(Checked first: enemies already turn to face you as you move round them, k3d_face_test.)
python3 tests/patches_p89_step_off.py"""
import os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
def rep(p, pairs):
    s = open(p, encoding='utf-8').read()
    for a, b in pairs:
        n = s.count(a); assert n == 1, (p, n, a[:90]); s = s.replace(a, b)
    open(p, 'w', encoding='utf-8').write(s)
rep('index.html', [
 ("function npcChase(n){const sx=Math.sign(player.tx-n.tx),sy=Math.sign(player.ty-n.ty),F=(x,y)=>npcFree(x,y,n,true);let m=null;",
  "function npcChase(n){const sx=Math.sign(player.tx-n.tx),sy=Math.sign(player.ty-n.ty),F=(x,y)=>npcFree(x,y,n,true);let m=null;\n"
  " if(!sx&&!sy){const o=DIRS.slice(0,4).filter(([dx,dy])=>F(n.tx+dx,n.ty+dy));if(o.length){const d=o[Math.floor(Math.random()*o.length)];n.tx+=d[0];n.ty+=d[1];}return;}   /* p89: you're on its tile: it steps off, as in OSRS */\n"),
])
print('p89 ok')
