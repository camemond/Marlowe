const boot=require('./boot');const g=boot(process.argv[2]);const q=g.q;
const T=(n)=>q(`for(let i=0;i<${n};i++)gameTick();`);
let fails=0;const ck=(n,ok,i='')=>{console.log((ok?'PASS ':'FAIL ')+n+(i!==''?' '+JSON.stringify(i):''));if(!ok)fails++;};
setTimeout(()=>{
 q("tutActive=false;cine=null;dlgClose();tutDone=true;");
 q('save()');const realSave=q("localStorage.getItem('marlowe-save-0.22')");
 q("open3d()");
 ck('3D view open',q("!!document.getElementById('k3dw')"));
 ck('kit: hand line, rod, bait, pins',q("['handline','rod','bread','worms','bpins'].every(id=>countItem(id)>0)"),q("['handline','rod','bread','worms','bpins'].map(id=>countItem(id))"));
 ck('pack keeps 8 free slots',q("freeSlots()")>=8,q("freeSlots()"));
 // fishing: sunfish spot
 const sp=q("JSON.stringify(spots.map(s=>[s.fish,s.x1,s.y1]))");console.log(sp);
 q("window.S0=spots.find(s=>s.fish==='sunfish');");
 const y=q("S0.y1");
 q(`k3dAct({k:'fish',x:32,y:${y},pos:[31,${y}]})`);
 ck('fishing starts (rod, Fishing 99)',q("action&&action.type==='fish'&&action.rod===true"),q("action&&action.type"));
 const b0=q("countItem('bread')"),x0=q("xp.fishing");
 T(40);
 ck('fish caught, bread used, XP gained',q("countItem('sunfish')")>0&&q("countItem('bread')")<b0&&q("xp.fishing")>x0,[q("countItem('sunfish')"),b0-q("countItem('bread')")]);
 ck('still fishing',q("action&&action.type==='fish'"));
 q("k3dStop()");ck('walking off stops fishing',q("action===null"));
 // hand line path: no rod
 q("removeItem('rod',99);");q(`k3dAct({k:'fish',x:32,y:${y},pos:[31,${y}]})`);ck('hand line when no rod',q("action&&action.type==='fish'&&action.rod===false"));q("k3dStop()");
 // catfish needs rod
 q(`k3dAct({k:'fish',x:32,y:20,pos:[31,20]})`);ck('catfish without rod refused',q("action===null&&!!document.querySelector('#dlg')||action===null"));q("dlgClose();addItem('rod',1)");
 // state message content
 q("k3dState()");ck('state built',q("k3dStJ.length>50"),q("k3dStJ.slice(0,160)"));
 // Larceny: wreck at 45,22
 q("window.WK=k3dObj('wreck',45,22);");ck('wreck found',q("!!WK&&isLk(WK)"));
 const lx=q("xp.larc"),pins=q("countItem('bpins')");
 q("k3dAct({k:'lk',t:'wreck',x:45,y:22,pos:[45,23]})");
 ck('picking the driver\'s door',q("action&&action.type==='lpick'&&action.p==='car'"),q("action&&[action.type,action.p]"));
 T(12);ck('door picked open, XP',q("lkS(WK,'car').open===1")&&q("xp.larc")>lx,[q("lkS(WK,'car').open"),q("xp.larc")-lx]);
 q("k3dState()");ck('state shows Search now',q("JSON.parse(k3dStJ).lk['wreck,45,22'].some(v=>v[0].startsWith('Search'))"),q("JSON.parse(k3dStJ).lk['wreck,45,22']"));
 q("k3dAct({k:'lk',t:'wreck',x:45,y:22,pos:[45,23]})");ck('searching',q("action&&action.type==='lsrch'"));T(8);
 q("k3dAct({k:'lk',t:'wreck',x:45,y:22,p:'trunk',a:'p',pos:[46,23]})");ck('trunk via menu option',q("action&&action.type==='lpick'&&action.p==='trunk'"));T(14);ck('trunk open',q("lkS(WK,'trunk').open===1"));
 // mailbox and shed
 q("k3dAct({k:'lk',t:'mbox',x:83,y:8,pos:[83,9]})");ck('mailbox pick',q("action&&action.type==='lpick'&&action.p==='mbox'"));T(14);ck('mailbox open',q("lkS(k3dObj('mbox',83,8),'mbox').open===1"));
 q("k3dAct({k:'lk',t:'shed',x:99,y:8,pos:[100,9]})");ck('shed padlock pick',q("action&&action.type==='lpick'&&action.p==='shed'"));
 q("k3dStop()");ck('stop cancels picking',q("action===null"));
 // house door: lock screen
 q("k3dAct({k:'door',name:'12 Juniper Court',x:83,y:6,pos:[83,6]})");
 ck('front door opens the lock screen',q("!!LK"),q("LK&&LK.cfg.title"));
 q("k3dState()");ck('state: lock act',q("JSON.parse(k3dStJ).act.type==='lock'"));
 q("window.__h0=xp.larc;LK.cfg.onOpen();");
 setTimeout(()=>{
  ck('door open after the pick',q("k3dHouse('12 Juniper Court').doors[0].open===1"));
  ck('XP for the door',q("xp.larc>__h0"));
  q("k3dAt([83,5])");ck('inside: game room is the house',q("curRoom===k3dHouse('12 Juniper Court').id"),q("curRoom"));
  const lb=q("JSON.stringify(k3dHouse('12 Juniper Court').inner.filter(o=>o.lsp).map(o=>[o.type,o.x1,o.y1]))");console.log(lb);
  q("k3dAct({k:'lsp',x:86,y:5,pos:[85,5]})");ck('lock box search starts',q("action&&action.type==='lsearch'"),q("action&&action.type"));
  T(10);ck('lock box done',q("k3dLsp(86,5).done===1"));
  q("k3dState()");ck('state lists the done box',q("JSON.parse(k3dStJ).lsp.includes('86,5')"));
  q("k3dAt([83,6])");ck('leaving locks the door behind you',q("k3dHouse('12 Juniper Court').doors[0].open===0&&LDONE.has(k3dHouse('12 Juniper Court').id)"));
  q("k3dAct({k:'door',name:'12 Juniper Court',x:83,y:6,pos:[83,6]})");ck('again: already been through',q("!LK"));
  q("save()");ck('real save untouched',q("localStorage.getItem('marlowe-save-0.22')")===realSave);
  ck('no script errors',g.errs.length===0,g.errs.slice(0,3));
  console.log(fails?fails+' FAILED':'ALL PASS');process.exit(0);
 },1200);
},3000);
