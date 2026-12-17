"""Smaller cars and bigger parking spots in the game's own map (17 Dec 2026, Cam: "Put it in the game").
Every parked car and wreck now stands on its whole footprint (2 wide x 3 long, the hatchback 3 long on Main Street, the Old Sable
Road wrecks 3 long), so the game and the 3D view agree on where each car is. The Kwik Stop back lot grows 4 tiles south
(x 24-29, y 39-42) and its two cars move to the new south row; the cone moves one tile west. The cruiser's road rules go back to
the pre-17-Dec values (the 3D cars are smaller again: 3.4 m cars, 3.6 m cruiser), and it steers round a parked car's middle.
  python3 tests/patches_p34_cars_lots_game.py index.html"""
import sys
def rep(s, a, b):
    assert s.count(a) == 1, (s.count(a), a[:90]); return s.replace(a, b)
f = sys.argv[1]; s = open(f).read()
s = rep(s, "prop('car',24,37,{y2:38});prop('car',-6,35,{x2:-5,", "fillT(24,39,29,42,LOT);prop('car',24,40,{x2:25,y2:42});prop('car',-6,34,{x2:-4,y2:35,")
s = rep(s, "prop('blocks',-3,39,{y2:40});", "prop('blocks',-3,38,{x2:-2,y2:40});")
s = rep(s, "prop('blocks',28,37,{y2:38});", "prop('blocks',28,40,{x2:29,y2:42});")
s = rep(s, "prop('qcar',26,33,{y2:34,", "prop('qcar',26,33,{x2:27,y2:35,")
s = rep(s, "prop('hatch',4,24,{x2:5});", "prop('hatch',4,24,{x2:6});")
s = rep(s, "prop('cone',26,35", "prop('cone',25,35")
s = rep(s, "for(const[x,y,col,side,hood]of CAR){if(tile[y*N+XO+x]!==OLDRD||tile[y*N+XO+x+1]!==OLDRD)continue;prop('wreck',x,y,{x2:x+1,",
           "for(const[x,y,col,side,hood]of CAR){if(tile[y*N+XO+x]!==OLDRD||tile[y*N+XO+x+1]!==OLDRD)continue;prop('wreck',x,y,{x2:block[y*N+XO+x+2]?x+1:x+2,")
s = rep(s, "function offOK(s,o){const nx=-s.hy,ny=s.hx;for(const e of[-.75,.75])for(const a of[-1.8,0,1.8]){",
           "function offOK(s,o){const nx=-s.hy,ny=s.hx;for(const e of[-.56,.56])for(const a of[-1,0,1]){")
s = rep(s, "const COP_V=2.1,COP_CAR=new Set(['car','qcar','hatch','blocks','wreck']);   /* 17 Dec 2026: the 3D cruiser and parked cars are real size (4.6 x 1.8 m), so it gives you and parked cars more room */",
           "const COP_V=2.1,COP_CAR=new Set(['car','qcar','hatch','blocks','wreck']);   /* p34: the 3D cars are 3.4 m and the cruiser 3.6 m on 5-tile streets again, so the pre-17-Dec room is back; a parked car is avoided round its middle */")
s = rep(s, "map(o=>[o.x1+.5,o.y1+.5,COP_CAR.has(o.type)?1.45:.95,0])", "map(o=>[(o.x1+(o.x2??o.x1)+1)/2,(o.y1+(o.y2??o.y1)+1)/2,.95,0])")
s = rep(s, "for(const[ox,oy,r,pl]of[[player.x,player.y,1.45,1]].concat(cop.obs)){const rx=ox-s.x,ry=oy-s.y,al=rx*s.hx+ry*s.hy,lat=rx*nx+ry*ny;if(al>-1.3&&al<6&&(Math.abs(lat-cop.off)<r+.3||(cop.side&&Math.abs(lat-cop.off)<r+.6))",
           "for(const[ox,oy,r,pl]of[[player.x,player.y,1.15,1]].concat(cop.obs)){const rx=ox-s.x,ry=oy-s.y,al=rx*s.hx+ry*s.hy,lat=rx*nx+ry*ny;if(al>-1.3&&al<6&&(Math.abs(lat-cop.off)<r+.05||(cop.side&&Math.abs(lat-cop.off)<r+.4))")
s = rep(s, "if(hit){const L=hit.lat-hit.r-.4,Rr=hit.lat+hit.r+.4,", "if(hit){const L=hit.lat-hit.r-.15,Rr=hit.lat+hit.r+.15,")
open(f, 'w').write(s); print('ok')
