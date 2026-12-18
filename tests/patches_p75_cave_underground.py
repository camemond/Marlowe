"""p75 (Cam, 18 Dec 2026): Innolugu's cave becomes its own underground area, OSRS-style, not a story room.
Cam: "the cave should not be a story room", "can we treat it like osrs treats caves and put them on a lower level?", "Go with A"
(A: its own underground part of the map, off to the side, like OSRS dungeons).

Before: the cave was drawn and walked by the story-room code (chFrame, made for the church sits), on top of the normal
3D player code. Two turners fought over the model every frame (you kept facing the way you came in), the page never sent
its camera heading or position (compass and minimap stood still, the old 2D angle), the minimap and the fight follow walked
a hidden town player with cave positions, and loot on the cave floor never reached the 3D view.

Now: the cave's tiles are part of the page's own walking grid, a region UGY (200) tiles south of the town (cave tile x,y =
page tile x, y+UGY; far beyond the camera's 110 m, so the town is never drawn behind it). You walk, run and turn with the
normal player code, the camera, compass, minimap, click marker, hover tile and fight follow all work as outside.
Game: the cave is no longer a chapter (k3dChapOK); the page's position counts there (k3dPos); Innolugu's side (foe, boss,
hits, fade) goes in marlowe3dUG every 50 ms; minimap and compass turn with the 3D camera in the cave; cave loot shows and
can be taken. Also: story rooms no longer fight the frame loop over which way the model faces (church, forge)."""
import sys
G = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
T = sys.argv[2] if len(sys.argv) > 2 else '3d-test/template.html'
def patch(p, reps):
    s = open(p, encoding='utf-8').read()
    for a, b in reps:
        assert s.count(a) == 1, (p, s.count(a), a[:100])
        s = s.replace(a, b)
    open(p, 'w', encoding='utf-8').write(s)
def cut(p, start, end, new):
    """replace everything from start up to (not including) end"""
    s = open(p, encoding='utf-8').read()
    assert s.count(start) == 1 and s.count(end) == 1, (p, start[:60], end[:60])
    i, j = s.index(start), s.index(end)
    assert i < j
    s = s[:i] + new + s[j:]
    open(p, 'w', encoding='utf-8').write(s)

# ------------------------------------------------------------------ the game
patch(G, [
 # the cave is not a story room
 ("||scene==='forge'||scene==='cave';}", "||scene==='forge';}   /* p75: the cave is an underground area of the 3D map */"),
 ("const two=!k3dChapOK()&&!k3dCineOK()&&(scene!=='world'||",
  "const two=!k3dChapOK()&&!k3dCineOK()&&(scene!=='world'&&scene!=='cave'||"),
 # the page's position counts in the cave too
 ("if(k3dDrive||LK||action||player.dieT||chap||scene!=='world'||!Array.isArray(d.pos))return;",
  "if(k3dDrive||LK||action||player.dieT||chap||(scene!=='world'&&scene!=='cave')||!Array.isArray(d.pos))return;"),
 (" if(scene!=='world'){setScene('world');instOut=null;}player.fl=0;player.tx=x;player.ty=y;player.x=x+.5;player.y=y+.5;player.route=[[player.x,player.y]];player.path=[];interact=null;try{wiUpdate();}catch(e){}return true;}",
  " if(scene!=='world'&&scene!=='cave'){setScene('world');instOut=null;}player.fl=0;player.tx=x;player.ty=y;player.x=x+.5;player.y=y+.5;player.route=[[player.x,player.y]];player.path=[];interact=null;try{wiUpdate();}catch(e){}return true;}   /* p75: in the cave you stay in the cave */"),
 # cave loot shows in 3D and can be taken
 ("function k3dTake(d){", "const k3dSc=()=>scene==='cave'?'cave':'world';   /* p75: the ground items the 3D view shows: the town's, or the cave's while you are in it */\nfunction k3dTake(d){"),
 ("q.x===(d.x|0)&&q.y===(d.y|0)&&(q.sc||'world')==='world');", "q.x===(d.x|0)&&q.y===(d.y|0)&&(q.sc||'world')===k3dSc());"),
 ("for(const g of ground){if((g.sc||'world')!=='world'||!ITEMS[g.id])continue;", "for(const g of ground){if((g.sc||'world')!==k3dSc()||!ITEMS[g.id])continue;"),
 # Innolugu's examine for the cave menu
 ("n.dead?Math.round(now-n.dying):0]:null,me:", "n.dead?Math.round(now-n.dying):0,n.ex]:null,me:"),
 # leaving: the game walks you to the mouth and the page follows
 ("if(d.a==='leave'){const o=objs.find(q=>q.type==='cavex');if(o)goTo(o);}",
  "if(d.a==='leave'){const o=objs.find(q=>q.type==='cavex');if(o){goTo(o);k3dDrive=true;}}   /* p75: the page follows the walk out */"),
 # Innolugu's side of the cave, every 50 ms
 ("setInterval(()=>{const w=document.getElementById('k3dw');if(!w)return;const two=",
  "/* p75: the cave is an underground area of the 3D map (OSRS-style); Innolugu's side of it (foe, boss, hits, fade) goes here */\n"
  "let k3dUGWas=false;setInterval(()=>{const f=document.querySelector('#k3dw iframe');if(!f||!f.contentWindow){k3dUGWas=false;return;}const ok=scene==='cave';if(!ok&&!k3dUGWas)return;\n"
  " try{f.contentWindow.postMessage({marlowe3dUG:ok?Object.assign(k3dCave(),{fade:fadeA}):null},'*');}catch(e){}k3dUGWas=ok;},50);\n"
  "setInterval(()=>{const w=document.getElementById('k3dw');if(!w)return;const two="),
 # minimap and compass turn with the 3D camera in the cave
 ("K3V={yaw:+v.yaw,x:+v.x,y:+v.y};", "K3V={yaw:+v.yaw,x:+v.x,y:+v.y,ug:v.ug?1:0};"),
 ("const k3dMini=()=>!!(K3V&&scene==='world'&&!chap&&document.getElementById('k3dw'));",
  "const k3dMini=()=>!!(K3V&&!chap&&document.getElementById('k3dw')&&(scene==='world'&&!K3V.ug||scene==='cave'&&K3V.ug));   /* p75: and underground in the cave */"),
 ("const k3m=k3dMini();if(k3m&&!mc3)buildMc3();const ox=k3m?mc3o[0]:-XO,oy=k3m?mc3o[1]:0;",
  "const k3m=k3dMini(),k3w=k3m&&scene==='world';if(k3w&&!mc3)buildMc3();const ox=k3w?mc3o[0]:-XO,oy=k3w?mc3o[1]:0;   /* p75: the wide streets are the town's only */"),
 ("mctx.drawImage(k3m?mc3:mc,0,0);", "mctx.drawImage(k3w?mc3:mc,0,0);"),
 ("const toM=(x,y)=>{if(k3m)[x,y]=k3wT(x,y);", "const toM=(x,y)=>{if(k3w)[x,y]=k3wT(x,y);"),
])

# ------------------------------------------------------------------ the 3D page
patch(T, [
 # cave positions: page tile (x, y+UGY) while the game says you are in the cave
 ("const K3T=(()=>{",
  "/* p75 (Cam, 18 Dec 2026: \"treat it like osrs treats caves and put them on a lower level\"): underground areas are part of the page's\n"
  "   own map, OSRS-style: a region UGY tiles south of the town, walked with the same player, camera, compass and minimap. The cave's\n"
  "   game tile (x, y) is page tile (x, y+UGY); UGA: the game says you are in the cave (marlowe3dState.scn). */\n"
  "const UGY=200;let UGA=false;\n"
  "const K3T=(()=>{"),
 ("  return {tX:x=>off(Math.floor(x),C)+(x-Math.floor(x)),tY:y=>off(Math.floor(y),R)+(y-Math.floor(y)),iX:X=>inv(Math.floor(X),C)+(X-Math.floor(X)),iY:Y=>inv(Math.floor(Y),R)+(Y-Math.floor(Y)),",
  "  return {tX:x=>UGA?x:off(Math.floor(x),C)+(x-Math.floor(x)),tY:y=>UGA?y+UGY:off(Math.floor(y),R)+(y-Math.floor(y)),iX:X=>UGA?X:inv(Math.floor(X),C)+(X-Math.floor(X)),iY:Y=>UGA?Y-UGY:inv(Math.floor(Y),R)+(Y-Math.floor(Y)),"),
 ("  const s=d.marlowe3dState;if(s){if(s.act&&s.act.at)",
  "  const s=d.marlowe3dState;if(s&&typeof s.scn==='string')UGA=s.scn==='cave';if(s){if(s.act&&s.act.at)"),
 # the underground grid
 ("const inMap=(x,y)=>x>=MX0&&y>=MY0&&x<MX0+MW&&y<MY0+MH;\nconst tileAt=(x,y)=> inMap(x,y)? MAP.tiles[y-MY0][x-MX0] : -1;",
  "const inW=(x,y)=>x>=MX0&&y>=MY0&&x<MX0+MW&&y<MY0+MH;   /* the town */\n"
  "/* p75: the cave, underground: its own walking grid from the cave set's blocking (scenes.json), drawn by sets.js */\n"
  "const UGD=SETS_DATA.cave,UGR={x0:UGD.X0,y0:UGD.Y0+UGY,w:UGD.tiles[0].length,h:UGD.tiles.length},UGT=99;\n"
  "const inUG=(x,y)=>x>=UGR.x0&&y>=UGR.y0&&x<UGR.x0+UGR.w&&y<UGR.y0+UGR.h;\n"
  "const UGB=new Uint8Array(UGR.w*UGR.h);for(let j=0;j<UGR.h;j++)for(let i=0;i<UGR.w;i++)UGB[j*UGR.w+i]=UGD.block[j][i]==='#'?1:0;\n"
  "for(const [x,y] of [[28,12],[28,13],[29,12],[29,13]])UGB[(y+UGY-UGR.y0)*UGR.w+x-UGR.x0]=1;   /* p73: Innolugu's server rack (the game blocks the same tiles) */\n"
  "const inMap=(x,y)=>inW(x,y)||inUG(x,y);\n"
  "const tileAt=(x,y)=> inW(x,y)? MAP.tiles[y-MY0][x-MX0] : inUG(x,y)?UGT:-1;"),
 ("const H={[ROAD]:0,", "const H={[UGT]:0,[ROAD]:0,"),
 ("const isBlk=(x,y,f=0)=>!inMap(x,y)||(f?BLK1:BLK)[(y-MY0)*MW+x-MX0]===1;\nconst setBlk=(x,y,v,f=0)=>{if(inMap(x,y))(f?BLK1:BLK)[(y-MY0)*MW+x-MX0]=v;};",
  "const isBlk=(x,y,f=0)=>inUG(x,y)?(!!f||UGB[(y-UGR.y0)*UGR.w+x-UGR.x0]===1):!inW(x,y)||(f?BLK1:BLK)[(y-MY0)*MW+x-MX0]===1;\nconst setBlk=(x,y,v,f=0)=>{if(inW(x,y))(f?BLK1:BLK)[(y-MY0)*MW+x-MX0]=v;};"),
 ("  const A=MW*MH,key=(x,y,f)=>f*A+(y-MY0)*MW+(x-MX0);",
  "  const ug=inUG(sx,sy),GX=ug?UGR.x0:MX0,GY=ug?UGR.y0:MY0,GW=ug?UGR.w:MW,GH=ug?UGR.h:MH,inG=ug?inUG:inW;   /* p75: the town or the cave, never across */\n"
  "  const A=GW*GH,key=(x,y,f)=>f*A+(y-GY)*GW+(x-GX);"),
 ("const nx=x+dx,ny=y+dy;if(!inMap(nx,ny))continue;const k=key(nx,ny,f);", "const nx=x+dx,ny=y+dy;if(!inG(nx,ny))continue;const k=key(nx,ny,f);"),
 ("    for(const L of LINKS)for(const [a,b] of", "    if(!ug)for(const L of LINKS)for(const [a,b] of"),
 ("path.push([r%MW+MX0,Math.floor(r/MW)+MY0,f]);", "path.push([r%GW+GX,Math.floor(r/GW)+GY,f]);"),
 # where the cave is drawn
 ("const CHOFF=new THREE.Vector3(0,0,420),CHYAW=Math.PI/4,CHD=11;",
  "const CHOFF=new THREE.Vector3(0,0,420),CHYAW=Math.PI/4,CHD=11;\n"
  "const UGOFF=new THREE.Vector3(0,0,UGY*S),UG=window.__k3dug={on:false,d:null,st:null,bg:null,fog:null,sunI:0};   /* p75: the cave set sits on its underground tiles */"),
 ("o.position.set(RACK_AT.x*S,0,RACK_AT.y*S).add(CHOFF);", "o.position.set(RACK_AT.x*S,0,RACK_AT.y*S).add(UGOFF);"),
 ("    o.visible=!!(CH.on&&CH.d&&CH.d.walk);scene.add(o);CV.rack=o;", "    o.visible=UG.on;scene.add(o);CV.rack=o;"),
 # Innolugu: from marlowe3dUG; your punches, death and splats come from the fight state like outside
 ("function caveFrame(dt,now){const d=CH.d,f=d.foe;", "function caveFrame(dt,now){const d=UG.d;if(!d)return;const f=d.foe;"),
 ("CV.inno.position.set((f[0]+.5)*S,0,(f[1]+.5)*S).add(CHOFF);", "CV.inno.position.set((f[0]+.5)*S,0,(f[1]+.5)*S).add(UGOFF);"),
 ("const g=new THREE.Vector3((f[0]+.5)*S,0,(f[1]+.5)*S).add(CHOFF),v=g.clone()", "const g=new THREE.Vector3((f[0]+.5)*S,0,(f[1]+.5)*S).add(UGOFF),v=g.clone()"),
 ("  if(d.me&&d.me[2]!==CV.punch){CV.punch=d.me[2];if(!doing&&!d.me[3]){doAct('punch');if(I&&!CV.dead)model.rotation.y=Math.atan2(I.position.x-model.position.x,I.position.z-model.position.z);}}\n"
  "  if(d.me&&d.me[3]&&!CV.pd){CV.pd=1;doAct('die');}else if(d.me&&!d.me[3])CV.pd=0;\n"
  "  for(const h of d.hits||[]){const who=h[0]==='p'?model:I;if(who)cvSplat(who,h[1],h[2]);}d.hits=[];",
  "  if(d.me&&d.me[2]!==CV.punch){CV.punch=d.me[2];if(I&&!CV.dead&&!d.me[3])player.face=Math.atan2(I.position.x-model.position.x,I.position.z-model.position.z);}   /* p75: face him; the swing, your death and your splats come from the fight state (ftEvents), as outside */\n"
  "  for(const h of d.hits||[])if(h[0]==='f'&&I)cvSplat(I,h[1],h[2]);d.hits=[];"),
 ("function caveEnd(){",
  "/* p75: going down and coming up (the game's scene, marlowe3dState.scn) */\n"
  "function ugEnter(){if(UG.on)return;UG.on=true;let st=UG.st;\n"
  "  if(!st){st=UG.st=buildSet(THREE,'cave',SETS_DATA.cave,'lo',{cut:true});st.group.position.copy(UGOFF);scene.add(st.group);for(const L of st.lights)if(L.isHemisphereLight)L.intensity*=CAVE_B.amb;}\n"
  "  st.group.visible=true;UG.sunI=sun.intensity;sun.intensity=.12*CAVE_B.sun;UG.bg=scene.background;UG.fog=scene.fog;scene.background=col('#17140f');scene.fog=null;hovTile.visible=false;HOV.k='';}\n"
  "function ugLeave(){if(!UG.on)return;UG.on=false;caveEnd();if(UG.st)UG.st.group.visible=false;sun.intensity=UG.sunI;scene.background=UG.bg;scene.fog=UG.fog;hovTile.visible=false;marker.visible=false;HOV.k='';}\n"
  "function ugFrame(dt,now){const st=UG.st;if(st){st.tick(now/1000,camera,cam.ty);for(const L of st.lights)if(L.isPointLight)L.intensity*=CAVE_B.torch;}caveFrame(dt,now);}\n"
  "addEventListener('message',e=>{const d=e.data||{};if(!('marlowe3dUG' in d))return;const u=d.marlowe3dUG;UG.d=u||null;if(!CH.on)chFadeEl.style.opacity=u?Math.max(0,Math.min(1,+u.fade||0)):0;});\n"
  "UG.t={ugWalk:(x,y)=>ugWalk(x,y),ugTap:(x,y)=>ugTap(x,y),ugHover:(x,y)=>ugHover(x,y),caveSend:m=>caveSend(m),ftTake:q=>ftTake(q),get FT(){return FT;},get CV(){return CV;}};   /* test hook (tests/k3d_ug_test.py) */\n"
  "function caveEnd(){"),
 # clicks, hover and the menu in the cave
 ("function onTap(...a){if(CN.on||LK.on)return;if(CH.on){if(CH.d&&CH.d.walk)chTap(...a);return;}", "function onTap(...a){if(CN.on||LK.on)return;if(UG.on&&!CH.on){ugTap(...a);return;}if(CH.on)return;"),
 ("function openMenu(...a){if(CH.on||CN.on||LK.on)return;return openMenu0(...a);}", "function openMenu(...a){if(CH.on||CN.on||LK.on)return;if(UG.on)return ugMenu(...a);return openMenu0(...a);}"),
 ("  opts.push(['Cancel','','',()=>{}]);\n  menuEl.textContent='';",
  "  opts.push(['Cancel','','',()=>{}]);showMenu(cx,cy,opts);}\nfunction showMenu(cx,cy,opts){   /* p75: shared with the cave's menu */\n  menuEl.textContent='';"),
 ("function hoverAt(cx,cy){HOV.x=cx;HOV.y=cy;HOV.in=true;if(CH.on&&CH.d&&CH.d.walk&&!CH.d.cam&&model&&!CN.on&&!LK.on){caveHover(cx,cy);return;}", "function hoverAt(cx,cy){HOV.x=cx;HOV.y=cy;HOV.in=true;if(UG.on&&!CH.on&&model&&!CN.on&&!LK.on){ugHover(cx,cy);return;}"),
 # minimap clicks in the cave come in cave tiles
 ("if(model&&!FT.dead){player.target=null;walkTo(w.x|0,w.y|0);}", "if(model&&!FT.dead){player.target=null;walkTo(w.x|0,(w.y|0)+(UG.on?UGY:0));}"),
 # the scene change
 ("if(was!=='world'&&scn==='world'&&st.me)tp(st.me[0],st.me[1]);}}",
  "if(scn==='cave'){ugEnter();if(st.me)tp(st.me[0],st.me[1]);}else if(was==='cave')ugLeave();   /* p75 */\n    if(was!=='world'&&scn==='world'&&st.me)tp(st.me[0],st.me[1]);}}"),
 # one turner: story rooms turn the model themselves
 ("    let dr=player.face-model.rotation.y;dr=Math.atan2(Math.sin(dr),Math.cos(dr));model.rotation.y+=dr*Math.min(1,dt*14);",
  "    if(!CH.on){let dr=player.face-model.rotation.y;dr=Math.atan2(Math.sin(dr),Math.cos(dr));model.rotation.y+=dr*Math.min(1,dt*14);}   /* p75: story rooms turn the model themselves (two turners fought) */"),
 ("if(CH.on)chFrame(dt,now);else styFrame(dt);renderer.render(scene,camera);", "if(CH.on)chFrame(dt,now);else{styFrame(dt);if(UG.on)ugFrame(dt,now);}renderer.render(scene,camera);"),
 # the compass and minimap: heading and position underground too
 ("x=model.position.x/S,y=model.position.z/S;\n    if(Math.abs(yaw-VIEWP.yaw)>.002||Math.abs(x-VIEWP.x)>.01||Math.abs(y-VIEWP.y)>.01){VIEWP.t=now;VIEWP.yaw=yaw;VIEWP.x=x;VIEWP.y=y;skPost({marlowe3dView:{yaw,x,y}});}}",
  "x=model.position.x/S,ug=UG.on?1:0,y=model.position.z/S-(ug?UGY:0);   /* p75: in the cave, its own tiles */\n    if(Math.abs(yaw-VIEWP.yaw)>.002||Math.abs(x-VIEWP.x)>.01||Math.abs(y-VIEWP.y)>.01||ug!==VIEWP.ug){VIEWP.t=now;VIEWP.yaw=yaw;VIEWP.x=x;VIEWP.y=y;VIEWP.ug=ug;skPost({marlowe3dView:{yaw,x,y,ug}});}}"),
])

# the old cave clicks and hover (story-room version) -> the underground versions
cut(T, "function chTap(cx,cy){", "function cvPlay(n,once){",
 "/* p75: in the cave the page walks you itself (findPath on the underground grid); a click on Innolugu attacks, the mouth leaves */\n"
 "function ugTile(cx,cy){mouse.set(cx/innerWidth*2-1,-(cy/innerHeight)*2+1);ray.setFromCamera(mouse,camera);const p=new THREE.Vector3();\n"
 "  if(!ray.ray.intersectPlane(new THREE.Plane(new THREE.Vector3(0,1,0),0),p))return null;p.sub(UGOFF);return [Math.floor(p.x/S),Math.floor(p.z/S)];}\n"
 "const ugInno=()=>!!(CV.inno&&CV.inno.visible&&!CV.dead&&ray.intersectObject(CV.inno,true).length);   /* after ugTile has aimed the ray */\n"
 "const ugExit=(x,y)=>y>=28&&x>=19&&x<=23;\n"
 "const ugLoot=()=>{for(const g of FT.gnd.values())if(ray.ray.intersectsBox(g.q.box))return g.q;return null;};   /* loot on the cave floor */\n"
 "function ugWalk(x,y){player.target=null;skPost({marlowe3dWalked:1});walkTo(x,y+UGY);}\n"
 "function ugTap(cx,cy){if(!model||FT.dead)return;const t=ugTile(cx,cy);\n"
 "  if(ugInno()){marker.visible=false;caveSend({a:'atk'});return;}const lq=ugLoot();if(lq){ftTake(lq);return;}if(!t)return;\n"
 "  if(ugExit(t[0],t[1])){marker.visible=false;caveSend({a:'leave'});return;}ugWalk(t[0],t[1]);}\n"
 "function ugHover(cx,cy){const el=document.getElementById('hover'),t=ugTile(cx,cy);let v='Walk here';hovTile.visible=false;\n"
 "  const lq=ugInno()?null:ugLoot();if(!lq&&ugInno())v='Attack|Innolugu';else if(lq)v='Take|'+lq.name;else if(t){if(ugExit(t[0],t[1]))v='Leave|Cave exit';else if(!isBlk(t[0],t[1]+UGY)){hovTile.position.set((t[0]+.5)*S,.035,(t[1]+UGY+.5)*S);hovTile.visible=true;}}\n"
 "  if(v===HOV.k)return;HOV.k=v;el.textContent='';const [a,n]=v.split('|');if(!n){el.textContent=a;return;}const sp=document.createElement('span');sp.className=a==='Attack'?'ye':a==='Take'?'or':'cy';sp.textContent=n;el.append(a+' ',sp);}\n"
 "function ugMenu(cx,cy){if(!model||FT.dead)return;closeMenu();const t=ugTile(cx,cy),inno=ugInno(),ex=t&&ugExit(t[0],t[1]),f=UG.d&&UG.d.foe,opts=[];\n"
 "  if(inno)opts.push(['Attack ','Innolugu','ye',()=>caveSend({a:'atk'})]);\n"
 "  const lq=ugLoot();if(lq)opts.push(['Take ',lq.name,'or',()=>ftTake(lq)]);\n"
 "  if(ex)opts.push(['Leave ','Cave exit','cy',()=>caveSend({a:'leave'})]);\n"
 "  if(t)opts.push(['Walk here','','',()=>ugWalk(t[0],t[1])]);\n"
 "  if(inno)opts.push(['Examine ','Innolugu','ye',()=>chat((f&&f[8])||'Innolugu.','ex')]);\n"
 "  if(ex)opts.push(['Examine ','Cave exit','cy',()=>chat('Daylight, back the way you came.','ex')]);\n"
 "  opts.push(['Cancel','','',()=>{}]);showMenu(cx,cy,opts);}\n")
print('p75 applied')
