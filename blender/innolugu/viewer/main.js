// Innolugu's server racks preview (18 Dec 2026): three triangle counts, with Innolugu (hair C, stand-in clothes) for scale.
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
const VER=[['rack_A','A: three cabinets, most detail'],['rack_B','B: fewer triangles'],['rack_C','C: two cabinets, fewest']];
const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setPixelRatio(Math.min(devicePixelRatio,2));r.outputColorSpace=THREE.SRGBColorSpace;
document.getElementById('v').appendChild(r.domElement);
const sc=new THREE.Scene();sc.background=new THREE.Color('#1c1e22');
sc.add(new THREE.HemisphereLight('#d8dce6','#5a5044',2.2));const dl=new THREE.DirectionalLight('#ffe2bc',2.2);dl.position.set(2.5,3.5,4);sc.add(dl);
const cam=new THREE.PerspectiveCamera(35,1,.05,60);const ctl=new OrbitControls(cam,r.domElement);ctl.enablePan=false;ctl.minDistance=1;ctl.maxDistance=14;
ctl.target.set(0,1.1,0);cam.position.set(1,1.6,6.6);
const floor=new THREE.Mesh(new THREE.PlaneGeometry(8,8),new THREE.MeshStandardMaterial({color:'#3a3530',roughness:1}));floor.rotation.x=-Math.PI/2;sc.add(floor);
sc.add(new THREE.GridHelper(8,7,'#4a4540','#423d38'));   // 1.15 m tiles roughly
let cur=0,spin=false,blink=true;const racks={},leds=[];
const tris=o=>{let n=0;o.traverse(m=>{if(m.isMesh)n+=(m.geometry.index?m.geometry.index.count:m.geometry.attributes.position.count)/3;});return n;};
function show(i){cur=i;for(const [k] of VER)if(racks[k])racks[k].visible=k===VER[i][0];ui();}
function ui(){const u=document.getElementById('ui');u.innerHTML='';
  VER.forEach(([k,l],i)=>{const b=document.createElement('button');b.textContent=l+(racks[k]?' ('+tris(racks[k])+' tris)':'');b.className=i===cur?'on':'';b.onclick=()=>show(i);u.appendChild(b);});
  for(const [l,f] of [['Front',()=>cam.position.set(1,1.5,6.6)],['Side',()=>cam.position.set(4.6,1.6,.6)],['Back',()=>cam.position.set(-2,2.4,-4)],[blink?'Lights: blinking':'Lights: steady',()=>{blink=!blink;ui();}],[spin?'Stop':'Spin',()=>{spin=!spin;ui();}]]){
    const b=document.createElement('button');b.textContent=l;b.onclick=f;u.appendChild(b);}
  document.getElementById('t').textContent="Innolugu's server racks (designed by Claude). Drag to turn.";}
const glb=async f=>{const txt=await (await fetch(f)).text();return new GLTFLoader().parseAsync(Uint8Array.from(atob(txt.trim()),c=>c.charCodeAt(0)).buffer,'');};
(async()=>{for(const [k] of VER){const g=await glb(k+'.txt');const o=g.scene;racks[k]=o;sc.add(o);   // front faces you; cables run off the back
    o.traverse(m=>{if(m.isMesh){m.material.roughness=1;m.material.metalness=0;if(m.material.map)m.material.map.colorSpace=THREE.SRGBColorSpace;if(m.material.emissiveMap){m.material.emissiveMap.colorSpace=THREE.SRGBColorSpace;m.material.emissive.set('#ffffff');leds.push(m.material);}}});}
  try{const g=await glb('inno_hair.txt');const p=g.scene;p.position.set(2.3,0,.6);p.rotation.y=0;p.scale.setScalar(1.15);
    p.traverse(o=>{if(o.isMesh){o.frustumCulled=false;if(o.material.map)o.material.map.colorSpace=THREE.SRGBColorSpace;}if(/^Hair_inno$|^Hair_innoB$/.test(o.name))o.visible=false;});sc.add(p);}catch(e){}
  show(0);window.READY=1;})();
function size(){const w=innerWidth,h=innerHeight;r.setSize(w,h);cam.aspect=w/h;cam.updateProjectionMatrix();}addEventListener('resize',size);size();
window.VIEW=(i,p)=>{show(i);cam.position.set(...p);ctl.update();r.render(sc,cam);};
(function loop(t){requestAnimationFrame(loop);for(const m of leds)m.emissiveIntensity=blink?(.55+.45*Math.sin(t*.011+m.id)*Math.sin(t*.0037)):1;
  if(spin){const p=cam.position.clone().sub(ctl.target);p.applyAxisAngle(new THREE.Vector3(0,1,0),.006);cam.position.copy(ctl.target).add(p);}ctl.update();r.render(sc,cam);})(0);
