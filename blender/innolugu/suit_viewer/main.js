// Innolugu's suit preview (18 Dec 2026): grey suit (the game's blazer), cream/gold striped tie, pocket square; A two-piece, B three-piece,
// each at two triangle counts. Glasses on / off (dropped, one cyan and one purple eye). Designed by Claude, no reference.
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
const VER=[['A','hi','A: two-piece'],['A','lo','A: fewer triangles'],['B','hi','B: three-piece (waistcoat)'],['B','lo','B: fewer triangles']];
const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setPixelRatio(Math.min(devicePixelRatio,2));r.outputColorSpace=THREE.SRGBColorSpace;
document.getElementById('v').appendChild(r.domElement);
const sc=new THREE.Scene();sc.background=new THREE.Color('#1c1e22');
sc.add(new THREE.HemisphereLight('#d8dce6','#5a5044',2.2));const dl=new THREE.DirectionalLight('#ffe2bc',2.2);dl.position.set(1.5,3.5,4);sc.add(dl);
const cam=new THREE.PerspectiveCamera(30,1,.05,60);const ctl=new OrbitControls(cam,r.domElement);ctl.enablePan=false;ctl.minDistance=.6;ctl.maxDistance=10;
const floor=new THREE.Mesh(new THREE.PlaneGeometry(6,6),new THREE.MeshStandardMaterial({color:'#3a3530',roughness:1}));floor.rotation.x=-Math.PI/2;sc.add(floor);
let vi=0,off=false,spin=false,mixer=null,eR=null,eL=null;const N={};
const VIEWS=[['Whole',[0,1.1,0],[.9,1.5,4.4]],['Chest',[0,1.55,0],[.25,1.6,1.25]],['Side',[0,1.4,0],[2.4,1.5,.3]],['Back',[0,1.3,0],[-1.2,1.6,-3.6]]];
function setView(v){ctl.target.set(...v[1]);cam.position.set(...v[2]);ctl.update();}
const tris=o=>{let n=0;o.traverse(m=>{if(m.isMesh)n+=(m.geometry.index?m.geometry.index.count:m.geometry.attributes.position.count)/3;});return n;};
function cnt(i){const [s,l]=VER[i];let n=0;for(const k of ['Top_blazer','Tie'+s+'_'+l,'Sq'+s+'_'+l].concat(s==='B'?['Vest_'+l]:[]))if(N[k])n+=tris(N[k]);return n;}
function apply(){const [s,l]=VER[vi];
  for(const k in N){if(/^(Tie|Sq|Vest)/.test(k))N[k].visible=k==='Tie'+s+'_'+l||k==='Sq'+s+'_'+l||(s==='B'&&k==='Vest_'+l);}
  if(N.Shades)N.Shades.visible=!off;if(N.Shades_floor)N.Shades_floor.visible=off;
  if(eR){eR.emissive.set(off?'#38e8ff':'#000');eL.emissive.set(off?'#b24bff':'#000');}ui();}
function ui(){const u=document.getElementById('ui');u.innerHTML='';
  VER.forEach((v,i)=>{const b=document.createElement('button');b.textContent=v[2]+' ('+cnt(i)+' tris)';b.className=i===vi?'on':'';b.onclick=()=>{vi=i;apply();};u.appendChild(b);});
  const g=document.createElement('button');g.textContent=off?'Below 30%: glasses off':'Glasses on';g.className=off?'on':'';g.onclick=()=>{off=!off;apply();};u.appendChild(g);
  for(const v of VIEWS){const b=document.createElement('button');b.textContent=v[0];b.onclick=()=>setView(v);u.appendChild(b);}
  const s=document.createElement('button');s.textContent=spin?'Stop':'Spin';s.onclick=()=>{spin=!spin;ui();};u.appendChild(s);
  document.getElementById('t').textContent="Innolugu's suit (tris = jacket + tie + square + waistcoat). Drag to turn.";}
(async()=>{const txt=await (await fetch('innolugu.txt')).text();
  const g=await new GLTFLoader().parseAsync(Uint8Array.from(atob(txt.trim()),c=>c.charCodeAt(0)).buffer,'');const p=g.scene;p.scale.setScalar(1.15);sc.add(p);
  p.traverse(o=>{if(o.isMesh){o.frustumCulled=false;const ms=Array.isArray(o.material)?o.material:[o.material];for(const m of ms){m.roughness=1;m.metalness=0;if(m.map){m.map.colorSpace=THREE.SRGBColorSpace;m.map.magFilter=THREE.NearestFilter;}
      if(m.name==='eye_black'){m.emissiveIntensity=2.2;eR=m;}if(m.name==='eye_black_L'){m.emissiveIntensity=2.2;eL=m;}}}
    if(o.name&&!N[o.name]&&(o.isMesh||o.isGroup||o.isSkinnedMesh))N[o.name]=o;});
  for(const k of ['Skin_collared'])if(N[k])N[k].visible=false;
  mixer=new THREE.AnimationMixer(p);const c=g.animations.find(a=>a.name==='Relaxed')||g.animations[0];if(c)mixer.clipAction(c).play();
  setView(VIEWS[0]);apply();window.READY=1;})();
function size(){const w=innerWidth,h=innerHeight;r.setSize(w,h);cam.aspect=w/h;cam.updateProjectionMatrix();}addEventListener('resize',size);size();
window.VIEW=(i,o,v)=>{vi=i;off=o;apply();setView(VIEWS[v]);if(mixer)mixer.update(.016);r.render(sc,cam);};
const clk=new THREE.Clock();
(function loop(t){requestAnimationFrame(loop);const dt=clk.getDelta();if(mixer)mixer.update(dt);
  if(off&&eR){eR.emissiveIntensity=1.6+.9*Math.sin(t*.009)*Math.sin(t*.0031)+(Math.random()<.03?-1.5:0);eL.emissiveIntensity=1.6+.9*Math.sin(t*.0077+1)*Math.sin(t*.0027)+(Math.random()<.03?-1.5:0);}
  if(spin){const q=cam.position.clone().sub(ctl.target);q.applyAxisAngle(new THREE.Vector3(0,1,0),.006);cam.position.copy(ctl.target).add(q);}ctl.update();r.render(sc,cam);})(0);
