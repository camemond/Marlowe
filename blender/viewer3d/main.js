import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
/* Marlowe 3D viewer (14 Dec 2026, Cam: "a 3d viewer with a drop down for all clothes hair and beard options and all weapons
   fishing pole etc and the welder animation"). The game's own 3D code is pasted in by build.py from 3d-test/template.html
   (look and equipment tables, applyLook/applyEquip, the arm set, held items), so the viewer shows exactly what the game does. */
const INIT={};let model=null,cur=null,doing=null;const player={moving:false,path:[]};const SK={kind:null};
const scene=new THREE.Scene();
/*__GAME_CODE__*/
LOOKTOP.collared='Top_collared';LOOKTOP.longsleeve='Top_longsleeve';SKIN_TOP.collared='Skin_collared';SKIN_TOP.longsleeve='Skin_longsleeve';BEARD3D.stache='Beard_stache';

/* ---------------------------------------------------------------- choices */
const OPT={
 top:[['longsleeve','Long sleeve'],['tee','Graphic tee'],['tank','Plain tee'],['collared','Collared button-up'],['flannel','Flannel'],['hoodie','Hoodie'],['track','Track jacket'],
  ['bomber','Bomber'],['leather','Leather jacket'],['varsity','Varsity jacket'],['puffer','Puffer'],['denim','Denim jacket'],['blazer','Blazer'],['field','Field jacket'],['hawaii','Hawaiian (heavy NPC body)']],
 legs:[['jeans','Jeans'],['ripped','Ripped jeans'],['cargo','Cargo pants'],['trackp','Track pants'],['chinos','Chinos'],['shorts','Shorts']],
 hair:[['','Bald'],['buzz','Buzz cut'],['crop','Textured crop'],['fade','Fade'],['slick','Swept back'],['spiky','Spiked'],['afro','Afro'],['long','Long: shoulder length'],['swept','Long: swept back'],['longA','Long: shoulder length + straight fringe'],['longB','Long: shoulder length + side-swept fringe'],['longC','Long: shoulder length + curtain fringe'],['ponyA','Long: ponytail + straight fringe'],['ponyB','Long: ponytail + side-swept fringe'],['ponyC','Long: ponytail + curtain fringe'],['sweptA','Long: swept back + straight fringe'],['sweptB','Long: swept back + side-swept fringe'],['sweptC','Long: swept back + curtain fringe'],['pony','Long: ponytail'],['bun','Long: low bun'],['dreads','Long: dreads']],
 beard:[['','Clean shaven'],['stubble','Stubble'],['mustache','Moustache'],['stache','Moustache and stubble'],['goatee','Goatee'],['full','Full beard']],
 shoes:[['','Sneakers'],['boots','Work boots'],['hightops','High-tops'],['slides','Slides']],
 chain:[['','No chain'],['1','Gold chain']],
 shades:[['','No sunglasses'],['1','Sunglasses']],
 hat:[['','No hat'],['snap','Snapback'],['back','Backwards cap'],['beanie','Beanie'],['bucket','Bucket hat'],['mail','Mail carrier cap'],['visor','Kwik Stop visor (Dale)'],['bandw','Bandana wrap']],
 head:[['','Nothing'],['bandana','Bandana'],['gaiter','Neck gaiter'],['mask','Ski mask'],['moto','Motorcycle helmet'],['mh_tin','Tin-plated helmet'],['mh_alu','Aluminium-plated helmet'],['mh_steel','Steel-plated helmet'],['mh_brass','Brass-plated helmet']],
 body:[['','Nothing'],['cjacket','Canvas work jacket'],['jacket','Padded jacket'],['wvest','Worn leather vest'],['vest','Leather vest'],['padding','Cardboard plate carrier'],['pc_tin','Tin plate carrier'],
  ['pc_alu','Aluminium plate carrier'],['pc_steel','Steel plate carrier'],['pc_brass','Brass plate carrier']],
 legq:[['','Nothing'],['mlg_cargo','Marksman cargo pants'],['mlg_rip','Ripstop utility pants'],['mlg_dk','Double-knee work pants'],['mlg_pad','Padded pants'],
  ['lg_card','Cardboard leg guards'],['lg_tin','Tin leg guards'],['lg_alu','Aluminium leg guards'],['lg_steel','Steel leg guards'],['lg_brass','Brass leg guards']],
 hands:[['','Bare hands'],['lgloves',"Marksman's gloves"],['gloves','Work gloves']],
 fem:[['','Regular'],['1','Female']],
 item:[['','Fists'],['wraps','Hand wraps'],['knuckles','Brass knuckles'],['bat','Baseball bat'],['pipe','Lead pipe'],['rebar','Rebar'],['bottle','Glass bottle'],['brick','Brick'],
  ['rspike','Railroad spike'],['tknife','Throwing knife'],['sling_w','Slingshot + tin washers'],['sling_n','Slingshot + steel nuts'],['rocket_b','Wrist-rocket + ball bearings'],
  ['rod','Fishing rod'],['line','Hand line'],['torch','Welding torch'],['pins','Bobby pins (lockpicking)'],
  ['shovel','Shovel (digging)'],['knife','Pocket knife (gutting, cutting)'],['hammer','Hammer (repair)'],['pliers','Pliers (salvage)'],['crowbar','Crowbar (salvage)'],['hacksaw','Hacksaw (salvage)'],['pan','Frying pan (cooking)'],
  ['j_fish','Job: fish'],['j_bottle','Job: return bottle'],['j_can','Job: return can'],['j_scrap','Job: scrap'],['j_radio','Job: radio'],['j_lamp','Job: lamp'],['j_toaster','Job: toaster'],['j_clothes','Job: clothes'],['j_body','Job: shrouded body']],
};
/* what each item holds in the game, and the actions it has (tools play their skill) */
const ITEM={'':{acts:['punch','kick','block']},wraps:{w:'wraps',acts:['punch','kick','block']},knuckles:{w:'knuckles',acts:['punch','kick','block']},
 bat:{w:'bat',acts:['swing','block']},pipe:{w:'pipe',acts:['swing','block']},rebar:{w:'rebar',acts:['swing','block']},
 bottle:{w:'bottle',acts:['throw']},brick:{w:'brick',acts:['throw']},rspike:{w:'rspike',acts:['throw']},tknife:{w:'tknife',acts:['throw']},
 sling_w:{w:'slingshot',a:'washers',acts:['sling']},sling_n:{w:'slingshot',a:'nuts',acts:['sling']},rocket_b:{w:'rocket',a:'bearings',acts:['sling']},
 rod:{acts:['fish'],tool:1},line:{acts:['fishline'],tool:1},torch:{acts:['weld'],tool:1},pins:{acts:['pick'],tool:1},
 shovel:{acts:['dig'],tool:1},knife:{acts:['work'],tool:1,wt:'knife'},hammer:{acts:['hammer'],tool:1},pliers:{acts:['rummage'],tool:1,wt:'pliers'},crowbar:{acts:['rummage'],tool:1,wt:'crowbar'},hacksaw:{acts:['rummage'],tool:1,wt:'hacksaw'},pan:{acts:['cook'],tool:1},
 j_fish:{acts:['work','pickup'],tool:1,wt:'knife',wi:'fish'},j_bottle:{acts:['work','pickup'],tool:1,wi:'bottle'},j_can:{acts:['work','pickup'],tool:1,wi:'can'},j_scrap:{acts:['work','pickup'],tool:1,wi:'scrap'},
 j_radio:{acts:['hammer','pickup'],tool:1,wi:'radio'},j_lamp:{acts:['hammer','pickup'],tool:1,wi:'lamp'},j_toaster:{acts:['hammer','pickup'],tool:1,wi:'toaster'},j_clothes:{acts:['sew','pickup'],tool:1,wi:'clothes'},j_body:{acts:['retort'],tool:1,wi:'body'}};
const ACTN={stand:'Stand',walk:'Walk',jog:'Jog',punch:'Punch',kick:'Kick',block:'Block',swing:'Swing (Pound / Pummel)',throw:'Throw',sling:'Shoot',fish:'Fish (cast, wait)',
 fishline:'Fish with a line (cast, wait)',weld:'Weld (start, loop)',pick:'Pick a lock (kneel, pick, stand)',die:'Death fall',dig:'Dig',work:'Work at a counter',rummage:'Salvage / rummage',cook:'Cook',hammer:'Hammer at a bench',pickup:'Pick up',sew:'Sew',retort:'Push into the retort'};
/* each action is a list of [clip, repeats] (a number is a pause in seconds on the last clip's end) */
const SEQ={hammer:[['HammerLoop',3]],pickup:[['PickUp',1],.4],sew:[['SewLoop',2]],retort:[['RetortLoop',2]],walk:[['Walk',1]],jog:[['Jog',1]],punch:[['Punch',1],.5],kick:[['Kick',1],.5],block:[['Punch',1],.5],swing:[['Swing',1],.5],throw:[['Throw',1],.6],sling:[['Slingshot',1],.6],
 fish:[['FishCastRod',1],['FishWaitRod',2]],fishline:[['FishCastLine',1],['FishWaitLine',2]],weld:[['WeldStart',1],['WeldLoop',3]],
 pick:[['PickStart',1],['PickLoop',2],['PickEnd',1],.6],die:[['Die',1],1.5],dig:[['DigLoop',2]],work:[['WorkLoop',2]],rummage:[['RummageLoop',2]],cook:[['CookLoop',2]]};
const S={top:'longsleeve',legs:'jeans',hair:'crop',beard:'',hat:'',head:'',body:'',legq:'',hands:'',item:'',act:'stand',
 skin:'#c99a76',hairC:'#5e4330',topC:'#556040',top2:'#e8e4dc',legC:'#34425e',shoeC:'#e8e4dc',hatC:'#a8282a'};
try{Object.assign(S,JSON.parse(localStorage.getItem('marlowe-viewer3d')||'{}'));}catch(e){}
/* cuts waiting on Cam's pick: the first visit after they appear opens on the first one */
try{const ph=Object.keys(window.PREVIEW_HAIRS||{});if(ph.length&&localStorage.getItem('marlowe-viewer3d-seen')!==ph.join()){localStorage.setItem('marlowe-viewer3d-seen',ph.join());Object.assign(S,{hair:ph[0],who:'',hat:'',head:'',body:'',act:'stand',item:''});}}catch(e){}
const save=()=>{try{localStorage.setItem('marlowe-viewer3d',JSON.stringify(S));}catch(e){}};

/* ---------------------------------------------------------------- scene */
const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setPixelRatio(Math.min(devicePixelRatio,2));r.outputColorSpace=THREE.SRGBColorSpace;
r.shadowMap.enabled=true;r.shadowMap.type=THREE.PCFSoftShadowMap;document.getElementById('v').appendChild(r.domElement);
scene.background=new THREE.Color('#23262b');scene.fog=new THREE.Fog('#23262b',9,20);
scene.add(new THREE.HemisphereLight('#ffffff','#56524c',1.8));const dl=new THREE.DirectionalLight('#fff4e4',1.8);dl.position.set(2.5,5,3.5);dl.castShadow=true;
dl.shadow.mapSize.set(1024,1024);Object.assign(dl.shadow.camera,{left:-2,right:2,top:2.5,bottom:-1,near:.5,far:12});scene.add(dl);
const cam=new THREE.PerspectiveCamera(30,1,.02,60);const ctl=new OrbitControls(cam,r.domElement);ctl.enablePan=false;ctl.minDistance=.3;ctl.maxDistance=10;ctl.target.set(0,1,0);
const cv=document.createElement('canvas');cv.width=cv.height=128;const g2=cv.getContext('2d');g2.fillStyle='#77746e';g2.fillRect(0,0,128,128);g2.strokeStyle='#5d5a55';g2.lineWidth=3;g2.strokeRect(1.5,1.5,125,125);
const gtx=new THREE.CanvasTexture(cv);gtx.wrapS=gtx.wrapT=THREE.RepeatWrapping;gtx.repeat.set(20,20);gtx.colorSpace=THREE.SRGBColorSpace;
const ground=new THREE.Mesh(new THREE.PlaneGeometry(20,20),new THREE.MeshStandardMaterial({map:gtx,roughness:1}));ground.rotation.x=-Math.PI/2;ground.receiveShadow=true;scene.add(ground);
/* water for the fishing float, 4.5 m in front of him */
const WATER=new THREE.Vector3(0,.0,4.5);const pond=new THREE.Mesh(new THREE.CircleGeometry(1.6,40),new THREE.MeshStandardMaterial({color:'#2b4552',roughness:.25,metalness:.1}));
pond.rotation.x=-Math.PI/2;pond.position.set(WATER.x,.004,WATER.z);scene.add(pond);
/* a small steel bench for the welding: top at .86 m, front edge 30 cm in front of him, plate on the seam 48 cm out (as the weld was keyed) */
const bench=new THREE.Group();{const m=new THREE.MeshStandardMaterial({color:'#4b4e53',roughness:.6,metalness:.4});const top=new THREE.Mesh(new THREE.BoxGeometry(1.1,.05,.6),m);top.position.y=.835;bench.add(top);
 for(const [x,z] of [[-.5,-.25],[.5,-.25],[-.5,.25],[.5,.25]]){const l=new THREE.Mesh(new THREE.BoxGeometry(.05,.81,.05),m);l.position.set(x,.405,z);bench.add(l);}
 const plate=new THREE.Mesh(new THREE.BoxGeometry(.32,.012,.22),new THREE.MeshStandardMaterial({color:'#8a8c8f',roughness:.4,metalness:.7}));plate.position.set(0,.866,-.12);bench.add(plate);
 bench.traverse(o=>{if(o.isMesh){o.castShadow=o.receiveShadow=true;}});bench.position.set(0,0,.60);bench.visible=false;scene.add(bench);}
const spark=new THREE.PointLight('#9fc8ff',0,2.5);scene.add(spark);

/* ---------------------------------------------------------------- the player */
let mixer,ACT={},CLIP={};
function look(){return {top:S.top,legs:S.legs,hair:S.hair,beard:S.beard,hat:S.hat,hatC:S.hatC,skin:S.skin,hairC:S.hairC,topC:S.topC,top2:S.top2,legC:S.legC,shoeC:S.shoeC,
  heavy:S.top==='hawaii'?1:0,shoes:S.shoes||'',beardC:S.beardC||undefined,under:S.under||undefined,chain:S.chain==1?1:S.chain||0,shades:S.shades==1?1:S.shades||0,leg2:S.leg2||undefined};}
/* characters (15 Dec 2026, Cam: "If you are ever showing me anything to review that's a 3-D asset, give me a 3-D viewer"): the storyline NPCs
   as the game's 3D page dresses them (their LOOKS look objects, pasted in by build.py) plus looks waiting on Cam's OK (PREVIEW) */
for(const [mesh,label] of Object.entries(window.PREVIEW_CHAINS||{}))OPT.chain.push([mesh,label+' (preview)']);
for(const [mesh,label] of Object.entries(window.PREVIEW_SHADES||{}))OPT.shades.push([mesh,label+' (preview)']);
for(const [k,[mesh,label]] of Object.entries(window.PREVIEW_HATS||{})){HAT3D[k]=mesh;OPT.hat.push([k,label+' (preview)']);}
for(const [k,[mesh,label]] of Object.entries(window.PREVIEW_TOPS||{})){LOOKTOP[k]=mesh;EXTRA_TOP.add(mesh);OPT.top.push([k,label+' (preview)']);}
for(const [k,[mesh,label]] of Object.entries(window.PREVIEW_SHOES||{})){SHOE3D[k]=mesh;OPT.shoes.push([k,label+' (preview)']);}
for(const [k,[mesh,label]] of Object.entries(window.PREVIEW_HAIRS||{})){HAIR3D[k]=mesh;OPT.hair.push([k,label+' (preview)']);}
for(const [k,[mesh,label]] of Object.entries(window.PREVIEW_BEARDS||{})){BEARD3D[k]=mesh;OPT.beard.push([k,label+' (preview)']);}
const NPCL=window.NPC_LOOKS||{},PREV=window.NPC_PREVIEW||{};
const CHARS=[['','Player (your own choices)'],...Object.keys(NPCL).map(k=>[k,(window.NPC_NAMES||{})[k]||k]),...Object.keys(PREV).map(k=>[k,((window.NPC_NAMES||{})[k]||k)+' (preview)'])];
function setChar(k){S.who=k;const L=NPCL[k]||PREV[k];for(const f of ['beardC','under','chain','shades','shoes','leg2'])delete S[f];
  S.fem=L&&L.fem?String(L.fem):'';if(L){S.hat='';Object.assign(S,{hair:L.hair||'',beard:L.beard||'',hairC:L.hairC||S.hairC},L);for(const f of ['head','body','legq','hands','item'])S[f]='';}
  for(const q of Object.keys(OPT))if($(q))$(q).value=S[q]||'';for(const q of ['skin','hairC','topC','top2','legC','shoeC','hatC'])if($(q)&&S[q])$(q).value=S[q];save();dress();if(typeof build==='function')build();}
function equip(){const it=ITEM[S.item]||{},e={};if(S.head)e.head=S.head;if(S.body)e.body=S.body;if(S.legq)e.legs=S.legq;if(S.hands)e.hands=S.hands;if(it.w)e.weapon=it.w;if(it.a)e.ammo=it.a;return e;}
/* female body (16 Dec 2026): shape key Female on the body and clothes, and a slightly shorter character */
function dress(){if(!model)return;WELDH=false;EQ=equip();LOOK=look();applyEquip(model,EQ);applyLook(model,LOOK,EQ);
  model.traverse(o=>{const d=o.morphTargetDictionary;if(!d||!o.morphTargetInfluences)return;if(d.Female!==undefined)o.morphTargetInfluences[d.Female]=S.fem?1:0;});
  model.scale.setScalar(S.fem?.94:1);}

/* ---------------------------------------------------------------- timeline */
let TL=[],TT=0,t=0,paused=false,slow=false;
function idle(){const it=ITEM[S.item]||{};const k=(it.w==='slingshot'||it.w==='rocket')&&it.a?it.a:it.w;return k&&ACT['Hold_'+k]?'Hold_'+k:'Relaxed';}
function build(){TL=[];TT=0;const seq=S.act==='stand'?[[idle(),1]]:SEQ[S.act]||[];let last=null;
  for(const s of seq){if(typeof s==='number'){if(last){TL.push({c:last,t0:TT,d:s,hold:1});TT+=s;}continue;}
    const [c,n]=s,cl=CLIP[c];if(!cl)continue;for(let i=0;i<n;i++){TL.push({c,t0:TT,d:cl.duration,i});TT+=cl.duration;}last=c;}
  if(S.act==='stand')TT=Math.max(TT,2);t=0;fly=null;}
function seg(tt){for(const s of TL)if(tt<s.t0+s.d)return s;return TL[TL.length-1];}
let curName='',fly=null;
const P={};   // rod, float, line, pins
function props(){const hand=model.getObjectByName('handR');P.hand=hand;P.rod=HELD.rod;P.tip=HELD.rod_tip;P.flo=HELD.float;
  const N=24;P.N=N;const lg=new THREE.BufferGeometry().setFromPoints(Array.from({length:N},()=>new THREE.Vector3()));
  P.line=new THREE.Line(lg,new THREE.LineBasicMaterial({color:'#d8dccc',transparent:true,opacity:.85}));P.line.frustumCulled=false;scene.add(P.line);}
const V1=new THREE.Vector3(),V2=new THREE.Vector3(),V3=new THREE.Vector3();
function pose(){if(!model||!TL.length)return;const s=seg(t),cl=CLIP[s.c],a=ACT[s.c];
  const lt=s.hold?cl.duration-1e-4:Math.min(cl.duration-1e-4,t-s.t0);
  armPre(model);if(curName!==s.c){mixer.stopAllAction();a.reset().play();a.setEffectiveWeight(1);curName=s.c;}a.time=lt;mixer.update(0);armPost(model);pitPost(model);if(window.__nopit)for(const b of pitBones(model))for(const [o,i] of b.mk)o.morphTargetInfluences[i]=0;
  cur={getClip:()=>cl,time:lt};
  const act=S.act;player.moving=act==='walk'||act==='jog';player.path=[];
  SK.kind=act==='fish'?'fish':act==='fishline'?'fishline':act==='pick'&&s.c!=='PickEnd'?'pick':null;
  doing=/^(fish|fishline|weld|dig|work|rummage|cook|hammer|pickup|sew|retort)$/.test(act)?{k:act}:act==='pick'?{k:s.c==='PickEnd'?'pickend':'pick'}:null;SK.tool=(ITEM[S.item]||{}).wt||null;SK.item=(ITEM[S.item]||{}).wi||null;
  heldFrame();
  /* fishing rod, float and line (the game's skFrame, with the cast timed from the start of the action) */
  const fishing=act==='fish'||act==='fishline',rodOn=act==='fish';if(P.rod)P.rod.visible=rodOn;
  const pins=act==='pick'&&((s.c==='PickStart'&&lt>=22/24)||s.c==='PickLoop'||(s.c==='PickEnd'&&lt<8/24));if(HELD.pick)HELD.pick.visible=pins;if(HELD.tension)HELD.tension.visible=pins;
  if(P.line){P.line.visible=fishing;if(P.flo)P.flo.visible=fishing;}
  if(fishing&&P.line){model.updateMatrixWorld(true);const from=(rodOn?P.tip:P.hand).getWorldPosition(V1),tc=t,land=rodOn?18/24:28.5/24,fd=rodOn?1.05:.85;let fp;
    if(tc<land)fp=V2.copy(from).add(V3.set(0,rodOn?-.45:-.3,0));
    else{const k=Math.min(1,(tc-land)/fd);/* the float leaves from where the line was at the release */fp=V2.copy(from).lerp(WATER,k);fp.y+=Math.sin(Math.PI*k)*(rodOn?2.2:1.3);
      if(k>=1){const sit=tc-land-fd;fp.y=WATER.y+.012+Math.sin(tc*2.1)*.008+(sit<.4?-.03*Math.sin(sit/.4*Math.PI):0);}}
    P.flo.position.copy(fp);P.flo.position.y-=.03;
    const pa=P.line.geometry.attributes.position,sit=tc-land-fd,sag=tc>=land?(sit>0?Math.min(1,sit*1.5)*(.35+from.distanceTo(fp)*.06):.05):0;
    for(let i=0;i<P.N;i++){const u=i/(P.N-1);V3.copy(from).lerp(fp,u);V3.y-=sag*4*u*(1-u);if(V3.y<WATER.y+.005)V3.y=WATER.y+.005;pa.setXYZ(i,V3.x,V3.y,V3.z);}pa.needsUpdate=true;}
  /* thrown items and slingshot ammo fly off from the release */
  const rel=s.c==='Throw'?11/24:s.c==='Slingshot'?27/24:-1;
  if(rel>0&&lt>=rel&&!s.hold){const k=Math.min(1,(lt-rel)/.55);if(!fly||fly.c!==s.c+s.t0){if(fly)scene.remove(fly.m);const m=heldProj(s.c==='Slingshot');
      if(m){model.updateMatrixWorld(true);fly={c:s.c+s.t0,m,p0:(s.c==='Slingshot'?HELD.pinch:P.hand).getWorldPosition(new THREE.Vector3())};scene.add(m);}else fly=null;}
    if(fly){fly.m.visible=k<1;fly.m.position.lerpVectors(fly.p0,V2.set(0,1.1,6),k);fly.m.position.y+=Math.sin(k*Math.PI)*.4;fly.m.rotation.x=lt*14;}}
  else if(fly){scene.remove(fly.m);fly=null;}
  /* welding: the bench in front, and a flickering blue light at the torch tip once he's working */
  bench.visible=act==='weld';const arc=act==='weld'&&(s.c==='WeldLoop'||lt>18/24);
  if(arc&&HELD.torch){HELD.torch.localToWorld(spark.position.set(.205,-.10,0));spark.intensity=1.5+Math.sin(t*61)*.8+Math.sin(t*23)*.6;}else spark.intensity=0;
  pond.visible=fishing;
  /* the ground slides under him when he walks or jogs (the clips walk on the spot) */
  if(player.moving){gtx.offset.y=(t*(act==='jog'?2.6:1.45)/1)%1;}
  ui.time(t,TT,s);}

/* ---------------------------------------------------------------- interface */
const $=id=>document.getElementById(id);
function fill(id,list){const el=$(id);el.innerHTML=list.map(([k,n])=>`<option value="${k}">${n}</option>`).join('');el.value=S[id];if(el.value!==S[id]){S[id]=list[0][0];el.value=S[id];}
  el.onchange=()=>{S[id]=el.value;if(id==='item')S.act=autoAct();save();dress();actUI();build();};}
for(const k of Object.keys(OPT))fill(k,OPT[k]);
for(const k of ['skin','hairC','topC','top2','legC','shoeC','hatC']){const el=$(k);el.value=S[k];el.oninput=()=>{S[k]=el.value;save();dress();};}
function autoAct(){const it=ITEM[S.item]||ITEM[''];return it.tool?it.acts[0]:'stand';}
function actsFor(){const it=ITEM[S.item]||ITEM[''];return it.tool?it.acts:['stand','walk','jog',...it.acts,'die'];}
function actUI(){const box=$('acts');const L=actsFor();if(!L.includes(S.act))S.act=L[0];
  box.innerHTML=L.map(k=>`<button data-a="${k}" class="${k===S.act?'on':''}">${ACTN[k]}</button>`).join('');
  box.querySelectorAll('button').forEach(b=>b.onclick=()=>{S.act=b.dataset.a;save();actUI();build();});}
const ui={time(tt,T,s){$('scrub').value=String(Math.round(tt/Math.max(T,1e-3)*1000));$('tc').textContent=`${s.c}  frame ${Math.floor((s.hold?CLIP[s.c].duration:tt-s.t0)*24)+1}`;}};
$('scrub').oninput=e=>{paused=true;$('pause').classList.add('on');t=+e.target.value/1000*TT;pose();};
$('pause').onclick=()=>{paused=!paused;$('pause').classList.toggle('on',paused);};
$('slow').onclick=()=>{slow=!slow;$('slow').classList.toggle('on',slow);};
$('step').onclick=()=>{paused=true;$('pause').classList.add('on');t=(t+1/24)%Math.max(TT,1e-3);pose();};
$('back').onclick=()=>{paused=true;$('pause').classList.add('on');t=(t-1/24+TT)%Math.max(TT,1e-3);pose();};
$('rand').onclick=()=>{for(const k of ['top','legs','hair','beard','hat']){const L=OPT[k];S[k]=L[Math.floor(Math.random()*L.length)][0];$(k).value=S[k];}
  const pal=['#556040','#2a3a5a','#7a2a24','#3a3a40','#a88a5a','#e0ddd4','#1e1e22','#5a2a4a','#2a5a5a'];S.topC=pal[Math.floor(Math.random()*pal.length)];$('topC').value=S.topC;save();dress();};
/* skeleton view (Cam, 14 Dec 2026): off / bones drawn over the model / bones with the model see-through. Bones are lines from each
   joint to its children with a dot on every joint, always drawn on top; always drawn on top. */
const SKEL={mode:0,helper:null,dots:null,bones:[],mats:new Map()};
function skelBuild(){const h=new THREE.SkeletonHelper(model);h.material=new THREE.LineBasicMaterial({color:'#ffd24a',depthTest:false,depthWrite:false,transparent:true,toneMapped:false});h.renderOrder=998;h.frustumCulled=false;scene.add(h);SKEL.helper=h;
  model.traverse(o=>{if(o.isBone)SKEL.bones.push(o);});const g=new THREE.BufferGeometry(),n=SKEL.bones.length,col=new Float32Array(n*3);
  SKEL.bones.forEach((b,i)=>{const c=new THREE.Color('#ffffff');col.set([c.r,c.g,c.b],i*3);});
  g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(n*3),3));g.setAttribute('color',new THREE.BufferAttribute(col,3));
  SKEL.dots=new THREE.Points(g,new THREE.PointsMaterial({size:7,sizeAttenuation:false,vertexColors:true,depthTest:false,depthWrite:false,transparent:true,toneMapped:false}));SKEL.dots.renderOrder=999;SKEL.dots.frustumCulled=false;scene.add(SKEL.dots);}
function skelSet(m){SKEL.mode=m;if(!SKEL.helper)skelBuild();SKEL.helper.visible=SKEL.dots.visible=m>0;
  model.traverse(o=>{if(!o.isMesh)return;for(const mt of [].concat(o.material)){if(!SKEL.mats.has(mt))SKEL.mats.set(mt,[mt.transparent,mt.opacity,mt.depthWrite]);const [t,op,dw]=SKEL.mats.get(mt);
    if(m===2){mt.transparent=true;mt.opacity=.28;mt.depthWrite=false;}else{mt.transparent=t;mt.opacity=op;mt.depthWrite=dw;}mt.needsUpdate=true;}});
  $('skel').textContent='Skeleton: '+['off','on','see-through'][m];$('skel').classList.toggle('on',m>0);}
function skelFrame(){if(!SKEL.mode||!SKEL.dots)return;model.updateMatrixWorld(true);const p=SKEL.dots.geometry.attributes.position;SKEL.bones.forEach((b,i)=>{b.getWorldPosition(V3);p.setXYZ(i,V3.x,V3.y,V3.z);});p.needsUpdate=true;}
$('skel').onclick=()=>skelSet((SKEL.mode+1)%3);
$('tog').onclick=()=>document.body.classList.toggle('hide');
let VK='three',follow=null;
function view(k){VK=k;follow=null;const port=innerWidth<innerHeight*1.1,d=port?5.6:4.2,h=1.15;
  document.querySelectorAll('[data-v]').forEach(b=>b.classList.toggle('on',b.dataset.v===k));if(k==='hand'||k==='face')return;
  const Pv={front:[0,h,d],three:[d*.72,h+.25,d*.72],side:[d,h,0],back:[0,h,-d],top:[d*.3,d*.9,d*.55]}[k];cam.position.set(...Pv);ctl.target.set(0,.95,0);ctl.update();}
document.querySelectorAll('[data-v]').forEach(b=>b.onclick=()=>view(b.dataset.v));
function size(){const w=$('v').clientWidth,h=$('v').clientHeight;r.setSize(w,h);cam.aspect=w/h;cam.updateProjectionMatrix();}
addEventListener('resize',()=>{size();});

/* ---------------------------------------------------------------- load */
function start(buf){new GLTFLoader().parse(buf,'',g=>{model=g.scene;model.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;o.frustumCulled=false;}});
  scene.add(model);mixer=new THREE.AnimationMixer(model);for(const c of g.animations){CLIP[c.name]=c;ACT[c.name]=mixer.clipAction(c);}
  heldSetup();props();$('who').innerHTML=CHARS.map(([k,n])=>`<option value="${k}">${n}</option>`).join('');$('who').onchange=e=>setChar(e.target.value);
  if(window.START_NPC)S.who=window.START_NPC;if(S.who&&(NPCL[S.who]||PREV[S.who]))setChar(S.who);$('who').value=S.who||'';dress();actUI();build();size();view('three');$('load').remove();window.ready=true;
  let last=performance.now();r.setAnimationLoop(now=>{let dt=Math.min(.05,(now-last)/1000);last=now;if(slow)dt*=.25;
    if(!paused&&!window.__freeze){t+=dt;if(t>=TT)t%=TT;pose();}
    if(VK==='hand'||VK==='face'){const b=model.getObjectByName(VK==='face'?'head':(S.item.startsWith('sling')||S.item.startsWith('rocket')?'handL':'handR'))||model;model.updateMatrixWorld(true);b.getWorldPosition(V1);
      if(follow!==VK+S.item){const sd=VK==='face'?0:1;cam.position.set(V1.x+.45*sd,V1.y+.08,V1.z+.62);ctl.target.copy(V1);follow=VK+S.item;}
      else{V2.copy(V1).sub(ctl.target);ctl.target.copy(V1);cam.position.add(V2);}}
    ctl.update();skelFrame();r.render(scene,cam);});},e=>{$('load').textContent='Could not load the player model: '+e;});}
const pct=$('pct');
(async()=>{if(window.GLB_B64){const s=atob(window.GLB_B64),a=new Uint8Array(s.length);for(let i=0;i<s.length;i++)a[i]=s.charCodeAt(i);start(a.buffer);return;}
  /* the model is published beside the page as base64 text (the host doesn't serve .glb files), in pieces under the host's file size limit:
     player.txt, player2.txt ... (window.GLB_PARTS says how many; each piece is whole base64 of a run of bytes) */
  const NP=window.GLB_PARTS||1,bufs=[];let got=0,total=0;
  for(let k=1;k<=NP;k++){const res=await fetch(k===1?'player.txt':'player'+k+'.txt');const n=+res.headers.get('Content-Length')||0,rd=res.body.getReader(),parts=[];let g=0;
    for(;;){const {done,value}=await rd.read();if(done)break;parts.push(value);g+=value.length;got+=value.length;pct.textContent=(got/1048576).toFixed(1)+' MB';}
    const txt=new TextDecoder().decode(await new Blob(parts).arrayBuffer()).trim(),bin=atob(txt),a=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)a[i]=bin.charCodeAt(i);bufs.push(a);total+=a.length;}
  pct.textContent='Building…';await new Promise(r=>setTimeout(r,20));
  const all=new Uint8Array(total);let o=0;for(const a of bufs){all.set(a,o);o+=a.length;}start(all.buffer);})().catch(e=>{$('load').textContent='Could not load the player model: '+e;});
/* for checking: set any choices and a time, then render */
window.__set=(o,tt,vw)=>{Object.assign(S,o);for(const k of Object.keys(OPT))$(k).value=S[k];dress();actUI();build();paused=true;t=tt||0;pose();if(vw)view(vw);ctl.update();
  if(VK==='hand'||VK==='face'){const b=model.getObjectByName(VK==='face'?'head':(S.item.startsWith('sling')||S.item.startsWith('rocket')?'handL':'handR'));model.updateMatrixWorld(true);b.getWorldPosition(V1);
    cam.position.set(V1.x+.45*(VK==='face'?0:1),V1.y+.08,V1.z+.62);ctl.target.copy(V1);follow=VK+S.item;ctl.update();}r.render(scene,cam);return {TT,TL:TL.map(s=>[s.c,s.t0,s.d])};};
/* checks: names of the visible meshes starting with a prefix, and their morph targets that are on */
window.__visible=pre=>{const o=[];model.traverse(x=>{if(x.name.startsWith(pre)){let v=true,y=x;while(y){if(!y.visible)v=false;y=y.parent;}if(v)o.push(x.name+(x.morphTargetDictionary?' '+Object.keys(x.morphTargetDictionary).filter(k=>x.morphTargetInfluences[x.morphTargetDictionary[k]]>0).join(','):''));}});return o;};
window.__cam=(p,tg)=>{cam.position.set(...p);ctl.target.set(...tg);ctl.update();follow=null;VK='free';r.render(scene,cam);};
window.__bone=n=>{const b=model.getObjectByName(n);if(!b)return null;model.updateMatrixWorld(true);return b.getWorldPosition(new THREE.Vector3()).toArray();};
window.__pit=()=>pitBones(model).map(b=>[b.sd,Math.round(b.ang),+b.f.toFixed(2)]);
window.__bones=()=>{const a=[];model.traverse(o=>{if(o.isBone)a.push(o.name);});return a;};
/* checks: paint the body's armpit / upper-arm zone magenta and count the pixels of it that show through the clothes */
window.__mark=(xmax=.46)=>{scene.fog=null;model.traverse(o=>{if(!o.isMesh||!(o.parent&&o.parent.name==='Head'||o.name==='Head'))return;const g=o.geometry,p=g.attributes.position,c=new Float32Array(p.count*3);let n=0;
  const skin=((o.material.name||o.userData.mname||'').split('.')[0])==='skin';o.userData.mname=o.userData.mname||o.material.name;
  for(let i=0;i<p.count;i++){const x=Math.abs(p.getX(i)),y=p.getY(i),on=skin&&x>.10&&x<xmax&&y>1.12&&y<1.40;if(on)n++;c[i*3]=on?1:0;c[i*3+2]=on?1:0;}
  g.setAttribute('color',new THREE.BufferAttribute(c,3));o.material=new THREE.MeshBasicMaterial({vertexColors:true});o.userData.marked=n;});
  for(const n of ['Hands','Face'])model.traverse(o=>{if(o.name===n||(o.parent&&o.parent.name===n))o.visible=false;});return 1;};
const _cb={buf:null};
window.__count=()=>{r.render(scene,cam);const gl=r.getContext(),w=gl.drawingBufferWidth,h=gl.drawingBufferHeight;if(!_cb.buf||_cb.buf.length!==w*h*4)_cb.buf=new Uint8Array(w*h*4);const b=_cb.buf;
  gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,b);let n=0;for(let i=0;i<b.length;i+=4)if(b[i]>128&&b[i+2]>128&&b[i+1]<64)n++;return n;};
/* every STEP-th frame of an action: for each arm that is raised (helper on), look at its armpit from 10 sides; returns [frame, side, camera, pixels] where the body shows */
const _up=new THREE.Vector3(0,1,0),PDIRS=[[0,0,1],[0,-.7,1],[.3,-1,0],[0,-.7,-1],[0,0,-1],[1,0,0],[1,-.7,0],[.8,0,.8],[.8,0,-.8],[.5,-.6,.6]];
function pitCam(b,ci,dist=.55){const s=b.u.getWorldPosition(new THREE.Vector3()),c=b.c.getWorldPosition(new THREE.Vector3());
  const ow=new THREE.Vector3(s.x-c.x,0,s.z-c.z).normalize(),fw=b.sd==='R'?new THREE.Vector3(-ow.z,0,ow.x):new THREE.Vector3(ow.z,0,-ow.x),tg=s.clone().addScaledVector(_up,-.07).addScaledVector(ow,.02),d=PDIRS[ci];
  const v=new THREE.Vector3().addScaledVector(ow,d[0]).addScaledVector(_up,d[1]).addScaledVector(fw,d[2]).normalize();cam.position.copy(tg).addScaledVector(v,dist);cam.lookAt(tg);cam.updateMatrixWorld();ctl.target.copy(tg);VK='free';follow=null;}
/* every STEP-th frame of an action: for each arm that is raised (helper on), look at its armpit from 10 sides; returns [frame, side, camera, pixels] where the body shows */
window.__sweep=(o,step=2,fmin=.02)=>{const info=window.__set(o,0,null),out=[],who={},N=Math.floor(info.TT*24);let shots=0;
  for(let k=0;k<N;k+=step){window.__set({},k/24+.001,null);for(const b of pitBones(model)){if(b.f<fmin&&!o.all)continue;
      for(let ci=0;ci<PDIRS.length;ci++){pitCam(b,ci);const n=window.__count();shots++;if(n>0){out.push([k+1,b.sd,ci,n]);if(o.who)for(const q of window.__who().out)for(const key of q)who[key]=(who[key]||0)+1;}}}}
  return {shots,out,who};};
window.__pitview=(o,fr,sd,ci,dist)=>{window.__set(o,(fr-1)/24+.001,null);pitCam(pitBones(model).find(b=>b.sd===sd),ci,dist);r.render(scene,cam);};
/* which body faces are seen in the current view: rays through a few of the magenta pixels; each face as its 3 corners [x, y, z] in the T-pose (Blender axes) */
const _rc=new THREE.Raycaster();
window.__who=()=>{const n=window.__count(),gl=r.getContext(),w=gl.drawingBufferWidth,h=gl.drawingBufferHeight,b=_cb.buf,out=[],px=[];if(!n)return {n,out};
  for(let i=0,k=0;i<b.length;i+=4,k++)if(b[i]>128&&b[i+2]>128&&b[i+1]<64)px.push(k);
  const ms=[];model.traverse(o=>{if(o.isSkinnedMesh&&o.userData.marked)ms.push(o);});const seen=new Set();
  for(let j=0;j<Math.min(6,px.length);j++){const k=px[Math.floor((j+.5)*px.length/Math.min(6,px.length))],x=(k%w+.5)/w*2-1,y=(Math.floor(k/w)+.5)/h*2-1;_rc.setFromCamera(new THREE.Vector2(x,y),cam);
    const hit=_rc.intersectObjects(ms,false)[0];if(!hit)continue;const p=hit.object.geometry.attributes.position,f=hit.face,key=[f.a,f.b,f.c].join('-');if(seen.has(key))continue;seen.add(key);
    out.push([f.a,f.b,f.c].map(i=>[+p.getX(i).toFixed(3),+(-p.getZ(i)).toFixed(3),+p.getY(i).toFixed(3)].join(' ')));}
  return {n,out};};
window.__skel=m=>{skelSet(m);skelFrame();r.render(scene,cam);};
