"""Story cutscenes in the 3D view (15 Dec 2026, Cam: "Story cutscenes"). Run after p20:
py -X utf8 tests/patches_p21_3d_cine.py, then 3d-test/build.py.
Every story cutscene in the town (Ray's tour via runScenes, Ellis, Ray's knees on the old road, the scrappers' camp,
the yard boss's whistle and his crew, Mr. Wen opening the trap door) sets the 2D `cine` camera. The game used to drop
back to the 2D view for these; now while cine is set in the world (not a church/shop visit or Lou's chair) it stays in
3D and every 100 ms posts marlowe3dCine {pt (null = follow the player), p pitch, z zoom, ang (2D angle), slow, marks
(footprints of the highlighted things)}, then null when it ends. The page (CN) moves its camera there: yaw = pi/4 + the
2D angle (2D angle 0 looks from the south-east), the 2D pitch, distance 16.6 / zoom (the page's 13 m view = 2D zoom 1.28), slow drift when the 2D one drifts;
outlines each mark on the ground in pulsing yellow like the 2D tour; ignores clicks while it runs; and puts the
camera back where you had it afterwards. The wake-up POV and the black fades are full-screen overlays already.
"""
def patch(P, pairs):
    s = open(P, encoding="utf-8").read()
    for old, new in pairs:
        n = s.count(old); assert n == 1, (P, n, old[:100]); s = s.replace(old, new)
    open(P, "w", encoding="utf-8", newline="").write(s); print("ok", P)

patch("index.html", [
    ("const two=!k3dChapOK()&&(scene!=='world'||!!cine||!!chap||!!csit||!!shopv);",
     "const two=!k3dChapOK()&&!k3dCineOK()&&(scene!=='world'||!!cine||!!chap||!!csit||!!shopv);"),
    ("const K3C=new WeakSet();",
     "/* story cutscenes in the world play in 3D (p21) */ function k3dCineOK(){return !!cine&&scene==='world'&&!chap&&!shopv&&!csit;}\n"
     "let k3dCineWas=false;setInterval(()=>{const f=document.querySelector('#k3dw iframe');if(!f||!f.contentWindow){k3dCineWas=false;return;}const ok=k3dCineOK();if(!ok&&!k3dCineWas)return;\n"
     " const d=ok?{pt:cine.follow?null:(cine.pt||null),p:cine.pitch||pitch,z:cine.zoom||zoom,ang:cine.ang!=null?cine.ang:ang,slow:cine.slow?1:0,marks:(cine.marks||[]).filter(Boolean).map(footprint)}:null;\n"
     " try{f.contentWindow.postMessage({marlowe3dCine:d},'*');}catch(e){}k3dCineWas=ok;},100);\n"
     "const K3C=new WeakSet();"),
])

P = "3d-test/template.html"
patch(P, [
    ("function onTap(...a){if(CH.on){", "function onTap(...a){if(CN.on)return;if(CH.on){"),
    ("function openMenu(...a){if(CH.on)return;", "function openMenu(...a){if(CH.on||CN.on)return;"),
    ("    cam.ty.lerp(model.position.clone().add(new THREE.Vector3(0,1.0,0)),Math.min(1,dt*8));\n",
     "    if(CN.on)cnCam(dt);else cam.ty.lerp(model.position.clone().add(new THREE.Vector3(0,1.0,0)),Math.min(1,dt*8));\n"),
    ("const CV={inno:null,",
     r"""/* ------------------------------------------------------------------ story cutscenes (15 Dec 2026, p21)
   The game posts marlowe3dCine while its 2D cutscene camera (cine) runs in the world; the 3D camera goes where the 2D one
   looks, at the 2D angle, pitch and zoom, and the tour's highlighted things get a pulsing yellow outline. */
const CN={on:false,d:null,save:null,marks:[]};
function cnMsg(d){if(!d){if(CN.on){CN.on=false;if(CN.save)Object.assign(cam,{yaw:CN.save.yaw,pitch:CN.save.pitch,dist:CN.save.dist});CN.save=null;cnMarks([]);}return;}
  if(!CN.on){CN.on=true;CN.save={yaw:cam.yaw,pitch:cam.pitch,dist:cam.dist};player.path=[];player.target=null;if(marker)marker.visible=false;}CN.d=d;cnMarks(d.marks||[]);}
function cnMarks(L){const j=JSON.stringify(L);if(j===CN.mj)return;CN.mj=j;for(const m of CN.marks)scene.remove(m);CN.marks=[];
  for(const [x1,y1,x2,y2] of L){const a=x1*S,b=y1*S,c=(x2+1)*S,e=(y2+1)*S,g=new THREE.BufferGeometry().setFromPoints([[a,b],[c,b],[c,e],[a,e],[a,b]].map(([x,z])=>new THREE.Vector3(x,.08,z)));
    const l=new THREE.Line(g,new THREE.LineBasicMaterial({color:'#ffd84a',transparent:true,depthTest:false}));l.renderOrder=998;scene.add(l);CN.marks.push(l);}}
function cnCam(dt){const d=CN.d,k=Math.min(1,dt*(d.slow?.45:3)),tgt=d.pt?new THREE.Vector3((d.pt[0])*S,1,(d.pt[1])*S):model.position.clone().add(new THREE.Vector3(0,1,0));
  cam.ty.lerp(tgt,k);let dy=Math.PI/4+(+d.ang||0)-cam.yaw;dy=Math.atan2(Math.sin(dy),Math.cos(dy));cam.yaw+=dy*k;cam.pitch+=((+d.p||.75)-cam.pitch)*k;cam.dist+=(16.6/(+d.z||1.28)-cam.dist)*k;   /* the page's normal 13 m view is the 2D zoom 1.28 */
  const a=.55+.45*Math.sin(performance.now()/260);for(const m of CN.marks)m.material.opacity=a;}
addEventListener('message',e=>{const d=e.data||{};if('marlowe3dCine' in d)cnMsg(d.marlowe3dCine);});
const CV={inno:null,"""),
])
