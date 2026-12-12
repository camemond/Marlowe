"""3D: a wall that runs straight across a door (the Bait & Tackle shack's north wall) gets a gap at the door,
like every other walk-in (12 Dec 2026). Run: python3 -I patch_door.py 3d-test/template.html"""
import sys
p=sys.argv[1];s=open(p,encoding='utf-8').read()
a="const TICK = 600;                   // ms, same game tick as Marlowe\n"
assert s.count(a)==1
b=a+r'''/* doors cut their wall: a wall segment drawn across a door (Bait & Tackle's shack walls are whole sides in 2D) is split
   so the door tile is open in the mesh and in walking, the same as the other walk-ins (12 Dec 2026) */
for(const dr of MAP.doors){const horiz=Math.abs(dr.y-Math.round(dr.y))>1e-6;const L=horiz?Math.round(dr.y):Math.round(dr.x),t=Math.floor(horiz?dr.x:dr.y);
  for(let i=0;i<MAP.walls.length;i++){const [a,b,c,d]=MAP.walls[i].seg;if(horiz?(b!==d||b!==L):(a!==c||a!==L))continue;
    const lo=Math.min(horiz?a:b,horiz?c:d),hi=Math.max(horiz?a:b,horiz?c:d);if(t<lo||t>=hi)continue;
    const part=(u,v)=>({seg:horiz?[u,L,v,L]:[L,u,L,v]});const keep=[];if(t>lo)keep.push(part(lo,t));if(t+1<hi)keep.push(part(t+1,hi));
    MAP.walls.splice(i,1,...keep);break;}}
'''
s=s.replace(a,b);open(p,'w',encoding='utf-8').write(s);print('ok')
