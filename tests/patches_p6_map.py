"""Code review batch 6: map code cleanup. Run: python3 -I p6_map.py index.html
- remove 11 functions nothing calls (curved-street drawing left over from the hill merge, old sparkle/glint/glow
  effects, an old hover ring, gear comparison popup, setBag, an empty setMark, valueMsg)
- bfsTo and findPath share one neighbour step (passable, no corner cutting, walls) instead of two copies"""
import sys
P = sys.argv[1]
s = open(P, encoding='utf-8').read()
def body(name):
    i = s.index('function ' + name + '('); k = s.index('{', i); d = 0
    for j in range(k, len(s)):
        if s[j] == '{': d += 1
        elif s[j] == '}':
            d -= 1
            if d == 0: return s[i:j + 1]
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (n, old[:120]); s = s.replace(old, new)
import re
for n in ['cdist', 'drawCurve', 'crvPath', 'gearCmpOpen', 'glint', 'groundGlow', 'hoverRing', 'richDetail', 'setBag', 'setMark', 'sparkle', 'valueMsg']:
    b = body(n)
    others = len(re.findall(r'\b' + n + r'\b', s.replace(b, '')))
    # crvPath is only used by drawCurve and cdist
    assert others == 0 or (n == 'crvPath'), (n, others)
    rep(b, '')

# one neighbour step for both breadth-first searches
STEP = """/* One step of the tile search used by bfsTo and findPath: calls f(index,x,y) for each open neighbour
   (in DIRS order), skipping blocked tiles, diagonal corner cuts and walls. */
function bfsNeighbours(c,BK,f){const cx=c%N-XO,cy=(c/N)|0;for(const[dx,dy]of DIRS){const nx=cx+dx,ny=cy+dy;if(nx<XL||ny<0||nx>=XR||ny>=N)continue;const ni=ny*N+XO+nx;if(BK[ni])continue;if(dx&&dy&&(BK[cy*N+XO+nx]||BK[ny*N+XO+cx]))continue;if(edgeBlk(cx,cy,nx,ny))continue;if(f(ni,nx,ny))return true;}return false;}
"""
rep("function bfsTo(sx,sy,goal){", STEP + "function bfsTo(sx,sy,goal){")
rep(" for(let h=0;h<q.length;h++){const c=q[h],cx=c%N-XO,cy=(c/N)|0;for(const[dx,dy]of DIRS){const nx=cx+dx,ny=cy+dy;if(nx<XL||ny<0||nx>=XR||ny>=N)continue;const ni=ny*N+XO+nx;if(prev[ni]!==-2||BK[ni])continue;if(dx&&dy&&(BK[cy*N+XO+nx]||BK[ny*N+XO+cx]))continue;if(edgeBlk(cx,cy,nx,ny))continue;prev[ni]=c;\n  if(goal(nx,ny)){const path=[];for(let k=ni;k!==s0;k=prev[k])path.push([k%N-XO,(k/N)|0]);return path.reverse();}q.push(ni);}}return null;}",
    " let hit=-1;for(let h=0;h<q.length&&hit<0;h++){const c=q[h];bfsNeighbours(c,BK,(ni,nx,ny)=>{if(prev[ni]!==-2)return false;prev[ni]=c;if(goal(nx,ny)){hit=ni;return true;}q.push(ni);return false;});}\n if(hit<0)return null;const path=[];for(let k=hit;k!==s0;k=prev[k])path.push([k%N-XO,(k/N)|0]);return path.reverse();}")
rep(" for(let h=0;h<q.length;h++){const c=q[h],cx=c%N-XO,cy=(c/N)|0;for(const[dx,dy]of DIRS){const nx=cx+dx,ny=cy+dy;if(nx<XL||ny<0||nx>=XR||ny>=N)continue;const ni=ny*N+XO+nx;if(dist[ni]>=0||BK[ni])continue;if(dx&&dy&&(BK[cy*N+XO+nx]||BK[ny*N+XO+cx]))continue;if(edgeBlk(cx,cy,nx,ny))continue;dist[ni]=dist[c]+1;prev[ni]=c;q.push(ni);}}",
    " for(let h=0;h<q.length;h++){const c=q[h];bfsNeighbours(c,BK,ni=>{if(dist[ni]>=0)return false;dist[ni]=dist[c]+1;prev[ni]=c;q.push(ni);return false;});}")
open(P, 'w', encoding='utf-8').write(s); print('patched')
