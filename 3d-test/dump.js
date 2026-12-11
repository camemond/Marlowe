/* Dumps a region of the live game for the 3D page. Needs a copy of index.html with window.__qa (see CLAUDE.md), path in $QA.
   node 3d-test/dump.js X0 Y0 X1 Y1 */
const { chromium } = require('playwright');
const [X0,Y0,X1,Y1]=(process.argv.slice(2).length?process.argv.slice(2):['-6','0','36','40']).map(Number);
const QA=process.env.QA||'/home/claude/work3/qa3.html';
(async()=>{
 const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']});
 const p=await b.newPage({viewport:{width:1200,height:800}});
 p.on('pageerror',e=>console.log('ERR',e.message));
 await p.goto('file://'+QA); await p.waitForTimeout(2500);
 const d=await p.evaluate(([X0,Y0,X1,Y1])=>__qa(`(()=>{
  try{tutActive=false;cine=null;dlgClose();}catch(e){}
  const W=SC.world, X0=${X0},X1=${X1},Y0=${Y0},Y1=${Y1};
  const T=[],BL=[],WD=[];for(let y=Y0;y<=Y1;y++){const r=[];let s='',w='';for(let x=X0;x<=X1;x++){const i=y*N+XO+x;r.push(W.tile[i]);s+=W.block[i]?'#':'.';w+=WDEP&&WDEP[i]>10?'v':WDEP&&WDEP[i]?'w':'.';}T.push(r);BL.push(s);WD.push(w);}
  const ser=(v,dep=0)=>{if(v==null)return v;if(typeof v==='function')return undefined;if(typeof v!=='object')return v;if(dep>2)return undefined;
    if(Array.isArray(v))return v.length>40?undefined:v.map(z=>ser(z,dep+1));const o={};for(const k in v){if(k==='sd'||k==='parent')continue;const z=ser(v[k],dep+1);if(z!==undefined)o[k]=z;}return o;};
  const objs=W.objs.filter(o=>o.x2>=X0&&o.x1<=X1+1&&o.y2>=Y0&&o.y1<=Y1+1).map(o=>ser(o));
  return JSON.stringify({X0,Y0,X1,Y1,T,BL,WD,objs});
 })()`),[X0,Y0,X1,Y1]);
 require('fs').writeFileSync(require('path').join(__dirname,'region.json'),d);
 await b.close();
})();
