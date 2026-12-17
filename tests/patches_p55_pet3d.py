"""p55: the pet turtle in 3D, step 2 (Cam approved the Canal Snapper, 17 Dec 2026: "Approve the snapper": B, stands up,
fewer triangles, shell and belly closed, a lip round the shell; designed by Claude from the 2D drawing, no other reference).
The model is 3d-test/pet/canal_snapper.glb (from blender/turtle3d/make_snapper.py, 628 tris), its parts pivoted at the joints.
Game: marlowe3dState carries pet [form, name, examine] while it is out; marlowe3dDo {k:'pet'} picks it up (the 2D click that did
this went with the 2D picture). Page: the turtle follows your path about a metre behind you, waddles while it moves (legs, arms,
tail, a sway), turns to face where it goes, jumps to your side when it falls too far behind; hidden in the church, forge and cave
sets. Left click / Pick-up walks to it and picks it up; Examine shows its text. Until the other forms are made, every form
shows as the Canal Snapper (its name and examine are the form's own)."""
P1 = 'index.html'
P2 = '3d-test/template.html'
P3 = '3d-test/build.py'


def patch(path, reps):
    s = open(path, encoding='utf-8').read()
    for a, b in reps:
        assert s.count(a) == 1, (path, s.count(a), a[:90])
        s = s.replace(a, b)
    open(path, 'w', encoding='utf-8').write(s)


patch(P1, [
    (" const st={act,spots:",
     " const st={act,pet:PET.own&&PET.out?[PET.form,PET.name,PET.ex]:null,   /* p55: the pet turtle follows you in 3D */\n  spots:"),
    (" if(d.k==='take'){k3dTake(d);return;}}",
     " if(d.k==='pet'){petPickNow();return;}   /* p55: Pick-up on the 3D turtle (the page walked you to it) */\n if(d.k==='take'){k3dTake(d);return;}}"),
    ("function petRelease(i){",
     "function petPickNow(){if(!PET.out)return;if(freeSlots()<1){chat(\"You don't have enough inventory space.\");return;}PET.out=0;addItem('turtpet',1);renderInv();save();chat('You pick up your '+PET.name+'.');}\nfunction petRelease(i){"),
])

PAGE = r'''/* p55: the pet turtle in 3D (Cam approved the Canal Snapper, 17 Dec 2026). The game says when it is out (marlowe3dState.pet =
   [form, name, examine]); it follows your path about a metre behind and waddles while it moves; Pick-up asks the game. */
const PET_GLB="__PET_GLB__",PETS={o:null,p:{},on:false,trail:[],x:0,y:0,z:0,yaw:0,t:0,mv:0,pick:null,st:null};window.__k3dpet=PETS;   /* test hook */
if(PET_GLB.length>100)new GLTFLoader().parse(b64buf(PET_GLB),'',g=>{const o=PETS.o=g.scene;o.visible=false;
  o.traverse(m=>{if(m.isMesh){m.castShadow=true;m.receiveShadow=true;}if(/^(Body|Head|Tail|Leg_[LR]|Arm_[LR])$/.test(m.name))PETS.p[m.name]=m;});
  for(const k in PETS.p)PETS.p[k].userData.r0=PETS.p[k].rotation.clone();scene.add(o);
  PETS.pick={name:'Canal Snapper',ex:'',act:'pet',x1:0,y1:0,x2:0,y2:0,box:new THREE.Box3()};});
function petState(v){PETS.st=Array.isArray(v)?v:null;if(PETS.pick&&PETS.st){PETS.pick.name=String(PETS.st[1]||'Canal Snapper');PETS.pick.ex=String(PETS.st[2]||'');}}
function petShow(on){if(!PETS.o||on===PETS.on)return;PETS.on=on;PETS.o.visible=on;const i=PICK.indexOf(PETS.pick);if(on&&i<0)PICK.push(PETS.pick);if(!on&&i>=0)PICK.splice(i,1);
  if(on){PETS.trail=[];petPlace();}}
/* next to you, a little behind */
function petPlace(){const a=model.rotation.y+2.4;PETS.x=model.position.x+Math.sin(a)*.9;PETS.z=model.position.z+Math.cos(a)*.9;PETS.y=model.position.y;PETS.yaw=a;PETS.trail=[[model.position.x,model.position.z]];}
function petFrame(dt,now){petShow(!!(PETS.st&&model&&!CH.on));if(!PETS.on)return;const mp=model.position,L=PETS.trail;
  const last=L[L.length-1];if(!last||Math.hypot(mp.x-last[0],mp.z-last[1])>.12){L.push([mp.x,mp.z]);if(L.length>60)L.shift();}
  if(Math.hypot(mp.x-PETS.x,mp.z-PETS.z)>7||Math.abs(mp.y-PETS.y)>1.5){petPlace();}   /* fell behind (a door, a jump across town): to your side */
  /* the point on your path about 1.1 m behind you */
  let need=1.1,tx=PETS.x,tz=PETS.z,px=mp.x,pz=mp.z;
  for(let k=L.length-1;k>=0;k--){const q=L[k],d=Math.hypot(px-q[0],pz-q[1]);if(d>=need){const f=need/d;tx=px+(q[0]-px)*f;tz=pz+(q[1]-pz)*f;need=0;break;}need-=d;px=q[0];pz=q[1];}
  if(need>0){tx=PETS.x;tz=PETS.z;}
  const ox=PETS.x,oz=PETS.z,k=1-Math.exp(-dt*5);PETS.x+=(tx-PETS.x)*k;PETS.z+=(tz-PETS.z)*k;
  {const dx=PETS.x-mp.x,dz=PETS.z-mp.z,r=Math.hypot(dx,dz);if(r<.65){const f=r>1e-3?.65/r:0;PETS.x=f?mp.x+dx*f:mp.x+.65;PETS.z=f?mp.z+dz*f:mp.z;}}   /* never under your feet */PETS.y+=(mp.y-PETS.y)*Math.min(1,dt*8);
  const sp=Math.hypot(PETS.x-ox,PETS.z-oz)/Math.max(dt,1e-3);PETS.mv+=((sp>.15?1:0)-PETS.mv)*Math.min(1,dt*6);
  if(sp>.15){const want=Math.atan2(PETS.x-ox,PETS.z-oz);let dr=want-PETS.yaw;dr=Math.atan2(Math.sin(dr),Math.cos(dr));PETS.yaw+=dr*Math.min(1,dt*8);}
  else{const want=Math.atan2(mp.x-PETS.x,mp.z-PETS.z);let dr=want-PETS.yaw;dr=Math.atan2(Math.sin(dr),Math.cos(dr));PETS.yaw+=dr*Math.min(1,dt*2);}   /* standing: turns to look at you */
  PETS.t+=dt*(4+Math.min(sp,4)*2);const o=PETS.o,P=PETS.p,w=PETS.mv,s=Math.sin(PETS.t*1.6),c=Math.cos(PETS.t*1.6);
  o.position.set(PETS.x,PETS.y+w*.008*Math.abs(c),PETS.z);o.rotation.set(0,PETS.yaw,w*.06*s);
  const R=(n,x,y,z)=>{const p=P[n];if(p){const r=p.userData.r0;p.rotation.set(r.x+x,r.y+y,r.z+z);}};
  R('Leg_L',w*.45*s,0,0);R('Leg_R',-w*.45*s,0,0);R('Arm_L',-w*.35*s,0,0);R('Arm_R',w*.35*s,0,0);R('Tail',0,w*.25*c,0);R('Head',0,.12*Math.sin(now/1100),0);
  const b=PETS.pick;b.box.min.set(PETS.x-.2,PETS.y,PETS.z-.2);b.box.max.set(PETS.x+.2,PETS.y+.5,PETS.z+.2);b.x1=b.x2=Math.floor(PETS.x/S);b.y1=b.y2=Math.floor(PETS.z/S);b.fl=player.fl||0;}
'''

patch(P2, [
    ("function pigeonsFrame(dt,now){", PAGE + "function pigeonsFrame(dt,now){"),
    ("pigeonsFrame(dt,now);skFrame(dt,now);", "pigeonsFrame(dt,now);petFrame(dt,now);skFrame(dt,now);"),
    ("function skState(st){if(!st||typeof st!=='object')return;SK.st=st;", "function skState(st){if(!st||typeof st!=='object')return;SK.st=st;petState(st.pet);"),
    ("  else if(q.act==='take')o.push(['Take ',q.name,'or',()=>ftTake(q)]);",
     "  else if(q.act==='take')o.push(['Take ',q.name,'or',()=>ftTake(q)]);\n  else if(q.act==='pet')o.push(['Pick-up ',q.name,'ye',()=>skGo(q,null)]);   /* p55 */"),
    ("  if(t.act==='take'){skPost({marlowe3dDo:{k:'take',id:t.id,x:t.x1,y:t.y1,pos}});return true;}",
     "  if(t.act==='take'){skPost({marlowe3dDo:{k:'take',id:t.id,x:t.x1,y:t.y1,pos}});return true;}\n  if(t.act==='pet'){skPost({marlowe3dDo:{k:'pet',pos}});return true;}   /* p55 */"),
])

patch(P2, [
    ("function skVerb(q){if(q.act==='fish')return 'Catch ';", "function skVerb(q){if(q.act==='pet')return 'Pick-up ';if(q.act==='fish')return 'Catch ';"),
])

patch(P3, [
    (".replace('__PIGEON_GLB__', base64.b64encode(open(os.path.join(here, 'pigeon', 'pigeon.glb'), 'rb').read()).decode())",
     ".replace('__PIGEON_GLB__', base64.b64encode(open(os.path.join(here, 'pigeon', 'pigeon.glb'), 'rb').read()).decode()).replace('__PET_GLB__', base64.b64encode(open(os.path.join(here, 'pet', 'canal_snapper.glb'), 'rb').read()).decode())"),
])
print('p55 applied')
