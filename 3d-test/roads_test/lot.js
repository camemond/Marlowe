const {chromium}=require('playwright'),path=require('path'),S=__dirname,TH=path.join(S,'../three/package');
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});const pg=await b.newPage({viewport:{width:900,height:700}});
 await pg.route('**/cdn.jsdelivr.net/**',r=>r.fulfill({path:path.join(TH,r.request().url().split('three@0.170.0/')[1]),contentType:'application/javascript'}));
 for(const v of ['before','after']){await pg.goto('about:blank');await pg.goto('file://'+S+'/'+v+'.html#27,37,0,1.35,20');await pg.waitForFunction('window.__k3d&&window.__k3d.model&&window.__k3d.cam',null,{timeout:180000});
  await pg.evaluate(()=>{document.getElementById('pv').style.display='none';});await pg.waitForTimeout(3500);await pg.screenshot({path:`${S}/lot_${v}.png`});}
 await b.close();})();
