// Innolugu's look preview (18 Dec 2026): hair C, the game's sunglasses, and where they go when they come off at 30%. Designed by Claude, no reference.
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
const GL=[['Shades','Glasses on (above 30%)'],['Shades_up','A: pushed up on his forehead'],['Shades_collar','B: hooked in his collar'],['Shades_floor','C: dropped on the floor']];
const EY=[['none','Eyes: plain'],[['#38e8ff','#b24bff'],'Eyes: cyan right, purple left'],[['#b24bff','#38e8ff'],'Eyes: purple right, cyan left']];
const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setPixelRatio(Math.min(devicePixelRatio,2));r.outputColorSpace=THREE.SRGBColorSpace;
document.getElementById('v').appendChild(r.domElement);
const sc=new THREE.Scene();sc.background=new THREE.Color('#1c1e22');
sc.add(new THREE.HemisphereLight('#d8dce6','#5a5044',2.2));const dl=new THREE.DirectionalLight('#ffe2bc',2.2);dl.position.set(1.5,3.5,4);sc.add(dl);
const cam=new THREE.PerspectiveCamera(30,1,.05,60);const ctl=new OrbitControls(cam,r.domElement);ctl.enablePan=false;ctl.minDistance=.6;ctl.maxDistance=10;
const floor=new THREE.Mesh(new THREE.PlaneGeometry(6,6),new THREE.MeshStandardMaterial({color:'#3a3530',roughness:1}));floor.rotation.x=-Math.PI/2;sc.add(floor);
let gi=3,ei=1,spin=false,eyeMat=null,eyeL=null,mixer=null;const parts={};
const VIEWS=[['Whole',[0,1.1,0],[.9,1.5,4.4]],['Head',[0,1.95,0],[.35,2.0,1.35]],['Head side',[0,1.95,0],[1.4,2.0,.1]],['Chest',[0,1.6,0],[.3,1.65,1.2]],['Floor',[-.37,.05,.44],[.2,.9,1.6]]];
function setView(v){ctl.target.set(...v[1]);cam.position.set(...v[2]);ctl.update();}
function apply(){for(const [k] of GL)if(parts[k])parts[k].visible=k===GL[gi][0];
  if(eyeMat&&eyeL){const c=EY[gi===0?0:ei][0];if(c==='none'){eyeMat.emissive.set('#000');eyeL.emissive.set('#000');}else{eyeMat.emissive.set(c[0]);eyeL.emissive.set(c[1]);}}ui();}
function ui(){const u=document.getElementById('ui');u.innerHTML='';
  const row=(list,cur,f)=>list.forEach(([k,l],i)=>{const b=document.createElement('button');b.textContent=l;b.className=i===cur?'on':'';b.onclick=()=>f(i);u.appendChild(b);});
  row(GL,gi,i=>{gi=i;apply();});row(EY,ei,i=>{ei=i;apply();});
  for(const v of VIEWS){const b=document.createElement('button');b.textContent=v[0];b.onclick=()=>setView(v);u.appendChild(b);}
  const s=document.createElement('button');s.textContent=spin?'Stop':'Spin';s.onclick=()=>{spin=!spin;ui();};u.appendChild(s);
  document.getElementById('t').textContent="Innolugu: hair C, glasses dropped on the floor (C), one cyan and one purple eye. Drag to turn.";}
(async()=>{const txt=await (await fetch('innolugu.txt')).text();
  const g=await new GLTFLoader().parseAsync(Uint8Array.from(atob(txt.trim()),c=>c.charCodeAt(0)).buffer,'');const p=g.scene;p.scale.setScalar(1.15);sc.add(p);
  p.traverse(o=>{if(o.isMesh){o.frustumCulled=false;const ms=Array.isArray(o.material)?o.material:[o.material];for(const m of ms){m.roughness=1;m.metalness=0;if(m.map)m.map.colorSpace=THREE.SRGBColorSpace;if(m.name==='eye_black'){m.emissiveIntensity=2.2;eyeMat=m;}if(m.name==='eye_black_L'){m.emissiveIntensity=2.2;eyeL=m;}}}
    if(/^Shades/.test(o.name)&&!parts[o.name])parts[o.name]=o;});
  for(const k in parts){const o=parts[k];o.traverse(m=>{if(m.isMesh&&m.material&&/lens/.test(m.material.name)){m.material.roughness=.35;}});}
  mixer=new THREE.AnimationMixer(p);const c=g.animations.find(a=>a.name==='Relaxed')||g.animations[0];if(c)mixer.clipAction(c).play();
  setView(VIEWS[0]);apply();window.READY=1;})();
function size(){const w=innerWidth,h=innerHeight;r.setSize(w,h);cam.aspect=w/h;cam.updateProjectionMatrix();}addEventListener('resize',size);size();
window.VIEW=(g,e,v)=>{gi=g;ei=e;apply();setView(VIEWS[v]);if(mixer)mixer.update(.016);r.render(sc,cam);};
const clk=new THREE.Clock();
(function loop(t){requestAnimationFrame(loop);const dt=clk.getDelta();if(mixer)mixer.update(dt);
  if(eyeMat&&gi>0&&ei>0){eyeMat.emissiveIntensity=1.6+.9*Math.sin(t*.009)*Math.sin(t*.0031)+(Math.random()<.03?-1.5:0);eyeL.emissiveIntensity=1.6+.9*Math.sin(t*.0077+1)*Math.sin(t*.0027)+(Math.random()<.03?-1.5:0);}   // flicker and glitch like Sable City eyes
  if(spin){const q=cam.position.clone().sub(ctl.target);q.applyAxisAngle(new THREE.Vector3(0,1,0),.006);cam.position.copy(ctl.target).add(q);}ctl.update();r.render(sc,cam);})(0);
