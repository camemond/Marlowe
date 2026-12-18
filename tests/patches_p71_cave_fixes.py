"""p71 (Cam, 18 Dec 2026): Innolugu's cave fixes.
1. Left click on the rock outcrop goes in by the cave mouth (clickObj had no 'go' step since the 2D click was removed in p43,
   so it walked to the rock's north-west corner, round the back).
2. Inside the cave the camera turns, tilts and zooms like outside (middle drag, arrow keys, pinch, wheel).
3. Inside the cave: the destination tile, the hover tile and the hover label (Walk here / Attack Innolugu).
4. The cave is brighter (CAVE_B: sun, the cave's own sky light and the torches scaled up)."""
import sys
G = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
T = sys.argv[2] if len(sys.argv) > 2 else '3d-test/template.html'
def patch(p, reps):
    s = open(p, encoding='utf-8').read()
    for a, b in reps:
        assert s.count(a) == 1, (p, s.count(a), a[:90])
        s = s.replace(a, b)
    open(p, 'w', encoding='utf-8').write(s)
patch(G, [
 (" if(o&&o.kind==='npc'){attackNpc(o);return true;}\n",
  " if(o&&o.kind==='npc'){attackNpc(o);return true;}\n if(o&&o.go){goTo(o);return true;}   /* p71: the cave mouth (and any other go prop) on a 3D left click */\n"),
])
patch(T, [
 # brightness
 ("CH.sunI=sun.intensity;if(d.sc==='cave')sun.intensity=.12;   /* the cave is lit by its torches */",
  "CH.sunI=sun.intensity;if(d.sc==='cave')sun.intensity=.12*CAVE_B.sun;   /* the cave is lit by its torches; p71: brighter (Cam) */\n"
  "  if(d.sc==='cave'&&!st.cb){st.cb=1;for(const L of st.lights)if(L.isHemisphereLight)L.intensity*=CAVE_B.amb;}\n"
  "  if(d.walk){cam.yaw=CHYAW;cam.pitch=.7;cam.dist=CHD;}hovTile.visible=false;"),
 ("const CH=window.__ch={on:false,",
  "const CAVE_B=window.__caveB={sun:8,amb:6,torch:2};   /* Cam picks: A 4,3,1.5  B 8,6,2  C 12,9,2.5 */   /* p71: cave light, times the 15 Dec values */\nconst CH=window.__ch={on:false,"),
 # camera: player-controlled in the cave
 ("  const c=d.cam||{f:1,p:.7,z:1.15},tgt=c.f||!c.pt?",
  "  if(d.walk&&!d.cam){const tg=model.position.clone().add(new THREE.Vector3(0,1,0));CH.ty.lerp(tg,Math.min(1,dt*6));CH.pitch=cam.pitch;CH.dist=cam.dist;   /* p71: turn, tilt, zoom as outside */\n"
  "    camera.position.set(CH.ty.x+Math.sin(cam.yaw)*Math.cos(cam.pitch)*cam.dist,CH.ty.y+Math.sin(cam.pitch)*cam.dist,CH.ty.z+Math.cos(cam.yaw)*Math.cos(cam.pitch)*cam.dist);camera.lookAt(CH.ty);\n"
  "    sun.position.set(CH.ty.x-14,24,CH.ty.z-8);sun.target.position.copy(CH.ty);if(st){st.tick(now/1000,camera,CH.ty);caveLights(st);}\n"
  "    if(marker.visible&&Math.floor(d.x)===CV.mk[0]&&Math.floor(d.y)===CV.mk[1])marker.visible=false;return;}\n"
  "  const c=d.cam||{f:1,p:.7,z:1.15},tgt=c.f||!c.pt?"),
 ("sun.position.set(CH.ty.x-14,24,CH.ty.z-8);sun.target.position.copy(CH.ty);if(st)st.tick(now/1000,camera,CH.ty);}",
  "sun.position.set(CH.ty.x-14,24,CH.ty.z-8);sun.target.position.copy(CH.ty);if(st){st.tick(now/1000,camera,CH.ty);caveLights(st);}}\n"
  "function caveLights(st){if(CH.sc!=='cave')return;for(const L of st.lights)if(L.isPointLight)L.intensity*=CAVE_B.torch;}   /* after the flicker sets them */"),
 # destination tile on a walk click, hidden on attack/leave
 ("const CV={inno:null,mx:null,acts:{},cur:null,atk:0,punch:0,bar:null,fx:[],dead:0};",
  "const CV={inno:null,mx:null,acts:{},cur:null,atk:0,punch:0,bar:null,fx:[],dead:0,mk:[-1,-1]};"),
 ("if(CV.inno&&CV.inno.visible&&!CV.dead&&ray.intersectObject(CV.inno,true).length){caveSend({a:'atk'});return;}\n  const p=new THREE.Vector3();",
  "if(CV.inno&&CV.inno.visible&&!CV.dead&&ray.intersectObject(CV.inno,true).length){marker.visible=false;caveSend({a:'atk'});return;}\n  const p=new THREE.Vector3();"),
 ("if(ty>=28&&tx>=19&&tx<=23){caveSend({a:'leave'});return;}caveSend({a:'walk',x:tx,y:ty});}",
  "if(ty>=28&&tx>=19&&tx<=23){marker.visible=false;caveSend({a:'leave'});return;}if(!caveIn(tx,ty))return;\n"
  "  CV.mk=[tx,ty];marker.position.set((tx+.5)*S+CHOFF.x,.03,(ty+.5)*S+CHOFF.z);marker.visible=true;caveSend({a:'walk',x:tx,y:ty});}\n"
  "/* p71: the cave floor (the game's ellipse, centre 21,16, radii 9.5 x 8.2) and the mouth */\n"
  "const caveIn=(x,y)=>((x+.5-21)/9.5)**2+((y+.5-16)/8.2)**2<=1||y>=24&&y<=29&&x>=19&&x<=23;\n"
  "function caveHover(cx,cy){const el=document.getElementById('hover');mouse.set(cx/innerWidth*2-1,-(cy/innerHeight)*2+1);ray.setFromCamera(mouse,camera);\n"
  "  let t='Walk here';hovTile.visible=false;if(CV.inno&&CV.inno.visible&&!CV.dead&&ray.intersectObject(CV.inno,true).length)t='Attack|Innolugu';\n"
  "  else{const p=new THREE.Vector3();if(ray.ray.intersectPlane(new THREE.Plane(new THREE.Vector3(0,1,0),0),p)){p.sub(CHOFF);const tx=Math.floor(p.x/S),ty=Math.floor(p.z/S);\n"
  "    if(ty>=28&&tx>=19&&tx<=23)t='Leave|Cave exit';else if(caveIn(tx,ty)){hovTile.position.set((tx+.5)*S+CHOFF.x,.035,(ty+.5)*S+CHOFF.z);hovTile.visible=true;}}}\n"
  "  if(t===HOV.k)return;HOV.k=t;el.textContent='';const [v,n]=t.split('|');if(!n){el.textContent=v;return;}const sp=document.createElement('span');sp.className=v==='Attack'?'ye':'cy';sp.textContent=n;el.append(v+' ',sp);}"),
 # hover in the cave
 ("function hoverAt(cx,cy){HOV.x=cx;HOV.y=cy;HOV.in=true;const el=document.getElementById('hover');",
  "function hoverAt(cx,cy){HOV.x=cx;HOV.y=cy;HOV.in=true;if(CH.on&&CH.d&&CH.d.walk&&!CH.d.cam&&model&&!CN.on&&!LK.on){caveHover(cx,cy);return;}const el=document.getElementById('hover');"),
 # leaving: marker and hover tile off
 ("function chEnd(){if(!CH.on)return;CH.on=false;caveEnd();",
  "function chEnd(){if(!CH.on)return;CH.on=false;caveEnd();marker.visible=false;hovTile.visible=false;HOV.k='';"),
])
print('p71 ok')
