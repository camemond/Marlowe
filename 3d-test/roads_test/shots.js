const {chromium}=require('playwright'),path=require('path'),S=__dirname,TH=path.join(S,'../three/package');
const SP=[['main','5,26,2.0,1.0,14,5.5,22.5,1,0','3,26,2.0,1.0,14,3.5,21.5,1,0'],['ns','12,30,2.6,1.1,16','12,30,2.6,1.1,16'],['cross','13,26,2.4,1.3,22','13,26,2.4,1.3,22'],['gate','10,47,2.4,1.1,14','9,47,2.4,1.1,14'],['square','21,19,2.4,1.1,16','21,17,2.4,1.1,16'],['lane','29,27,2.4,1.1,15','29,27,2.4,1.1,15'],['osr','51,23,2.4,1.15,16','52,23,2.4,1.15,16']];
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});const pg=await b.newPage({viewport:{width:900,height:600}});
 await pg.route('**/cdn.jsdelivr.net/**',r=>r.fulfill({path:path.join(TH,r.request().url().split('three@0.170.0/')[1]),contentType:'application/javascript'}));
 pg.on('pageerror',e=>console.log('ERR',e.message));
 for(const v of ['before','after'])for(const [k,a,bb] of SP){if(process.argv[2]&&!process.argv[2].split(',').includes(k))continue;const p=v==='before'?a:bb;
  await pg.goto('about:blank');await pg.goto('file://'+S+'/'+v+'.html#'+p);await pg.waitForFunction('window.__k3d&&window.__k3d.model&&window.__k3d.cam',null,{timeout:180000});await pg.waitForTimeout(3500);
  await pg.screenshot({path:`${S}/s_${k}_${v}.png`});console.log(v,k);}
 await b.close();})();
