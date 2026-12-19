"""Node check of the storyline NPC looks in 3D: Manny's gold chain and Dale's visor (15 Dec 2026) without a browser: loads 3d-test/player.glb with three.js, runs the
page's look code and checks Chain_gold (318 tris) shows for Manny's look and nowhere else, and that he has his moustache.
Needs node and an npm install of three@0.170.0 (path in THREE_DIR, default /tmp/bld).
Run: python3 -I tests/k3d_chain/chain_node.py"""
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
const sneak=()=>{let v=false;M.traverse(o=>{if(o.name==='Shoes')v=vis(o);});return v;};
const tris=n=>{let t=0;M.traverse(o=>{if(o.isMesh&&o.name.startsWith(n))t+=(o.geometry.index?o.geometry.index.count:o.geometry.attributes.position.count)/3;});return t;};
check('chain is 318 triangles',tris('Chain_gold')===318,tris('Chain_gold'));
const manny=%s;applyEquip(M,{});applyLook(M,manny,{});
check('Manny: chain shows',shown('Chain_gold').length>0,shown('Chain_gold'));check('Manny: moustache shows',shown('Beard_mustache').length>0,shown('Beard_'));
{const dl=%s;applyLook(M,dl,{});check('Dale: visor shows (160 tris)',shown('Hat_visor').length>0&&tris('Hat_visor')===160,[shown('Hat_'),tris('Hat_visor')]);check('Dale: no other hat, no scalp patch',shown('Hat_').every(n=>n.startsWith('Hat_visor'))&&shown('Scalp_').length===0,shown('Scalp_'));
 check('Dale: graphic tee and chinos',shown('Top_tee').length>0&&shown('Bottom_chinos').length>0);}
{const gl=%s;applyLook(M,gl,{});check('Gus: work boots show (308 tris), sneakers hidden',shown('Boots_work').length>0&&tris('Boots_work')===308&&!sneak(),[shown('Boots_'),sneak(),tris('Boots_work')]);check('Gus: puffer, cargo, snapback',shown('Top_puffer').length>0&&shown('Bottom_cargo').length>0&&shown('Hat_snap').length>0);}
{applyLook(M,{top:'collared',topC:'#3a4a6a',legs:'jeans',legC:'#2e3a4a',hair:'crop',beard:'none'},{});const fk=[];M.traverse(o=>{if(o.parent&&o.parent.name==='Head'&&o.morphTargetDictionary&&o.morphTargetInfluences[o.morphTargetDictionary.Fit_collared]>.5)fk.push(o.name);});check('player: collared shirt from the thrift store shows, body on Fit_collared',shown('Top_collared').length>0&&shown('Top_').filter(n=>!n.startsWith('Top_collared')).length===0&&fk.length>0,[shown('Top_'),fk]);}
{const wl=%s;applyLook(M,wl,{});check('Walt: collared, cargo, snapback, full beard, boots',shown('Top_collared').length>0&&shown('Bottom_cargo').length>0&&shown('Hat_snap').length>0&&shown('Beard_full').length>0&&shown('Boots_work').length>0&&!sneak(),[shown('Top_'),shown('Beard_'),sneak()]);}
/* p26: Sal, Ellis, Lou, Gus Marsh */
for(const [nm,L,want] of [['Sal',%s,['Top_denim','Bottom_cargo','Beard_goatee','Hair_buzz']],['Ellis',%s,['Top_blazer','Bottom_jeans','Hair_slick']],['Lou',%s,['Top_tee','Bottom_chinos','Hair_fade','Beard_full']],['Gus Marsh',%s,['Top_flannel','Bottom_jeans','Hat_beanie','Beard_full']]]){applyLook(M,L,{});
  check(nm+': '+want.join(', ')+', boots',want.every(w=>shown(w).length>0)&&shown('Boots_work').length>0&&!sneak()&&shown('Chain_').length===0,[shown('Top_'),shown('Bottom_'),shown('Hair_'),shown('Beard_'),shown('Hat_'),sneak()]);}
{applyLook(M,{skin:'#c99a76',hair:'crop',top:'tee',legs:'jeans'},{});check('no boots in the look: sneakers, no boots',shown('Boots_').length===0&&sneak(),[shown('Boots_'),sneak()]);}
/* 16 Dec 2026: Mr. Wen (his own haircut, cream track suit) and Lenny (long beard, long hair under the beanie) */
{applyLook(M,{top:'track',topC:'#e9e5da',top2:'#5a1712',legs:'trackp',legC:'#e9e5da',leg2:'#5a1712',hair:'wen',hairC:'#8d8d8a',beard:'',skin:'#c79a72',shoeC:'#1a1a1a'},{});
  check('Mr. Wen: Hair_wen (186 tris) alone, track jacket and track pants, no beard',shown('Hair_').join()==='Hair_wen'&&tris('Hair_wen')===186&&shown('Top_track').length>0&&shown('Bottom_track').length>0&&shown('Beard_').length===0,[shown('Hair_'),tris('Hair_wen'),shown('Top_'),shown('Bottom_'),shown('Beard_')]);}
{applyLook(M,{top:'puffer',topC:'#4a4a3a',top2:'#3a3a2e',legs:'cargo',legC:'#3a3226',hair:'long',hairC:'#6a6a64',beard:'longb',beardC:'#7a7670',skin:'#c99a76',shoeC:'#5a5248',hat:'beanie',hatC:'#5a2a24'},{});
  let fit=null;M.traverse(o=>{if(o.isMesh&&o.name.startsWith('Beard_long')&&o.morphTargetDictionary){const d=o.morphTargetDictionary;fit=[o.morphTargetInfluences[d.Fit_puffer],Object.keys(d).filter(n=>n!=='Fit_puffer').every(n=>o.morphTargetInfluences[d[n]]===0)];}});
  check('Lenny: long beard (278 tris) alone with only Fit_puffer on, long hair, beanie, puffer, cargo',shown('Beard_').join()==='Beard_long'&&tris('Beard_long')===278&&fit&&fit[0]===1&&fit[1]&&shown('Hair_shoulder').length>0&&shown('Hat_beanie').length>0&&shown('Top_puffer').length>0&&shown('Bottom_cargo').length>0,[shown('Beard_'),tris('Beard_long'),fit,shown('Hair_'),shown('Hat_')]);
  applyLook(M,{top:'tee',legs:'jeans',hair:'crop',beard:'full',skin:'#c99a76'},{});check('full beard still shows the full beard',shown('Beard_').join()==='Beard_full',shown('Beard_'));}
/* 16 Dec 2026: Lin the cook (tall chef's hat, 88 tris) */
{applyLook(M,{top:'collared',topC:'#e9e5da',legs:'chinos',legC:'#2b2b30',hair:'long',hairC:'#1a1410',beard:'',skin:'#d8b48a',shoeC:'#1a1a1a',hat:'cook'},{});
  check("Lin: chef's hat (88 tris) alone, long hair, collared shirt, chinos",shown('Hat_').every(n=>n.startsWith('Hat_cook'))&&tris('Hat_cook')===88&&shown('Hair_shoulder').length>0&&shown('Top_collared').length>0&&shown('Bottom_chinos').length>0,[shown('Hat_'),tris('Hat_cook'),shown('Hair_'),shown('Top_')]);}
/* 16 Dec 2026: Ida (denim jacket, jeans, long hair, no hat) */
{applyLook(M,{top:'denim',topC:'#4a6a92',top2:'#e8e4dc',under:'#e8e4dc',legs:'jeans',legC:'#1e1e22',hair:'long',hairC:'#141210',beard:'',skin:'#8a5a3a',shoes:'hightops',shoeC:'#a8282a',fem:1},{});
  check('Ida: high-tops (194 tris) alone, sneakers and work boots hidden',shown('Boots_').every(n=>n.startsWith('Boots_hitop'))&&shown('Boots_hitop').length>0&&tris('Boots_hitop')===194&&!sneak(),[shown('Boots_'),tris('Boots_hitop'),sneak()]);
  check('Ida: denim jacket, jeans, long hair, no hat or beard',shown('Top_denim').length>0&&shown('Bottom_jeans').length>0&&shown('Hair_shoulder').length>0&&shown('Hat_').length===0&&shown('Beard_').length===0,[shown('Top_'),shown('Hair_'),shown('Hat_')]);}
/* 16 Dec 2026: the player's chain (144 tris, over the top with its Fit_ key) and sunglasses (114 tris) */
{const fit=()=>{const a=[];M.traverse(o=>{if(o.isMesh&&o.name.startsWith('Chain_neck')&&o.morphTargetDictionary)for(const [k,i] of Object.entries(o.morphTargetDictionary))if(o.morphTargetInfluences[i])a.push(k);});return a;};
  applyLook(M,{skin:'#c99a76',hair:'crop',top:'hoodie',legs:'jeans',chain:1,shades:1},{});
  check('player with chain and sunglasses: Chain_neck (144) on Fit_hooded, Shades (114), no Chain_gold',shown('Chain_neck').length>0&&tris('Chain_neck')===144&&fit().join()==='Fit_hooded'&&shown('Shades').length>0&&tris('Shades')===114&&!shown('Chain_gold').length,[shown('Chain_'),tris('Chain_neck'),fit(),shown('Shades'),tris('Shades')]);
  applyLook(M,{skin:'#c99a76',hair:'crop',top:'tee',legs:'jeans',chain:1,shades:1},{body:'wvest',head:'mask'});
  check('under a vest and ski mask: no chain, no sunglasses',!shown('Chain_neck').length&&!shown('Shades').length,[shown('Chain_'),shown('Shades')]);
  applyLook(M,{skin:'#c99a76',hair:'crop',top:'tee',legs:'jeans'},{});
  check('no chain or sunglasses in the look: both hidden',!shown('Chain_neck').length&&!shown('Shades').length,[shown('Chain_'),shown('Shades')]);
  applyLook(M,{top:'tee',topC:'#e8e4dc',legs:'chinos',hair:'fade',beard:'full',skin:'#5e3a24',shoes:'boots',chain:1},{});check('Lou wears the chain',shown('Chain_neck').length>0&&!shown('Chain_gold').length,shown('Chain_'));
  applyLook(M,{top:'hawaii',heavy:1,chain:1,legs:'jeans',skin:'#c89a72'},{});check('Manny keeps his own chain only',shown('Chain_gold').length>0&&!shown('Chain_neck').length,shown('Chain_'));}
/* 16 Dec 2026: backwards cap (the snapback turned round, 274 tris): players and Sal */
{applyLook(M,{skin:'#c99a76',hair:'crop',top:'tee',legs:'jeans',hat:'back',hatC:'#c8682a'},{});
  check('player in the backwards cap: Hat_back (274 tris) alone, crop with its Hat_back key',shown('Hat_').every(n=>n.startsWith('Hat_back'))&&shown('Hat_back').length>0&&tris('Hat_back')===274&&shown('Hair_crop').length>0,[shown('Hat_'),tris('Hat_back'),shown('Hair_'),shown('Scalp_')]);}
/* 16 Dec 2026: bandana (worn item, headband 72 tris), bandana wrap (hat, 102 tris), work gloves (250 tris) */
{applyEquip(M,{head:'bandana',hands:'gloves'});applyLook(M,{skin:'#c99a76',hair:'crop',top:'tee',legs:'jeans',hat:'snap'},{head:'bandana',hands:'gloves'});
  check('worn bandana: Hat_bandana (72 tris) alone in place of the look hat, hair still shows',shown('Hat_').every(n=>n.startsWith('Hat_bandana'))&&shown('Hat_bandana').length>0&&tris('Hat_bandana')===72&&shown('Hair_crop').length>0,[shown('Hat_'),tris('Hat_bandana'),shown('Hair_')]);
  check('work gloves: Gloves_work (250 tris), bare hands hidden',shown('Gloves_work').length>0&&tris('Gloves_work')===250&&!shown('Hands').length&&!shown('Gloves_marksman').length,[shown('Gloves_'),tris('Gloves_work'),shown('Hands')]);
  applyEquip(M,{});applyLook(M,{skin:'#c99a76',hair:'long',top:'tee',legs:'jeans',hat:'bandw'},{});
  check('bandana wrap as a hat: Hat_bandwrap (102 tris) alone, no gloves, hands back',shown('Hat_').every(n=>n.startsWith('Hat_bandwrap'))&&shown('Hat_bandwrap').length>0&&tris('Hat_bandwrap')===102&&!shown('Gloves_work').length&&shown('Hands').length>0,[shown('Hat_'),tris('Hat_bandwrap'),shown('Gloves_'),shown('Hands')]);
  applyLook(M,{skin:'#c99a76',hair:'crop',top:'tee',legs:'jeans'},{});check('no bandana worn: both hidden',!shown('Hat_band').length,shown('Hat_'));}
/* 16 Dec 2026: hand tools in the held items (the fewest-triangle versions) */
{const T={shovel:41,hammer:57,pliers:84,crowbar:46,hacksaw:68,knife:28,pan:34},bad=[];
  for(const [k,n] of Object.entries(T)){const o=M.getObjectByName('Held_'+k);let c=0;if(o)o.traverse(q=>{if(q.isMesh)c+=(q.geometry.index?q.geometry.index.count:q.geometry.attributes.position.count)/3;});if(c!==n)bad.push(k+':'+c);}
  check('hand tools: Held_shovel, hammer, pliers, crowbar, hacksaw, knife, pan with their sizes',!bad.length,bad);}
{const T={job_fish:52,job_bottle:44,job_can:44,job_scrap:152,job_radio:176,job_lamp:148,job_toaster:60,job_clothes:48,job_body:76,job_urn:88},bad=[];
  for(const [k,n] of Object.entries(T)){const o=M.getObjectByName('Held_'+k);let c=0;if(o)o.traverse(q=>{if(q.isMesh)c+=(q.geometry.index?q.geometry.index.count:q.geometry.attributes.position.count)/3;});if(c!==n)bad.push(k+':'+c);}
  check('job items: Held_job_fish ... urn with their sizes',!bad.length,bad);}
/* 16 Dec 2026: slides (200 tris, with their own bare foot) */
{applyLook(M,{skin:'#c99a76',hair:'crop',top:'tee',legs:'shorts',shoes:'slides',shoeC:'#1e1e22'},{});
  check('player in slides: slides (200 tris) alone, sneakers and other shoes hidden',shown('Boots_').every(n=>n.startsWith('Boots_slide'))&&shown('Boots_slide').length>0&&tris('Boots_slide')===200&&!sneak(),[shown('Boots_'),tris('Boots_slide'),sneak()]);}
/* 16 Dec 2026: the field jacket (866 tris): a player whose 2D top is Field jacket; the body under it wears Fit_collared */
{const fitOn=()=>{let r=null;M.traverse(o=>{if(o.parent&&o.parent.name==='Head'&&o.morphTargetDictionary&&o.morphTargetDictionary.Fit_collared!==undefined)r=o.morphTargetInfluences[o.morphTargetDictionary.Fit_collared];});return r;};
  applyLook(M,{top:'field',topC:'#4a5038',top2:'#3a4030',legs:'cargo',hair:'crop',beard:'',skin:'#c99a76'},{});
  check('player in the field jacket: Top_field (866 tris) alone, body on Fit_collared',shown('Top_').every(n=>n.startsWith('Top_field'))&&shown('Top_field').length>0&&tris('Top_field')===866&&fitOn()===1,[shown('Top_'),tris('Top_field'),fitOn()]);
  applyLook(M,{top:'tee',legs:'jeans',hair:'crop',beard:'',skin:'#c99a76'},{});check('not worn: field jacket hidden',!shown('Top_field').length,shown('Top_'));}
/* 16 Dec 2026: the blazer (793 tris): Ruth; the body under it wears Fit_collared; a regular-body player gets it from the 2D blazer */
{const fitOn=()=>{let r=null;M.traverse(o=>{if(o.parent&&o.parent.name==='Head'&&o.morphTargetDictionary&&o.morphTargetDictionary.Fit_collared!==undefined)r=o.morphTargetInfluences[o.morphTargetDictionary.Fit_collared];});return r;};
  applyLook(M,{top:'blazer',topC:'#5a5a60',top2:'#e8e4dc',legs:'chinos',legC:'#3a3a40',hair:'long',hairC:'#3a3a40',beard:'',skin:'#d8b8a0',shoes:'boots',shoeC:'#1a1a1a',hat:'beanie',hatC:'#3a3a40',fem:1},{});
  check('Ruth: blazer (793 tris) alone, chinos, beanie, boots, body on Fit_collared',shown('Top_').every(n=>n.startsWith('Top_blazer'))&&shown('Top_blazer').length>0&&tris('Top_blazer')===793&&shown('Bottom_chinos').length>0&&shown('Hat_beanie').length>0&&shown('Boots_work').length>0&&fitOn()===1,[shown('Top_'),tris('Top_blazer'),fitOn()]);
  applyLook(M,{top:'blazer',legs:'jeans',hair:'crop',beard:'',skin:'#c99a76'},{});check('player in the 2D blazer: Top_blazer alone, body on Fit_collared',shown('Top_').every(n=>n.startsWith('Top_blazer'))&&shown('Top_blazer').length>0&&fitOn()===1,[shown('Top_'),fitOn()]);}
/* 16 Dec 2026: fringes: each of the nine shows alone, folds under a hat (its Hat_ key on), and June wears the side-swept one */
{const FR={longA:'Hair_shoulderfrA',longB:'Hair_shoulderfrB',longC:'Hair_shoulderfrC',ponyA:'Hair_ponyfrA',ponyB:'Hair_ponyfrB',ponyC:'Hair_ponyfrC',sweptA:'Hair_sweptfrA',sweptB:'Hair_sweptfrB',sweptC:'Hair_sweptfrC'},T={shoulder:322,pony:300,swept:318};let ok=true,bad=[];
  for(const [k,m] of Object.entries(FR)){applyLook(M,{top:'tee',legs:'jeans',hair:k,beard:'',skin:'#c99a76'},{});const sh=shown('Hair_'),t=tris(m),want=T[m.slice(5).replace(/fr[ABC]$/,'')];
    applyLook(M,{top:'tee',legs:'jeans',hair:k,beard:'',skin:'#c99a76',hat:'beanie'},{});let hk=0;M.traverse(o=>{if((o.name===m||(o.parent&&o.parent.name===m))&&o.morphTargetDictionary&&o.morphTargetDictionary.Hat_beanie!==undefined)hk=Math.max(hk,o.morphTargetInfluences[o.morphTargetDictionary.Hat_beanie]);});
    if(!(sh.length&&sh.every(n=>n===m||n.startsWith(m+'_'))&&t===want&&hk===1)){ok=false;bad.push([k,sh,t,hk]);}}
  check('the nine fringe cuts: each alone, right size, beanie key on',ok,bad);
  applyLook(M,{top:'puffer',topC:'#3a4a5a',legs:'trackp',legC:'#5a8aa0',hair:'longB',hairC:'#6a4a2a',beard:'',skin:'#e0bc9a',shoeC:'#e8e4dc',fem:1},{});
  check('June: puffer, track pants, long hair with the side-swept fringe',shown('Top_puffer').length>0&&shown('Bottom_track').length>0&&shown('Hair_').every(n=>n.startsWith('Hair_shoulderfrB'))&&shown('Hair_').length>0,[shown('Top_'),shown('Hair_')]);}
/* 16 Dec 2026: female body: key Female on the body, hands and clothes, on only for looks with fem */
{const fem=L=>{applyLook(M,L,{});let n=0,on=0;M.traverse(o=>{const d=o.morphTargetDictionary;if(o.isMesh&&d&&d.Female!==undefined){n++;if(o.morphTargetInfluences[d.Female]===1)on++;}});return [n,on];};
  const a=fem({top:'collared',legs:'chinos',hair:'long',skin:'#d8b48a',fem:1}),b=fem({top:'tee',legs:'jeans',hair:'crop',skin:'#c99a76'});
  check('female body: the Female key is on every piece for a fem look and off for the player',a[0]>25&&a[1]===a[0]&&b[1]===0,[a,b]);}
const p={skin:'#c99a76',hair:'crop',hairC:'#3e2a1e',beard:'',top:'tee',topC:'#556040',legs:'jeans',legC:'#34425e'};
applyLook(M,p,{});check('player: no chain',shown('Chain_gold').length===0);
applyLook(M,{...p,chain:1},{});check('player with the 2D chain option: no chain (built for Manny only)',shown('Chain_gold').length===0);
applyLook(M,{...manny,top:'tee'},{});check('heavy look in another shirt: no chain',shown('Chain_gold').length===0);
console.log(fails.length?'FAILED '+fails.length:'ALL PASS');process.exit(fails.length?1:0);
""" % (os.path.join(R, '3d-test', 'player.glb'), re.search(r"manny:\{[^\n]*?look:(\{[^}]*\})", mod).group(1), re.search(r"dale:\{[^\n]*?look:(\{[^}]*\})", mod).group(1), re.search(r"gus:\{[^\n]*?look:(\{[^}]*\})", mod).group(1), re.search(r"keeper:\{[^\n]*?look:(\{[^}]*\})", mod).group(1), re.search(r"sal:\{[^\n]*?look:(\{[^}]*\})", mod).group(1), re.search(r"ellis:\{[^\n]*?look:(\{[^}]*\})", mod).group(1), "{top:'tee',topC:'#e8e4dc',top2:'#e8e4dc',legs:'chinos',legC:'#1e1e22',hair:'fade',hairC:'#141210',beard:'full',beardC:'#141210',hat:'none',hatC:'#1e1e22',skin:'#5e3a24',shoes:'boots',shoeC:'#2a2420'}",  # Lou's look is set later in the page (LOOKS.lou, p26)
    re.search(r"augie:\{[^\n]*?look:(\{[^}]*\})", mod).group(1))
f = os.path.join(TD, 'chain_test.mjs'); open(f, 'w').write(src)
sys.exit(subprocess.call(['node', f], cwd=TD))
