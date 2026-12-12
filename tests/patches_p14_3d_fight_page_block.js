/* ------------------------------------------------------------------ fighting (12 Dec 2026)
   The game owns the fight (2D rules: attack styles, accuracy and max hit rolls, damage, XP, thrown items and slingshot
   ammo, enemies chasing you, auto-retaliate, loot, your death and the walk back to the town square). The page shows
   it: the six enemies (rat, sewer rat, raccoon, street punk, scrapper, yard boss) where the game has them, with their
   own Idle / Walk / Attack / Hit / Die, your approved Punch (every melee attack: punch, kick, block, armed or not),
   Throw (thrown items and the slingshot) and death fall, red and blue hit splats, health bars, thrown items in flight
   and loot on the ground (the game's own item icons; Take picks it up). Clicking an enemy posts marlowe3dDo {k:'fight'};
   while the game says you're fighting, the page walks you to the tile the game's player is on. Walking anywhere else
   posts marlowe3dStop (the fight stops, as in 2D). The page posts its tile (marlowe3dPos) so enemies chase you. */
const FT={log:[],n:{splat:0,proj:0},pend:null,foes:new Map(),models:{},fight:-1,me:null,dead:0,seq:0,fpath:null,fgoal:'',cancelT:-1e9,posJ:'',gnd:new Map(),icons:{},tex:{},fx:[],lastPa:new Map(),pbarT:-1e9,pbar:null,pbarJ:''};
/* models: the same enemy files the enemies block loads (ENEMY_GLB). While the game drives the fight, that block's own
   wandering enemies are hidden and left out of clicks (ftFoes), so each enemy shows once, where the game has it. */
for(const [k,b] of Object.entries(ENEMY_GLB||{}))new GLTFLoader().parse(b64buf(b),'',g=>{g.scene.traverse(o=>{if(o.isMesh){o.castShadow=true;o.frustumCulled=false;}});
  const bb=new THREE.Box3().setFromObject(g.scene);FT.models[k]={scene:g.scene,anims:g.animations,h:Math.max(.25,bb.max.y-bb.min.y)};for(const f of FT.foes.values())if(f.type===k&&!f.g)ftBuild(f);},e=>console.warn('foe model',k,e));
/* hit splats and health bars: sprites drawn like the 2D ones (drawSplat, drawBarOver) */
function ftSplatTex(d){const k='s'+d;if(FT.tex[k])return FT.tex[k];const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d');g.translate(32,32);g.scale(2.6,2.6);
  g.fillStyle=d>0?'#a81812':'#1f4f9c';g.beginPath();for(let i=0;i<10;i++){const a=i/10*Math.PI*2,r=i%2?8.5:10.5;g.lineTo(Math.cos(a)*r,Math.sin(a)*r*.85);}g.closePath();g.fill();g.strokeStyle='rgba(0,0,0,.6)';g.lineWidth=.8;g.stroke();
  g.font='bold 11px Verdana,sans-serif';g.fillStyle='#fff';const tw=g.measureText(String(d)).width;g.fillText(String(d),-tw/2,4);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return FT.tex[k]=t;}
const ftSprite=(tex,w,h)=>{const m=new THREE.Sprite(new THREE.SpriteMaterial({map:tex,depthTest:false,depthWrite:false,transparent:true,fog:false}));m.scale.set(w,h,1);m.renderOrder=999;scene.add(m);return m;};
function ftBar(){const c=document.createElement('canvas');c.width=60;c.height=12;const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;const s=ftSprite(t,.6,.12);s.visible=false;return {s,c,t,j:''};}
function ftBarSet(b,hp,mx){const j=hp+'/'+mx;if(j===b.j)return;b.j=j;const g=b.c.getContext('2d');g.fillStyle='#000';g.fillRect(0,0,60,12);g.fillStyle='#c0261b';g.fillRect(2,2,56,8);g.fillStyle='#2fae3a';g.fillRect(2,2,Math.max(0,56*hp/Math.max(1,mx)),8);b.t.needsUpdate=true;}
/* enemies */
function ftBuild(f){const M=FT.models[f.type];if(!M)return;const g=SkeletonUtils.clone(M.scene);scene.add(g);f.g=g;f.h=M.h;f.mx=new THREE.AnimationMixer(g);f.acts={};
  for(const c of M.anims)f.acts[c.name]=f.mx.clipAction(c);f.mx.addEventListener('finished',e=>{if(e.action===f.cur&&f.cur!==f.acts.Die){f.busy=0;ftLoop(f);}});
  f.cur=null;ftPlay(f,'Idle');const a=f.acts.Idle;if(a)a.time=rnd(f.sx,f.sy)*a.getClip().duration;ftPlace(f);}
function ftPlay(f,n,once){const a=f.acts&&f.acts[n];if(!a)return false;if(a===f.cur&&!once)return true;a.setLoop(once?THREE.LoopOnce:THREE.LoopRepeat,once?1:Infinity);a.clampWhenFinished=!!once;a.timeScale=n==='Walk'&&EDEF[f.type]?EDEF[f.type].wts:1;a.reset().play();
  if(f.cur&&f.cur!==a)a.crossFadeFrom(f.cur,.15,false);f.cur=a;if(once)f.busy=1;return true;}
function ftLoop(f){if(f.dead||f.busy)return;ftPlay(f,f.moveT0&&performance.now()-f.moveT0<TICK?'Walk':'Idle');}
const ftPos=(x,y)=>new THREE.Vector3((x+.5)*S,posH(x,y,0),(y+.5)*S);
function ftPlace(f){if(!f.g)return;f.g.position.copy(ftPos(f.x,f.y));f.g.rotation.y=f.face||0;}
function ftFoes(list){const seen=new Set();
  for(const [i,type,x,y,hp,mx,dead,tgt,name,ex,passive] of list||[]){seen.add(i);let f=FT.foes.get(i);
    if(!f){f={i,type,x,y,sx:x,sy:y,hp,hpMax:mx,dead:0,face:rnd(x,y,3)*Math.PI*2,bar:ftBar(),barT:-1e9};FT.foes.set(i,f);
      f.q={name,ex,x1:x,y1:y,x2:x,y2:y,act:'foe',foe:f,box:new THREE.Box3()};PICK.push(f.q);ftBuild(f);}
    f.name=name;f.q.name=name;f.q.ex=ex;f.tgt=tgt;f.passive=passive;
    if(dead&&!f.dead){f.dead=1;f.deadT=performance.now();f.busy=0;if(!ftPlay(f,'Die',true)&&f.g)f.g.visible=false;}
    else if(!dead&&f.dead){f.dead=0;f.busy=0;f.x=x;f.y=y;f.moveT0=0;if(f.g){f.g.visible=true;ftPlay(f,'Idle');ftPlace(f);}}
    else if(!dead&&(x!==f.x||y!==f.y)){f.from=f.g?f.g.position.clone():ftPos(f.x,f.y);f.x=x;f.y=y;f.moveT0=performance.now();if(!f.busy)ftPlay(f,'Walk');}
    f.hp=hp;f.hpMax=mx;ftBarSet(f.bar,hp,mx);}
  for(const [i,f] of FT.foes)if(!seen.has(i)){if(f.g)scene.remove(f.g);scene.remove(f.bar.s);const k=PICK.indexOf(f.q);if(k>=0)PICK.splice(k,1);FT.foes.delete(i);}}
/* loot on the ground: the game's own item icons, Take walks onto the tile and picks it up */
function ftGround(list,icons){for(const [id,u] of Object.entries(icons||{})){if(FT.icons[id])continue;const t=new THREE.TextureLoader().load(u);t.colorSpace=THREE.SRGBColorSpace;t.magFilter=THREE.NearestFilter;FT.icons[id]=t;}
  const want=new Map();for(const [id,n,x,y,name] of list||[]){const k=id+','+x+','+y;const w=want.get(k);if(w)w.n+=n;else want.set(k,{id,n,x,y,name});}
  for(const [k,g] of FT.gnd)if(!want.has(k)){scene.remove(g.s);const i=PICK.indexOf(g.q);if(i>=0)PICK.splice(i,1);FT.gnd.delete(k);}
  for(const [k,w] of want){if(FT.gnd.has(k))continue;const tex=FT.icons[w.id];if(!tex)continue;const s=new THREE.Sprite(new THREE.SpriteMaterial({map:tex,transparent:true,alphaTest:.3}));
    const p=ftPos(w.x,w.y);const n=[...want.keys()].filter(q=>q.endsWith(','+w.x+','+w.y)).indexOf(k);s.position.set(p.x+(n%3-1)*.22,p.y+.2,p.z+(Math.floor(n/3)%3-1)*.22);s.scale.set(.38,.38,1);scene.add(s);
    const q={name:w.name,ex:'',x1:w.x,y1:w.y,x2:w.x,y2:w.y,act:'take',id:w.id,box:new THREE.Box3(new THREE.Vector3(w.x*S,p.y-.05,w.y*S),new THREE.Vector3((w.x+1)*S,p.y+.45,(w.y+1)*S))};PICK.push(q);FT.gnd.set(k,{s,q});}}
/* clicks: Attack an enemy (the game walks you to it), Take loot */
function ftAttack(q){if(FT.dead)return;const f=q.foe;if(!f||f.dead)return;player.path=[];player.target=null;marker.visible=false;FT.fpath=null;FT.cancelT=-1e9;
  skPost({marlowe3dDo:{k:'fight',i:f.i,pos:[player.x,player.y]}});}
function ftTake(q){if(FT.dead)return;if(walkTo(q.x1,q.y1)){player.target=q;marker.visible=false;if(!player.path.length)gameTick();}}
function ftWalk(){if(FT.fight>=0&&!(FT.fpath&&player.path===FT.fpath)){FT.cancelT=performance.now();FT.fight=-1;skPost({marlowe3dStop:1});}}
/* your tile to the game, so an enemy that is after you follows you in 3D */
function ftTick(){if(!SK.st||FT.dead)return;const mv=player.path.length>0,j=player.x+','+player.y+','+(mv?1:0);if(j===FT.posJ)return;FT.posJ=j;skPost({marlowe3dPos:{pos:[player.x,player.y],mv}});}
function ftState(st){if(!st.foes)return;ftFoes(st.foes);ftGround(st.gnd,st.icons);
  const me=st.me||[player.x,player.y,1,1,0],dead=!!me[4];
  if(dead&&!FT.dead){FT.dead=1;player.path=[];player.target=null;marker.visible=false;doAct('die');}
  else if(!dead&&FT.dead){FT.dead=0;stopAct();tp(me[0],me[1]);FT.posJ='';}
  FT.me=me;ftBarSet(FT.pbar||(FT.pbar=ftBar()),me[2],me[3]);
  FT.fight=performance.now()-FT.cancelT<900?-1:st.fight;
  if(FT.fight>=0&&!FT.dead){const goal=me[0]+','+me[1],userWalk=player.path.length&&player.path!==FT.fpath;
    if(!userWalk&&(player.x!==me[0]||player.y!==me[1])&&(FT.fgoal!==goal||!(FT.fpath&&player.path===FT.fpath&&player.path.length))){
      if(walkTo(me[0],me[1])){FT.fpath=player.path;FT.fgoal=goal;marker.visible=false;}}}
  else FT.fgoal='';
  if(st.seq&&st.seq>FT.seq){FT.seq=st.seq;ftEvents(st.ev||[]);}}
function ftFaceFoe(f){if(f)player.face=Math.atan2((f.x+.5)-(player.x+.5),(f.y+.5)-(player.y+.5));}
function ftEvents(ev){const now=performance.now();FT.log.push(...ev.map(e=>[Math.round(now)].concat(e)));if(FT.log.length>60)FT.log.splice(0,FT.log.length-60);
  for(const e of ev){
    if(e[0]==='pa'){const f=FT.foes.get(e[1]);ftFaceFoe(f);FT.lastPa.set(e[1],{r:!!e[2],t:now});
      const pj=e[2]&&f?{k:'proj',f,col:e[3]||'#888',t:now+460,d:300}:null;   /* the item leaves the hand at the throw's release frame */
      if(!player.moving&&!player.path.length){doAct(e[2]?'throw':'punch');if(pj)FT.fx.push(pj);}else FT.pend={k:e[2]?'throw':'punch',t:now,pj};}   /* still stepping in: swing on arrival */
    else if(e[0]==='na'){const f=FT.foes.get(e[1]);if(f&&!f.dead){f.face=Math.atan2((player.x+.5)-(f.x+.5),(player.y+.5)-(f.y+.5));ftPlay(f,'Attack',true);}}
    else if(e[0]==='h'){let d=e[3]||0;if(e[1]==='p'){d=Math.max(d,250);FT.pbarT=now+d;}
      else{const pa=FT.lastPa.get(e[1]);d=pa&&now-pa.t<1500?Math.max(d,pa.r?760:250):d;const f=FT.foes.get(e[1]);if(f){f.barT=now+d;FT.fx.push({k:'hit',f,t:now+d});}}
      FT.fx.push({k:'splat',who:e[1],dmg:e[2],t:now+d});}}}
const FT_V=new THREE.Vector3();
function ftHead(who){if(who==='p')return model.position.clone().setY(model.position.y+1.95);const f=FT.foes.get(who);if(!f||!f.g)return null;return f.g.position.clone().setY(f.g.position.y+f.h+.12);}
function ftFrame(dt,now){
  if(FT.foes.size)for(const e of ENEMIES)if(e&&e.o.visible){e.o.visible=false;const k=PICK.indexOf(e.pick);if(k>=0)PICK.splice(k,1);}

  for(const f of FT.foes.values()){if(!f.g)continue;f.mx.update(dt);
    if(f.moveT0&&!f.dead){const k=Math.min(1,(now-f.moveT0)/TICK),to=ftPos(f.x,f.y);f.g.position.lerpVectors(f.from||to,to,k);if(to.distanceTo(f.from||to)>.01&&!f.busy)f.face=Math.atan2(to.x-f.from.x,to.z-f.from.z);if(k>=1){f.moveT0=0;ftLoop(f);}}
    if(f.tgt&&!f.dead&&!f.moveT0)f.face=Math.atan2((player.x+.5)-(f.x+.5),(player.y+.5)-(f.y+.5));
    let dr=f.face-f.g.rotation.y;dr=Math.atan2(Math.sin(dr),Math.cos(dr));f.g.rotation.y+=dr*Math.min(1,dt*10);
    if(f.dead&&f.g.visible&&now-f.deadT>((f.acts.Die?f.acts.Die.getClip().duration:0)*1000+1200))f.g.visible=false;
    const p=f.g.position,r=f.h>1?.35:.32;f.q.box.min.set(p.x-r,p.y,p.z-r);f.q.box.max.set(p.x+r,p.y+f.h+.05,p.z+r);if(f.dead)f.q.box.makeEmpty();
    f.q.x1=f.q.x2=f.x;f.q.y1=f.q.y2=f.y;
    f.bar.s.visible=!f.dead&&f.g.visible&&(f.tgt||now>=f.barT&&now-f.barT<6000);if(f.bar.s.visible)f.bar.s.position.set(p.x,p.y+f.h+.42,p.z);}
  if(FT.pbar){const show=!FT.dead&&(FT.fight>=0||now>=FT.pbarT&&now-FT.pbarT<6000);FT.pbar.s.visible=show&&!!model;if(show&&model)FT.pbar.s.position.set(model.position.x,model.position.y+2.28,model.position.z);}
  if(FT.fight>=0&&!player.moving&&!player.path.length)ftFaceFoe(FT.foes.get(FT.fight));
  if(FT.pend&&!player.moving&&!player.path.length){const P=FT.pend;FT.pend=null;if(now-P.t<900&&!FT.dead){doAct(P.k);if(P.pj){P.pj.t=now+460;FT.fx.push(P.pj);}}}
  for(let i=FT.fx.length-1;i>=0;i--){const x=FT.fx[i],age=now-x.t;
    if(x.k==='hit'){if(age<0)continue;FT.fx.splice(i,1);const f=x.f;if(f.g&&!f.dead&&!f.busy)ftPlay(f,'Hit',true);continue;}
    if(x.k==='splat'){if(age<0)continue;if(!x.s){x.s=ftSprite(ftSplatTex(x.dmg),.42,.42);FT.n.splat++;}const h=ftHead(x.who);if(age>1000||!h){scene.remove(x.s);FT.fx.splice(i,1);continue;}
      x.s.position.copy(h).y+=age/1000*.12-.25;continue;}
    if(x.k==='proj'){if(age<0)continue;if(!x.m){const hand=model.getObjectByName('handR')||model;x.p0=hand.getWorldPosition(new THREE.Vector3());
        x.m=new THREE.Mesh(new THREE.SphereGeometry(.06,10,8),new THREE.MeshStandardMaterial({color:x.col,roughness:.5}));x.m.castShadow=true;scene.add(x.m);FT.n.proj++;}
      const k=Math.min(1,age/x.d),to=x.f.g?x.f.g.position.clone().setY(x.f.g.position.y+x.f.h*.6):ftPos(x.f.x,x.f.y);x.m.position.lerpVectors(x.p0,to,k);x.m.position.y+=Math.sin(k*Math.PI)*.5;
      if(k>=1){scene.remove(x.m);FT.fx.splice(i,1);}}}}
