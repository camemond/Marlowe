// Boot Marlowe's index.html in jsdom with a do-nothing canvas, for logic tests (no browser available here).
const {JSDOM,VirtualConsole}=require('jsdom');const fs=require('fs');
module.exports=function boot(file,seed=12345){
 let s=fs.readFileSync(file,'utf8');const tail='}\n</script>';if(s.split(tail).length!==2)throw 'tail';s=s.replace(tail,'window.__qa=e=>eval(e);\n'+tail);
 const errs=[];const vc=new VirtualConsole();vc.on('jsdomError',e=>errs.push(String(e.message||e)));vc.on('error',e=>errs.push('console: '+e));
 const dom=new JSDOM(s,{runScripts:'dangerously',pretendToBeVisual:true,url:'https://example.test/',virtualConsole:vc,beforeParse(w){
  let r=seed>>>0;w.Math.random=function(){r=(r+0x6D2B79F5)>>>0;let t=r;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296;};
  w.__raf=[];w.requestAnimationFrame=cb=>{w.__raf.push(cb);return w.__raf.length;};w.cancelAnimationFrame=()=>{};
  const noop=function(){return P;};const P=new Proxy(noop,{get(t,k){if(k==='measureText')return()=>({width:10});if(k==='getImageData'||k==='createImageData')return()=>({data:new Uint8ClampedArray(4)});if(k===Symbol.toPrimitive)return()=>0;if(k==='canvas')return {width:800,height:600};return P;},set(){return true;},apply(){return P;}});
  w.HTMLCanvasElement.prototype.getContext=function(){return P;};w.HTMLCanvasElement.prototype.toDataURL=()=>'data:,';
  w.matchMedia=w.matchMedia||(()=>({matches:false,addEventListener(){},addListener(){}}));
  w.Path2D=function(){};w.Image=class{set src(v){setTimeout(()=>this.onload&&this.onload(),0);}};
 }});
 return {dom,w:dom.window,q:e=>dom.window.__qa(e),errs};
}
