import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
import {MeshoptDecoder} from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import * as SkeletonUtils from 'three/examples/jsm/utils/SkeletonUtils.js';
/* Marlowe pet turtle, Canal Snapper in 3D: preview of two designs at three sizes each, next to the player (17 Dec 2026).
   The turtles are designed by Claude from the game's 2D drawing, no other reference; the player is the game's own model and look code. */
const INIT={};let model=null,cur=null,doing=null;const player={moving:false,path:[]};const SK={kind:null};
const scene=new THREE.Scene();
/*__GAME_CODE__*/
const $=i=>document.getElementById(i);
const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setPixelRatio(Math.min(devicePixelRatio,2));r.outputColorSpace=THREE.SRGBColorSpace;
r.toneMapping=THREE.ACESFilmicToneMapping;r.toneMappingExposure=1.05;r.shadowMap.enabled=true;r.shadowMap.type=THREE.PCFSoftShadowMap;$('v').appendChild(r.domElement);
scene.background=new THREE.Color('#9aa6ab');
const cam=new THREE.PerspectiveCamera(40,1,.02,60);const ctl=new OrbitControls(cam,r.domElement);ctl.enablePan=true;
scene.add(new THREE.HemisphereLight('#dde6ee','#5d5440',1.35));
const sun=new THREE.DirectionalLight('#fff1dc',2.3);sun.position.set(-3,5,3);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-2,right:2,top:2,bottom:-2,near:.5,far:15});sun.shadow.bias=-.0005;scene.add(sun);
const gr=new THREE.Mesh(new THREE.PlaneGeometry(12,12),new THREE.MeshStandardMaterial({color:'#5e7140',roughness:1}));gr.rotation.x=-Math.PI/2;gr.receiveShadow=true;scene.add(gr);
const TRIS=window.TURTLE_TRIS,FN=window.FORM_NAMES,FX=window.FORM_TEXT;let O='snapper',Lv='mid',walk=true,near=true;const T={};let you=null;
$('forms').innerHTML=Object.keys(FN).map(k=>`<button data-o="${k}" aria-pressed="false">${FN[k]}</button>`).join('');
function show(){for(const k in T)T[k].root.visible=k===O+'_'+Lv;document.querySelectorAll('[data-o]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.o===O));document.querySelectorAll('[data-l]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.l===Lv));
  $('cap').innerHTML='<b>'+FN[O]+'</b>: '+FX[O]+' <b>'+TRIS[O+'_'+Lv]+' triangles.</b><small>'+(O==='snapper'?'Approved by Cam (17 Dec). ':'')+'Designed by Claude from the game\'s 2D drawings, no other reference. Your character is the game\'s own model, for size.</small>';}
document.querySelectorAll('[data-o]').forEach(b=>b.onclick=()=>{O=b.dataset.o;show();});
document.querySelectorAll('[data-l]').forEach(b=>b.onclick=()=>{Lv=b.dataset.l;show();});
$('walk').onclick=e=>{walk=!walk;e.currentTarget.setAttribute('aria-pressed',walk);};
function view(){if(near){const y=.25;cam.position.set(1.0,y+.4,1.2);ctl.target.set(.45,y,.2);}else{cam.position.set(2.2,1.5,2.8);ctl.target.set(.2,.6,0);}ctl.update();}
$('near').onclick=e=>{near=!near;e.currentTarget.setAttribute('aria-pressed',near);view();};
function size(){const w=innerWidth,h=innerHeight;r.setSize(w,h);cam.aspect=w/h;cam.updateProjectionMatrix();}addEventListener('resize',size);
/* a walk made of turning the parts at their joints (no skeleton): diagonal legs together (A), or a waddle (B) */
function pose(t,o){const P=T[o.k].parts,w=walk?1:0,s=Math.sin(t*7),c=Math.cos(t*7);
  if(false){for(const [n,ph] of [['Leg_FL',0],['Leg_BR',0],['Leg_FR',Math.PI],['Leg_BL',Math.PI]]){const p=P[n];if(p){p.rotation.x=w*.38*Math.sin(t*7+ph);p.rotation.z=w*.08*Math.cos(t*7+ph);}}
    P.Body.position.y=P.Body.userData.y+w*.004*Math.abs(c);P.Head.rotation.y=.12*Math.sin(t*.9)+w*.05*s;P.Head.rotation.x=.04*Math.sin(t*1.3);P.Tail.rotation.y=w*.18*c;}
  else{P.Leg_L.rotation.x=w*.45*s;P.Leg_R.rotation.x=-w*.45*s;P.Arm_L.rotation.x=-w*.35*s;P.Arm_R.rotation.x=w*.35*s;T[o.k].root.rotation.z=w*.06*s;T[o.k].root.position.y=w*.008*Math.abs(c);
    P.Head.rotation.y=.12*Math.sin(t*.9);P.Tail.rotation.y=w*.25*c;}}
function start(buf){const L=new GLTFLoader();L.setMeshoptDecoder(MeshoptDecoder);L.parse(buf,'',g=>{GLTF0=g;model=g.scene;
  const c=SkeletonUtils.clone(g.scene);delete c.userData.armB;you=npcDress(c,{look:{top:'longsleeve',legs:'jeans',hair:'crop',beard:'',skin:'#c99a76',hairC:'#5e4330',topC:'#556040',top2:'#e8e4dc',legC:'#34425e',shoeC:'#e8e4dc'}});
  you.traverse(o=>{if(o.name.startsWith('Held_'))o.visible=false;if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}});scene.add(you);you.position.set(-.35,0,0);you.rotation.y=.5;
  const mx=new THREE.AnimationMixer(you),cl=g.animations.find(c=>c.name==='Relaxed');if(cl)mx.clipAction(cl).play();
  let n=0;const keys=Object.keys(window.TURTLES);for(const k of keys){const s=atob(window.TURTLES[k]),a=new Uint8Array(s.length);for(let i=0;i<s.length;i++)a[i]=s.charCodeAt(i);
    new GLTFLoader().parse(a.buffer,'',t=>{const root=t.scene;root.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}});root.position.set(.45,0,.2);root.rotation.y=-.6;scene.add(root);
      const parts={};root.traverse(o=>{if(/^(Body|Head|Tail|Leg_|Arm_)/.test(o.name)&&!parts[o.name.replace(/_\d+$/,'')])parts[o.name]=o;});if(parts.Body)parts.Body.userData.y=parts.Body.position.y;
      if(k.startsWith('lanternback')){const L=new THREE.PointLight('#ffd27a',.6,1.2,2);L.position.set(0,.21,.12);root.add(L);}T[k]={root,parts};if(++n===keys.length){show();view();size();$('load').remove();window.ready=true;}});}
  const clock=new THREE.Clock();let t=0;r.setAnimationLoop(()=>{const dt=Math.min(.05,clock.getDelta());if(!window.__freeze)t+=dt;armPre(you);mx.update(dt);armPost(you);pitPost(you);
    for(const k in T)if(T[k].root.visible)pose(t,{k});ctl.update();r.render(scene,cam);});},e=>{$('load').textContent='Could not load: '+e;});}
(async()=>{if(window.GLB_B64){const s=atob(window.GLB_B64),a=new Uint8Array(s.length);for(let i=0;i<s.length;i++)a[i]=s.charCodeAt(i);start(a.buffer);return;}
  const res=await fetch('player.txt'),rd=res.body.getReader(),parts=[];let got=0;
  for(;;){const {done,value}=await rd.read();if(done)break;parts.push(value);got+=value.length;$('pct').textContent=(got/1048576).toFixed(1)+' MB';}
  const txt=new TextDecoder().decode(await new Blob(parts).arrayBuffer()).trim(),bin=atob(txt),a=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)a[i]=bin.charCodeAt(i);start(a.buffer);})().catch(e=>{$('load').textContent='Could not load: '+e;});
window.__set=(o,l,w,nr)=>{O=o;Lv=l;walk=w;near=nr;show();view();};
window.__cam=(p,tg)=>{cam.position.set(...p);ctl.target.set(...tg);ctl.update();};
