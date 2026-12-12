// Logic test of the 3D page's fishing/Larceny block with a stubbed THREE (no browser or WebGL here).
const fs=require('fs');const tpl=fs.readFileSync(process.argv[2],'utf8');
const a=tpl.indexOf('/* ------------------------------------------------------------------ fishing and Larceny');
const b=tpl.indexOf('/* ------------------------------------------------------------------ camera controls */');
const block=tpl.slice(a,b);const MAP=JSON.parse(fs.readFileSync(process.argv[3],'utf8'));const gameSt=JSON.parse(fs.readFileSync(process.argv[4],'utf8'));
class V3{constructor(x=0,y=0,z=0){this.x=x;this.y=y;this.z=z;}set(x,y,z){this.x=x;this.y=y;this.z=z;return this;}copy(v){return this.set(v.x,v.y,v.z);}clone(){return new V3(this.x,this.y,this.z);}
 add(v){this.x+=v.x;this.y+=v.y;this.z+=v.z;return this;}lerp(v,k){this.x+=(v.x-this.x)*k;this.y+=(v.y-this.y)*k;this.z+=(v.z-this.z)*k;return this;}
 distanceTo(v){return Math.hypot(v.x-this.x,v.y-this.y,v.z-this.z);}normalize(){const l=Math.hypot(this.x,this.y,this.z)||1;this.x/=l;this.y/=l;this.z/=l;return this;}setScalar(s){return this.set(s,s,s);}}
class O3{constructor(){this.position=new V3();this.scale=new V3(1,1,1);this.rotation={x:0,y:0,z:0};this.quaternion={copy(){}};this.children=[];this.visible=true;this.userData={};this.material={opacity:1};}
 add(...c){this.children.push(...c);return this;}getWorldPosition(v){return v.copy(this.position);}getWorldScale(v){return v.set(1,1,1);}getObjectByName(){return new O3();}}
class G{constructor(){this.attributes={position:{setXYZ(){},needsUpdate:false}};}translate(){return this;}rotateZ(){return this;}}
const THREE={Vector3:V3,Box3:class{constructor(a,b){this.min=a;this.max=b;}},Group:O3,Object3D:O3,Mesh:class extends O3{constructor(g,m){super();this.geometry=g;this.material=m||{};}},Line:class extends O3{constructor(g){super();this.geometry=g;}},
 Quaternion:class{setFromUnitVectors(){return this;}},MeshBasicMaterial:class{constructor(o){Object.assign(this,o);}clone(){return Object.assign(new this.constructor({}),this);}},MeshStandardMaterial:class{},LineBasicMaterial:class{},
 RingGeometry:G,CylinderGeometry:G,SphereGeometry:G,BufferGeometry:class{setFromPoints(){return new G();}},DoubleSide:2};
const S=1.15;const PICK=[];const posted=[];const chats=[];const calls=[];
for(const p of MAP.props){if(!p.ex||p.t==='pipes')continue;PICK.push({name:p.name||p.t,ex:p.ex,x1:Math.floor(p.x1),y1:Math.floor(p.y1),x2:Math.floor(p.x2??p.x1),y2:Math.floor(p.y2??p.y1),t:p.t,lk:p.lk});}
const WALKINS=MAP.blds.filter(b=>b.walkin);const walkinAt=(x,y)=>WALKINS.find(b=>x>=b.x1&&x<=b.x2&&y>=b.y1&&y<=b.y2)||null;
const WALLS=[new Set(),new Set()];
function wallEdge(x,y,dx,dy,f=0){const W=WALLS[f];W.add(`${x},${y},${dx},${dy}`);W.add(`${x+dx},${y+dy},${-dx},${-dy}`);}
function unWall(x,y,dx,dy,f=0){const W=WALLS[f];W.delete(`${x},${y},${dx},${dy}`);W.delete(`${x+dx},${y+dy},${-dx},${-dy}`);}
const player={x:31,y:6,fl:0,path:[],moving:false,face:0,target:null};let doing=null;
const scene={add(){},remove(){}};const model=new O3();const INIT={ui:true};
const parent={postMessage:m=>posted.push(JSON.parse(JSON.stringify(m)))};
const chat=(t)=>chats.push(t);const walkTo=(x,y)=>calls.push(['walkTo',x,y]);const walkToObj=o=>calls.push(['walkToObj',o.name]);
function doAct(k){doing={k};calls.push(['doAct',k]);return true;}function stopAct(){doing=null;calls.push(['stopAct']);}
const timers=[];const setTimeout=(f)=>timers.push(f);const performance={now:()=>T};let T=1000;
const run=new Function('THREE','S','PICK','WALKINS','walkinAt','WALLS','wallEdge','unWall','player','scene','model','INIT','parent','chat','walkTo','walkToObj','doAct','stopAct','setTimeout','performance','getDoing',
  block.replace(/doing\b(?!:)/g,'getDoing()')+'\nreturn {SK,skState,skArrive,skOpts,skVerb,skWalk,skInside,skFrame,skDoors,get skPend(){return skPend;}};');
const K=run(THREE,S,PICK,WALKINS,walkinAt,WALLS,wallEdge,unWall,player,scene,model,INIT,parent,chat,walkTo,walkToObj,doAct,stopAct,setTimeout,performance,()=>doing);
let fails=0;const ok=(c,m,x)=>{console.log((c?'PASS ':'FAIL ')+m+(x!==undefined?' '+JSON.stringify(x):''));if(!c)fails++;};
// before the game speaks, nothing is live
ok(!K.SK.st&&!K.skArrive(PICK.find(p=>p.t==='mbox')),'standalone page: no game, nothing changes');
const lkP=PICK.filter(p=>p.act==='lk'),lspP=PICK.filter(p=>p.act==='lsp');
ok(lkP.length===15,'lockable props tagged',lkP.length);ok(lspP.length===27,'search spots tagged',lspP.length);
K.skState(gameSt);
const keys=Object.keys(gameSt.lk);const mine=lkP.map(p=>p.t+','+p.x1+','+p.y1);
ok(mine.every(k=>keys.includes(k))&&keys.every(k=>mine.includes(k)),'3D lockables match the game\'s list',[mine.length,keys.length,keys.filter(k=>!mine.includes(k)),mine.filter(k=>!keys.includes(k))]);
const dn=Object.keys(gameSt.doors);ok(dn.length===8&&dn.every(n=>WALKINS.some(b=>b.name===n)),'game doors are 3D houses',dn);
const fishP=PICK.filter(p=>p.act==='fish');ok(fishP.length===gameSt.spots.length,'fishing spots clickable',fishP.length);
ok(K.skVerb(fishP[0])==='Catch ','spot verb Catch');
posted.length=0;player.x=31;player.y=fishP[0].y1;K.skArrive(fishP[0]);ok(posted[0]&&posted[0].marlowe3dDo.k==='fish'&&posted[0].marlowe3dDo.x===32,'arrive at spot posts fish',posted[0]);
// fishing animation
calls.length=0;K.skState({...gameSt,act:{type:'fish',rod:true,at:[32,fishP[0].y1],p:null,box:false,walk:false}});
ok(calls.some(c=>c[0]==='doAct'&&c[1]==='fish'),'rod cast animation',calls);ok(Math.abs(player.face-Math.PI/2)<.01,'faces the water',player.face);
T=1000;K.skFrame(.016,T);ok(K.SK.props&&K.SK.props.rod.visible&&K.SK.props.flo.visible,'rod and float shown');
T+=900;K.skFrame(.016,T);ok(K.SK.fl,'float cast after the release frame');T+=2000;for(let i=0;i<70;i++)K.skFrame(.016,T+=16);ok(Math.abs(K.SK.props.flo.position.y+.72)<.05,'float sits on the water',K.SK.props.flo.position.y);
ok(Math.abs(K.SK.props.flo.position.x-32.5*S)<.01,'float over the spot');
// walking off
posted.length=0;player.path=[[31,7]];K.skWalk();K.skWalk();ok(posted.filter(m=>m.marlowe3dStop).length===1,'walking off posts stop once');
K.skFrame(.016,T+=16);ok(!K.SK.props.rod.visible&&!K.SK.props.flo.visible,'props hidden while walking');player.path=[];doing=null;
calls.length=0;K.skState({...gameSt,act:null});ok(!calls.some(c=>c[0]==='doAct'),'no end animation after walking off',calls);
// hand line
calls.length=0;K.skState({...gameSt,act:{type:'fish',rod:false,at:[32,6]}});ok(calls.some(c=>c[1]==='fishline'),'hand line animation');K.skFrame(.016,T+=16);ok(!K.SK.props.rod.visible&&K.SK.props.line.visible,'line without rod');
calls.length=0;K.skState({...gameSt,act:null});ok(calls.some(c=>c[0]==='stopAct'),'stopping fishing ends the animation');
// lock picking a car
const car=lkP.find(p=>p.t==='wreck');const L=gameSt.lk[car.t+','+car.x1+','+car.y1];ok(K.skVerb(car)===L[L.length-1][0]+' ','car verb from the game',K.skVerb(car));
const opts=K.skOpts(car);ok(opts.length===L.length-1,'car menu options',opts.map(o=>o[0]));
calls.length=0;opts[0][3]();ok(K.skPend&&K.skPend.p===L[0][1]&&calls[0][0]==='walkToObj','menu option walks there');
posted.length=0;player.x=car.x1;player.y=car.y1+1;K.skArrive(car);ok(posted[0].marlowe3dDo.k==='lk'&&posted[0].marlowe3dDo.p===L[0][1]&&posted[0].marlowe3dDo.a===L[0][2],'arrive posts the picked option',posted[0]);
posted.length=0;K.skArrive(car);ok(posted[0].marlowe3dDo.p==null,'left click: game picks the default');
calls.length=0;K.skState({...gameSt,act:{type:'lpick',rod:false,at:[car.x1,car.y1,car.x2,car.y2],p:'car'}});ok(calls.some(c=>c[1]==='pick'),'pick animation');
T+=500;K.skFrame(.016,T);ok(!K.SK.props.pins.visible,'pins hidden before frame 22');T+=500;K.skFrame(.016,T);ok(K.SK.props.pins.visible,'pins in hand');
calls.length=0;K.skState({...gameSt,act:null});ok(calls.some(c=>c[1]==='pickend'),'pick end animation');K.skFrame(.016,T+=100);ok(K.SK.props.pins.visible,'pins until PickEnd frame 8');K.skFrame(.016,T+=400);ok(!K.SK.props.pins.visible,'pins put away');
// houses
const h=WALKINS.find(b=>b.name==='12 Juniper Court');player.x=83;player.y=8;K.skState({...gameSt,doors:{...gameSt.doors,'12 Juniper Court':0}});
ok(WALLS[0].has('83,6,0,-1'),'shut door blocks the doorway from outside');
posted.length=0;player.x=83;player.y=6;K.skArrive({building:h});ok(posted[0]&&posted[0].marlowe3dDo.k==='door'&&posted[0].marlowe3dDo.name==='12 Juniper Court','door click posts door',posted[0]);
calls.length=0;K.skState({...gameSt,doors:{...gameSt.doors,'12 Juniper Court':1}});ok(!WALLS[0].has('83,6,0,-1'),'opened door unblocked');timers.splice(0).forEach(f=>f());ok(calls.some(c=>c[0]==='walkTo'&&c[1]===83&&c[2]===5),'walks in after the lock gives',calls);
posted.length=0;player.x=83;player.y=5;K.skInside(null,h);ok(posted[0]&&posted[0].marlowe3dAt,'going in tells the game');
K.skState({...gameSt,doors:{...gameSt.doors,'12 Juniper Court':0}});ok(!WALLS[0].has('83,6,0,-1'),'from inside you can always leave');
posted.length=0;player.x=83;player.y=6;K.skInside(h,null);ok(posted[0]&&posted[0].marlowe3dAt,'leaving tells the game');ok(WALLS[0].has('83,6,0,-1'),'door shut behind you');
// search spots
const box=lspP.find(p=>p.t==='lbox'&&p.x1===86&&p.y1===5);ok(K.skVerb(box)==='Pick-lock ','lock box verb');posted.length=0;K.skArrive(box);ok(posted[0].marlowe3dDo.k==='lsp','search spot posts lsp');
calls.length=0;K.skState({...gameSt,act:{type:'lsearch',at:[86,5,86,5],box:true}});ok(calls.some(c=>c[1]==='pick'),'lock box uses the pick animation');
K.skState({...gameSt,act:null});calls.length=0;K.skState({...gameSt,act:{type:'lsearch',at:[86,2,86,2],box:false}});ok(!calls.some(c=>c[0]==='doAct'),'drawers: no animation');
K.skState({...gameSt,lsp:['86,5']});ok(K.skVerb(box)==='Examine '&&K.skOpts(box).length===0,'done box: Examine only');chats.length=0;K.skArrive(box);ok(chats.length===1,'done box examined');
// spots move
K.skState({...gameSt,spots:gameSt.spots.slice(0,2)});ok(PICK.filter(p=>p.act==='fish').length===2,'moved spots replace the old ones');
console.log(fails?fails+' FAILED':'ALL PASS');
