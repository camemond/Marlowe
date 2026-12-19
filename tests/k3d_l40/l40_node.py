"""Node check of the level-40 coyote Marksmanship set in 3D (17 Dec 2026, p65): with real three.js and the page's look code, the
jacket, brush pants, arm guard and trapper cap show over every look top and pants, the body takes Fit_track, the bracer takes
Fit_shooting_jacket under either Marksmanship jacket and the worn top's key otherwise, the cap hides the hair but not the beard,
triangle counts, and nothing shows when not worn.  Run: THREE_DIR=... python3 -I tests/k3d_l40/l40_node.py"""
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
const UGY=200,S=1.15;let UGA=false;   /* p75 globals the copied part now uses */
""" + mod[mod.index('const WIRED='):mod.index('\n', mod.index('const WIRED='))] + "\n" + mod[i:j] + """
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
for(const [n,want] of [['Top_coyote_jacket',0],['Pants_coyote',298],['Gloves_coyote',310],['Cap_coyote',160]])if(want)check(n+' '+want+' tris',tris(n)===want,tris(n));
check('coyote jacket under 800 tris (elbow fix)',tris('Top_coyote_jacket')>0&&tris('Top_coyote_jacket')<=800,tris('Top_coyote_jacket'));
const SET={body:'coy_jacket',legs:'coy_pants',hands:'coy_guard',head:'coy_cap'};
for(const t of tops){applyEquip(M,SET);applyLook(M,{...base,top:t,beard:'full'},SET);
  for(const n of ['Top_coyote_jacket','Pants_coyote','Gloves_coyote','Cap_coyote'])check(t+': '+n+' shows',anyShown(n));
  const tv=[];M.traverse(o=>{if(o.isMesh&&/^Top_(?!coyote_jacket)/.test(o.name)&&vis(o))tv.push(o.name);});check(t+': no other top shows',tv.length===0,tv);
  check(t+': bare hands hidden',!anyShown('Hands'));check(t+': hair hidden',shown('Hair_').length===0,shown('Hair_'));check(t+': beard stays',shown('Beard_').length>0);
  const hk=keysOf('Head');check(t+': body on Fit_track + Coy_back (p101)',Object.values(hk).length>0&&Object.values(hk).every(a=>a.length===2&&a[0]==='Fit_track'&&a[1]==='Coy_back'),hk);
  const gk=keysOf('Gloves_coyote');check(t+': bracer on Fit_shooting_jacket',Object.values(gk).length>0&&Object.values(gk).every(a=>a.length===1&&a[0]==='Fit_shooting_jacket'),gk);}
for(const t of tops){const E={hands:'coy_guard'};applyEquip(M,E);applyLook(M,{...base,top:t},E);
  const hk=Object.values(keysOf('Head'))[0]||[],want=hk[0]||'Fit_longsleeve',gk=keysOf('Gloves_coyote');   /* the bracer follows the body's key (a top with no piece of its own wears the long sleeve: the basis) */
  check(t+': bracer on the worn top key',Object.values(gk).length>0&&Object.values(gk).every(a=>a.length===(want==='Fit_longsleeve'?0:1)&&(a.length===0||a[0]===want)),[want,gk]);
  check(t+': hair shows without the cap',shown('Hair_').length>0);}
{const E={hands:'coy_guard',body:'jacket'};applyEquip(M,E);applyLook(M,{...base,top:'puffer'},E);const gk=keysOf('Gloves_coyote');
  check('padded jacket: bracer on Fit_shooting_jacket',Object.values(gk).every(a=>a.length===1&&a[0]==='Fit_shooting_jacket'),gk);}
for(const lg of ['jeans','ripped','cargo','trackp','chinos','shorts']){const E={legs:'coy_pants'};LOOK={...base,legs:lg};applyEquip(M,E);applyLook(M,LOOK,E);
  check(lg+': brush pants show',anyShown('Pants_coyote'));const pv=[];M.traverse(o=>{if(o.isMesh&&/^Bottom_/.test(o.name)&&vis(o))pv.push(o.name);});check(lg+': no thrift pants show',pv.length===0,pv);}
{LOOK={...base,top:'puffer'};applyEquip(M,{});applyLook(M,LOOK,{});for(const n of ['Top_coyote_jacket','Pants_coyote','Gloves_coyote','Cap_coyote'])check('not worn: '+n+' hidden',!anyShown(n));
  check('not worn: hands show',anyShown('Hands'));}
console.log(fails.length?'FAILED '+fails.length:'ALL PASS');process.exit(fails.length?1:0);
""" % os.path.join(R, '3d-test', 'player.glb')
f = os.path.join(TD, 'l40_test.mjs'); open(f, 'w').write(src)
sys.exit(subprocess.call(['node', f], cwd=TD))
