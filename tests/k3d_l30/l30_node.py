"""Node check of the level-30 Marksmanship pieces in 3D (14 Dec 2026, Cam picked jacket 583 and pants 382): loads 3d-test/player.glb
with real three.js, runs the page's look code and checks that the padded jacket shows over every look top (and hides it), puts the body
(Head) and a worn gaiter on Fit_track, that the padded pants replace every thrift pants look, the triangle counts, and that nothing
shows when they're not worn.
Needs node and an npm install of three@0.170.0 (path in THREE_DIR, default /tmp/bld).
Run: python3 -I tests/k3d_l30/l30_node.py"""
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
const tops=['tee','tank','hoodie','bomber','leather','track','flannel','varsity','puffer','denim','plain','collared'];
const tris=nm=>{let n=0;M.traverse(o=>{if(o.isMesh&&(o.name===nm||(o.parent&&o.parent.name===nm)))n+=(o.geometry.index?o.geometry.index.count:o.geometry.attributes.position.count)/3;});return n;};
/* 14 Dec 2026: the elbow fix (blender/story/elbow_fix.py) added sleeve rings: 583 -> 743, still under Cam's 800 a piece */check('jacket 743 tris',tris('Top_padded_jacket')===743,tris('Top_padded_jacket'));check('pants 382 tris',tris('Pants_padded')===382,tris('Pants_padded'));
for(const t of tops){const E={body:'jacket'};applyEquip(M,E);applyLook(M,{...base,top:t},E);
  check(t+': jacket shows',anyShown('Top_padded_jacket'));
  const tv=[];M.traverse(o=>{if(o.isMesh&&/^Top_(?!padded_jacket)/.test(o.name)&&vis(o))tv.push(o.name);});check(t+': no other top shows',tv.length===0,tv);
  const hk=keysOf('Head');check(t+': body on Fit_track',Object.values(hk).length>0&&Object.values(hk).every(a=>a.length===1&&a[0]==='Fit_track'),hk);}
{const E={body:'jacket',head:'gaiter'};applyEquip(M,E);applyLook(M,{...base,top:'puffer'},E);const gk=keysOf('Neck_gaiter');
  check('gaiter over the jacket on Fit_track',Object.values(gk).length>0&&Object.values(gk).every(a=>a.length===1&&a[0]==='Fit_track'),gk);}
for(const lg of ['jeans','ripped','cargo','trackp','chinos','shorts']){const E={legs:'mlg_pad',body:'jacket'};LOOK={...base,legs:lg};applyEquip(M,E);applyLook(M,LOOK,E);
  check(lg+': padded pants show',anyShown('Pants_padded'));const pv=[];M.traverse(o=>{if(o.isMesh&&/^Bottom_/.test(o.name)&&vis(o))pv.push(o.name);});check(lg+': no thrift pants show',pv.length===0,pv);}
{LOOK={...base,top:'puffer'};applyEquip(M,{});applyLook(M,LOOK,{});check('not worn: jacket hidden',!anyShown('Top_padded_jacket'));check('not worn: pants hidden',!anyShown('Pants_padded'));
  const hk=keysOf('Head');check('not worn: body back on the worn top (Fit_puffer)',Object.values(hk).every(a=>a.length===1&&a[0]==='Fit_puffer'),hk);}
{const ms=new Set();M.traverse(o=>{if(o.isMesh&&(['Top_padded_jacket','Pants_padded'].includes(o.name)||(o.parent&&o.parent.name==='Top_padded_jacket')))ms.add(o.material.name.split('.')[0]);});
  check('materials padj, padj_band, padj_zip, mpad',['padj','padj_band','padj_zip','mpad'].every(m=>ms.has(m)),[...ms]);}
console.log(fails.length?'FAILED '+fails.length:'ALL PASS');process.exit(fails.length?1:0);
""" % os.path.join(R, '3d-test', 'player.glb')
f = os.path.join(TD, 'l30_test.mjs'); open(f, 'w').write(src)
sys.exit(subprocess.call(['node', f], cwd=TD))
