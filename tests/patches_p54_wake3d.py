"""p54: the blackout wake-up scene in 3D (2D removal plan, Part 2 step 4; Cam picked option B, 17 Dec 2026: "Approve option B").
Previewed in blender/wake3d (viewer 89e452ea-0728-4c12-bdd5-4445cc5f1577), with Cam's fixes: Gus's shadow head held still, his
hands kept on top of the desk, arms moving and lifting less, his head and hat 45% shorter in the shadow only, armpits clear.
Game: povPlay asks the 3D page to play it ({marlowe3dWake:1}) with the 3D view raised over the black screen, and waits for
{marlowe3dWakeDone:{ok}} (25 s at most). The old 2D drawing (now povPlay2d) still plays if the 3D view isn't there or ready,
or the page answers ok:false. Page: wkStart/wkFrame/wkEnd build the room, play the 13 s shot on the main renderer (shadows and
tone mapping forced on for it, as Lighting may be off) and throw the room away after. Room, desk, chair, candle and window
designed by Claude, no reference; Gus Marsh is the game's own model and look."""
P1 = 'index.html'
P2 = '3d-test/template.html'


def patch(path, reps):
    s = open(path, encoding='utf-8').read()
    for a, b in reps:
        assert s.count(a) == 1, (path, s.count(a), a[:90])
        s = s.replace(a, b)
    open(path, 'w', encoding='utf-8').write(s)


patch(P1, [
    ("function povPlay(done){const c=document.createElement('canvas');",
     "/* p54: the wake-up plays in 3D (Cam picked option B, 17 Dec 2026); the 2D drawing below stays for when the 3D view can't */\n"
     "function povPlay(done){const w=document.getElementById('k3dw'),f=w&&w.querySelector('iframe');if(!f||!f.contentWindow||!k3dReadyAt){povPlay2d(done);return;}\n"
     " let fin=false;const end=ok=>{if(fin)return;fin=true;removeEventListener('message',onm);clearTimeout(to);w.style.zIndex=0;if(ok)done&&done();else povPlay2d(done);};\n"
     " const onm=e=>{const d=e.data&&e.data.marlowe3dWakeDone;if(d&&e.source===f.contentWindow)end(!!d.ok);},to=setTimeout(()=>{try{f.contentWindow.postMessage({marlowe3dWake:0},'*');}catch(e){}end(true);},25000);\n"
     " addEventListener('message',onm);w.style.zIndex=60;try{f.contentWindow.postMessage({marlowe3dWake:1},'*');}catch(e){end(false);}}\n"
     "function povPlay2d(done){const c=document.createElement('canvas');"),
])

PAGE = r'''/* p54: the blackout wake-up scene in 3D (2D removal plan, Part 2; Cam picked option B, 17 Dec 2026; previewed in blender/wake3d).
   The game sends {marlowe3dWake:1}. This page builds the room at 18 Juniper Court (room, desk, chair, candle and window designed by
   Claude, no reference) with Gus Marsh writing at his desk, plays the 13 s shot over everything (your eyes open on his candle shadow on
   the wall, then roll back to him just behind your head) and answers {marlowe3dWakeDone:{ok}}. Built when asked, thrown away after.
   Gus's shadow comes from an unseen copy of him with the head 45% shorter (Cam); his arms are the work motion at half, lifted and turned out. */
const WK={on:false,t:0,t0:0,s:null,el:null,lc:null,DUR:13,sz:new THREE.Vector2()};window.__k3dwake=WK;   /* test hook */
WK.seek=T=>{WK.t0=performance.now()-T*1000;};   /* for tests: jump to a moment */
function wkMake(){
  const scene=new THREE.Scene();scene.background=new THREE.Color('#050403');
  const cam=new THREE.PerspectiveCamera(62,1,.02,40);
  const LX=-1.8,RX=2.0,BZ=-3.2,FZ=2.8,CY=2.5,W=RX-LX,D=FZ-BZ,MX=(LX+RX)/2,MZ=(BZ+FZ)/2;
  function tex(w,h,draw){const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');draw(g,w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=4;return t;}
  const line=(g,x0,y0,x1,y1,col,w)=>{g.strokeStyle=col;g.lineWidth=w;g.beginPath();g.moveTo(x0,y0);g.lineTo(x1,y1);g.stroke();};
  /* metres on a wall -> canvas pixels: u from the wall's left edge (as you face it), v up from the floor */
  const PXM=200;
  function wallTex(wm,hm,base,extra){return tex(Math.round(wm*PXM),Math.round(hm*PXM),(g,w,h)=>{g.fillStyle=base;g.fillRect(0,0,w,h);
    for(let x=.32;x<wm;x+=.32)line(g,x*PXM,0,x*PXM,h,'rgba(0,0,0,.16)',2.4);                     /* old wallpaper seams */
    line(g,0,h-.12*PXM,w,h-.12*PXM,'rgba(0,0,0,.45)',6);g.fillStyle='rgba(0,0,0,.25)';g.fillRect(0,h-.12*PXM,w,.12*PXM);   /* skirting */
    line(g,0,.09*PXM,w,.09*PXM,'rgba(0,0,0,.4)',6);                                                  /* picture rail under the ceiling */
    if(extra)extra(g,w,h);});}
  const mat=(t,c)=>new THREE.MeshStandardMaterial({map:t||null,color:c||'#ffffff',roughness:1,metalness:0});
  function plane(wm,hm,m,pos,rot){const p=new THREE.Mesh(new THREE.PlaneGeometry(wm,hm),m);p.position.set(...pos);p.rotation.set(...rot);p.receiveShadow=true;scene.add(p);return p;}
  /* back wall (you look up at it): tally marks, a peeling strip */
  plane(W,CY,mat(wallTex(W,CY,'#7a6650',(g,w,h)=>{const U=x=>(x-LX)*PXM,V=y=>h-y*PXM;
    for(let gi=0;gi<4;gi++)for(let k=0;k<5;k++){const x0=-1.3+gi*.22+k*.035;if(k<4)line(g,U(x0),V(.75),U(x0),V(.95),'rgba(20,14,10,.8)',3);else line(g,U(x0-.16),V(.78),U(x0+.01),V(.92),'rgba(20,14,10,.8)',3);}
    g.fillStyle='rgba(18,12,8,.35)';g.beginPath();g.moveTo(U(.5),V(1.2));g.lineTo(U(.62),V(1.2));g.lineTo(U(.6),V(2.1));g.lineTo(U(.48),V(2.1));g.fill();})),[MX,CY/2,BZ],[0,0,0]);
  /* right wall with the window, left wall, the wall behind you */
  plane(D,CY,mat(wallTex(D,CY,'#6e5c48')),[RX,CY/2,MZ],[0,-Math.PI/2,0]);
  plane(D,CY,mat(wallTex(D,CY,'#6e5c48')),[LX,CY/2,MZ],[0,Math.PI/2,0]);
  plane(W,CY,mat(wallTex(W,CY,'#6e5c48')),[MX,CY/2,FZ],[0,Math.PI,0]);
  /* ceiling boards (run front to back), a water stain and a crack */
  plane(W,D,mat(tex(Math.round(W*PXM),Math.round(D*PXM),(g,w,h)=>{g.fillStyle='#75664f';g.fillRect(0,0,w,h);for(let x=.1;x<W;x+=.19)line(g,x*PXM,0,x*PXM,h,'rgba(0,0,0,.3)',2.8);
    const U=x=>(x-LX)*PXM,V=z=>(z-BZ)*PXM;   /* the ceiling plane faces down: its v runs toward the back wall */
    g.fillStyle='rgba(70,56,34,.45)';g.beginPath();g.ellipse(U(.9),h-V(-2.3),.42*PXM,.26*PXM,.4,0,7);g.fill();
    line(g,U(-.6),h-V(-1.4),U(-.2),h-V(-1.9),'rgba(0,0,0,.5)',3);line(g,U(-.2),h-V(-1.9),U(-.3),h-V(-2.4),'rgba(0,0,0,.5)',3);})),[MX,CY,MZ],[Math.PI/2,0,0]);
  /* floorboards */
  plane(W,D,mat(tex(Math.round(W*PXM/2),Math.round(D*PXM/2),(g,w,h)=>{g.fillStyle='#4a3a2a';g.fillRect(0,0,w,h);for(let x=0;x<w;x+=.15*PXM/2)line(g,x,0,x,h,'rgba(0,0,0,.35)',2);
    for(let x=0,k=0;x<w;x+=.15*PXM/2,k++){const y=((k*.37)%1)*h;line(g,x,y,x+.15*PXM/2,y,'rgba(0,0,0,.3)',2);}})),[MX,0,MZ],[-Math.PI/2,0,0]);
  /* boarded window on the right wall (2D: depth 1.35..2.15, height 1.0..1.85), moonlight through the gaps */
  {const z0=-1.35,z1=-2.15,y0=1.0,y1=1.85;const pane=new THREE.Mesh(new THREE.PlaneGeometry(z0-z1,y1-y0),new THREE.MeshBasicMaterial({color:'#1a2232'}));pane.position.set(RX-.004,(y0+y1)/2,(z0+z1)/2);pane.rotation.y=-Math.PI/2;scene.add(pane);
   const fm=mat(null,'#3a2e22');for(const [a,b,c,d] of [[y1+.03,z0+.04,.06,z0-z1+.12],[y0-.03,z0+.04,.06,z0-z1+.12]]){const f=new THREE.Mesh(new THREE.BoxGeometry(.05,c,d),fm);f.position.set(RX-.025,a,(z0+z1)/2);scene.add(f);}
   for(let k=0;k<4;k++){const b=new THREE.Mesh(new THREE.BoxGeometry(.025,.14,z0-z1+.14),mat(null,k%2?'#5a4630':'#4e3c28'));b.position.set(RX-.03,y0+.13+k*.2,(z0+z1)/2);b.rotation.x=(k%2?-1:1)*.05;b.castShadow=true;b.receiveShadow=true;scene.add(b);}
   const moon=new THREE.SpotLight('#8aa4d8',2.2,6,.5,.6,1.4);moon.position.set(RX+.6,y1+.3,(z0+z1)/2);moon.target.position.set(0,0,(z0+z1)/2+.3);moon.castShadow=true;moon.shadow.mapSize.set(512,512);scene.add(moon,moon.target);}
  /* the dead bulb on its cord */
  {const cord=new THREE.Mesh(new THREE.CylinderGeometry(.004,.004,.32,5),mat(null,'#100c0a'));cord.position.set(.55,CY-.16,-1.75);scene.add(cord);
   const bulb=new THREE.Mesh(new THREE.SphereGeometry(.032,10,8),mat(null,'#5a564a'));bulb.scale.y=1.4;bulb.position.set(.55,CY-.35,-1.75);bulb.castShadow=true;scene.add(bulb);}
  scene.add(new THREE.HemisphereLight('#2a3348','#0a0806',.6));
  /* candlelight bouncing off the floor and walls: a weak warm fill with no shadow, so faces turned from the candle still read */
  {const b=new THREE.PointLight('#b06a38',1.2,0,1.2);b.position.set(.1,.35,.2);scene.add(b);}

  /* ---------------------------------------------------------------- the candle, on an upturned crate behind Gus (in 2D it sat on the floor by you; in 3D that
     puts Gus right in front of his own shadow, so here it is behind him and his shadow falls on the wall you face) */
  const CAND=new THREE.Vector3(.55,.6,2.25);
  {const cr=new THREE.Mesh(new THREE.BoxGeometry(.4,.6,.36),mat(null,'#3a4250'));cr.position.set(CAND.x,.3,CAND.z);cr.castShadow=cr.receiveShadow=true;scene.add(cr);const sau=new THREE.Mesh(new THREE.CylinderGeometry(.06,.05,.012,14),mat(null,'#8a8478'));sau.position.set(CAND.x,CAND.y+.006,CAND.z);scene.add(sau);
   const wax=new THREE.Mesh(new THREE.CylinderGeometry(.018,.02,.2,10),mat(null,'#e8dcc0'));wax.position.set(CAND.x,CAND.y+.112,CAND.z);scene.add(wax);}
  const flame=new THREE.Mesh(new THREE.SphereGeometry(.012,8,6),new THREE.MeshBasicMaterial({color:'#ffd48a'}));flame.scale.set(1,2.2,1);flame.position.set(CAND.x,CAND.y+.235,CAND.z);scene.add(flame);
  const candle=new THREE.PointLight('#ffa860',9,0,1.25);candle.position.set(CAND.x,CAND.y+.27,CAND.z);candle.castShadow=true;candle.shadow.mapSize.set(1024,1024);candle.shadow.bias=-.004;candle.shadow.radius=4;scene.add(candle);

  /* ---------------------------------------------------------------- the desk and chair (2D: Gus at x .38, depth 1.5, facing the desk on his left) */
  const GUS=new THREE.Vector3(.45,0,1.0);   /* just behind your head, at his desk */
  const wood=mat(null,'#4a3624'),wood2=mat(null,'#3e2c1e');
  function box(w,h,d,m,x,y,z){const b=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),m);b.position.set(x,y,z);b.castShadow=b.receiveShadow=true;scene.add(b);return b;}
  const DESK={x:GUS.x-.68,z:GUS.z,top:.603};   /* top just under his hands in WorkLoop (lowered 1.2 cm with the arms turned out) */
  box(.7,.03,.5,wood,DESK.x,DESK.top-.015,DESK.z);for(const [dx,dz] of [[-.32,-.22],[.32,-.22],[-.32,.22],[.32,.22]])box(.04,DESK.top-.03,.04,wood2,DESK.x+dx,(DESK.top-.03)/2,DESK.z+dz);
  const paper=new THREE.Mesh(new THREE.PlaneGeometry(.21,.29),mat(null,'#d8d0bc'));paper.rotation.x=-Math.PI/2;paper.rotation.z=.15;paper.position.set(DESK.x+.2,DESK.top+.002,DESK.z+.02);paper.receiveShadow=true;scene.add(paper);
  const pencil=box(.006,.006,.15,mat(null,'#c8a040'),DESK.x+.2,DESK.top+.006,DESK.z-.08);pencil.rotation.y=.6;
  const chair=new THREE.Group();scene.add(chair);

  let ARM_LIFT=.16,ARM_AMP=.5,ARM_OUT=.3;   /* Cam: "clipping at his armpit": upper arms turned out from the chest so the sleeves clear the torso */
  const P={};
  function person(look){const c=SkeletonUtils.clone(GLTF0.scene);delete c.userData.armB;delete c.userData.pitB;c.position.set(0,0,0);c.rotation.set(0,0,0);const n=npcDress(c,look);n.traverse(o=>{if(o.name.startsWith('Held_'))o.visible=false;if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}});scene.add(n);
    const mx=new THREE.AnimationMixer(n);return {n,mx,clip:k=>GLTF0.animations.find(c=>c.name===k)};}
  const V1=new THREE.Vector3(),V2=new THREE.Vector3(),Q1=new THREE.Quaternion(),E1=new THREE.Euler();
  const bone=(p,k)=>p.n.getObjectByName(k);
  /* Gus sits (SitLoop) with the arms of the game's work-at-a-counter motion (WorkLoop): both clips are the game's own, mixed per bone */
  const ARMB=/^(shoulder|upper_arm|forearm|hand)/;
  function setupGus(){const g=P.gus=person(LOOKS.augie);const sit=g.clip('SitLoop'),wk=g.clip('WorkLoop');
    const legs=new THREE.AnimationClip('SitBody',sit.duration,sit.tracks.filter(t=>!ARMB.test(t.name))),arms=new THREE.AnimationClip('WorkArms',wk.duration,wk.tracks.filter(t=>ARMB.test(t.name)));
    g.mx.clipAction(legs).play();g.arms=g.mx.clipAction(arms);g.arms.play();
    /* Cam, 17 Dec: "move and lift a little less": the work motion is mixed half and half with its own first frame held still */
    const still=g.mx.clipAction(arms.clone());still.play();still.time=0;still.paused=true;g.arms.setEffectiveWeight(ARM_AMP);still.setEffectiveWeight(1-(ARM_AMP));g.still=still;g.n.rotation.y=-Math.PI/2;
    armPre(g.n);g.mx.update(0);armPost(g.n);g.n.updateMatrixWorld(true);bone(g,'hips').getWorldPosition(V1);
    g.n.position.set(GUS.x-V1.x,-.03,GUS.z-V1.z);g.n.updateMatrixWorld(true);bone(g,'hips').getWorldPosition(V1);
    /* the chair under him: seat .44 m up (as Lenny's crate), back behind him */
    const sx=V1.x+.04;const s=new THREE.Mesh(new THREE.BoxGeometry(.42,.04,.42),wood);s.position.set(sx,.42,V1.z);chair.add(s);
    const bk=new THREE.Mesh(new THREE.BoxGeometry(.04,.55,.42),wood);bk.position.set(sx+.2,.72,V1.z);chair.add(bk);
    for(const [dx,dz] of [[-.18,-.18],[.18,-.18],[-.18,.18],[.18,.18]]){const l=new THREE.Mesh(new THREE.BoxGeometry(.035,.42,.035),wood2);l.position.set(sx+dx,.21,V1.z+dz);chair.add(l);}
    chair.traverse(o=>{if(o.isMesh)o.castShadow=o.receiveShadow=true;});
    /* his shadow comes from an unseen copy of him (Cam, 17 Dec: "his head/hat can be 45% shorter in only the shadow"): Gus himself casts
       none; the copy takes his pose every frame, draws nothing on screen (no colour, no depth) and casts the shadow with its head 45% shorter */
    g.n.traverse(o=>{if(o.isMesh)o.castShadow=false;});
    const d=SkeletonUtils.clone(g.n),sm=new THREE.MeshBasicMaterial({colorWrite:false,depthWrite:false});
    d.traverse(o=>{if(o.isMesh){o.material=Array.isArray(o.material)?o.material.map(()=>sm):sm;o.castShadow=true;o.receiveShadow=false;o.frustumCulled=false;}});scene.add(d);
    g.sh=d;g.pairs=[];g.n.traverse(o=>{if(o.isBone){const b=d.getObjectByName(o.name);if(b)g.pairs.push([o,b]);}});g.shHead=d.getObjectByName('head');
    const ma=[],mb=[];g.n.traverse(o=>{if(o.isMesh&&o.morphTargetInfluences)ma.push(o);});d.traverse(o=>{if(o.isMesh&&o.morphTargetInfluences)mb.push(o);});g.mpairs=ma.map((o,i)=>[o,mb[i]]);}
  const SHADOW_HEAD=.55;
  /* Gus writes: small quick strokes of the right hand, a pause now and then, his head bent over the page */
  /* turn a bone about a world axis (world quaternion q), keeping its parent */
  const PQ=new THREE.Quaternion(),WQ=new THREE.Quaternion();
  function worldTurn(b,q){b.parent.getWorldQuaternion(PQ);b.getWorldQuaternion(WQ);b.quaternion.copy(PQ.invert().multiply(q.clone().multiply(WQ)));b.updateMatrixWorld(true);}
  const ZAX=new THREE.Vector3(0,0,1);
  const XAX=new THREE.Vector3(1,0,0);
  function gusFrame(t,dt){const g=P.gus;const hd=bone(g,'head'),nk=bone(g,'neck');
    armPre(g.n);g.mx.update(dt*.6);armPost(g.n);
    /* SitLoop nods his head about 20 degrees on its loop; the candle makes his shadow about 4 times bigger, so that read as his
       head flicking (Cam, 17 Dec). Head and neck are held at the clip's first frame instead, with only the slow bend below. */
    if(!g.hq0){g.hq0=hd.quaternion.clone();g.nq0=nk.quaternion.clone();}hd.quaternion.copy(g.hq0);nk.quaternion.copy(g.nq0);g.n.updateMatrixWorld(true);
    /* lift both arms a little (about the axis across his body) so his hands stay on top of the desk through the whole work motion */
    const lift=ARM_LIFT;for(const k of ['upper_armR','upper_armL'])worldTurn(bone(g,k),Q1.setFromAxisAngle(ZAX,-lift));const abd=ARM_OUT;worldTurn(bone(g,'upper_armR'),Q1.setFromAxisAngle(XAX,abd));worldTurn(bone(g,'upper_armL'),Q1.setFromAxisAngle(XAX,-abd));
    hd.quaternion.multiply(Q1.setFromEuler(E1.set(.3+Math.sin(t*.6)*.025,0,0)));
    pitPost(g.n);   /* the game's armpit fix: the body's ArmUp keys follow how far each arm is raised */
    /* the shadow copy follows */
    g.sh.position.copy(g.n.position);g.sh.quaternion.copy(g.n.quaternion);for(const [a,b] of g.pairs){b.position.copy(a.position);b.quaternion.copy(a.quaternion);b.scale.copy(a.scale);}
    g.shHead.scale.set(1,SHADOW_HEAD,1);
    for(const [a,b] of g.mpairs)for(let i=0;i<a.morphTargetInfluences.length;i++)b.morphTargetInfluences[i]=a.morphTargetInfluences[i];}
     /* Cam: "move and lift a little less". Measured: lowest finger .608 m, desk top .603 m (underside .573, knees about .56) */

  setupGus();
  const room=[],ppl=new Set();for(const r of [P.gus.n,P.gus.sh])r.traverse(o=>ppl.add(o));scene.traverse(o=>{if(o.isMesh&&!ppl.has(o))room.push(o);});
  const EYE=new THREE.Vector3(-.05,.2,.05),LOOK0=new THREE.Vector3(.15,1.55,-3.2),TG=new THREE.Vector3();
  /* how open your eyes are (the 2D scene's curve) */
  const opA=T=>T<1.2?T/1.2*.25:T<2?.25-(T-1.2)/.8*.22:T<3.2?.03+(T-2)/1.2*.55:T<3.6?.58-(T-3.2)/.4*.4:Math.min(1,.18+(T-3.6)/1.6*.82);
  const ease=x=>x<=0?0:x>=1?1:x*x*(3-2*x);
  function frame(t,dt,aspect){gusFrame(t,dt);const fl=.86+.08*Math.sin(t*9.3)+.06*Math.sin(t*23.7);candle.intensity=9*fl;flame.scale.set(1,2.2*fl,1);
    candle.position.set(CAND.x+Math.sin(t*13.1)*.0012,CAND.y+.27,CAND.z+Math.cos(t*9.7)*.001);
    /* a tall phone screen keeps at least the width a 1.2 : 1 screen sees */
    cam.aspect=aspect;cam.fov=aspect<1.2?Math.min(95,2*Math.atan(Math.tan(31*Math.PI/180)*1.2/aspect)*180/Math.PI):62;
    const sway=Math.sin(t*.7)*.01;cam.position.set(EYE.x+sway,EYE.y,EYE.z);TG.copy(LOOK0);
    P.gus.n.updateMatrixWorld(true);bone(P.gus,'head').getWorldPosition(V1);V1.y-=.1;const k=ease((t-5.8)/3.2);TG.lerp(V1,k);cam.position.y+=k*.04;
    cam.lookAt(TG);cam.updateProjectionMatrix();
    return {op:opA(t),blur:Math.max(0,10-t*1.8),fade:t>WK.DUR-1.2?Math.min(1,(t-(WK.DUR-1.2))/1.2):0};}
  function dispose(){for(const o of room){o.geometry.dispose();for(const m of [].concat(o.material)){if(m.map)m.map.dispose();m.dispose();}}
    P.gus.sh.traverse(o=>{if(o.isMesh)for(const m of [].concat(o.material))m.dispose();});
    scene.traverse(o=>{if(o.isLight&&o.shadow&&o.shadow.map)o.shadow.map.dispose();});}
  return {scene,cam,frame,dispose,P};}
function wkStart(){if(WK.on)return;
  try{if(!GLTF0)throw new Error('model not loaded');if(!WK.s)WK.s=wkMake();
    WK.sm=renderer.shadowMap.enabled;WK.tm=renderer.toneMapping;renderer.shadowMap.enabled=true;renderer.toneMapping=THREE.ACESFilmicToneMapping;   /* even with Lighting off */
    const el=WK.el=document.createElement('div');el.style.cssText='position:fixed;inset:0;z-index:2147483000;background:transparent';   /* also keeps clicks off the town */
    el.innerHTML='<div style="position:absolute;inset:0;pointer-events:none;background:radial-gradient(ellipse at center,rgba(0,0,0,0) 45%,rgba(0,0,0,.8) 100%)"></div><canvas style="position:absolute;inset:0;width:100%;height:100%"></canvas>';
    document.body.appendChild(el);WK.lc=el.querySelector('canvas');WK.t=0;WK.t0=performance.now();WK.on=true;}
  catch(e){console.warn('wake',e);wkEnd(false);}}
function wkEnd(ok){if(WK.on){renderer.shadowMap.enabled=WK.sm;renderer.toneMapping=WK.tm;}WK.on=false;renderer.domElement.style.filter='';
  if(WK.el){WK.el.remove();WK.el=null;}if(WK.s){try{WK.s.dispose();}catch(e){}WK.s=null;}
  try{parent.postMessage({marlowe3dWakeDone:{ok:!!ok}},'*');}catch(e){}}
function wkFrame(dt){WK.t=(performance.now()-WK.t0)/1000;   /* on the clock, so a slow phone doesn't stretch it */
  const sz=renderer.getSize(WK.sz),o=WK.s.frame(WK.t,dt,sz.x/Math.max(1,sz.y));renderer.render(WK.s.scene,WK.s.cam);
  const c=WK.lc,g=c.getContext('2d'),w=c.width=Math.round(innerWidth*Math.min(2,devicePixelRatio||1)),h=c.height=Math.round(innerHeight*Math.min(2,devicePixelRatio||1));g.clearRect(0,0,w,h);
  const lid=(1-o.op)*h*.5+2;g.fillStyle='#000';   /* eyelids, as in the 2D scene */
  if(o.op<1){g.beginPath();g.moveTo(-10,-10);g.lineTo(w+10,-10);g.lineTo(w+10,lid);g.quadraticCurveTo(w/2,lid+h*.18*o.op,-10,lid);g.closePath();g.fill();
    g.beginPath();g.moveTo(-10,h+10);g.lineTo(w+10,h+10);g.lineTo(w+10,h-lid);g.quadraticCurveTo(w/2,h-lid-h*.18*o.op,-10,h-lid);g.closePath();g.fill();}
  if(o.fade>0){g.fillStyle='rgba(0,0,0,'+o.fade.toFixed(3)+')';g.fillRect(0,0,w,h);}
  renderer.domElement.style.filter=o.blur>.3?'blur('+(o.blur*1.1).toFixed(1)+'px)':'';   /* CSS filter (Safari honours it; ctx.filter is never used) */
  if(WK.t>=WK.DUR)wkEnd(true);}
addEventListener('message',e=>{const d=e.data||{};if('marlowe3dWake' in d){if(d.marlowe3dWake)wkStart();else if(WK.on)wkEnd(false);}});   /* 0: the game gave up waiting */
'''

patch(P2, [
    ("addEventListener('message',e=>{const d=e.data||{};if('marlowe3dTalk' in d)PT.on=d.marlowe3dTalk;});\n",
     "addEventListener('message',e=>{const d=e.data||{};if('marlowe3dTalk' in d)PT.on=d.marlowe3dTalk;});\n" + PAGE),
    ("  if(CH.on)chFrame(dt,now);else styFrame(dt);renderer.render(scene,camera);ptFrame(now);",
     "  if(WK.on)wkFrame(dt);else{if(CH.on)chFrame(dt,now);else styFrame(dt);renderer.render(scene,camera);}ptFrame(now);   /* p54: the wake-up scene takes the screen while it plays */"),
])
print('p54 applied')
