# p83 (18 Dec 2026): Innolugu fixes from Cam's test-portal run.
#  - "Innos minions aren't spawning, I did get the message in chat and they didn't appear": the copies ran in the rules but
#    had no 3D model. Now drawn with Cam's pick (hologram A, low 1,237 tris, half size all over; designed by Claude, no
#    reference): 3d-test/innolugu/inno_copy.glb (inno_anims.py copies, low), embedded as INNO_COPY_GLB. Normal 3D foes
#    (K3D_FOES + 'innoclone'): click to attack, hit splats, bar; they build up from the feet with a beam from his eyes,
#    flicker, backhand like him, and break apart in slices when they die.
#  - "The server rack shouldn't alternate it should randomly pick between range and cybernetics".
#  - "Whatever you did to the attack styles menu revert it, make sure it all fits": the combat tab shared the Nerve book's
#    .pk class, which p80 turned into round icon cells. The combat tab gets its own class (.cbs) with the old look.
import sys
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
def rep(path, pairs):
    p = ROOT + '/' + path; s = open(p, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:80], s.count(a)); s = s.replace(a, b)
    open(p, 'w', encoding='utf-8').write(s)

rep('index.html', [
 # rack: random pick
 ("INNO.wind={k:INNO.alt?'r':'c',t:2,L:2};INNO.alt^=1;",
  "INNO.wind={k:Math.random()<.5?'r':'c',t:2,L:2};   /* p83: a random pick, not alternating (Cam) */"),
 # copies are 3D foes
 ("'coyote','innocent']);   /* p76: + Innolugu, in his cave */",
  "'coyote','innocent','innoclone']);   /* p76: + Innolugu, in his cave; p83: + his copies */"),
 # combat tab: its own class, the old look
 (".pkh{margin-bottom:6px;color:#9fd0ff;font-weight:700}",
  ".cbs{background:rgba(0,0,0,.2);border:2px solid transparent;border-radius:4px;padding:3px 5px;margin-bottom:3px;cursor:pointer}.cbs.on{border-color:#6fb0ff;background:rgba(47,111,176,.35)}.cbs b{color:#fff}.cbs i{display:block;font-style:normal;font-size:10.5px;line-height:1.2;color:#c8bca0}\n.pkh{margin-bottom:6px;color:#9fd0ff;font-weight:700}"),
 ("const d=document.createElement('div');d.className='pk'+(i===cur?' on':'');const xpTo=",
  "const d=document.createElement('div');d.className='cbs'+(i===cur?' on':'');const xpTo="),
 ("const ar=SETS.ar!==false,b=document.createElement('div');b.className='pk'+(ar?' on':'');b.style.marginTop='8px';",
  "const ar=SETS.ar!==false,b=document.createElement('div');b.className='cbs'+(ar?' on':'');b.style.marginTop='5px';"),
 ("cl.style.cssText='color:#c8bca0;margin-bottom:8px';cl.textContent='Combat level: '+cmbLvl();",
  "cl.style.cssText='color:#c8bca0;margin-bottom:5px';cl.textContent='Combat level: '+cmbLvl();"),
])

PAGE = r'''/* p83: Innolugu's copies (Cam picked hologram A, low 1,237 tris, half size all over; designed by Claude, no reference).
   Normal foes ('innoclone'): they build up from the feet where a beam from his eyes lands, flicker out now and then,
   backhand like him, and break apart in slices when they die. */
const INNO_COPY_GLB = '__INNO_COPY_GLB__';
const ICP={g:null,n:0,CY:new THREE.Color('#38e8ff'),PU:new THREE.Color('#b24bff'),beams:[],tx:null};
function cpMat(m,U){const q=m.clone();q.roughness=1;q.metalness=0;q.transparent=true;q.depthWrite=true;
  q.onBeforeCompile=s=>{Object.assign(s.uniforms,U);
    s.vertexShader='uniform float uH,uB;varying float vWY;\n'+s.vertexShader.replace('#include <project_vertex>',`vec4 cw=modelMatrix*vec4(transformed,1.);vWY=(cw.y-uB)/uH;
      #include <project_vertex>`);
    s.fragmentShader='uniform float uT,uSeed,uRev,uDis,uFl,uEye;uniform vec3 cC,cP;varying float vWY;\n'+s.fragmentShader.replace('#include <dithering_fragment>',`#include <dithering_fragment>
      float wy=vWY;if(wy>uRev)discard;float bb=floor(wy*26.);float hh=fract(sin(bb*91.7+uSeed*3.1)*4375.5);if(hh<uDis)discard;
      vec3 V=normalize(vViewPosition);float fr=pow(1.-abs(dot(normalize(vNormal),V)),2.);
      vec3 tint=mix(cC,cP,smoothstep(.2,1.9,wy));float lum=dot(gl_FragColor.rgb,vec3(.3,.59,.11));
      float scan=.55+.45*step(.45,fract(wy*48.-uT*1.2));
      gl_FragColor.rgb=tint*(.18+lum*1.25)*scan+tint*fr*1.5;gl_FragColor.a=(.32+.55*fr)*scan*uFl;
      if(uEye>.5)gl_FragColor.rgb=(uEye<1.5?cC:cP)*2.6;
      if(uRev<3.&&wy>uRev-.05)gl_FragColor.rgb=tint*3.;`);};
  q.customProgramCacheKey=()=>'innocopy';return q;}
function copyBuild(f){
  if(ICP.g===null&&INNO_COPY_GLB[0]!=='_'){ICP.g=1;new GLTFLoader().parse(b64buf(INNO_COPY_GLB),'',g=>{ICP.g=g;for(const q of FT.foes.values())if(q.type==='innoclone'&&!q.g)copyBuild(q);},e=>{console.warn('inno copy',e);ICP.g=0;});}
  if(!ICP.g||ICP.g===1)return;
  const g=SkeletonUtils.clone(ICP.g.scene);g.scale.setScalar(1.15*.5);
  const U={uT:{value:0},uSeed:{value:(ICP.n++)*7.31+1},uRev:{value:-1},uDis:{value:0},uFl:{value:1},uH:{value:.5},uB:{value:0},cC:{value:ICP.CY},cP:{value:ICP.PU}};
  g.traverse(m=>{if(!m.isMesh)return;m.frustumCulled=false;m.castShadow=false;m.receiveShadow=false;if(/^Shades/.test(m.name)||/^Shades/.test(m.parent&&m.parent.name||'')){m.visible=false;return;}
    const ms=(Array.isArray(m.material)?m.material:[m.material]).map(x=>cpMat(x,{...U,uEye:{value:x.name==='eye_black'?1:x.name==='eye_black_L'?2:0}}));m.material=ms.length===1?ms[0]:ms;m.renderOrder=1;});
  scene.add(g);f.g=g;f.h=1.05;f.U=U;f.cp={t:0,fl:0,flT:1+Math.random()*2,shown:0};f.mx=new THREE.AnimationMixer(g);f.acts={};
  for(const [k,n] of [['Idle','Relaxed'],['Walk','Walk'],['Attack','Inno_MeleeA'],['Die','Relaxed']]){const c=ICP.g.animations.find(c=>c.name===n);if(c)f.acts[k]=f.mx.clipAction(c);}
  f.mx.addEventListener('finished',e=>{if(e.action===f.cur&&f.cur!==f.acts.Die){f.busy=0;ftLoop(f);}});f.cur=null;ftPlay(f,'Idle');ftPlace(f);copyBeam(f);}
/* the beam from his eyes to where a copy builds up */
function copyBeam(f){const I=CV.inno;if(!I||!I.visible||!f.g)return;I.updateMatrixWorld(true);const h=I.getObjectByName('head');
  const e=h?h.localToWorld(new THREE.Vector3(0,.09,-.1)):I.position.clone().setY(I.position.y+1.9);const to=f.g.position.clone();to.y+=.05;
  const pts=[];for(let k=0;k<=12;k++){const p=e.clone().lerp(to,k/12);if(k>0&&k<12){p.x+=(Math.random()-.5)*.05;p.y+=(Math.random()-.5)*.05;}pts.push(p);}
  const l=new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts),new THREE.LineBasicMaterial({color:f.i%2?ICP.PU:ICP.CY,blending:THREE.AdditiveBlending,transparent:true,opacity:0,depthWrite:false,fog:false}));
  scene.add(l);ICP.beams.push({l,t:0});}
function copyFrame(f,dt,now){const c=f.cp,U=f.U;if(!c)return;c.t+=dt;U.uT.value+=dt;U.uB.value=f.g.position.y;if(f.acts.Walk)f.acts.Walk.timeScale=1.7;
  if(f.dead){if(!c.dT)c.dT=now;const t=(now-c.dT)/1000;U.uDis.value=Math.min(1.01,t/.45);U.uFl.value=1;if(t>.5)f.g.visible=false;return;}
  if(c.dT){c.dT=0;U.uDis.value=0;f.g.visible=true;}
  const r=c.t-.35;U.uRev.value=r<0?-1:r>.65?9:Math.min(3.5,r/.6*2.2);
  c.flT-=dt;if(c.flT<0){c.flT=1+Math.random()*2.2;c.fl=.06+Math.random()*.06;}let fl=1;if(c.fl>0){c.fl-=dt;fl=Math.random()<.5?.1:.6;}U.uFl.value=fl;}
function copyFx(dt){for(let k=ICP.beams.length-1;k>=0;k--){const b=ICP.beams[k];b.t+=dt;const t=b.t;b.l.material.opacity=t<.1?t/.1:Math.max(0,1-(t-.35)/.4);if(t>.75){scene.remove(b.l);b.l.geometry.dispose();ICP.beams.splice(k,1);}}}
window.__k3dcp=ICP;
function caveFrame(dt,now){for(const f of FT.foes.values())if(f.type==='innoclone'&&f.g)copyFrame(f,dt,now);copyFx(dt);'''

rep('3d-test/template.html', [
 ("function caveFrame(dt,now){", PAGE),
 ("function ftBuild(f){if(f.type==='innocent')return innoBuild(f);",
  "function ftBuild(f){if(f.type==='innocent')return innoBuild(f);if(f.type==='innoclone')return copyBuild(f);"),
])
rep('3d-test/build.py', [
 (".replace('__INNO_ANIM_GLB__', base64.b64encode(open(os.path.join(here, 'innolugu', 'inno_anims.glb'), 'rb').read()).decode())",
  ".replace('__INNO_ANIM_GLB__', base64.b64encode(open(os.path.join(here, 'innolugu', 'inno_anims.glb'), 'rb').read()).decode()).replace('__INNO_COPY_GLB__', base64.b64encode(open(os.path.join(here, 'innolugu', 'inno_copy.glb'), 'rb').read()).decode())"),
])
print('p83 ok')
