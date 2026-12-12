const boot=require('./boot');const g=boot(process.argv[2]);const q=g.q;
setTimeout(()=>{q("tutActive=false;cine=null;dlgClose();tutDone=true;");q("open3d()");q("k3dState()");require('fs').writeFileSync(process.argv[3],q("k3dStJ"));console.log('saved');process.exit(0);},1500);
