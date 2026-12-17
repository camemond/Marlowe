import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
import {MeshoptDecoder} from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import * as SkeletonUtils from 'three/examples/jsm/utils/SkeletonUtils.js';
/* Marlowe: the blackout wake-up scene in 3D, three versions to compare (17 Dec 2026, Cam: "lets see all 3").
   The room at 18 Juniper Court as the 2D scene drew it (povDraw in index.html): the same size, boarded window, dead bulb,
   tally marks, water stain, candle on the floor, Gus Marsh writing at a desk. The room pieces are designed by Claude, no
   reference. Gus and the player are dressed by the game's own look code, pasted in by build.py.
   Coordinates: the 2D scene's (x, depth, height) is three's (x, height, -depth). */
const INIT={};let model=null,cur=null,doing=null;const player={moving:false,path:[]};const SK={kind:null};
const scene=new THREE.Scene();
/*__GAME_CODE__*/
const $=i=>document.getElementById(i);

/* ---------------------------------------------------------------- renderer */
const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setPixelRatio(Math.min(devicePixelRatio,2));r.outputColorSpace=THREE.SRGBColorSpace;
r.toneMapping=THREE.ACESFilmicToneMapping;r.toneMappingExposure=1.05;r.shadowMap.enabled=true;r.shadowMap.type=THREE.PCFSoftShadowMap;$('v').appendChild(r.domElement);
scene.background=new THREE.Color('#050403');
const cam=new THREE.PerspectiveCamera(62,1,.02,40);const ctl=new OrbitControls(cam,r.domElement);ctl.enabled=false;ctl.enablePan=false;

/* ---------------------------------------------------------------- the room (2D: x -1.8..2.0, depth .55..3.2 (and on behind you), height 2.5) */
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

/* ---------------------------------------------------------------- people */
let GLTF=null;const P={};
function person(look){const c=SkeletonUtils.clone(GLTF.scene);delete c.userData.armB;const n=npcDress(c,{look});n.traverse(o=>{if(o.name.startsWith('Held_'))o.visible=false;if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}});scene.add(n);
  const mx=new THREE.AnimationMixer(n);return {n,mx,clip:k=>GLTF.animations.find(c=>c.name===k)};}
const V1=new THREE.Vector3(),V2=new THREE.Vector3(),Q1=new THREE.Quaternion(),E1=new THREE.Euler();
const bone=(p,k)=>p.n.getObjectByName(k);
/* Gus sits (SitLoop) with the arms of the game's work-at-a-counter motion (WorkLoop): both clips are the game's own, mixed per bone */
const ARMB=/^(shoulder|upper_arm|forearm|hand)/;
function setupGus(){const g=P.gus=person(window.WAKE_LOOKS.augie);const sit=g.clip('SitLoop'),wk=g.clip('WorkLoop');
  const legs=new THREE.AnimationClip('SitBody',sit.duration,sit.tracks.filter(t=>!ARMB.test(t.name))),arms=new THREE.AnimationClip('WorkArms',wk.duration,wk.tracks.filter(t=>ARMB.test(t.name)));
  g.mx.clipAction(legs).play();g.arms=g.mx.clipAction(arms);g.arms.play();
  /* Cam, 17 Dec: "move and lift a little less": the work motion is mixed half and half with its own first frame held still */
  const still=g.mx.clipAction(arms.clone());still.play();still.time=0;still.paused=true;g.arms.setEffectiveWeight(window.__amp??ARM_AMP);still.setEffectiveWeight(1-(window.__amp??ARM_AMP));g.still=still;g.n.rotation.y=-Math.PI/2;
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
function setupYou(){const y=P.you=person({top:'longsleeve',legs:'jeans',hair:'crop',beard:'',skin:'#c99a76',hairC:'#5e4330',topC:'#556040',top2:'#e8e4dc',legC:'#34425e',shoeC:'#e8e4dc'});
  const c=y.clip('Die'),a=y.mx.clipAction(c);a.play();a.time=c.duration-.001;a.paused=true;y.mx.update(0);y.n.updateMatrixWorld(true);
  /* lie with your head toward Gus and your feet toward the back wall */
  bone(y,'head').getWorldPosition(V1);bone(y,'hips').getWorldPosition(V2);const ang=Math.atan2(V1.x-V2.x,V1.z-V2.z);y.n.rotation.y=-ang;   /* head toward Gus (+z), feet toward the back wall */y.n.updateMatrixWorld(true);
  bone(y,'head').getWorldPosition(V1);y.n.position.x+=-.05-V1.x;y.n.position.z+=.05-V1.z;y.n.updateMatrixWorld(true);y.hq=bone(y,'head').quaternion.clone();}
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
  if(window.__amp!=null){g.arms.setEffectiveWeight(window.__amp);g.still.setEffectiveWeight(1-window.__amp);}const lift=window.__lift??ARM_LIFT;for(const k of ['upper_armR','upper_armL'])worldTurn(bone(g,k),Q1.setFromAxisAngle(ZAX,-lift));const abd=window.__abd??ARM_OUT;worldTurn(bone(g,'upper_armR'),Q1.setFromAxisAngle(XAX,abd));worldTurn(bone(g,'upper_armL'),Q1.setFromAxisAngle(XAX,-abd));
  hd.quaternion.multiply(Q1.setFromEuler(E1.set(.3+Math.sin(t*.6)*.025,0,0)));
  if(!window.__noPit)pitPost(g.n);   /* the game's armpit fix: the body's ArmUp keys follow how far each arm is raised */
  /* the shadow copy follows */
  g.sh.position.copy(g.n.position);g.sh.quaternion.copy(g.n.quaternion);for(const [a,b] of g.pairs){b.position.copy(a.position);b.quaternion.copy(a.quaternion);b.scale.copy(a.scale);}
  g.shHead.scale.set(1,window.__shHead??SHADOW_HEAD,1);
  for(const [a,b] of g.mpairs)for(let i=0;i<a.morphTargetInfluences.length;i++)b.morphTargetInfluences[i]=a.morphTargetInfluences[i];}
let ARM_LIFT=.16,ARM_AMP=.5,ARM_OUT=.3;   /* Cam: "clipping at his armpit": upper arms turned out from the chest so the sleeves clear the torso */
   /* Cam: "move and lift a little less". Measured: lowest finger .608 m, desk top .603 m (underside .573, knees about .56) */

/* ---------------------------------------------------------------- the three versions */
const EYE=new THREE.Vector3(-.05,.2,.05),LOOK0=new THREE.Vector3(.15,1.55,-3.2);
const OPT={A:{dur:9.5,cap:'A: the same shot as now, in 3D. You lie on the floor looking up; a candle behind Gus Marsh throws his shadow big on the wall in front of you while he writes. Only his shadow is seen.'},
 B:{dur:13,cap:'B: as A, then your eyes roll back to Gus Marsh himself, just behind your head, writing at the desk, before it fades.'},
 C:{dur:11,cap:'C: seen from above. You lie on the floor near Gus Marsh and come round (your head stirs); Gus Marsh writes at the desk.'}};
let O='A',t=0,free=false;
const lidC=$('lid'),lg=lidC.getContext('2d');
/* how open your eyes are (the 2D scene's curve) and how blurred */
const opA=T=>T<1.2?T/1.2*.25:T<2?.25-(T-1.2)/.8*.22:T<3.2?.03+(T-2)/1.2*.55:T<3.6?.58-(T-3.2)/.4*.4:Math.min(1,.18+(T-3.6)/1.6*.82);
const ease=x=>x<=0?0:x>=1?1:x*x*(3-2*x);
const TG=new THREE.Vector3();
function shot(T){const dur=OPT[O].dur;let op=1,blur=0,fade=0;
  if(O==='A'||O==='B'){op=opA(T);blur=Math.max(0,10-T*1.8);
    const sway=Math.sin(T*.7)*.01;cam.fov=62;cam.position.set(EYE.x+sway,EYE.y,EYE.z);TG.copy(LOOK0);
    if(O==='B'){P.gus.n.updateMatrixWorld(true);bone(P.gus,'head').getWorldPosition(V1);V1.y-=.1;const k=ease((T-5.8)/3.2);TG.lerp(V1,k);cam.position.y+=k*.04;}
    cam.lookAt(TG);}
  else{op=1;blur=Math.max(0,4-T*1.4);
    const k=ease(T/dur);cam.fov=42;cam.position.set(1.6-k*.35,2.3-k*.4,-2.7+k*.6);TG.set(.05,.35,.35);cam.lookAt(TG);
    /* your eyes: shut, a flicker, then open; your head turns toward the candle and back */
    const y=P.you,b=T<2.4?1:T<2.7?0:T<3.0?1:T<4.4?1-ease((T-3)/1.4):(T%3.4)<.12?1:0;
    y.n.traverse(o=>{const d=o.morphTargetDictionary;if(d&&d.Blink!==undefined)o.morphTargetInfluences[d.Blink]=b;});
    bone(y,'head').quaternion.copy(y.hq).multiply(Q1.setFromEuler(E1.set(0,0,ease((T-4.2)/1.5)*.35-ease((T-7.5)/1.5)*.2)));}
  if(T<1&&O==='C')fade=1-T;if(T>dur-1.2)fade=Math.min(1,(T-(dur-1.2))/1.2);
  cam.updateProjectionMatrix();return {op,blur,fade};}
function overlay(o){const w=lidC.width=Math.round(innerWidth*Math.min(2,devicePixelRatio)),h=lidC.height=Math.round(innerHeight*Math.min(2,devicePixelRatio));lg.clearRect(0,0,w,h);
  if(free){r.domElement.style.filter='';return;}const lid=(1-o.op)*h*.5+2;lg.fillStyle='#000';
  if(o.op<1){lg.beginPath();lg.moveTo(-10,-10);lg.lineTo(w+10,-10);lg.lineTo(w+10,lid);lg.quadraticCurveTo(w/2,lid+h*.18*o.op,-10,lid);lg.closePath();lg.fill();
    lg.beginPath();lg.moveTo(-10,h+10);lg.lineTo(w+10,h+10);lg.lineTo(w+10,h-lid);lg.quadraticCurveTo(w/2,h-lid-h*.18*o.op,-10,h-lid);lg.closePath();lg.fill();}
  if(o.fade>0){lg.fillStyle='rgba(0,0,0,'+o.fade.toFixed(3)+')';lg.fillRect(0,0,w,h);}
  r.domElement.style.filter=o.blur>.3?'blur('+(o.blur*1.1).toFixed(1)+'px)':'';}
function pick(k){O=k;t=0;document.querySelectorAll('[data-o]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.o===k));P.you.n.visible=k==='C';$('cap').innerHTML=OPT[k].cap+'<small>Room, desk, chair, candle and window designed by Claude, no reference. Gus Marsh and your character are the game\'s own models.</small>';}
document.querySelectorAll('[data-o]').forEach(b=>b.onclick=()=>pick(b.dataset.o));
$('replay').onclick=()=>{t=0;};
$('free').onclick=e=>{free=!free;e.currentTarget.setAttribute('aria-pressed',free);ctl.enabled=free;if(free){cam.fov=55;cam.updateProjectionMatrix();cam.position.set(1.6,1.9,1.6);ctl.target.set(-.1,.6,-1.2);ctl.update();}};
function size(){const w=innerWidth,h=innerHeight;r.setSize(w,h);cam.aspect=w/h;cam.updateProjectionMatrix();}
addEventListener('resize',size);

/* ---------------------------------------------------------------- load and run */
function start(buf){const L=new GLTFLoader();L.setMeshoptDecoder(MeshoptDecoder);L.parse(buf,'',g=>{GLTF=g;model=g.scene;setupGus();setupYou();pick('A');size();$('load').remove();window.ready=true;
  let last=performance.now();r.setAnimationLoop(now=>{const dt=Math.min(.05,(now-last)/1000);last=now;if(!window.__freeze){t+=dt;if(t>OPT[O].dur+1)t=0;}
    gusFrame(t,dt);const fl=.86+.08*Math.sin(t*9.3)+.06*Math.sin(t*23.7);candle.intensity=9*fl;flame.scale.set(1,2.2*fl,1);
    candle.position.set(CAND.x+Math.sin(t*13.1)*.0012,CAND.y+.27,CAND.z+Math.cos(t*9.7)*.001);
    let o={op:1,blur:0,fade:0};if(free)ctl.update();else o=shot(t);overlay(o);r.render(scene,cam);});},e=>{$('load').textContent='Could not load the model: '+e;});}
(async()=>{if(window.GLB_B64){const s=atob(window.GLB_B64),a=new Uint8Array(s.length);for(let i=0;i<s.length;i++)a[i]=s.charCodeAt(i);start(a.buffer);return;}
  const res=await fetch('player.txt'),rd=res.body.getReader(),parts=[];let got=0;
  for(;;){const {done,value}=await rd.read();if(done)break;parts.push(value);got+=value.length;$('pct').textContent=(got/1048576).toFixed(1)+' MB';}
  const txt=new TextDecoder().decode(await new Blob(parts).arrayBuffer()).trim(),bin=atob(txt),a=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)a[i]=bin.charCodeAt(i);start(a.buffer);})().catch(e=>{$('load').textContent='Could not load the model: '+e;});
/* for checking: show one version at one moment */
window.__at=(k,tt)=>{pick(k);t=tt;window.__freeze=true;};
window.__free=(p,tg)=>{free=true;ctl.enabled=true;cam.fov=55;cam.updateProjectionMatrix();cam.position.set(...p);ctl.target.set(...tg);ctl.update();};
window.__handMin=()=>{const g=P.gus;g.n.updateMatrixWorld(true);let m=9,v=new THREE.Vector3();g.n.traverse(o=>{if(o.isSkinnedMesh&&(o.name==='Hands'||(o.parent&&o.parent.name==='Hands'))){const n=o.geometry.attributes.position.count;for(let i=0;i<n;i++){o.getVertexPosition(i,v);o.localToWorld(v);if(v.x<.3&&v.y<m)m=v.y;}}});return +m.toFixed(3);};
window.__mark=()=>{const g=P.gus;g.n.traverse(o=>{if(!o.isMesh||!(o.name==='Head'||(o.parent&&o.parent.name==='Head')))return;const mn=(o.material.name||'').split('.')[0];if(mn!=='skin')return;
  const ge=o.geometry,p=ge.attributes.position,c=new Float32Array(p.count*3);for(let i=0;i<p.count;i++){const x=Math.abs(p.getX(i)),y=p.getY(i),on=x>.10&&x<.46&&y>1.12&&y<1.40;c[i*3]=on?1:0;c[i*3+2]=on?1:0;}
  ge.setAttribute('color',new THREE.BufferAttribute(c,3));o.material=new THREE.MeshBasicMaterial({vertexColors:true});});return 1;};
window.__count=()=>{r.render(scene,cam);const gl=r.getContext(),w=gl.drawingBufferWidth,h=gl.drawingBufferHeight,b=new Uint8Array(w*h*4);gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,b);let n=0;for(let i=0;i<b.length;i+=4)if(b[i]>150&&b[i+2]>150&&b[i+1]<80)n++;return n;};
window.__headQ=()=>{const b=P.gus.n.getObjectByName('head');return b.quaternion.toArray().map(v=>+v.toFixed(3));};
window.__bone=(who,n)=>{const b=P[who].n.getObjectByName(n);P[who].n.updateMatrixWorld(true);return b.getWorldPosition(new THREE.Vector3()).toArray().map(v=>+v.toFixed(3));};
