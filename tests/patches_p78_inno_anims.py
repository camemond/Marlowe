"""p78: Innolugu's own animations and the rack's shots in the 3D page (Cam, 18 Dec: melee A backhand with the arm kept straight;
at 80% he types at his racks and turns his head to look at you; ranged = B bolt (green), cybernetics = C data burst (cyan/purple),
both from the server racks, the racks glowing and surging over the wind-up, and still from the racks under 30%; wind-up = he
keeps typing; the back of his head covered (scalp patch)). Page only (3d-test/template.html + build.py); the game's rules are
unchanged. Clips and scalp come from 3d-test/innolugu/inno_anims.glb (blender/innolugu/inno_anims.py game).
Designed by Claude, no reference."""
import sys,pathlib
R=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else '.')
def rep(p,pairs):
    f=R/p;s=f.read_text(encoding='utf-8')
    for a,b in pairs:
        n=s.count(a);assert n==1,(p,n,a[:80]);s=s.replace(a,b)
    f.write_text(s,encoding='utf-8')
NEW=r"""
/* p78: Innolugu's own clips (Inno_MeleeA backhand as his Attack, Inno_RackLoop typing at his racks), his scalp patch, the head
   turn toward you at the rack, and the racks' shots: over the wind-up the server lights and fronts glow in the attack's colour,
   light surges up them twice, then a projectile leaves the top of the middle rack and lands on you as the game's hit does.
   Ranged = bolt (green), cybernetics = data burst (cyan/purple), from the racks in every phase (Cam). */
const IA={g:null,rk:0,look:0,keep:[],wk:'',bones:null};
const RF={t:-1,k:'',dur:1.2,fly:.48,grp:null,glow:null,surge:null,lt:null,st:'',o:{}};
const RF_COL={c:['#38e8ff','#b24bff'],r:['#58ff86','#1fb04c']};
function innoAnims(f){
  if(IA.g===null&&INNO_ANIM_GLB&&INNO_ANIM_GLB[0]!=='_'){IA.g=1;new GLTFLoader().parse(b64buf(INNO_ANIM_GLB),'',g=>{IA.g=g;for(const q of FT.foes.values())if(q.type==='innocent'&&q.g)innoAnims(q);},e=>{console.warn('inno anims',e);IA.g=0;});}
  if(!IA.g||IA.g===1||!f.mx||f.iaOK)return;f.iaOK=1;const C=n=>IA.g.animations.find(c=>c.name===n);
  const a=C('Inno_MeleeA'),r=C('Inno_RackLoop');if(a)f.acts.Attack=f.mx.clipAction(a);if(r)f.acts.Rack=f.mx.clipAction(r);
  innoScalp(f.g);f.pre=()=>{for(const [b,q] of IA.keep)b.quaternion.copy(q);IA.keep=[];};   /* three writes only changed values: put the clip's pose back first */
  if(f.rack&&!f.busy)ftLoop(f);}
function innoScalp(I){if(I.userData.scalp)return;let src=null;IA.g.scene.traverse(o=>{if(o.isSkinnedMesh&&/Scalp/.test(o.name))src=o;});
  let S0=null;I.traverse(o=>{if(o.isSkinnedMesh&&(o.name==='Head'||(o.parent&&o.parent.name==='Head'))&&!S0)S0=o;});if(!src||!S0)return;I.userData.scalp=1;
  const map=src.skeleton.bones.map(b=>S0.skeleton.bones.findIndex(q=>q.name===b.name)),G=src.geometry.clone(),si=G.attributes.skinIndex;
  for(let i=0;i<si.count;i++)for(let k=0;k<4;k++)si.setComponent(i,k,Math.max(0,map[si.getComponent(i,k)]));
  const m=new THREE.SkinnedMesh(G,src.material.clone());m.material.roughness=1;m.material.metalness=0;m.name='Inno_scalp';m.frustumCulled=false;m.castShadow=true;
  S0.parent.add(m);m.bind(S0.skeleton,S0.bindMatrix);IA.scalp=m;}
const RACK_DIR=(()=>{const x=RACK_AT.x-27.5,y=RACK_AT.y-13.5,l=Math.hypot(x,y);return {x:x/l,y:y/l,l,face:Math.atan2(x,y)};})();
const RACK_REACH=.53;   /* his wrists' reach (.46 m keyed x 1.15): he stands this far from the rack's front */
const _iq=new THREE.Quaternion(),_ip=new THREE.Quaternion(),_iv=new THREE.Vector3(),_ih=new THREE.Vector3(),_iu=new THREE.Vector3(0,1,0);
function innoFrame(f,dt,now){const b=UG.d&&UG.d.boss;
  const on=!!(b&&b[0]===2&&!b[4]&&f.x===27&&f.y===13+UGY&&!f.dead&&!f.moveT0&&f.acts.Rack);
  if(on!==!!f.rack){f.rack=on;if(!f.busy)ftLoop(f);}
  IA.rk+=((on?1:0)-IA.rk)*Math.min(1,dt*3);
  if(on)f.face=RACK_DIR.face;
  if(!f.moveT0&&IA.rk>.001){f.g.position.copy(ftPos(f.x,f.y));f.g.position.x+=RACK_DIR.x*(RACK_DIR.l*S-RACK_REACH)*IA.rk;f.g.position.z+=RACK_DIR.y*(RACK_DIR.l*S-RACK_REACH)*IA.rk;}
  /* the look: at the keys, then round at you for a while; during a wind-up at the rack, then after the shot at you */
  let want=on&&(now/1000%4.4)>2.6?1:0;if(on&&RF.t>=0)want=RF.t<RF.dur-RF.fly+.05?0:RF.t<RF.dur+.9?1:0;
  IA.look+=(want-IA.look)*Math.min(1,dt*4.5);if(IA.look<.003||!model)return;
  if(!IA.bones){let S0=null;f.g.traverse(o=>{if(o.isSkinnedMesh&&!S0)S0=o;});if(!S0)return;const B=n=>S0.skeleton.bones.find(q=>q.name===n);IA.bones=[[B('chest'),.22],[B('neck'),.33],[B('head'),.45]];}
  f.g.updateMatrixWorld(true);const hb=IA.bones[2][0];if(!hb)return;hb.getWorldPosition(_ih);_iv.copy(model.position).setY(_ih.y).sub(_ih);
  const ry=f.g.rotation.y;let ang=Math.atan2(_iv.x,_iv.z)-ry;ang=Math.atan2(Math.sin(ang),Math.cos(ang));ang=Math.max(-1.92,Math.min(1.92,ang));
  for(const [bn,s] of IA.bones){if(!bn)continue;IA.keep.push([bn,bn.quaternion.clone()]);bn.parent.getWorldQuaternion(_ip);_iq.setFromAxisAngle(_iu,ang*s*IA.look);
    bn.quaternion.premultiply(_ip.clone().invert().multiply(_iq).multiply(_ip));bn.updateMatrixWorld(true);}}
/* the racks' shots */
function rfSetup(){if(RF.grp||!CV.rack||CV.rack===1)return;RF.grp=new THREE.Group();scene.add(RF.grp);
  RF.glow=new THREE.Mesh(new THREE.PlaneGeometry(1.76,2.0),new THREE.MeshBasicMaterial({color:'#38e8ff',blending:THREE.AdditiveBlending,transparent:true,depthWrite:false,opacity:0}));RF.glow.position.set(0,1.03,.012);CV.rack.add(RF.glow);
  const c=document.createElement('canvas');c.width=8;c.height=64;const x=c.getContext('2d'),gr=x.createLinearGradient(0,0,0,64);gr.addColorStop(0,'rgba(255,255,255,0)');gr.addColorStop(.5,'rgba(255,255,255,1)');gr.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=gr;x.fillRect(0,0,8,64);
  RF.surge=new THREE.Mesh(new THREE.PlaneGeometry(1.8,.32),new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(c),color:'#38e8ff',blending:THREE.AdditiveBlending,transparent:true,depthWrite:false,opacity:0}));RF.surge.position.set(0,.3,.02);CV.rack.add(RF.surge);
  RF.lt=new THREE.PointLight('#38e8ff',0,6,2);RF.lt.position.set(0,1.4,.5);CV.rack.add(RF.lt);RF.tex=eyeHaloTex();}
const rfSpr=(col,s,op=1)=>{const m=new THREE.Sprite(new THREE.SpriteMaterial({map:RF.tex,color:col,blending:THREE.AdditiveBlending,transparent:true,depthWrite:false,opacity:op}));m.scale.setScalar(s);m.renderOrder=7;return m;};
function rfClear(){if(!RF.grp)return;for(const o of [...RF.grp.children])RF.grp.remove(o);RF.o={};}
function rfStart(k,dur){rfSetup();if(!RF.grp)return;rfClear();RF.t=0;RF.k=k;RF.dur=Math.max(.6,dur);RF.st=k==='r'?'bolt':'data';const [c1,c2]=RF_COL[k],o=RF.o;
  if(RF.st==='bolt'){const n=16;o.line=new THREE.Line(new THREE.BufferGeometry().setFromPoints(Array.from({length:n},()=>new THREE.Vector3())),new THREE.LineBasicMaterial({color:'#ffffff',blending:THREE.AdditiveBlending,transparent:true}));
    o.line2=new THREE.Line(o.line.geometry.clone(),new THREE.LineBasicMaterial({color:c1,blending:THREE.AdditiveBlending,transparent:true}));o.beads=[];for(let i=0;i<n;i++){const s=rfSpr(i%3?c1:c2,.16,.8);o.beads.push(s);RF.grp.add(s);}
    o.head=rfSpr(c1,.5);o.head2=rfSpr(c2,.8,.6);RF.grp.add(o.line,o.line2,o.head,o.head2);}
  else{o.cubes=[];for(let i=0;i<16;i++){const m=new THREE.Mesh(new THREE.BoxGeometry(.055,.055,.055),new THREE.MeshBasicMaterial({color:i%2?c2:c1}));m.userData={o:i*.028,dx:(Math.random()-.5)*.35,dy:(Math.random()-.5)*.3,rs:[Math.random()*12,Math.random()*12,Math.random()*12]};m.add(rfSpr(i%2?c2:c1,.2,.7));o.cubes.push(m);RF.grp.add(m);}}
  o.hit=rfSpr(c1,.1,0);o.hit2=rfSpr(c2,.1,0);RF.grp.add(o.hit,o.hit2);for(const q of RF.grp.children)q.visible=false;}
const rfBez=(a,c,b,t)=>new THREE.Vector3().copy(a).multiplyScalar((1-t)*(1-t)).addScaledVector(c,2*(1-t)*t).addScaledVector(b,t*t);
const rfSm=(a,b,x)=>{const t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t);};
function rfFrame(dt,now){const b=UG.d&&UG.d.boss,k=b&&b[1]||'';
  if(k&&k!==RF.wk&&CV.rack&&CV.rack!==1)rfStart(k,(b[2]||2)*TICK/1000);RF.wk=k;
  if(!RF.grp)return;const on=RF.t>=0;
  if(!on){RF.glow.material.opacity=0;RF.surge.material.opacity=0;RF.lt.intensity=0;return;}
  RF.t+=dt;const t=RF.t,[c1,c2]=RF_COL[RF.k];
  const a=CV.rack.localToWorld(new THREE.Vector3(0,2.02,.06)),bb=model?model.position.clone().setY(model.position.y+1.25):a.clone(),c=a.clone().lerp(bb,.5);c.y=Math.max(a.y,bb.y)+.9;
  RF.fly=Math.max(.35,Math.min(.7,a.distanceTo(bb)/14));const L=RF.dur-RF.fly;
  const g=t<L?rfSm(0,L,t):Math.max(0,1-(t-L)/.7),flare=Math.max(0,1-Math.abs(t-L)/.12);
  const ec=new THREE.Color(c1).lerp(new THREE.Color(c2),.5+.5*Math.sin(now*.02));
  for(const q of CV.leds){q.emissive.copy(new THREE.Color('#fff').lerp(ec,Math.min(1,g*1.5)));q.emissiveIntensity=1+2.5*g+3*flare;}
  RF.glow.material.color.copy(ec);RF.glow.material.opacity=.22*g+.35*flare+.05*g*Math.sin(now*.05);RF.lt.color.copy(ec);RF.lt.intensity=5*g+10*flare;
  const su=[[L*.14,L*.58],[L*.53,L]].map(([p,q])=>t>=p&&t<=q?(t-p)/(q-p):-1).find(u=>u>=0);
  if(su!==undefined){RF.surge.position.y=.15+su*1.9;RF.surge.material.opacity=Math.sin(su*Math.PI)*1.1;RF.surge.material.color.set(su<.5?c1:c2);}else RF.surge.material.opacity=0;
  const u=(t-L)/RF.fly,o=RF.o;
  if(RF.st==='bolt'){const vis=u>=0&&u<=1.12;o.line.visible=o.line2.visible=o.head.visible=o.head2.visible=vis;o.beads.forEach(s=>s.visible=vis);
    if(vis){const n=o.beads.length,uh=Math.min(1,u),ut=Math.max(0,u-.45),P=o.line.geometry.attributes.position,P2=o.line2.geometry.attributes.position;
      for(let i=0;i<n;i++){const v=rfBez(a,c,bb,ut+(uh-ut)*i/(n-1));if(i&&i<n-1)v.add(new THREE.Vector3((Math.random()-.5)*.13,(Math.random()-.5)*.13,(Math.random()-.5)*.13));P.setXYZ(i,v.x,v.y,v.z);P2.setXYZ(i,v.x+.01,v.y-.01,v.z);o.beads[i].position.copy(v);o.beads[i].material.opacity=.3+.6*Math.random();}
      P.needsUpdate=P2.needsUpdate=true;const hp=rfBez(a,c,bb,uh);o.head.position.copy(hp);o.head2.position.copy(hp);o.line.material.opacity=o.line2.material.opacity=u>1?1-(u-1)/.12:1;}}
  else for(const m of o.cubes){const d=m.userData,uu=u-d.o;m.visible=uu>=0&&uu<=1;if(!m.visible)continue;const p=rfBez(a,c,bb,uu),sp=Math.sin(uu*Math.PI);
    m.position.copy(p).add(new THREE.Vector3(d.dx*sp,d.dy*sp,d.dx*.5*sp));m.rotation.set(now*.001*d.rs[0],now*.001*d.rs[1],now*.001*d.rs[2]);}
  const hu=(t-L-RF.fly)/.35;o.hit.visible=o.hit2.visible=hu>=0&&hu<=1;
  if(hu>=0&&hu<=1){o.hit.position.copy(bb);o.hit2.position.copy(bb);o.hit.scale.setScalar(.3+1.0*hu);o.hit2.scale.setScalar(.5+1.6*hu);o.hit.material.opacity=1-hu;o.hit2.material.opacity=.8*(1-hu);}
  if(t>RF.dur+.9){RF.t=-1;rfClear();for(const q of CV.leds)q.emissive.set('#ffffff');}}
window.__k3dia={IA,RF,rfStart};   /* test hook (tests/k3d_inno_anim_test.py) */
"""
rep('3d-test/template.html',[
("const WIRED_GLB = '__WIRED_GLB__';","const INNO_ANIM_GLB = '__INNO_ANIM_GLB__';   /* p78: Innolugu's backhand and rack typing clips + his scalp patch */\nconst WIRED_GLB = '__WIRED_GLB__';"),
("  f.mx.addEventListener('finished',e=>{if(e.action===f.cur&&f.cur!==f.acts.Die){f.busy=0;ftLoop(f);}});f.cur=null;ftPlay(f,'Idle');ftPlace(f);}\nfunction caveFrame(",
 "  f.mx.addEventListener('finished',e=>{if(e.action===f.cur&&f.cur!==f.acts.Die){f.busy=0;ftLoop(f);}});f.cur=null;ftPlay(f,'Idle');ftPlace(f);innoAnims(f);}\nfunction caveFrame("),
("  for(const f of FT.foes.values())if(f.type==='innocent'){if(!f.g)innoBuild(f);if(f.g)caveGlass(f.g,UG.d&&UG.d.boss,now);}}",
 "  for(const f of FT.foes.values())if(f.type==='innocent'){if(!f.g)innoBuild(f);if(f.g){caveGlass(f.g,UG.d&&UG.d.boss,now);innoFrame(f,dt,now);}}rfFrame(dt,now);}"+NEW),
("function ftLoop(f){if(f.dead||f.busy)return;ftPlay(f,f.moveT0&&performance.now()-f.moveT0<TICK?'Walk':'Idle');}",
 "function ftLoop(f){if(f.dead||f.busy)return;ftPlay(f,f.moveT0&&performance.now()-f.moveT0<TICK?'Walk':f.rack&&f.acts.Rack?'Rack':'Idle');}   /* p78: Innolugu types at his racks */"),
("  for(const f of FT.foes.values()){if(!f.g)continue;f.mx.update(dt);","  for(const f of FT.foes.values()){if(!f.g)continue;if(f.pre)f.pre();f.mx.update(dt);"),
("    if(f.tgt&&!f.dead&&!f.moveT0)f.face=","    if(f.tgt&&!f.dead&&!f.moveT0&&!f.rack)f.face="),
("    else if(e[0]==='na'){const f=FT.foes.get(e[1]);if(f&&!f.dead){",
 "    else if(e[0]==='na'){const f=FT.foes.get(e[1]),ib=UG.d&&UG.d.boss;if(f&&!f.dead&&!(f.type==='innocent'&&(f.rack||ib&&(ib[1]||ib[0]===2)))){   /* p78: his ranged and cybernetics come from the racks: no swing */"),
("function ugLeave(){if(!UG.on)return;UG.on=false;caveEnd();","function ugLeave(){if(!UG.on)return;UG.on=false;caveEnd();RF.t=-1;rfClear();"),
])
rep('3d-test/build.py',[
(".replace('__WIRED_GLB__',",".replace('__INNO_ANIM_GLB__', base64.b64encode(open(os.path.join(here, 'innolugu', 'inno_anims.glb'), 'rb').read()).decode()).replace('__WIRED_GLB__',"),
])
print('p78 ok')
