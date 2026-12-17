"""Node check of the 3D enemies (12 Dec 2026) without a browser: runs the page's map/pathfinding code and the
enemy block from 3d-test/kwik3d.html under node with real three.js (GLTFLoader, SkeletonUtils) and steps 3 minutes
of frames. Needs node and an npm install of three (path in THREE_DIR, default /home/claude/bld).
Run: python3 -I tests/k3d_enemies/enemies_node.py"""
import os, re, subprocess, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TD = os.environ.get('THREE_DIR', '/home/claude/bld')
s = open(os.path.join(R, '3d-test', 'kwik3d.html')).read()
mod = re.search(r'<script type="module">(.*?)</script>', s, re.S).group(1)
def cut(a, b):
    i = mod.index(a); j = mod.index(b, i); return mod[i:j]
mapjs = re.search(r'const MAP\s*=\s*(\{.*?\});\n', mod, re.S)
assert mapjs, 'MAP'
src = """
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import * as SkeletonUtils from 'three/examples/jsm/utils/SkeletonUtils.js';
import {MeshoptDecoder} from 'three/examples/jsm/libs/meshopt_decoder.module.js';   /* the embedded enemies are packed (17 Dec 2026) */
globalThis.self??=globalThis;await MeshoptDecoder.ready;{const gp=GLTFLoader.prototype.parse;GLTFLoader.prototype.parse=function(...a){if(!this.meshoptDecoder)this.setMeshoptDecoder(MeshoptDecoder);return gp.apply(this,a);};}
const INIT={};const MAP=""" + mapjs.group(1) + """;
const S=1.15,F2=68*.043;const CAL=null,TOWER=null,CAL2=null;
""" + cut('const rnd=', '\n') + "\n" + cut('const GRASS=0', 'const WALKINS') + cut('const BLK=new', '/* links between floors') + """
const LINKS=[],STAIRH={};
""" + cut('const posH=', '/* ------------------------------------------------------------------ renderer') + """
/* node has no image decoding: drop textures from each glb's JSON (the 15 Dec yard boss / scrappers carry textures) */
function b64buf(b){let u=Buffer.from(b,'base64');const jl=u.readUInt32LE(12),J=JSON.parse(u.slice(20,20+jl).toString());
  if(J.textures){delete J.textures;delete J.images;delete J.samplers;for(const m of J.materials||[]){const p=m.pbrMetallicRoughness||{};delete p.baseColorTexture;delete m.normalTexture;delete m.emissiveTexture;}
    let js=Buffer.from(JSON.stringify(J));const pad=(4-js.length%4)%4;js=Buffer.concat([js,Buffer.alloc(pad,32)]);const bin=u.slice(20+jl);
    const h=Buffer.alloc(20);h.writeUInt32LE(0x46546C67,0);h.writeUInt32LE(2,4);h.writeUInt32LE(20+js.length+bin.length,8);h.writeUInt32LE(js.length,12);h.writeUInt32LE(0x4E4F534A,16);u=Buffer.concat([h,js,bin]);}
  return u.buffer.slice(u.byteOffset,u.byteOffset+u.byteLength);}
const scene={add(){}},PICK=[];const model={position:new THREE.Vector3(37*S,0,29*S)};
""" + cut('/* ------------------------------------------------------------------ enemies', 'window.__k3d=') + """
const fails=[];const check=(n,ok,i='')=>{console.log((ok?'PASS ':'FAIL ')+n+(i!==''?' '+JSON.stringify(i):''));if(!ok)fails.push(n);};
await new Promise(r=>setTimeout(r,1500));
check('camp scrapper model loads (fights only, no wander spawn)',!!ENEMY_GLB.cscrap&&!ENEMIES.some(e=>e&&e.t==='cscrap'));
check('all 29 enemies spawned (16 town + 13 park, 15 Dec 2026)',ENEMIES.filter(Boolean).length===29,ENEMIES.filter(Boolean).length);
check('every enemy has Idle/Walk/Attack/Hit/Die',ENEMIES.every(e=>['Idle','Walk','Attack','Hit','Die'].every(n=>e.A[n])));
check('every spawn tile is open',ENEMIES.every(e=>!isBlk(e.sx,e.sy)),ENEMIES.filter(e=>isBlk(e.sx,e.sy)).map(e=>[e.t,e.sx,e.sy]));
{const EP=PICK.filter(p=>p.t!=='pigeon');   /* the seven town square pigeons (17 Dec 2026) are picks too */
check('they are pickable (Examine) with the game names',EP.length===29&&EP[15].name==='Yard boss (level 30)'&&EP[28].name==='Coyote (level 15)',EP.map(p=>p.name).slice(-1));
check('seven pigeons, Examine only',PICK.filter(p=>p.t==='pigeon').length===7&&PICK.filter(p=>p.t==='pigeon').every(p=>p.name==='Pigeon'&&p.ex),PICK.length);}
let now=0;const moved=new Set(),out=[],blk=[],walked=new Set();const dt=.05;
for(let k=0;k<3600;k++){now+=dt*1000;enemiesFrame(dt,now);
  for(const e of ENEMIES){if(e.x!==e.sx||e.y!==e.sy)moved.add(e.i);if(!eIn(e,e.x,e.y))out.push([e.t,e.x,e.y]);if(isBlk(e.x,e.y))blk.push([e.t,e.x,e.y]);if(e.cur===e.A.Walk)walked.add(e.i);}}
check('they wander (moved off their spawn)',moved.size>=13,moved.size);
check('they play Walk while moving',walked.size>=13,walked.size);
check('they stay inside their area',out.length===0,out.slice(0,5));
check('they never stand on a blocked tile',blk.length===0,blk.slice(0,5));
const pk=ENEMIES[9].pick,p=ENEMIES[9].o.position;check('pick box follows the model',pk.box.containsPoint(new THREE.Vector3(p.x,p.y+.5,p.z)));
const step=n=>{for(let k=0;k<n;k++){now+=dt*1000;enemiesFrame(dt,now);}};
const clip=e=>e.cur&&e.cur.getClip().name;
for(const i of [0,6,9,15]){const e=ENEMIES[i];
  check(e.t+': attack plays',enemyAct(i,'attack')&&clip(e)==='Attack');step(4);check(e.t+': attack holds its place',!e.to&&e.path.length===0);step(60);check(e.t+': back to standing after attack',clip(e)==='Idle'||clip(e)==='Walk',clip(e));
  enemyAct(i,'hit');step(2);check(e.t+': hit plays',clip(e)==='Hit');step(40);check(e.t+': back to standing after hit',clip(e)==='Idle'||clip(e)==='Walk',clip(e));
  enemyAct(i,'die');step(120);const x=e.x,y=e.y;step(200);check(e.t+': die stays down and still',clip(e)==='Die'&&e.dead&&e.x===x&&e.y===y&&e.A.Die.time>=e.A.Die.getClip().duration-.05);
  check(e.t+': a dead enemy ignores attack',!enemyAct(i,'attack'));
  enemyAct(i,'respawn');step(2);check(e.t+': respawn stands it up at its spawn',clip(e)==='Idle'&&!e.dead&&e.x===e.sx&&e.y===e.sy);}
console.log(fails.length?'FAILED: '+fails.join(', '):'ALL PASSED');process.exit(fails.length?1:0);
"""
open(os.path.join(TD, 'k3d_enemies_test.mjs'), 'w').write(src)
sys.exit(subprocess.run(['node', 'k3d_enemies_test.mjs'], cwd=TD).returncode)
