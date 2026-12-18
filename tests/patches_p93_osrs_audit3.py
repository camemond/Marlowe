"""p93: OSRS audit, pass 2 (re-check against the research; edge cases).
 1. Walls: melee needs no wall between the two tiles (you and enemies), and enemies no longer step through wall edges
    (their steps only checked blocked tiles, so a chase could cross a walk-in's wall).
 2. Ranged: you walk the path toward the enemy (the tile beside it) and fire from the first tile that is in range with a clear
    line, checked after each tick's step, as OSRS approach interactions do. Before: walked to the nearest tile that was in range,
    which could be off the direct path. Enemies behind the sanctuary wall keep the old rule.
python3 tests/patches_p93_osrs_audit3.py"""
import os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
def rep(p, pairs):
    s = open(p, encoding='utf-8').read()
    for a, b, *k in pairs:
        n = s.count(a); assert n == (k[0] if k else 1), (p, n, a[:90]); s = s.replace(a, b)
    open(p, 'w', encoding='utf-8').write(s)
rep('index.html', [
 ("const orthoAdj=(ax,ay,bx,by)=>Math.abs(ax-bx)+Math.abs(ay-by)===1;",
  "const orthoAdj=(ax,ay,bx,by)=>Math.abs(ax-bx)+Math.abs(ay-by)===1,meleeAdj=(ax,ay,bx,by)=>orthoAdj(ax,ay,bx,by)&&!edgeBlk(ax,ay,bx,by);   /* p93: melee reach: a side tile with no wall between */"),
 # you
 ("ok=rng?inR(player.tx,player.ty):orthoAdj(player.tx,player.ty,n.tx,n.ty);", "ok=rng?inR(player.tx,player.ty):meleeAdj(player.tx,player.ty,n.tx,n.ty);"),
 (" if(!ok){const p=bfsTo(player.tx,player.ty,rng?inR:(x,y)=>orthoAdj(x,y,n.tx,n.ty));if(!p){chat(\"I can't reach that!\");action=null;return;}player.path=p;return;}",
  " if(!ok){let p=n.wall?null:bfsTo(player.tx,player.ty,(x,y)=>meleeAdj(x,y,n.tx,n.ty));if(!p&&rng)p=bfsTo(player.tx,player.ty,inR);   /* p93: ranged walks toward the enemy and fires from the first tile in range */if(!p){chat(\"I can't reach that!\");action=null;return;}player.path=p;return;}"),
 (" if(player.route.length>1&&!player.path.length&&action&&action.type==='fight')guard(()=>fightTick(1));", " if(player.route.length>1&&action&&action.type==='fight')guard(()=>fightTick(1));"),
 # enemies
 ("  if(!orthoAdj(n.tx,n.ty,player.tx,player.ty)&&!n.ybCrew)npcChase(n);   /* p88: step, then swing if that brought it in reach */\n  if(orthoAdj(n.tx,n.ty,player.tx,player.ty)){",
  "  if(!meleeAdj(n.tx,n.ty,player.tx,player.ty)&&!n.ybCrew)npcChase(n);   /* p88: step, then swing if that brought it in reach */\n  if(meleeAdj(n.tx,n.ty,player.tx,player.ty)){"),
 ("function npcChase(n){const sx=Math.sign(player.tx-n.tx),sy=Math.sign(player.ty-n.ty),F=(x,y)=>npcFree(x,y,n,true);let m=null;",
  "function npcChase(n){const sx=Math.sign(player.tx-n.tx),sy=Math.sign(player.ty-n.ty),F=(x,y)=>npcFree(x,y,n,true)&&!edgeBlk(n.tx,n.ty,x,y);   /* p93: not through a wall */let m=null;"),
 ("function npcHome(n){const sx=Math.sign(n.sx-n.tx),sy=Math.sign(n.sy-n.ty),F=(x,y)=>npcFree(x,y,n,true);", "function npcHome(n){const sx=Math.sign(n.sx-n.tx),sy=Math.sign(n.sy-n.ty),F=(x,y)=>npcFree(x,y,n,true)&&!edgeBlk(n.tx,n.ty,x,y);"),
 ("x=n.tx+d[0],y=n.ty+d[1];if(npcFree(x,y,n,false)){n.tx=x;n.ty=y;}}}}", "x=n.tx+d[0],y=n.ty+d[1];if(npcFree(x,y,n,false)&&!edgeBlk(n.tx,n.ty,x,y)){n.tx=x;n.ty=y;}}}}"),
])
print('p93 ok')
