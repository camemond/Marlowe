// Preview viewer for the 3D church interiors (15 Dec 2026). Built by 3d-test/sets_viewer/build.py.
import * as THREE from 'three';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
import {buildSet} from './sets.js';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
const SCN=window.SCENES;
const r=new THREE.WebGLRenderer({antialias:true});r.setPixelRatio(Math.min(devicePixelRatio,2));r.outputColorSpace=THREE.SRGBColorSpace;r.shadowMap.enabled=true;
document.getElementById('v').appendChild(r.domElement);
const sc=new THREE.Scene();sc.background=new THREE.Color('#14161a');
const sun=new THREE.DirectionalLight('#fff2dc',1.1);sun.position.set(-20,30,-10);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-14,right:14,top:14,bottom:-14,near:1,far:80});sc.add(sun);sc.add(sun.target);
const cam=new THREE.PerspectiveCamera(40,1,.05,120);const ctl=new OrbitControls(cam,r.domElement);ctl.enablePan=false;ctl.minDistance=1;ctl.maxDistance=40;
// a 1.75 m figure standing in the aisle, and one sitting in a pew, for scale
const fig=new THREE.Group();{const m=new THREE.MeshStandardMaterial({color:'#8a8f98',roughness:1});const b=new THREE.Mesh(new THREE.CapsuleGeometry(.2,1.0,4,10),m);b.position.y=.7;fig.add(b);const h=new THREE.Mesh(new THREE.SphereGeometry(.13,12,8),m);h.position.y=1.62;fig.add(h);}
let K='chapel',L='hi',cur=null,VK='aisle',showFig=true;const S=1.15;
function show(){if(cur)sc.remove(cur.group);cur=buildSet(THREE,K,SCN[K],L);sc.add(cur.group);if(typeof place==='function')place();if(!fig.parent)sc.add(fig);fig.position.set(20*S,0,21.5*S);fig.visible=showFig;
  sun.target.position.set(20*S,0,18*S);let n=0;cur.group.traverse(o=>{if(o.isMesh&&o.geometry)n+=(o.geometry.index?o.geometry.index.count:o.geometry.attributes.position.count)/3;});
  document.getElementById('info').textContent=({chapel:'St Agnes',church:'St Columba\'s',forge:'Mr. Wen\'s forge',cave:'The cave'}[K])+': about '+Math.round(n)+' triangles';view(VK);ui();}
function view(k){VK=k;const c=[20*S,1.6,18*S];const P={aisle:[[20*S,1.7,24.2*S],[20*S,1.6,12*S]],pew:[[18.2*S,1.1,15.6*S],[20*S,2.5,12*S]],high:[[26.5*S,13,27*S],c],side:[[8*S,9,18*S],c],altar:[[20*S,3,12.5*S],[20*S,1.2,22*S]],pewside:[[20.6*S,1.5,13.6*S],[17.9*S,.8,15.4*S]]}[k];
  cam.position.set(...P[0]);ctl.target.set(...P[1]);ctl.update();ui();}
function ui(){document.querySelectorAll('[data-k]').forEach(b=>b.classList.toggle('on',b.dataset.k===K));document.querySelectorAll('[data-l]').forEach(b=>b.classList.toggle('on',b.dataset.l===L));
  document.querySelectorAll('[data-view]').forEach(b=>b.classList.toggle('on',b.dataset.view===VK));document.getElementById('fig').classList.toggle('on',showFig);}
document.querySelectorAll('[data-k]').forEach(b=>b.onclick=()=>{K=b.dataset.k;show();});
document.querySelectorAll('[data-l]').forEach(b=>b.onclick=()=>{L=b.dataset.l;show();});
document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>view(b.dataset.view));
document.getElementById('fig').onclick=()=>{showFig=!showFig;fig.visible=showFig;ui();};
function size(){const w=innerWidth,h=innerHeight;r.setSize(w,h);cam.aspect=w/h;cam.fov=w<h?60:40;cam.updateProjectionMatrix();}
addEventListener('resize',size);size();show();
r.setAnimationLoop(t=>{const dt=clock.getDelta();if(mixer){mixer.update(dt);if(seq){seq.t+=dt;if(seq.t>=seq.len)seq.next();}}ctl.update();if(cur)cur.tick(t/1000,cam,ctl.target);r.render(sc,cam);});
// the player sitting in a pew (blender/anims/sit.py preview): SitStart, the loop twice, SitEnd, then standing
let mixer=null,man=null,clips={},seq=null;const clock=new THREE.Clock();
if(window.PLAYER){const b=Uint8Array.from(atob(window.PLAYER),c=>c.charCodeAt(0)).buffer;
  new GLTFLoader().parse(b,'',g=>{man=g.scene;const keep=/^(Head|Hands|Top_hoodie|Bottom_jeans|Shoes|Hair_buzz)/;
    man.traverse(o=>{if(o.isMesh){let r=o;while(r.parent&&r.parent!==man&&!keep.test(r.name))r=r.parent;o.visible=keep.test(r.name)||keep.test(o.name);o.castShadow=true;}});
    man.rotation.y=Math.PI;sc.add(man);mixer=new THREE.AnimationMixer(man);g.animations.forEach(a=>clips[a.name]=mixer.clipAction(a));place();stand();});}
function place(){if(!man)return;const sx=(K==='chapel'?17.9:17.9)*S,sz=15*S+S*.55;man.position.set(sx,0,sz-.30);}
function play(n,once){mixer.stopAllAction();const a=clips[n];a.reset();a.setLoop(once?THREE.LoopOnce:THREE.LoopRepeat,once?1:Infinity);a.clampWhenFinished=true;a.play();return a;}
function stand(){seq=null;play('Relaxed');}
function sit(){if(!mixer)return;const st=[['SitStart',1],['SitLoop',2],['SitEnd',1]];let i=0,t=0;seq={i,t};
  const go=()=>{const [n,k]=st[seq.i];const a=play(n,k===1);seq.len=a.getClip().duration*k;seq.t=0;};go();seq.next=()=>{seq.i++;if(seq.i>=st.length)stand();else go();};}
document.getElementById('sit').onclick=()=>{sit();view('pewside');};
window.ready=true;window.__v={set:(k,l,v)=>{if(k)K=k;if(l)L=l;show();if(v)view(v);}};
