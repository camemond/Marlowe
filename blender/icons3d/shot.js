const {chromium}=require('playwright');const fs=require('fs');
const J=JSON.parse(fs.readFileSync(process.argv[2]));
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>{if(m.type()==='error')console.log('CON',m.text())});
await p.goto('http://localhost:8765/index.html');await p.waitForFunction('window.ready',null,{timeout:120000});
fs.mkdirSync(process.argv[3],{recursive:true});
for(const it of J){try{const u=await p.evaluate(o=>window.shot(o),it);fs.writeFileSync(process.argv[3]+'/'+it.id+'.png',Buffer.from(u.split(',')[1],'base64'));}catch(e){console.log('FAIL',it.id,e.message.slice(0,200));}}
await b.close();})();
