"""Node check of the Marksman's gloves in 3D (14 Dec 2026, Cam approved: the slim hands unchanged, 250 tris, baked brown leather texture)
without a browser: wearing them shows Gloves_marksman (mglove) and hides the bare Hands; taking them off brings the hands back.
Needs node and an npm install of three@0.170.0 (path in THREE_DIR, default /tmp/bld).
Run: python3 -I tests/k3d_mglove/mglove_node.py"""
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
const gshown=()=>{let n=0,tris=0,mat=null;M.traverse(o=>{if(o.isMesh&&(o.name==='Gloves_marksman'||(o.parent&&o.parent.name==='Gloves_marksman'))&&vis(o)){n++;tris+=(o.geometry.index?o.geometry.index.count:o.geometry.attributes.position.count)/3;mat=o.material.name;}});return [n,tris,mat];};
const hands=()=>{let n=0;M.traverse(o=>{if(o.isMesh&&(o.name==='Hands'||(o.parent&&o.parent.name==='Hands'))&&vis(o))n++;});return n;};
for(const top of ['tee','plain','collared','puffer','leather']){const E={hands:'lgloves'};applyEquip(M,E);applyLook(M,{...base,top},E);const [n,t,m]=gshown();
  check(top+': gloves show (250 tris, mglove)',n>0&&t===250&&m==='mglove',[n,t,m]);check(top+': bare hands hidden',hands()===0);}
{const E={hands:'lgloves',body:'cjacket',legs:'mlg_rip',head:'gaiter'};applyEquip(M,E);applyLook(M,base,E);check('level-10 outfit: gloves on, hands hidden',gshown()[0]>0&&hands()===0);}
{applyEquip(M,{});applyLook(M,base,{});check('not worn: gloves hidden, hands back',gshown()[0]===0&&hands()>0);}
console.log(fails.length?'FAILED '+fails.length:'ALL PASS');process.exit(fails.length?1:0);
""" % os.path.join(R, '3d-test', 'player.glb')
f = os.path.join(TD, 'mglove_test.mjs'); open(f, 'w').write(src)
sys.exit(subprocess.call(['node', f], cwd=TD))
