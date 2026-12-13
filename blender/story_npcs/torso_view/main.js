import * as THREE from 'three';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
{
const $=id=>document.getElementById(id);
const view=$('view');
const R=new THREE.WebGLRenderer({antialias:true});R.setPixelRatio(Math.min(2,devicePixelRatio));R.outputColorSpace=THREE.SRGBColorSpace;view.appendChild(R.domElement);
const scene=new THREE.Scene();scene.background=new THREE.Color('#2b2d31');
const cam=new THREE.PerspectiveCamera(30,1,.05,50);cam.position.set(0,1.3,3.2);
const ctl=new OrbitControls(cam,R.domElement);ctl.target.set(0,1.1,0);ctl.enableDamping=true;ctl.minDistance=.4;ctl.maxDistance=6;ctl.update();
scene.add(new THREE.HemisphereLight('#f4f1ea','#4a4640',1.6));
const sun=new THREE.DirectionalLight('#fff6e8',2.2);sun.position.set(1.5,3,2.5);scene.add(sun);
const rim=new THREE.DirectionalLight('#cfe0ff',.9);rim.position.set(-2,2,-2.5);scene.add(rim);
const floor=new THREE.Mesh(new THREE.CircleGeometry(1.2,48),new THREE.MeshLambertMaterial({color:'#3a3c41'}));floor.rotation.x=-Math.PI/2;scene.add(floor);
const grid=new THREE.PolarGridHelper(1.2,8,4,48,'#4c4f55','#44474c');grid.position.y=.002;scene.add(grid);
const hx=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)),toh=a=>'#'+a.map(v=>Math.max(0,Math.min(255,Math.round(v))).toString(16).padStart(2,'0')).join('');
const mixc=(a,b,t)=>{a=hx(a);b=hx(b);return toh(a.map((v,i)=>v+(b[i]-v)*t));},shc=(a,k)=>toh(hx(a).map(v=>v*k));
const SK='#c89a72',LEG='#3a3a44',SH='#1a1a1a',HAIR='#3a2a20';
const COL={skin:SK,torso_skin:SK,lip:mixc(SK,'#2e1814',.7),brow:shc(HAIR,.68),jeans:LEG,jeans_seam:shc(LEG,.82),shoe:SH,laces:shc(SH,.86),sole:shc(SH,.6),hawaii_collar:'#dbdbdb'};
const ST={shirt:true,ghost:false,tint:false,wire:false,heavy:true,pose:'Relaxed',play:true};
let model,mixer,ACT={},cur,shirt=[],torsoMats=[],all=[];
function fit(){const w=view.clientWidth,h=view.clientHeight;R.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix();}
new ResizeObserver(fit).observe(view);fit();
const bin=atob(GLB),buf=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)buf[i]=bin.charCodeAt(i);
new GLTFLoader().parse(buf.buffer,'',g=>{
  model=g.scene;scene.add(model);
  model.traverse(o=>{if(!o.isMesh)return;o.frustumCulled=false;all.push(o);
    for(const m of [].concat(o.material)){m.roughness=1;m.metalness=0;const n=m.name.split('.')[0];if(COL[n])m.color.set(COL[n]);if(n==='torso_skin')torsoMats.push(m);}
    if(o.name.startsWith('Top_hawaii'))shirt.push(o);if(o.name==='Skin_hawaii')o.visible=false;});/* the body's own arms replace the per-shirt arm patch */
  mixer=new THREE.AnimationMixer(model);for(const c of g.animations)ACT[c.name]=mixer.clipAction(c);
  const tri=f=>{let n=0;model.traverse(o=>{if(o.isMesh&&f(o))n+=(o.geometry.index?o.geometry.index.count:o.geometry.attributes.position.count)/3;});return n;};
  let tt=0;model.traverse(o=>{if(o.isMesh&&o.material.name==='torso_skin')tt+=o.geometry.index.count/3;});
  $('stats').textContent=`Torso ${tt} tris · shirt ${tri(o=>shirt.includes(o))} tris · whole model ${tri(()=>true)} tris`;
  apply();setPose('Relaxed');$('load').remove();
},e=>{$('load').textContent='Could not load the model: '+e;});
function apply(){if(!model)return;
  for(const o of shirt){o.visible=ST.shirt;for(const m of [].concat(o.material)){m.transparent=ST.ghost;m.opacity=ST.ghost?.28:1;m.depthWrite=!ST.ghost;m.needsUpdate=true;}}
  for(const m of torsoMats)m.color.set(ST.tint?'#e0703c':SK);
  for(const o of all)for(const m of [].concat(o.material))m.wireframe=ST.wire;
  model.traverse(o=>{const d=o.morphTargetDictionary;if(d&&d.Heavy!==undefined)o.morphTargetInfluences[d.Heavy]=ST.heavy?1:0;});
  for(const b of document.querySelectorAll('[data-k]'))b.setAttribute('aria-pressed',String(!!ST[b.dataset.k]));
  $('ghost').disabled=!ST.shirt;
  for(const b of document.querySelectorAll('[data-pose]'))b.setAttribute('aria-pressed',String(b.dataset.pose===ST.pose));
  $('play').textContent=ST.play?'Pause':'Play';}
function setPose(p){ST.pose=p;const a=ACT[p];if(a){a.reset().play();if(cur&&cur!==a)a.crossFadeFrom(cur,.25,false);cur=a;}apply();}
for(const b of document.querySelectorAll('[data-k]'))b.onclick=()=>{ST[b.dataset.k]=!ST[b.dataset.k];apply();};
for(const b of document.querySelectorAll('[data-pose]'))b.onclick=()=>setPose(b.dataset.pose);
$('play').onclick=()=>{ST.play=!ST.play;apply();};
const VIEWS={front:[0,1.25,3],side:[3,1.25,0],back:[0,1.25,-3],three:[2.1,1.45,2.1],close:[.55,1.32,1.25]};
for(const b of document.querySelectorAll('[data-view]'))b.onclick=()=>{const v=VIEWS[b.dataset.view];cam.position.set(...v);ctl.target.set(0,b.dataset.view==='close'?1.22:1.1,0);ctl.update();};
addEventListener('keydown',e=>{if(e.target.tagName==='INPUT')return;const k=e.key.toLowerCase();if(k==='s'){ST.shirt=!ST.shirt;apply();}if(k===' '){e.preventDefault();ST.play=!ST.play;apply();}});
const clock=new THREE.Clock();
R.setAnimationLoop(()=>{const dt=clock.getDelta();if(mixer&&ST.play)mixer.update(dt);ctl.update();R.render(scene,cam);});
}
