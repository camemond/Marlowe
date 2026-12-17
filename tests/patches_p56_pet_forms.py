"""p56: the pet turtle's other nine forms in 3D (Cam, 17 Dec 2026: "Approve all fewer"). Models are the Fewer versions from
blender/turtle3d/make_forms.py, copied to 3d-test/pet/<key>.glb (Canal Snapper stays 3d-test/pet/canal_snapper.glb). All
designed by Claude from the game's 2D drawings, no other reference, except Hoodlum's hood (the street punk's hoodie hood).
build.py embeds them as a list in PETF order (__PET_GLBS__); the page loads a form's model the first time it is needed
(marlowe3dState.pet[0] = the form) and swaps it in when you transform your turtle. No change to the game file."""
P2 = '3d-test/template.html'
P3 = '3d-test/build.py'


def patch(path, reps):
    s = open(path, encoding='utf-8').read()
    for a, b in reps:
        assert s.count(a) == 1, (path, s.count(a), a[:90])
        s = s.replace(a, b)
    open(path, 'w', encoding='utf-8').write(s)


patch(P2, [
    ('''const PET_GLB="__PET_GLB__",PETS={o:null,p:{},on:false,trail:[],x:0,y:0,z:0,yaw:0,t:0,mv:0,pick:null,st:null};window.__k3dpet=PETS;   /* test hook */
if(PET_GLB.length>100)new GLTFLoader().parse(b64buf(PET_GLB),'',g=>{const o=PETS.o=g.scene;o.visible=false;
  o.traverse(m=>{if(m.isMesh){m.castShadow=true;m.receiveShadow=true;}if(/^(Body|Head|Tail|Leg_[LR]|Arm_[LR])$/.test(m.name))PETS.p[m.name]=m;});
  for(const k in PETS.p)PETS.p[k].userData.r0=PETS.p[k].rotation.clone();scene.add(o);
  PETS.pick={name:'Canal Snapper',ex:'',act:'pet',x1:0,y1:0,x2:0,y2:0,box:new THREE.Box3()};});
function petState(v){PETS.st=Array.isArray(v)?v:null;if(PETS.pick&&PETS.st){PETS.pick.name=String(PETS.st[1]||'Canal Snapper');PETS.pick.ex=String(PETS.st[2]||'');}}
function petShow(on){if(!PETS.o||on===PETS.on)return;PETS.on=on;PETS.o.visible=on;''',
     '''/* p56: one model per form (PETF order), each loaded the first time it is needed and kept */
const PET_GLBS=__PET_GLBS__,PETS={o:null,p:{},m:[],f:-1,on:false,trail:[],x:0,y:0,z:0,yaw:0,t:0,mv:0,st:null,
  pick:{name:'Canal Snapper',ex:'',act:'pet',x1:0,y1:0,x2:0,y2:0,box:new THREE.Box3()}};window.__k3dpet=PETS;   /* test hook */
function petUse(f){f=f>=0&&f<PET_GLBS.length&&PET_GLBS[f].length>100?f:0;if(f===PETS.f)return;PETS.f=f;
  const set=M=>{if(PETS.f!==f)return;if(PETS.o)PETS.o.visible=false;PETS.o=M.o;PETS.p=M.p;M.o.visible=PETS.on;};
  if(PETS.m[f]){set(PETS.m[f]);return;}if(!(PET_GLBS[f].length>100))return;
  new GLTFLoader().parse(b64buf(PET_GLBS[f]),'',g=>{const o=g.scene,p={};o.visible=false;
    o.traverse(m=>{if(m.isMesh){m.castShadow=true;m.receiveShadow=true;}if(/^(Body|Head|Tail|Leg_[LR]|Arm_[LR])$/.test(m.name))p[m.name]=m;});
    for(const k in p)p[k].userData.r0=p[k].rotation.clone();scene.add(o);PETS.m[f]={o,p};set(PETS.m[f]);});}
function petState(v){PETS.st=Array.isArray(v)?v:null;if(PETS.st){petUse(Math.floor(+PETS.st[0]||0));PETS.pick.name=String(PETS.st[1]||'Canal Snapper');PETS.pick.ex=String(PETS.st[2]||'');}}
function petShow(on){if(on===PETS.on)return;PETS.on=on;if(PETS.o)PETS.o.visible=on;'''),
    ("function petFrame(dt,now){petShow(!!(PETS.st&&model&&!CH.on));",
     "function petFrame(dt,now){petShow(!!(PETS.st&&PETS.o&&model&&!CH.on));"),
])

patch(P3, [
    (".replace('__PET_GLB__', base64.b64encode(open(os.path.join(here, 'pet', 'canal_snapper.glb'), 'rb').read()).decode())",
     ".replace('__PET_GLBS__', json.dumps([base64.b64encode(open(os.path.join(here, 'pet', k + '.glb'), 'rb').read()).decode() for k in ('canal_snapper', 'capshell', 'puddler', 'hoodlum', 'glassback', 'treadle', 'lanternback', 'flapjack', 'gilly', 'hardhat')]))"),
])
print('p56 applied')
