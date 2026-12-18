import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
const TOPS=[['longsleeve','Fitted long sleeve (base)'],['plain','Fitted crew tee (base)'],['collared','Collared button-up (base)'],['tee','Graphic tee'],['flannel','Flannel'],['track','Track jacket'],['hooded','Hoodie'],['bomber','Bomber jacket'],['leather','Leather jacket'],['varsity','Varsity jacket'],['puffer','Puffer jacket'],['denim','Denim jacket']];
const r=new THREE.WebGLRenderer({antialias:true});r.setPixelRatio(Math.min(devicePixelRatio,2));r.outputColorSpace=THREE.SRGBColorSpace;
document.getElementById('v').appendChild(r.domElement);
const sc=new THREE.Scene();sc.background=new THREE.Color('#2a2d33');sc.fog=new THREE.Fog('#2a2d33',8,18);
sc.add(new THREE.HemisphereLight('#ffffff','#5a5a5a',1.9));const dl=new THREE.DirectionalLight('#ffffff',1.7);dl.position.set(2,4,3);sc.add(dl);
const cam=new THREE.PerspectiveCamera(30,1,.1,60);const ctl=new OrbitControls(cam,r.domElement);ctl.enablePan=false;ctl.minDistance=1.2;ctl.maxDistance=9;ctl.maxPolarAngle=Math.PI*.6;
const cv=document.createElement('canvas');cv.width=cv.height=128;const g2=cv.getContext('2d');g2.fillStyle='#7d7a74';g2.fillRect(0,0,128,128);
g2.strokeStyle='#5f5c57';g2.lineWidth=3;g2.strokeRect(1.5,1.5,125,125);for(let i=0;i<500;i++){g2.fillStyle=`rgba(0,0,0,${Math.random()*.06})`;g2.fillRect(Math.random()*128,Math.random()*128,2,2);}
const tx=new THREE.CanvasTexture(cv);tx.wrapS=tx.wrapT=THREE.RepeatWrapping;tx.repeat.set(16,16);tx.colorSpace=THREE.SRGBColorSpace;
const ground=new THREE.Mesh(new THREE.PlaneGeometry(18.4,18.4),new THREE.MeshStandardMaterial({map:tx,roughness:1}));ground.rotation.x=-Math.PI/2;sc.add(ground);
const TOPC='#4e5d72',dk=(h,f)=>'#'+new THREE.Color(h).multiplyScalar(f).getHexString();
const COL={skin:'#c99a76',eye_black:'#141414',brow:'#3a2a1e',lip:'#8a5a48',hair:'#5e4330',jeans:'#34425e',shoe:'#e8e4dc',sole:'#8e8a84',laces:'#c8c4bc',
  tee:TOPC,gtee_print:'#d8d2c4',shirt:TOPC,shirt_button:'#2a2a2a',flannel:TOPC,flannel_band:dk(TOPC,.75),flannel_button:'#2a2a2a',track:TOPC,track_trim:'#22252a',track_zip:'#9a9a9a',track_pull:'#9a9a9a',
  hoodie:TOPC,hoodie_rib:dk(TOPC,.8),bomber:TOPC,bomber_rib:'#22252a',bomber_zip:'#9a9a9a',bomber_pull:'#9a9a9a',leather:'#2b2523',leather_zip:'#9a9a9a',undershirt:'#e8e4dc',
  varsity:TOPC,varsity_rib:'#22252a',varsity_sleeve:'#d8d2c4',varsity_snap:'#d8d2c4',puffer:TOPC,puffer_band:dk(TOPC,.8),puffer_zip:'#9a9a9a',
  denim:'#4b6286',denim_trim:'#3e5272',denim_stitch:'#b89a5a',denim_button:'#8a7a5a',vest:'#6a563c',vest_trim:'#3b2f22',beard:'#4a3424',beard_mouth:'#2a1c14'};
const ARMSET={ang:1,width:.01};
const _q=new THREE.Quaternion(),_qp=new THREE.Quaternion(),_rq=new THREE.Quaternion(),_v=new THREE.Vector3(),_af=new THREE.Vector3(),_ax=new THREE.Vector3(),_m=new THREE.Matrix3();
let arm=[],root,mx,act,clips={},mode='Relaxed',top='longsleeve',PANTS='8',JK='on',DES='A',slow=false,GOFF=0,VK='three';const SPEED={Relaxed:0,Walk:1.45,Jog:2.6};
function armPre(){for(const b of arm)if(b.base){b.s.position.copy(b.base.sp);b.u.quaternion.copy(b.base.uq);}}
function armPost(){root.updateWorldMatrix(true,false);root.getWorldQuaternion(_rq);_af.set(0,0,1).applyQuaternion(_rq);_ax.set(1,0,0).applyQuaternion(_rq);
  for(const b of arm){b.base={sp:b.s.position.clone(),uq:b.u.quaternion.clone()};
    b.s.parent.updateWorldMatrix(true,false);_m.setFromMatrix4(b.s.parent.matrixWorld).invert();_v.copy(_ax).multiplyScalar(b.sg*ARMSET.width).applyMatrix3(_m);b.s.position.add(_v);
    b.u.parent.updateWorldMatrix(true,false);b.u.parent.getWorldQuaternion(_qp);_q.copy(_qp).multiply(b.u.quaternion);_rq.setFromAxisAngle(_af,b.sg*ARMSET.ang*Math.PI/180);_q.premultiply(_rq);b.u.quaternion.copy(_qp.invert().multiply(_q));}}
const owner=o=>o.parent&&o.parent.type==='Group'&&o.parent.name?o.parent.name:o.name;
function apply(){root.traverse(o=>{if(!o.isMesh)return;const n=owner(o);
  if(n.startsWith('Top_'))o.visible=JK==='off'&&n==='Top_'+top;
  if(n==='SJ')o.visible=JK==='on';if(n.startsWith('CG_'))o.visible=n==='CG_'+DES+'_'+PANTS;if(n==='Hands')o.visible=PANTS==='bare';
  
  const fk=JK==='off'?'Fit_'+top:'Fit_track';
  const d=o.morphTargetDictionary;if(d&&n==='Head')for(const k in d)o.morphTargetInfluences[d[k]]=k===fk?1:0;const gk=JK==='off'?'Fit_'+top:'Fit_shooting_jacket';if(d&&n.startsWith('CG_'))for(const k in d)o.morphTargetInfluences[d[k]]=k===gk?1:0;});
  document.getElementById('top').value=top;ui();}
function play(fade){armPre();const a=mx.clipAction(clips[mode]);if(act===a)return;a.reset().play();if(act&&fade)act.crossFadeTo(a,.25,false);else if(act)act.stop();act=a;}
function ui(){document.querySelectorAll('[data-m]').forEach(b=>b.classList.toggle('on',b.dataset.m===mode));document.getElementById('slow').classList.toggle('on',slow);
  for(const [k,v] of [['d',DES],['j',JK],['p',PANTS]])document.querySelectorAll('[data-'+k+']').forEach(b=>b.classList.toggle('on',b.dataset[k]===v));}
function view(k){VK=k;const port=innerWidth<innerHeight,d=port?4.6:3.6,h=1.25;const P={front:[0,h,d],side:[d,h,0],back:[0,h,-d],three:[d*.7,h,d*.7],close:[d*.32,1.3,d*.32],arm:[1.2,1.75,1.1],head:[d*.16,1.68,d*.28]}[k];cam.position.set(...P);if(k==='arm')ctl.target.set(.45,1.0,0);else ctl.target.set(0,k==='close'?1.25:k==='head'?1.64:1.0,0);ctl.update();}
const sel=document.getElementById('top');sel.innerHTML=TOPS.map(([k,n])=>`<option value="${k}">${n}</option>`).join('');
sel.onchange=()=>{top=sel.value;apply();};
const step=d=>{const i=TOPS.findIndex(t=>t[0]===top);top=TOPS[(i+d+TOPS.length)%TOPS.length][0];apply();};
document.getElementById('prev').onclick=()=>step(-1);document.getElementById('next').onclick=()=>step(1);
document.querySelectorAll('[data-m]').forEach(b=>b.onclick=()=>{mode=b.dataset.m;play(true);ui();});
document.querySelectorAll('[data-d]').forEach(b=>b.onclick=()=>{DES=b.dataset.d;if(PANTS==='bare')PANTS='8';apply();});document.querySelectorAll('[data-p]').forEach(b=>b.onclick=()=>{PANTS=b.dataset.p;apply();});document.querySelectorAll('[data-j]').forEach(b=>b.onclick=()=>{JK=b.dataset.j;apply();});
document.getElementById('slow').onclick=()=>{slow=!slow;ui();};
document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>view(b.dataset.view));
function size(){const w=innerWidth,h=innerHeight;r.setSize(w,h);cam.aspect=w/h;cam.fov=w<h?44:30;cam.updateProjectionMatrix();}
addEventListener('resize',()=>{size();});size();view('three');
const buf=Uint8Array.from(atob(GLB),c=>c.charCodeAt(0)).buffer;
new GLTFLoader().parse(buf,'',g=>{for(const a of g.animations)clips[a.name]=a;root=g.scene;sc.add(root);
  root.traverse(o=>{if(o.isMesh){o.material=o.material.clone();o.material.metalness=0;o.material.roughness=o.material.map?.8:1;o.material.side=THREE.DoubleSide;const c=COL[o.material.name.split('.')[0]];if(c)o.material.color.set(c);o.frustumCulled=false;}});
  for(const sd of ['L','R']){const s=root.getObjectByName('shoulder'+sd),u=root.getObjectByName('upper_arm'+sd);if(s&&u)arm.push({s,u,sg:sd==='L'?1:-1});}
  mx=new THREE.AnimationMixer(root);play(false);apply();document.getElementById('load').remove();window.ready=true;
  let last=performance.now();r.setAnimationLoop(t=>{let dt=Math.min(.05,(t-last)/1000);last=t;if(slow)dt*=.25;
    armPre();mx.update(dt);armPost();GOFF=(GOFF+SPEED[mode]*dt/1.15)%1;tx.offset.y=-GOFF;ctl.update();r.render(sc,cam);});
},e=>{document.getElementById('load').textContent='Could not load: '+e;});
window.__root=()=>root;window.__pick=(px,py)=>{const rc=new THREE.Raycaster();rc.setFromCamera(new THREE.Vector2(px/innerWidth*2-1,-(py/innerHeight)*2+1),cam);const hs=rc.intersectObject(root,true).filter(h=>h.object.visible);if(!hs.length)return null;const h=hs[0];const n=h.object.parent&&h.object.parent.name?h.object.parent.name:h.object.name;const p=h.object.geometry.attributes.position;return [n,p.getX(h.face.a),p.getY(h.face.a),p.getZ(h.face.a)];};window.__cam=(p,t)=>{cam.position.set(...p);ctl.target.set(...t);ctl.update();};
window.__pause=(on)=>{slow=false;if(mx)mx.timeScale=on?0:1;};
window.__seek=(s)=>{if(act){act.time=s;}};
window.__v={set:(t,m,p,j,vw)=>{if(t)top=t;if(m){mode=m;play(false);}if(p)DES=p;if(j)PANTS=j;apply();if(vw)view(vw);}};
