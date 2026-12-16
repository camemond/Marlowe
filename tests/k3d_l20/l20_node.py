"""Node check of the level-20 Marksmanship pieces in 3D (14 Dec 2026, Cam approved): the leather vest (Vest_leather, 324 tris) over every top
with that top's Fit_ key; the knit ski mask (Ski_mask, 252 tris) with the top's Fit_ key and NO haircut, beard, hat or scalp patch showing
for every hair and beard; the double-knee pants (Pants_dk, 512 tris, mdk) hiding the thrift pants.
Needs node and an npm install of three@0.170.0 (path in THREE_DIR, default /tmp/bld).
Run: python3 -I tests/k3d_l20/l20_node.py"""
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
const keysOf=nm=>{const a={};M.traverse(o=>{if(o.isMesh&&o.morphTargetDictionary&&(o.name===nm||(o.parent&&o.parent.name===nm))){const d=o.morphTargetDictionary;a[o.name]=Object.keys(d).filter(k=>o.morphTargetInfluences[d[k]]===1);}});return a;};
const anyShown=nm=>{let n=0;M.traverse(o=>{if(o.isMesh&&(o.name===nm||(o.parent&&o.parent.name===nm))&&vis(o))n++;});return n>0;};
const tris=nm=>{let t=0;M.traverse(o=>{if(o.isMesh&&(o.name===nm||(o.parent&&o.parent.name===nm))&&vis(o))t+=(o.geometry.index?o.geometry.index.count:o.geometry.attributes.position.count)/3;});return t;};
const TOPS={tee:'tee',tank:'plain',hoodie:'hooded',bomber:'bomber',leather:'leather',track:'track',flannel:'flannel',varsity:'varsity',puffer:'puffer',denim:'denim',plain:'longsleeve',collared:'collared'};
const only=(kk,k)=>Object.values(kk).length>0&&Object.values(kk).every(a=>a.length===1&&a[0]==='Fit_'+k);
for(const [t,k] of Object.entries(TOPS)){const E={body:'vest'};applyEquip(M,E);applyLook(M,{...base,top:t},E);
  check(t+': leather vest shows (324)',anyShown('Vest_leather')&&tris('Vest_leather')===324,tris('Vest_leather'));check(t+': top still shows',shown(LOOKTOP[t]||'Top_longsleeve').length>0);
  check(t+': vest on Fit_'+k,only(keysOf('Vest_leather'),k),keysOf('Vest_leather'));}
const HAIRS=Object.keys(HAIR3D),BEARDS=Object.keys(BEARD3D);
for(const [t,k] of Object.entries(TOPS)){for(const hair of HAIRS){for(const beard of BEARDS){const E={head:'mask'};applyEquip(M,E);applyLook(M,{...base,top:t,hair,beard,hat:'snap'},E);
  const hb=[...shown('Hair_'),...shown('Beard_'),...shown('Hat_'),...shown('Scalp_')];
  if(hb.length){check(t+'/'+hair+'/'+beard+': mask hides hair, beard and hat',false,hb);}}}
  const E={head:'mask'};applyEquip(M,E);applyLook(M,{...base,top:t,hair:'crop',beard:'full'},E);
  check(t+': ski mask shows (252) on Fit_'+k,anyShown('Ski_mask')&&tris('Ski_mask')===252&&only(keysOf('Ski_mask'),k),[tris('Ski_mask'),keysOf('Ski_mask')]);}
check('every top x '+HAIRS.length+' hairs x '+BEARDS.length+' beards checked under the mask',true);
for(const legs of ['jeans','ripped','cargo','trackp','chinos','shorts']){const E={legs:'mlg_dk'};applyEquip(M,E);applyLook(M,{...base,legs},E);
  let m=null;M.traverse(o=>{if(o.isMesh&&(o.name==='Pants_dk'||(o.parent&&o.parent.name==='Pants_dk'))&&vis(o))m=o.material.name;});
  check(legs+': double-knee pants show (512, mdk)',tris('Pants_dk')===512&&m==='mdk',[tris('Pants_dk'),m]);check(legs+': thrift pants hidden',shown('Bottom_').length===0,shown('Bottom_'));}
{applyEquip(M,{});applyLook(M,{...base,hair:'crop',beard:'full'},{});check('nothing worn: all three hidden, hair and beard back',!anyShown('Vest_leather')&&!anyShown('Ski_mask')&&!anyShown('Pants_dk')&&shown('Hair_').length>0&&shown('Beard_').length>0);}
console.log(fails.length?'FAILED '+fails.length:'ALL PASS');process.exit(fails.length?1:0);
""" % os.path.join(R, '3d-test', 'player.glb')
f = os.path.join(TD, 'l20_test.mjs'); open(f, 'w').write(src)
sys.exit(subprocess.call(['node', f], cwd=TD))
