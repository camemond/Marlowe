"""3D enemies (12 Dec 2026, Cam approved the six models and their animations).
Adds the game's town enemies (rat, sewer rat, raccoon, street punk, scrapper, yard boss) to the 3D page with their own
models (3d-test/enemies/npc_*.glb, built by blender/npcs/). No fighting in 3D yet: they idle and wander in their area.
Run: python3 -I tests/patches_p13_3d_enemies.py   then   python3 3d-test/build.py"""
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rep(path,a,b):
    s=open(path).read();assert s.count(a)==1,(path,a[:60],s.count(a));open(path,'w').write(s.replace(a,b))
T=os.path.join(R,'3d-test','template.html')
ENEMY=r'''/* ------------------------------------------------------------------ enemies (12 Dec 2026)
   The game's six town enemies with their own models (Cam approved the designs and the animations on 12 Dec):
   rat, sewer rat, raccoon, street punk, scrapper, yard boss. Models: 3d-test/enemies/npc_*.glb (blender/npcs/),
   each with the clips Idle, Walk, Attack, Hit and Die. Spawns, names and wander areas are copied from the game
   (index.html: npcs, NPCDEF, AREAS). There is no fighting in 3D yet: they stand and wander inside their area.
   The game (or a test) can play the rest: postMessage({marlowe3dEnemy:{i,a}}) or __k3d.enemyAct(i,a), with
   i = index in ESPAWN and a = attack | hit | die | idle | respawn. attack and hit play once and go back to standing
   (attack turns to face you first); die plays once and stays down until idle or respawn. */
const ENEMY_GLB=__ENEMY_GLB__;
const EDEF={rat:{name:'Rat',lv:1,ex:'A filthy alley rat.',sp:1.1,wts:2,h:.25},srat:{name:'Sewer rat',lv:3,ex:'A big sewer rat. It does not back down.',sp:1.0,wts:1.6,h:.3},
  coon:{name:'Raccoon',lv:5,ex:'A raccoon with a torn ear. It has claimed these dumpsters.',sp:1.05,wts:1.5,h:.45},
  punk:{name:'Street punk',lv:10,ex:'A kid in a dirty hoodie, looking for trouble.',sp:1.45,wts:1,h:1.85},
  scrap:{name:'Scrapper',lv:20,ex:'A scrapper working the rail yard. He does not like company.',sp:1.45,wts:1,h:1.85},
  vet:{name:'Yard boss',lv:30,ex:'He runs the scrappers. The scars say he has been doing it a while.',sp:1.5,wts:1,h:2.05}};
const EAREA={hall:[13,29,0,2],lot:[22,30,33,38],south:[35,39,26,30],yard:[35,39,0,17]};   // x1,x2,y1,y2
const ESPAWN=[['rat',17,1,'hall'],['rat',20,0,'hall'],['rat',22,2,'hall'],['rat',25,1,'hall'],['srat',18,2,'hall'],['srat',27,1,'hall'],
  ['coon',25,33,'lot'],['coon',27,37,'lot'],['coon',24,38,'lot'],['punk',35,28,'south'],['punk',38,28,'south'],['punk',36,30,'south'],
  ['scrap',36,3,'yard'],['scrap',38,10,'yard'],['scrap',37,15,'yard'],['vet',38,6,'yard']];
const ENEMIES=[];
const eIn=(e,x,y)=>x>=e.ar[0]&&x<=e.ar[1]&&y>=e.ar[2]&&y<=e.ar[3];
const ePos=(x,y)=>new THREE.Vector3((x+.5)*S,posH(x,y,0),(y+.5)*S);
function ePlay(e,n,once){const a=e.A[n];if(!a||(a===e.cur&&!once))return;a.reset();a.setLoop(once?THREE.LoopOnce:THREE.LoopRepeat,once?1:Infinity);
  a.clampWhenFinished=!!once;a.timeScale=n==='Walk'?EDEF[e.t].wts:1;a.play();if(e.cur&&e.cur!==a)a.crossFadeFrom(e.cur,n==='Hit'?.08:.2,false);e.cur=a;}
function eStop(e){/* drop the walk at the nearest tile, where the model stands now */const p=e.o.position;e.x=Math.floor(p.x/S);e.y=Math.floor(p.z/S);e.path=[];e.to=null;}
function eWander(e){for(let k=0;k<10;k++){const gx=e.ar[0]+Math.floor(Math.random()*(e.ar[1]-e.ar[0]+1)),gy=e.ar[2]+Math.floor(Math.random()*(e.ar[3]-e.ar[2]+1));
    if((gx===e.x&&gy===e.y)||Math.abs(gx-e.x)+Math.abs(gy-e.y)>6||isBlk(gx,gy))continue;
    const p=findPath(e.x,e.y,(x,y,f)=>x===gx&&y===gy&&f===0,0);
    if(p&&p.length&&p.length<=8&&p.every(s=>s[2]===0&&eIn(e,s[0],s[1]))){e.path=p.map(s=>[s[0],s[1]]);return true;}}return false;}
function enemyAct(i,a){const e=ENEMIES[i];if(!e)return false;
  if(a==='die'){eStop(e);e.dead=true;ePlay(e,'Die',true);return true;}
  if(a==='respawn'){eStop(e);e.x=e.sx;e.y=e.sy;e.o.position.copy(ePos(e.x,e.y));}
  if(a==='idle'||a==='respawn'){e.dead=false;e.wait=2+Math.random()*4;e.cur=null;for(const c of Object.values(e.A))c.stop();ePlay(e,'Idle');return true;}
  if(e.dead)return false;
  if(a==='attack'){eStop(e);if(model){const p=e.o.position;e.face=Math.atan2(model.position.x-p.x,model.position.z-p.z);}ePlay(e,'Attack',true);return true;}
  if(a==='hit'){eStop(e);ePlay(e,'Hit',true);return true;}
  return false;}
(function(){const proto={};const keys=Object.keys(ENEMY_GLB);let left=keys.length;
  for(const k of keys)new GLTFLoader().parse(b64buf(ENEMY_GLB[k]),'',g=>{proto[k]=g;if(--left===0)spawn();},err=>console.warn('enemy model '+k,err));
  function spawn(){ESPAWN.forEach(([t,x,y,ar],i)=>{const g=proto[t];if(!g)return;const o=SkeletonUtils.clone(g.scene);
      if(isBlk(x,y)){/* blocked in 3D (a prop the 2D game lets it stand on): nearest open tile in its area */const A0=EAREA[ar];let bd=1e9,bx=x,by=y;
        for(let yy=A0[2];yy<=A0[3];yy++)for(let xx=A0[0];xx<=A0[1];xx++){const d=(xx-x)**2+(yy-y)**2;if(!isBlk(xx,yy)&&d<bd){bd=d;bx=xx;by=yy;}}x=bx;y=by;}
      o.traverse(m=>{if(m.isMesh){m.castShadow=true;m.receiveShadow=true;m.frustumCulled=false;}});
      const mx=new THREE.AnimationMixer(o),A={};for(const c of g.animations)A[c.name]=mx.clipAction(c);
      const d=EDEF[t],e={i,t,x,y,sx:x,sy:y,ar:EAREA[ar],o,mx,A,cur:null,path:[],to:null,from:new THREE.Vector3(),t0:0,dur:1,face:rnd(x,y,7)*6.283,wait:1+rnd(x,y,8)*6,dead:false};
      o.position.copy(ePos(x,y));o.rotation.y=e.face;scene.add(o);
      mx.addEventListener('finished',ev=>{if(ev.action===e.A.Die||ev.action!==e.cur)return;ePlay(e,'Idle');});
      ePlay(e,'Idle');A.Idle.time=rnd(x,y,9)*A.Idle.getClip().duration;
      e.pick={name:`${d.name} (level ${d.lv})`,ex:d.ex,enemy:i,t,x1:x,y1:y,x2:x,y2:y,box:new THREE.Box3()};PICK.push(e.pick);
      ENEMIES[i]=e;});}
})();
function enemiesFrame(dt,now){for(const e of ENEMIES){if(!e)continue;e.mx.update(dt);
  if(!e.dead){const busy=e.cur===e.A.Attack||e.cur===e.A.Hit;
    if(e.to){const k=Math.min(1,(now-e.t0)/e.dur),b=ePos(e.to[0],e.to[1]);e.o.position.lerpVectors(e.from,b,k);if(k>=1){e.x=e.to[0];e.y=e.to[1];e.to=null;}}
    if(!e.to&&!busy){
      if(e.path.length){const n=e.path.shift();e.from.copy(e.o.position);e.to=n;e.t0=now;e.dur=S/EDEF[e.t].sp*1000*(n[0]!==e.x&&n[1]!==e.y?1.414:1);
        e.face=Math.atan2(n[0]-e.x,n[1]-e.y);ePlay(e,'Walk');}
      else{if(e.cur===e.A.Walk)ePlay(e,'Idle');e.wait-=dt;if(e.wait<=0){e.wait=3+Math.random()*8;eWander(e);}}}}
  let dr=e.face-e.o.rotation.y;dr=Math.atan2(Math.sin(dr),Math.cos(dr));e.o.rotation.y+=dr*Math.min(1,dt*8);
  const p=e.o.position,r=EDEF[e.t].h>1?.35:.3,h=e.dead?.35:EDEF[e.t].h;e.pick.box.min.set(p.x-r,p.y,p.z-r);e.pick.box.max.set(p.x+r,p.y+h,p.z+r);
  e.pick.x1=e.pick.x2=Math.floor(p.x/S);e.pick.y1=e.pick.y2=Math.floor(p.z/S);}}
'''
rep(T,"window.__k3d={setLook(L)",ENEMY+"window.__k3d={enemyAct,get enemies(){return ENEMIES.map(e=>e&&{t:e.t,x:e.x,y:e.y,dead:e.dead,clip:e.cur?e.cur.getClip().name:null,pos:e.o.position.toArray()})},setLook(L)")
rep(T,"mixer.update(dt);for(const m of NPCMIX)m.update(dt);","mixer.update(dt);for(const m of NPCMIX)m.update(dt);enemiesFrame(dt,now);")
rep(T,"if(typeof d.marlowe3dAct==='string')","if(d.marlowe3dEnemy)enemyAct(d.marlowe3dEnemy.i,d.marlowe3dEnemy.a);if(typeof d.marlowe3dAct==='string')")
B=os.path.join(R,'3d-test','build.py')
rep(B,"page = t.replace('__MAP__', json.dumps(m, separators=(',', ':'))).replace('__GLB__', g)",
"""# the six town enemies (12 Dec 2026): blender/npcs/ -> 3d-test/enemies/npc_*.glb
eg = {k: base64.b64encode(open(os.path.join(here, 'enemies', 'npc_%s.glb' % k), 'rb').read()).decode() for k in ('rat', 'srat', 'coon', 'punk', 'scrap', 'vet')}
page = t.replace('__MAP__', json.dumps(m, separators=(',', ':'))).replace('__GLB__', g).replace('__ENEMY_GLB__', json.dumps(eg))""")
print('patched')
