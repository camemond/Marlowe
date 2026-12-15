"""St Agnes and St Columba's sit visits in 3D (15 Dec 2026, Cam: "it should just be the same animation we built in 2d, but now
in 3d, from the same camera angle. players should not have a pov view anywhere in the church").
The game still runs the visit (chapelVisit / chapIn / chapUpdate / chapOut: fade, walk up the aisle from the door to the pew
at (18,15), sit, the slow camera drift to (19.4,17.2), Ruth's talk at St Agnes, fade out, narration). While it runs the game
no longer falls back to the 2D view: every 50 ms it posts marlowe3dChap {sc, in, x, y, sit, fade, ruth, cam:{f,pt,p,z,s}}
and the 3D page shows the room (3d-test/sets.js, built 420 m south of the town so nothing of the world shows), walks the
player where the game's player is, plays SitStart then SitLoop when he sits (blender/anims/sit.py), and puts its camera where
the 2D one is: the 2D view's angle 0 (from the south-east, yaw pi/4), the 2D pitch, distance from the 2D zoom, following him
up the aisle and then drifting slowly to the 2D point. Ruth sits on the same pew at St Agnes from Sanctuary stage 2, as in 2D.
Run: py -X utf8 tests/patches_p18_3d_chapel.py   (then blender export3d.py with the sit actions, then 3d-test/build.py)
"""
import re

def patch(P, pairs):
    s = open(P, encoding="utf-8").read()
    for old, new in pairs:
        n = s.count(old); assert n == 1, (P, n, old[:100]); s = s.replace(old, new)
    open(P, "w", encoding="utf-8", newline="").write(s); print("ok", P)

# ------------------------------------------------------------------ game
patch("index.html", [
    ("setInterval(()=>{const w=document.getElementById('k3dw');if(!w)return;const two=scene!=='world'||!!cine||!!chap||!!csit||!!shopv;",
     "/* the church sit visits play in the 3D view (15 Dec 2026, p18) */ function k3dChapOK(){return !!chap&&(chap.sc==='chapel'||chap.sc==='church');}\n"
     "let k3dChapWas=false;setInterval(()=>{const f=document.querySelector('#k3dw iframe');if(!f||!f.contentWindow){k3dChapWas=false;return;}const ok=k3dChapOK();if(!ok&&!k3dChapWas)return;\n"
     " const d=ok?{sc:chap.sc,in:scene===chap.sc,x:player.x,y:player.y,sit:!!player.sit,fade:fadeA,ruth:chap.sc==='chapel'&&story.sanct.st>=2,cam:cine?{f:cine.follow?1:0,pt:cine.pt||null,p:cine.pitch,z:cine.zoom,s:cine.slow?1:0}:null}:{fade:fadeA};\n"
     " try{f.contentWindow.postMessage({marlowe3dChap:d},'*');}catch(e){}k3dChapWas=ok||fadeA>0;},50);\n"
     "setInterval(()=>{const w=document.getElementById('k3dw');if(!w)return;const two=!k3dChapOK()&&(scene!=='world'||!!cine||!!chap||!!csit||!!shopv);"),
    ("if(k3dDrive||LK||action||player.dieT||scene!=='world'||!Array.isArray(d.pos))return;",
     "if(k3dDrive||LK||action||player.dieT||chap||scene!=='world'||!Array.isArray(d.pos))return;"),
])

# ------------------------------------------------------------------ page
P = "3d-test/template.html"
s = open(P, encoding="utf-8").read()
a = s.index("for(const p of NPCS){const L=LOOKS[p.t];const n=SkeletonUtils.clone(gltf.scene);\n    if(L.look){")
b = s.index("npcHat(n,L);}\n    n.position.set", a)
dress = s[a + len("for(const p of NPCS){const L=LOOKS[p.t];const n=SkeletonUtils.clone(gltf.scene);\n    "):b + len("npcHat(n,L);}")]
s = s[:a] + "GLTF0=gltf;for(const p of NPCS){const L=LOOKS[p.t];const n=npcDress(SkeletonUtils.clone(gltf.scene),L);" + s[b + len("npcHat(n,L);}"):]
open(P, "w", encoding="utf-8", newline="").write(s)

CH = r"""
/* ------------------------------------------------------------------ church sit visits (15 Dec 2026, p18)
   The game runs the visit and posts marlowe3dChap every 50 ms; this shows the room (sets.js, built CHOFF away from the
   town), the player walking up the aisle and sitting, and puts the camera where the 2D one is (no POV anywhere). */
let GLTF0=null;
function npcDress(n,L){__DRESS__ return n;}
const CHOFF=new THREE.Vector3(0,0,420),CHYAW=Math.PI/4,CHD=11;
const CH={on:false,d:null,sets:{},sc:null,ty:new THREE.Vector3(),pitch:.7,dist:CHD,sit:0,ruth:null,rmix:null,bg:null,fog:null};
const chFadeEl=document.createElement('div');chFadeEl.style.cssText='position:fixed;inset:0;background:#000;opacity:0;pointer-events:none;z-index:4';document.body.appendChild(chFadeEl);
function chRoot(d){return new THREE.Vector3(d.x*S,0,d.y*S).add(CHOFF);}
function chSeat(d){return new THREE.Vector3(d.x*S,0,(Math.floor(d.y)+.55)*S-.30).add(CHOFF);}   // sit.py: seat centre .30 m behind the origin
function chMsg(d){if(!d){chEnd();chFadeEl.style.opacity=0;return;}chFadeEl.style.opacity=Math.max(0,Math.min(1,+d.fade||0));
  if(!d.sc||!d.in||!SETS_DATA[d.sc]){if(CH.on)chEnd();return;}CH.d=d;if(!CH.on||CH.sc!==d.sc)chStart(d);}
function chStart(d){if(!model)return;if(CH.on)chEnd();CH.on=true;CH.sc=d.sc;
  let st=CH.sets[d.sc];if(!st){st=CH.sets[d.sc]=buildSet(THREE,d.sc,SETS_DATA[d.sc],'lo');st.group.position.copy(CHOFF);scene.add(st.group);}
  for(const k in CH.sets)CH.sets[k].group.visible=k===d.sc;
  CH.bg=scene.background;CH.fog=scene.fog;scene.background=col('#17140f');scene.fog=null;
  player.path=[];player.moving=false;player.target=null;marker.visible=false;doing=null;CH.sit=0;
  model.position.copy(chRoot(d));model.rotation.y=Math.PI;CH.ty.copy(model.position).y+=1;CH.pitch=d.cam?d.cam.p:.7;CH.dist=CHD/((d.cam&&d.cam.z)||1.15);play('Relaxed');
  if(CH.ruth)CH.ruth.visible=false;
  if(d.ruth&&GLTF0){if(!CH.ruth){const n=npcDress(SkeletonUtils.clone(GLTF0.scene),LOOKS.ruth);scene.add(n);CH.ruth=n;CH.rmix=new THREE.AnimationMixer(n);
      const c=GLTF0.animations.find(c=>c.name==='SitLoop')||GLTF0.animations.find(c=>c.name==='Relaxed');const a=CH.rmix.clipAction(c);a.time=1.7;a.play();}
    CH.ruth.position.copy(chSeat({x:16.55,y:15.5}));CH.ruth.rotation.y=Math.PI;CH.ruth.visible=true;}}
function chEnd(){if(!CH.on)return;CH.on=false;for(const k in CH.sets)CH.sets[k].group.visible=false;if(CH.ruth)CH.ruth.visible=false;
  scene.background=CH.bg;scene.fog=CH.fog;doing=null;CH.sit=0;placePlayer();play(idleClip());cam.ty.copy(model.position);}
function chFrame(dt,now){const d=CH.d;if(!d||!model)return;const st=CH.sets[CH.sc];
  if(d.sit){if(!CH.sit){CH.sit=1;doAct('sit');}const g=chSeat(d);model.position.lerp(g,Math.min(1,dt*6));
    let dr=Math.PI-model.rotation.y;dr=Math.atan2(Math.sin(dr),Math.cos(dr));model.rotation.y+=dr*Math.min(1,dt*8);}
  else{CH.sit=0;const g=chRoot(d),v=g.clone().sub(model.position);v.y=0;const L=v.length();
    if(L>.03){if(!doing)play('Walk');model.position.add(v.multiplyScalar(Math.min(1,dt*10)));const want=Math.atan2(g.x-model.position.x,g.z-model.position.z);
      if(L>.08){let dr=want-model.rotation.y;dr=Math.atan2(Math.sin(dr),Math.cos(dr));model.rotation.y+=dr*Math.min(1,dt*10);}}
    else if(!doing)play('Relaxed');}
  if(CH.rmix)CH.rmix.update(dt);
  const c=d.cam||{f:1,p:.7,z:1.15},tgt=c.f||!c.pt?model.position.clone().add(new THREE.Vector3(0,1,0)):new THREE.Vector3(c.pt[0]*S,1,c.pt[1]*S).add(CHOFF);
  const k=Math.min(1,dt*(c.s?.45:6));CH.ty.lerp(tgt,k);CH.pitch+=((c.p||.7)-CH.pitch)*k;CH.dist+=(CHD/(c.z||1.15)-CH.dist)*k;
  camera.position.set(CH.ty.x+Math.sin(CHYAW)*Math.cos(CH.pitch)*CH.dist,CH.ty.y+Math.sin(CH.pitch)*CH.dist,CH.ty.z+Math.cos(CHYAW)*Math.cos(CH.pitch)*CH.dist);camera.lookAt(CH.ty);
  sun.position.set(CH.ty.x-14,24,CH.ty.z-8);sun.target.position.copy(CH.ty);if(st)st.tick(now/1000,camera,CH.ty);}
addEventListener('message',e=>{const d=e.data||{};if('marlowe3dChap' in d)chMsg(d.marlowe3dChap);});
"""
CH = CH.replace("__DRESS__", dress)
sets = open("3d-test/sets.js", encoding="utf-8").read().replace("export function buildSet", "function buildSet")
patch(P, [
    ("const GLB_B64 = \"__GLB__\";", "const GLB_B64 = \"__GLB__\";\nconst SETS_DATA = __SETS_DATA__;\n/* __SETS_JS__ */"),
    ("weld:[['WeldStart',1],['WeldLoop',0]]", "weld:[['WeldStart',1],['WeldLoop',0]],sit:[['SitStart',1],['SitLoop',0]]"),
    ("new GLTFLoader().parse(b64buf(GLB_B64),'',gltf=>{", CH + "new GLTFLoader().parse(b64buf(GLB_B64),'',gltf=>{"),
    ("function gameTick(){", "function gameTick(){if(CH.on)return;"),
    ("renderer.render(scene,camera);", "if(CH.on)chFrame(dt,now);renderer.render(scene,camera);"),
    ("function onTap(", "function onTap(...a){if(CH.on)return;return onTap0(...a);} function onTap0("),
    ("function openMenu(", "function openMenu(...a){if(CH.on)return;return openMenu0(...a);} function openMenu0("),
    ("if(d.marlowe3dWalk&&!SK.kind)", "if(d.marlowe3dWalk&&!SK.kind&&!CH.on)"),
])
patch("3d-test/build.py", [
    (".replace('__ENEMY_GLB__', json.dumps(eg))",
     ".replace('__ENEMY_GLB__', json.dumps(eg)).replace('__SETS_DATA__', open(os.path.join(here, 'scenes.json'), encoding='utf-8').read()).replace('/* __SETS_JS__ */', open(os.path.join(here, 'sets.js'), encoding='utf-8').read().replace('export function buildSet', 'function buildSet'))"),
])
patch("blender/export3d.py", [
    ('"WeldStart", "WeldLoop", "PickStart", "PickLoop", "PickEnd", "Die", "Kick", "Slingshot",',
     '"WeldStart", "WeldLoop", "PickStart", "PickLoop", "PickEnd", "Die", "Kick", "Slingshot", "SitStart", "SitLoop", "SitEnd",'),
])
