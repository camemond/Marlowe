import * as THREE from 'three';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
{
/* Manny torso viewer (13 Dec 2026). v2: every shirt, normal/heavy body, the body's per-shirt fit (shape key Fit_<shirt>), dropdowns. */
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
const SK='#c89a72',LEG='#3a3a44',SH='#1a1a1a',HAIR='#3a2a20',top='#556040',top2='#e8e4dc';
/* colours as the game's 3D page (applyLook) sets them; the Hawaiian print is baked, so 'hawaii' isn't tinted */
const COL={skin:SK,torso_skin:SK,lip:mixc(SK,'#2e1814',.7),brow:shc(HAIR,.68),jeans:LEG,jeans_seam:shc(LEG,.82),shoe:SH,laces:shc(SH,.86),sole:shc(SH,.6),hawaii_collar:'#dbdbdb',
  tee:top,tee_rib:shc(top,.84),gtee_print:top2,tee_print:top2,flannel:top,flannel_band:shc(top,.88),flannel_collar:top,flannel_pocket:top,flannel_button:shc(top,.75),bomber:top,bomber_rib:shc(top,.7),bomber_zip:'#1a1a1a',bomber_pull:'#c9c4b8',
  leather:top,leather_band:shc(top,.7),leather_collar:top,leather_zip:'#b8b8b8',undershirt:'#c8d4dc',hoodie:top,hoodie_rib:shc(top,.84),hood_in:shc(top,.8),track:top,track_trim:top2,track_zip:top2,track_pull:top2,
  varsity:top,varsity_sleeve:top2,varsity_rib:top2,varsity_snap:top2,varsity_letter:top2,puffer:top,puffer_band:shc(top,.6),puffer_zip:'#151518',denim:top,denim_trim:shc(top,.72),denim_stitch:'#c9a24a',denim_button:'#8a8a8a',shirt:top,shirt_button:shc(top,.75)};
const SHIRTS=[['tee','Graphic tee'],['plain','Plain tee'],['longsleeve','Long sleeve'],['collared','Collared shirt'],['flannel','Flannel'],['track','Track jacket'],['hooded','Hoodie'],
  ['bomber','Bomber'],['leather','Leather jacket'],['varsity','Varsity jacket'],['puffer','Puffer'],['denim','Denim jacket'],['hawaii','Hawaiian shirt']];
$('shirtSel').innerHTML=SHIRTS.map(([k,n])=>`<option value="${k}">${n}</option>`).join('');
const ST={shirt:'hawaii',show:'solid',look:'normal',heavy:true,pose:'Relaxed',play:true};
$('shirtSel').value=ST.shirt;
let model,mixer,ACT={},cur,torsoMats=[],all=[],body=[],TOPS={};
function fit(){const w=view.clientWidth,h=view.clientHeight;R.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix();}
new ResizeObserver(fit).observe(view);fit();
const bin=atob(GLB),buf=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)buf[i]=bin.charCodeAt(i);
const tris=o=>(o.geometry.index?o.geometry.index.count:o.geometry.attributes.position.count)/3;
new GLTFLoader().parse(buf.buffer,'',g=>{
  model=g.scene;scene.add(model);
  model.traverse(o=>{if(!o.isMesh)return;o.frustumCulled=false;all.push(o);
    for(const m of [].concat(o.material)){m.roughness=1;m.metalness=0;const n=m.name.split('.')[0];if(COL[n])m.color.set(COL[n]);if(n==='torso_skin'){torsoMats.push(m);body.push(o);}}
    const t=o.name.match(/^Top_([a-z]+)/);if(t)(TOPS[t[1]]=TOPS[t[1]]||[]).push(o);if(o.name.startsWith('Skin_'))o.visible=false;});
  mixer=new THREE.AnimationMixer(model);for(const c of g.animations)ACT[c.name]=mixer.clipAction(c);
  apply();setPose('Relaxed');$('load').remove();
},e=>{$('load').textContent='Could not load the model: '+e;});
function apply(){if(!model)return;
  for(const [k,list] of Object.entries(TOPS))for(const o of list){o.visible=k===ST.shirt&&ST.show!=='off';
    for(const m of [].concat(o.material)){const gh=ST.show==='ghost';if(m.transparent!==gh){m.transparent=gh;m.needsUpdate=true;}m.opacity=gh?.28:1;m.depthWrite=!gh;}}
  for(const m of torsoMats)m.color.set(ST.look==='tint'||ST.look==='both'?'#e0703c':SK);
  for(const o of all)for(const m of [].concat(o.material))m.wireframe=ST.look==='wire'||ST.look==='both';
  /* the body's fit to the chosen shirt, and the heavy body on everything that has it */
  model.traverse(o=>{const d=o.morphTargetDictionary;if(!d)return;for(const [n,i] of Object.entries(d))o.morphTargetInfluences[i]=n==='Heavy'?(ST.heavy?1:0):n==='Fit_'+ST.shirt?1:0;});
  let bt=0;for(const o of body)bt+=o.geometry.groups.length?0:0;
  let tt=0;model.traverse(o=>{if(o.isMesh&&o.material.name==='torso_skin')tt+=tris(o);});
  const st=(TOPS[ST.shirt]||[]).reduce((a,o)=>a+tris(o),0);
  $('stats').textContent=`Body ${tt} tris · ${$('shirtSel').selectedOptions[0].text} ${st} tris`;
  $('play').textContent=ST.play?'Pause':'Play';}
function setPose(p){ST.pose=p;const a=ACT[p];if(a){a.reset().play();if(cur&&cur!==a)a.crossFadeFrom(cur,.25,false);cur=a;}apply();}
$('shirtSel').onchange=e=>{ST.shirt=e.target.value;apply();};
$('showSel').onchange=e=>{ST.show=e.target.value;apply();};
$('bodySel').onchange=e=>{ST.heavy=e.target.value==='heavy';apply();};
$('lookSel').onchange=e=>{ST.look=e.target.value;apply();};
$('poseSel').onchange=e=>setPose(e.target.value);
$('play').onclick=()=>{ST.play=!ST.play;apply();};
const VIEWS={front:[0,1.25,3],three:[2.1,1.45,2.1],side:[3,1.25,0],back:[0,1.25,-3],close:[.55,1.32,1.25]};
$('viewSel').onchange=e=>{const k=e.target.value,v=VIEWS[k];cam.position.set(...v);ctl.target.set(0,k==='close'?1.22:1.1,0);ctl.update();};
addEventListener('keydown',e=>{if(['INPUT','SELECT'].includes(e.target.tagName))return;const k=e.key.toLowerCase();
  if(k==='s'){ST.show=ST.show==='off'?'solid':'off';$('showSel').value=ST.show;apply();}if(k===' '){e.preventDefault();ST.play=!ST.play;apply();}});
const clock=new THREE.Clock();
R.setAnimationLoop(()=>{const dt=clock.getDelta();if(mixer&&ST.play)mixer.update(dt);ctl.update();R.render(scene,cam);});
}
