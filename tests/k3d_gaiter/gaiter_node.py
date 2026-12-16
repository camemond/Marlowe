"""Node check of the neck gaiter in 3D (14 Dec 2026, Cam picked design B rag wrap at 192 tris) without a browser: loads 3d-test/player.glb
with real three.js, runs the page's look code and checks that wearing it shows Neck_gaiter over every thrift top with that top's Fit_ key on, and the beard still shows.
Needs node and an npm install of three@0.170.0 (path in THREE_DIR, default /tmp/bld).
Run: python3 -I tests/k3d_gaiter/gaiter_node.py"""
import os, re, subprocess, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TD = os.environ.get('THREE_DIR', '/tmp/bld')
s = open(os.path.join(R, '3d-test', 'kwik3d.html')).read()
mod = re.search(r'<script type="module">(.*?)</script>', s, re.S).group(1)
i = mod.index('const EQ3D'); j = mod.index("new GLTFLoader().parse(b64buf(GLB_B64)", i)
src = """
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import fs from 'fs';
const INIT={};globalThis.window=globalThis;{const D=new Proxy(function(){},{get:(t,k)=>k===Symbol.toPrimitive?()=>0:D,apply:()=>D,set:()=>true});globalThis.document=D;globalThis.addEventListener??=()=>{};globalThis.performance??={now:()=>0};}   /* the church block (p18) writes window.__ch */
""" + mod[i:j] + """
let buf=fs.readFileSync(%r);
/* node has no image decoding: drop the textures from the glb's JSON (colours and shapes are what's checked) */
{const jl=buf.readUInt32LE(12),J=JSON.parse(buf.slice(20,20+jl).toString());delete J.textures;delete J.images;delete J.samplers;
 const strip=o=>{if(o&&typeof o==='object')for(const k of Object.keys(o)){if(/Texture$/.test(k))delete o[k];else strip(o[k]);}};strip(J.materials);
 let js=Buffer.from(JSON.stringify(J));const pad=(4-js.length%%4)%%4;js=Buffer.concat([js,Buffer.alloc(pad,0x20)]);
 const rest=buf.slice(20+jl),h=Buffer.alloc(20);h.writeUInt32LE(0x46546C67,0);h.writeUInt32LE(2,4);h.writeUInt32LE(20+js.length+rest.length,8);h.writeUInt32LE(js.length,12);h.writeUInt32LE(0x4E4F534A,16);
 buf=Buffer.concat([h,js,rest]);}
const g=await new Promise((res,rej)=>new GLTFLoader().parse(buf.buffer.slice(buf.byteOffset,buf.byteOffset+buf.byteLength),'',res,rej));
const M=g.scene,fails=[];const check=(n,ok,i='')=>{console.log((ok?'PASS ':'FAIL ')+n+(i!==''?' '+JSON.stringify(i):''));if(!ok)fails.push(n);};
const vis=o=>{for(let p=o;p;p=p.parent)if(!p.visible)return false;return true;};
const shown=pre=>{const a=[];M.traverse(o=>{if(o.isMesh&&o.name.startsWith(pre)&&vis(o))a.push(o.name);});return a;};
const morph=(k='Hat_snap')=>{const a={};M.traverse(o=>{if(o.isMesh&&o.name.startsWith('Hair_')&&o.morphTargetDictionary){const d=o.morphTargetDictionary;a[o.name]=[o.morphTargetInfluences[d[k]],Object.keys(d).filter(n=>n!==k).every(n=>o.morphTargetInfluences[d[n]]===0)];}});return a;};

const base={skin:'#c99a76',hair:'crop',hairC:'#3e2a1e',beard:'none',top:'tee',topC:'#556040',legs:'jeans',legC:'#34425e',hat:'none'};
const vkeys=()=>{const a={};M.traverse(o=>{if(o.isMesh&&o.morphTargetDictionary&&(o.name.startsWith('Neck_gaiter')||(o.parent&&o.parent.name==='Neck_gaiter'))){const d=o.morphTargetDictionary;a[o.name]=Object.keys(d).filter(k=>o.morphTargetInfluences[d[k]]===1);}});return a;};
const vshown=()=>{let n=0;M.traverse(o=>{if(o.isMesh&&(o.name.startsWith('Neck_gaiter')||(o.parent&&o.parent.name==='Neck_gaiter'))&&vis(o))n++;});return n;};
const TOPS={tee:'tee',tank:'plain',hoodie:'hooded',bomber:'bomber',leather:'leather',track:'track',flannel:'flannel',varsity:'varsity',puffer:'puffer',denim:'denim',plain:'longsleeve',collared:'collared'};  // collared is its own 3D top since Walt's shirt (15 Dec)
const E={head:'gaiter'};
for(const [t,k] of Object.entries(TOPS)){applyEquip(M,E);applyLook(M,{...base,top:t},E);const kk=vkeys();
  check(t+': gaiter shows',vshown()>0);check(t+': its top still shows',shown(LOOKTOP[t]||'Top_longsleeve').length>0);
  check(t+': only Fit_'+k+' on',Object.values(kk).length>0&&Object.values(kk).every(a=>a.length===1&&a[0]==='Fit_'+k),kk);}
{applyEquip(M,{});applyLook(M,base,{});check('not worn: gaiter hidden',vshown()===0);}
{applyEquip(M,E);applyLook(M,{...base,beard:'full'},E);check('full beard still shows with the gaiter',shown('Beard_full').length>0);check('hair still shows',shown('Hair_crop').length>0);}
{let t=0;M.traverse(o=>{if(o.isMesh&&(o.name==='Neck_gaiter'||(o.parent&&o.parent.name==='Neck_gaiter'))){const g=o.geometry;t+=(g.index?g.index.count:g.attributes.position.count)/3;}});check('192 tris',t===192,t);}
{let ok=false;M.traverse(o=>{if(o.isMesh&&(o.name.startsWith('Neck_gaiter')||(o.parent&&o.parent.name==='Neck_gaiter'))&&o.material.name==='gaiter')ok=true;});check('gaiter material present',ok);}
console.log(fails.length?'FAILED '+fails.length:'ALL PASS');process.exit(fails.length?1:0);
""" % os.path.join(R, '3d-test', 'player.glb')
f = os.path.join(TD, 'gaiter_test.mjs'); open(f, 'w').write(src)
sys.exit(subprocess.call(['node', f], cwd=TD))
