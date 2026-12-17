const {chromium}=require('playwright'),path=require('path'),S=__dirname,TH=path.join(S,'../three/package');
const SP=[['lane',[29,27],[29,27]],['lot',[27,36],[27,36]],['canal',[31,20],[32,20]],['main',[36,25],[37,25]],['fence',[38,3],[39,3]]];
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});const pg=await b.newPage({viewport:{width:900,height:600}});
 await pg.route('**/cdn.jsdelivr.net/**',r=>r.fulfill({path:path.join(TH,r.request().url().split('three@0.170.0/')[1]),contentType:'application/javascript'}));
 pg.on('pageerror',e=>console.log('ERR',e.message));
 for(const v of ['before','after'])for(const [k,a,bb] of SP){const p=v==='before'?a:bb;
  await pg.goto('about:blank');await pg.goto('file://'+S+'/'+v+'.html#'+p[0]+','+p[1]+',2.4,1.2,17');await pg.waitForFunction('window.__k3d&&window.__k3d.model&&window.__k3d.cam',null,{timeout:180000});await pg.waitForTimeout(3500);
  await pg.screenshot({path:`${S}/s_${k}_${v}.png`});console.log(v,k);}
 await b.close();})();
