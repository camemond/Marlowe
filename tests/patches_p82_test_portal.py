# p82 (18 Dec 2026): Innolugu test portal (Cam: "build a test environment for me to test innolugu. Put a Test Portal
# button in settings that requires a password to access (make the password "innocent"). The test portal should spawn
# you outside of the cave, there should be just a simple crate there you can click to access your bank. put the player
# in full titanium gear, with the machete. put 10000 of the best cooked fished in the bank, put all best in slot range
# gear in the bank with 100000 arrows. give the player level 70 in every stat. Include the new bow and machete from
# innos drops in the players bank", then "give me 1000 energy drinks too").
# The test character lives in its own save (marlowe-save-0.22-test) and a sessionStorage flag; the real save is never
# written while the portal is open. Every trip through the portal starts a fresh test kit from the real character
# (story kept, so no tutorial). Leaving reloads the real save. The crate is the town's crate piece (one box), drawn
# by the 3D page from marlowe3dState.tbank.
import sys
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
def rep(path, pairs):
    p = ROOT + '/' + path; s = open(p, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:80], s.count(a)); s = s.replace(a, b)
    open(p, 'w', encoding='utf-8').write(s)

GAME = r'''/* p81: Innolugu test portal (Settings, password). Its own save; the real one is never touched while it is open. */
const TPASS='innocent',TBP=[21,87],TBC=[23,87];
const TEST_BANK=[['c_catfish',10000],['energy',1000],['coy_cap',1],['coy_jacket',1],['coy_pants',1],['coy_guard',1],['cbow',1],['garrows',100000],['wcbow',1],['wmachete',1]];
function testEnter(){save();let d=null;try{d=JSON.parse(localStorage.getItem(SAVE)||'null');}catch(_){}if(!d||typeof d!=='object')d={};
 const X={};for(const[k]of SKILLS)X[k]=XPT[70];d.xp=X;d.hp=70;d.nv=70;d.inv=[];d.job=null;d.wg=1;
 d.equip={head:{id:'mh_ti',n:1},body:{id:'pc_ti',n:1},legs:{id:'lg_ti',n:1},hands:null,weapon:{id:'machete',n:1},ammo:null};
 d.bank=TEST_BANK.map(([id,n])=>({id,n}));d.x=TBP[0];d.y=TBP[1];d.fl=0;
 try{localStorage.setItem(SAVE+'-test',JSON.stringify(d));sessionStorage.setItem('marlowe-test','1');}catch(e){chat("The test portal couldn't open here.");return;}
 loadingBackup=true;location.reload();}
function testLeave(){try{sessionStorage.removeItem('marlowe-test');}catch(_){}loadingBackup=true;location.reload();}
function testAsk(){if(TESTM){dialog([{who:'narr',title:'TEST PORTAL',text:'Leave the test portal and go back to your real character?'},{who:'you',opts:[['Leave',testLeave],['Stay',()=>{}]]}]);return;}
 let w=document.getElementById('tpw');if(w)w.remove();w=document.createElement('div');w.id='tpw';
 w.style.cssText='position:fixed;left:50%;top:50%;transform:translate(-50%,-50%);z-index:61;background:#2a241e;border:2px solid #6a5a48;border-radius:8px;padding:14px 16px;min-width:240px;color:#e8dcc0;font:14px Verdana,sans-serif;box-shadow:0 8px 30px rgba(0,0,0,.6)';
 w.innerHTML='<b style="color:#ff981f;letter-spacing:1px">TEST PORTAL</b><div style="margin:8px 0 6px;font-size:12px;color:#a89878">Password</div><input id="tpin" type="password" autocomplete="off" style="width:100%;box-sizing:border-box;padding:6px;font:14px Verdana,sans-serif;background:#1a1612;color:#e8dcc0;border:1px solid #6a5a48;border-radius:4px"><div id="tperr" style="min-height:16px;margin-top:4px;font-size:11px;color:#ff7a5a"></div><div style="display:flex;gap:6px;margin-top:6px"><button class="btn" id="tpok" style="flex:1">Enter</button><button class="btn" id="tpno" style="flex:1">Cancel</button></div>';
 document.body.appendChild(w);w.addEventListener('pointerdown',e=>e.stopPropagation());w.addEventListener('keydown',e=>e.stopPropagation());
 const inp=w.querySelector('#tpin'),go=()=>{if(inp.value===TPASS){w.remove();testEnter();}else{w.querySelector('#tperr').textContent='Wrong password.';inp.value='';inp.focus();}};
 w.querySelector('#tpok').onclick=e=>{e.stopPropagation();go();};w.querySelector('#tpno').onclick=e=>{e.stopPropagation();w.remove();};inp.onkeydown=e=>{e.stopPropagation();if(e.key==='Enter')go();if(e.key==='Escape')w.remove();};setTimeout(()=>inp.focus(),30);}
function testSetup(){const o={kind:'p',type:'tbank',x1:TBC[0],y1:TBC[1],x2:TBC[0],y2:TBC[1],name:'Bank crate',ex:'A plain wooden crate. Your test bank is inside.',h:30,block:false,tbank:1,bank:1,id:oid++};
 SC.world.objs.push(o);if(scene==='world'&&!objs.includes(o))objs.push(o);
 const b=document.createElement('div');b.id='testban';b.textContent='TEST PORTAL';b.style.cssText='position:fixed;top:6px;left:50%;transform:translateX(-50%);z-index:59;background:rgba(120,20,20,.85);color:#ffd9a0;font:bold 12px Verdana,sans-serif;padding:3px 10px;border-radius:4px;letter-spacing:1px;pointer-events:none';document.body.appendChild(b);
 setTimeout(()=>chat('Test portal: nothing you do here changes your real character. Settings, Leave Test Portal to go back.','w'),900);}
function save(){'''

rep('index.html', [
 ("const BUILD='0.203',SAVE='marlowe-save-0.22';",
  "const BUILD='0.203',SAVE='marlowe-save-0.22';const TESTM=(()=>{try{return sessionStorage.getItem('marlowe-test')==='1';}catch(_){return false;}})(),SAVEK=TESTM?SAVE+'-test':SAVE;   /* p81: the test portal's own save */"),
 ("function save(){if(loadingBackup)return;try{localStorage.setItem(k3dChar?SAVE+'-3dtest':SAVE,",
  GAME + "if(loadingBackup)return;try{localStorage.setItem(k3dChar?SAVE+'-3dtest':SAVEK,"),
 ("(function load(){let d=null;try{d=JSON.parse(localStorage.getItem(SAVE)||'null');}",
  "(function load(){let d=null;try{d=JSON.parse(localStorage.getItem(SAVEK)||'null');}"),
 ("applyStoryVis();syncName();})();", "applyStoryVis();syncName();if(TESTM)testSetup();})();"),
 ('<button class="btn" id="setbug" style="width:100%">Report a bug</button>\';',
  '<button class="btn" id="setbug" style="width:100%">Report a bug</button><button class="btn" id="settp" style="width:100%;margin-top:6px">\'+(TESTM?\'Leave Test Portal\':\'Test Portal\')+\'</button>\';'),
 ("sw.querySelector('#setbug').onclick=e=>{e.stopPropagation();sw.style.display='none';document.getElementById('bugb').click();};",
  "sw.querySelector('#setbug').onclick=e=>{e.stopPropagation();sw.style.display='none';document.getElementById('bugb').click();};sw.querySelector('#settp').onclick=e=>{e.stopPropagation();sw.style.display='none';testAsk();};"),
 ("function clickObj(o){\n", "function clickObj(o){\n if(o&&o.tbank){approach(o,()=>openBank('You open the crate.'));return true;}   /* p81: the test portal's bank crate */\n"),
 ("function objOpts(o){const opts=[];", "function objOpts(o){const opts=[];if(o&&o.tbank)opts.push(['Bank ',o.name,()=>approach(o,()=>openBank('You open the crate.'))]);"),
 ("function openBank(){closePanes();bankOpen=true;bankEl.classList.add('open');setTab('inv');renderBank();chat('The teller slides the window open.');}",
  "function openBank(m){closePanes();bankOpen=true;bankEl.classList.add('open');setTab('inv');renderBank();chat(typeof m==='string'?m:'The teller slides the window open.');}"),
 ("objk:scene==='world'?k3dObjKeys():null",
  "tbank:TESTM&&scene==='world'?TBC:null,objk:scene==='world'?k3dObjKeys():null"),
])

PAGE = r'''/* p81: the test portal's bank crate (the town's crate piece), from marlowe3dState.tbank (game tile) */
const TB={g:null,p:null,k:''};
function tbState(v){const off=()=>{const i=PICK.indexOf(TB.p);if(i>=0)PICK.splice(i,1);};
  if(!v){if(TB.g)TB.g.visible=false;off();return;}
  const X=Math.floor(K3T.tX(v[0])),Y=Math.floor(K3T.tY(v[1])),k=X+','+Y;
  if(TB.k!==k){if(TB.g)scene.remove(TB.g);off();const g=new THREE.Group(),b=tileH(X,Y);
    const m=new THREE.Mesh(new THREE.BoxGeometry(.55,.5,.55),new THREE.MeshStandardMaterial({color:'#9a7a4a',roughness:1,flatShading:true}));m.position.y=.25;m.castShadow=m.receiveShadow=true;g.add(m);
    g.position.set((X+.5)*S,b,(Y+.5)*S);scene.add(g);TB.g=g;TB.k=k;
    TB.p={name:'Bank crate',ex:'A plain wooden crate. Your test bank is inside.',x1:X,y1:Y,x2:X,y2:Y,t:'tbank',act:'obj',box:new THREE.Box3(new THREE.Vector3(X*S,b,Y*S),new THREE.Vector3((X+1)*S,b+.8,(Y+1)*S))};}
  TB.g.visible=true;if(!PICK.includes(TB.p))PICK.push(TB.p);}
window.__k3dtb=TB;
function objState(st){
  tbState(st.tbank||null);'''
rep('3d-test/template.html', [("function objState(st){\n", PAGE + "\n")])
print("p82 ok")
