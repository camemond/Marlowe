"""p77: remove the story-room cave code left over after p75/p76 (Cam: "Do step 3").
The cave now runs as an underground area; chStart/chFrame never see sc 'cave' and the
game no longer sends walk/foe/me/hits. No behaviour change."""
import sys,pathlib
R=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else '.')
def rep(p,pairs):
    f=R/p;s=f.read_text(encoding='utf-8')
    for a,b in pairs:
        n=s.count(a);assert n==1,(p,n,a[:80]);s=s.replace(a,b)
    f.write_text(s,encoding='utf-8')
rep('3d-test/template.html',[
("CH.sunI=sun.intensity;if(d.sc==='cave')sun.intensity=.12*CAVE_B.sun;   /* the cave is lit by its torches; p71: brighter (Cam) */\n  if(d.sc==='cave'&&!st.cb){st.cb=1;for(const L of st.lights)if(L.isHemisphereLight)L.intensity*=CAVE_B.amb;}\n  if(d.walk){cam.yaw=CHYAW;cam.pitch=.7;cam.dist=CHD;}hovTile.visible=false;",
 "CH.sunI=sun.intensity;hovTile.visible=false;"),
("if(CH.rmix)CH.rmix.update(dt);if(d.walk)caveFrame(dt,now);\n","if(CH.rmix)CH.rmix.update(dt);\n"),
("""  if(d.walk&&!d.cam){const tg=model.position.clone().add(new THREE.Vector3(0,1,0));CH.ty.lerp(tg,Math.min(1,dt*6));CH.pitch=cam.pitch;CH.dist=cam.dist;   /* p71: turn, tilt, zoom as outside */
    camera.position.set(CH.ty.x+Math.sin(cam.yaw)*Math.cos(cam.pitch)*cam.dist,CH.ty.y+Math.sin(cam.pitch)*cam.dist,CH.ty.z+Math.cos(cam.yaw)*Math.cos(cam.pitch)*cam.dist);camera.lookAt(CH.ty);
    sun.position.set(CH.ty.x-14,24,CH.ty.z-8);sun.target.position.copy(CH.ty);if(st){st.tick(now/1000,camera,CH.ty);caveLights(st);}
    if(marker.visible&&Math.floor(d.x)===CV.mk[0]&&Math.floor(d.y)===CV.mk[1])marker.visible=false;return;}
""",""),
("if(st){st.tick(now/1000,camera,CH.ty);caveLights(st);}}\nfunction caveLights(st){if(CH.sc!=='cave')return;for(const L of st.lights)if(L.isPointLight)L.intensity*=CAVE_B.torch;}   /* after the flicker sets them */\n",
 "if(st)st.tick(now/1000,camera,CH.ty);}\n"),
("const CV={inno:null,mk:[-1,-1],rack:null,leds:[]};","const CV={inno:null,rack:null,leds:[]};"),
])
rep('index.html',[
("const K3C=new WeakSet();function k3dCave(){if(scene!=='cave')return {};const n=npcs.find(q=>q.type==='innocent'),now=performance.now(),hs=[];\n for(const h of hits){if(K3C.has(h))continue;K3C.add(h);const w=h.e===player?'p':h.e===n?'f':null;if(w)hs.push([w,h.dmg,Math.max(0,Math.round(h.t-now))]);}\n return {walk:1,foe:n?[n.x-.5,n.y-.5,n.hp,n.hpMax,n.dead?1:0,n.atk,n.face,n.dead?Math.round(now-n.dying):0,n.ex]:null,me:[hp,lvl('health'),player.punch,player.dieT?1:0],hits:hs,\n  boss:",
 "function k3dCave(){if(scene!=='cave')return {};const n=npcs.find(q=>q.type==='innocent'),now=performance.now();   /* p77: only the boss extras; he fights as a normal foe (p76) */\n return {boss:"),
(" if(d.a==='walk'){walkTo(d.x|0,d.y|0);return;}const n=npcs.find(q=>q.type==='innocent');if(d.a==='atk'&&n&&!n.dead){attackNpc(n);return;}\n",""),
("npcs:scene==='forge'?[['wen',21,17,'W']]:[],...k3dCave(),cam:","npcs:scene==='forge'?[['wen',21,17,'W']]:[],cam:"),
])
print('p77 ok')
