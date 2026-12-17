// Checks a packed model against its original: same parts, names, shape keys, materials, bones, animations, no shift.
// Run from a folder with three@0.170 in node_modules: node cmp.mjs 3d-test/player.glb 3d-test/packed/player.glb
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import fs from 'fs';
globalThis.self=globalThis;
async function load(p){let buf=fs.readFileSync(p);
 const jl=buf.readUInt32LE(12),J=JSON.parse(buf.slice(20,20+jl).toString());delete J.textures;delete J.images;delete J.samplers;
 const strip=o=>{if(o&&typeof o==='object')for(const k of Object.keys(o)){if(/Texture$/.test(k))delete o[k];else strip(o[k]);}};strip(J.materials);
 if(J.extensionsRequired)J.extensionsRequired=J.extensionsRequired.filter(e=>e!=='EXT_texture_webp');
 let js=Buffer.from(JSON.stringify(J));const pad=(4-js.length%4)%4;js=Buffer.concat([js,Buffer.alloc(pad,0x20)]);
 const rest=buf.slice(20+jl),h=Buffer.alloc(20);h.writeUInt32LE(0x46546C67,0);h.writeUInt32LE(2,4);h.writeUInt32LE(20+js.length+rest.length,8);h.writeUInt32LE(js.length,12);h.writeUInt32LE(0x4E4F534A,16);
 buf=Buffer.concat([h,js,rest]);await MeshoptDecoder.ready;
 return new Promise((res,rej)=>new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parse(buf.buffer.slice(buf.byteOffset,buf.byteOffset+buf.byteLength),'',res,rej));}
const [a,b]=[await load(process.argv[2]),await load(process.argv[3])];
const info=g=>{const m=new Map(),names=[];g.scene.updateMatrixWorld(true);g.scene.traverse(o=>{names.push(o.type+':'+o.name+(o.visible?'':'(hidden)'));if(o.isMesh){const ge=o.geometry;ge.computeBoundingBox();const bb=ge.boundingBox.clone().applyMatrix4(o.isSkinnedMesh?o.bindMatrix:o.matrixWorld);
  const P=ge.attributes.position,c=new THREE.Vector3(),v=new THREE.Vector3();let sum=new THREE.Vector3();for(let i=0;i<P.count;i++){v.fromBufferAttribute(P,i);sum.add(v);}
  m.set(o.name,{tri:(ge.index?ge.index.count:P.count)/3,vc:P.count,morph:Object.keys(o.morphTargetDictionary||{}).join(','),mat:o.material.name,col:o.material.color&&o.material.color.getHexString(),bb:[...bb.min.toArray(),...bb.max.toArray()],skin:!!o.isSkinnedMesh,bones:o.skeleton?o.skeleton.bones.length:0,attrs:Object.keys(ge.attributes).sort().join(','),vcol:!!o.material.vertexColors,
   mmax:Object.values(ge.morphAttributes.position||[]).map(t=>{let mx=0;for(let i=0;i<t.count;i++){v.fromBufferAttribute(t,i);mx=Math.max(mx,v.length());}return mx;}),side:o.material.side,rough:o.material.roughness,metal:o.material.metalness,transp:o.material.transparent,opac:o.material.opacity,flat:o.material.flatShading});}});return{m,names};};
const A=info(a),B=info(b);let bad=0;const say=(...x)=>{bad++;if(bad<40)console.log(...x);};
if(A.names.length!==B.names.length)say('node count',A.names.length,B.names.length);
const sa=new Set(A.names),sb=new Set(B.names);for(const n of sa)if(!sb.has(n))say('missing in new:',n);for(const n of sb)if(!sa.has(n))say('extra in new:',n);
let maxbb=0,maxm=0;
for(const [n,x] of A.m){const y=B.m.get(n);if(!y){say('mesh missing',n);continue;}
 for(const k of ['tri','morph','mat','col','skin','bones','attrs','vcol','side','rough','metal','transp','opac','flat'])if(x[k]!==y[k])say(n,k,x[k],'->',y[k]);
 if(x.vc!==y.vc)say(n,'verts',x.vc,'->',y.vc);
 for(let i=0;i<6;i++)maxbb=Math.max(maxbb,Math.abs(x.bb[i]-y.bb[i]));
 x.mmax.forEach((v,i)=>{maxm=Math.max(maxm,Math.abs(v-(y.mmax[i]??0)));});}
console.log('meshes',A.m.size,B.m.size,'| largest bounding-box shift (m)',maxbb.toFixed(5),'| largest shape-key size change (m)',maxm.toFixed(5));
const an=g=>g.animations.map(c=>c.name+':'+c.duration.toFixed(3)+':'+c.tracks.length).sort().join('|');
console.log('animations same:',an(a)===an(b),a.animations.length,b.animations.length);
if(an(a)!==an(b)){const x=an(a).split('|'),y=new Set(an(b).split('|'));console.log(x.filter(s=>!y.has(s)).slice(0,8),[...y].filter(s=>!x.includes(s)).slice(0,8));}
console.log('differences',bad);
