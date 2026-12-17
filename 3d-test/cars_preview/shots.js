const {chromium}=require('playwright'),path=require('path'),S=__dirname,TH=path.join(S,'../three/package');
const SPOTS={kwik:'26,38,2.4,1.25,18',back:'-1,37,0.8,1.3,14',main:'5,25,2.0,0.55,8,5.5,22.5,1,0',osr:'51,23,2.4,1.15,16'};
const only=process.argv[2];
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});const pg=await b.newPage({viewport:{width:900,height:600}});
 await pg.route('**/cdn.jsdelivr.net/**',r=>r.fulfill({path:path.join(TH,r.request().url().split('three@0.170.0/')[1]),contentType:'application/javascript'}));
 pg.on('pageerror',e=>console.log('ERR',e.message));
 for(const v of ['before','after'])for(const [k,h] of Object.entries(SPOTS)){if(only&&k!==only)continue;
  await pg.goto('about:blank');await pg.goto('file://'+S+'/'+v+'.html#'+h);await pg.waitForFunction('window.__k3d&&window.__k3d.model&&window.__k3d.cam',null,{timeout:180000});
  await pg.waitForTimeout(4000);
  await pg.screenshot({path:`${S}/shot_${k}_${v}.png`});console.log(v,k);}
 await b.close();})();
