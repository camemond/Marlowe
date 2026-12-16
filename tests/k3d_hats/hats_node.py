"""Node check of the thrift hats in 3D (13 Dec 2026) without a browser: loads 3d-test/player.glb with real three.js,
runs the page's look code (applyEquip/applyLook from 3d-test/kwik3d.html) and checks the Snapback and the Beanie, the hair shape keys
and the scalp patches for every haircut, with and without a helmet.
Needs node and an npm install of three@0.170.0 (path in THREE_DIR, default /tmp/bld).
Run: python3 -I tests/k3d_hats/hats_node.py"""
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
const morph=(k='Hat_snap')=>{const a={};M.traverse(o=>{if(o.isMesh&&o.name.startsWith('Hair_')&&o.morphTargetDictionary){const d=o.morphTargetDictionary;a[o.name]=[o.morphTargetInfluences[d[k]],Object.keys(d).filter(n=>n!==k&&!/^(Fit_|Vest$|Carrier$)/.test(n)).every(n=>o.morphTargetInfluences[d[n]]===0)];}});return a;};
const base={skin:'#c99a76',hair:'crop',hairC:'#3e2a1e',beard:'none',top:'tee',topC:'#556040',legs:'jeans',legC:'#34425e',hat:'snap',hatC:'#2a7a7a'};
for(const ht of ['snap','beanie','bucket','mail'])for(const hc of Object.keys(HAIR3D)){const L={...base,hair:hc,hat:ht};applyEquip(M,{});applyLook(M,L,{});
  const hn=HAIR3D[hc].slice(5),m=morph('Hat_'+ht);
  check(ht+'+'+hc+': hat shows',shown('Hat_').length>0&&shown('Hat_').every(n=>n.startsWith('Hat_'+ht)),shown('Hat_'));
  {let has=false;M.traverse(o=>{if(o.name==='Scalp_'+ht+'_'+hn)has=true;});/* no patch when the cut has no hair outside the hat (short cuts under the bucket hat) */
  check(ht+'+'+hc+': only its scalp patch shows',JSON.stringify(shown('Scalp_'))===JSON.stringify(has?['Scalp_'+ht+'_'+hn]:[]),shown('Scalp_'));}
  check(ht+'+'+hc+': its hair key on, the others off',Object.values(m).every(([v,o])=>v===1&&o),m);}
{applyLook(M,{...base,hat:'none'},{});check('no hat: hat hidden',shown('Hat_').length===0);check('no hat: no scalp patch',shown('Scalp_').length===0);check('no hat: hair keys off',Object.values(morph()).every(([v,o])=>v===0&&o),morph());}
{applyLook(M,{...base,hat:'back'},{});check('backwards cap: Hat_back shows alone',shown('Hat_').length>0&&shown('Hat_').every(n=>n.startsWith('Hat_back')),shown('Hat_'));}
for(const h of ['moto','mh_brass','mask']){const E={head:h};applyEquip(M,E);applyLook(M,base,E);check(h+' hides the hat and patch',shown('Hat_').length+shown('Scalp_').length===0,[shown('Hat_'),shown('Scalp_')]);}
{const E={head:'gaiter'};applyEquip(M,E);applyLook(M,base,E);check('gaiter keeps the hat',shown('Hat_').length>0);}
{applyEquip(M,{});applyLook(M,base,{});let col=null;M.traverse(o=>{if(o.isMesh&&o.name.startsWith('Hat_snap')&&o.material.name==='cap_crown')col='#'+o.material.color.getHexString();});check('crown takes the hat colour',col==='#2a7a7a',col);
 let sc=null;M.traverse(o=>{if(o.isMesh&&o.name==='Scalp_snap_crop')sc='#'+o.material.color.getHexString();});check('scalp patch takes the hair colour',sc==='#3e2a1e',sc);
 applyLook(M,{...base,hat:'beanie',hatC:'#5a2a24'},{});let bk=null;M.traverse(o=>{if(o.isMesh&&o.name.startsWith('Hat_beanie')&&o.material.name==='beanie_knit')bk='#'+o.material.color.getHexString();});check('beanie takes the hat colour',bk==='#5a2a24',bk);
 applyLook(M,{...base,hat:'bucket',hatC:'#3a4a2a'},{});let bu=null,bb=null;M.traverse(o=>{if(o.isMesh&&o.name.startsWith('Hat_bucket')){if(o.material.name==='bucket')bu='#'+o.material.color.getHexString();if(o.material.name==='bucket_band')bb='#'+o.material.color.getHexString();}});check('bucket hat takes the hat colour, band stays dark',bu==='#3a4a2a'&&bb==='#2a2a2a',[bu,bb]);}
{applyEquip(M,{});applyLook(M,{...base,hat:'mail',hatC:'#6a5440'},{});const mc={};M.traverse(o=>{if(o.isMesh&&o.name.startsWith('Hat_mail'))mc[o.material.name]='#'+o.material.color.getHexString();});
 check('mail cap: crown takes the hat colour, patch and slide fixed',mc.mcap_crown==='#6a5440'&&mc.mcap_patch==='#e6dcc0'&&mc.mcap_slide==='#b8902e',mc);}
/* long hair (15 Dec 2026): five cuts; each also turns on the worn top's Fit_ key, and Vest / Carrier over a vest or a plate carrier */
const fk=(n,k)=>{let v=null;M.traverse(o=>{if(o.isMesh&&(o.name===n||o.name.startsWith(n+'_'))&&o.morphTargetDictionary&&o.morphTargetDictionary[k]!==undefined)v=o.morphTargetInfluences[o.morphTargetDictionary[k]];});return v;};
for(const [hc,hn] of [['long','Hair_shoulder'],['swept','Hair_swept'],['pony','Hair_pony'],['bun','Hair_bun'],['dreads','Hair_dreads']]){
  applyEquip(M,{});applyLook(M,{...base,hair:hc,hat:'none',top:'puffer'},{});
  check(hc+': shows '+hn+' only',JSON.stringify([...new Set(shown('Hair_').map(n=>n.replace(/_[0-9]+$/,'')))])===JSON.stringify([hn]),shown('Hair_'));
  const pf=fk(hn,'Fit_puffer');check(hc+': Fit_puffer on (or none needed)',pf===null||pf===1,pf);
  for(const [id,key] of [['wvest','Vest'],['vest','Vest'],['pc_brass','Carrier'],['padding','Carrier']]){const E={body:id};applyEquip(M,E);applyLook(M,{...base,hair:hc,hat:'none',top:'tee'},E);
    const v=fk(hn,key);check(hc+' + '+id+': '+key+' key on (or none needed)',v===null||v===1,v);}
  for(const ht of ['snap','visor']){applyEquip(M,{});applyLook(M,{...base,hair:hc,hat:ht,top:'tee'},{});
    check(hc+' + '+ht+': its hat key on',fk(hn,'Hat_'+ht)===1,fk(hn,'Hat_'+ht));
    check(hc+' + '+ht+': its scalp patch only',shown('Scalp_').every(n=>n.startsWith('Scalp_'+ht+'_'+hn.slice(5))),shown('Scalp_'));}}
{applyEquip(M,{head:'mask'});applyLook(M,{...base,hair:'dreads'},{head:'mask'});check('ski mask hides long hair',shown('Hair_').length===0,shown('Hair_'));}
console.log(fails.length?'FAILED '+fails.length:'ALL PASS');process.exit(fails.length?1:0);
""" % os.path.join(R, '3d-test', 'player.glb')
f = os.path.join(TD, 'hats_test.mjs'); open(f, 'w').write(src)
sys.exit(subprocess.call(['node', f], cwd=TD))
