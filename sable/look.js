/* SABLE CITY LOOK TEST (not part of the game): one street corner at night. Keys: 1/2 switch look A/B, C switches tall-building mode (fade / cut). */
const SBL={v:'A',cut:false,cutR:5,cutH:84,L:[],P:[],cab:[],steam:[]};
const NC={warm:'#ffd890',pink:'#ff3fd0',cyan:'#3ff2ff',purple:'#a46bff',blue:'#4a8cff',red:'#ff3f66',amber:'#ffb23f',white:'#e8f4ff'};
function sbRGB(h){const n=parseInt(h.slice(1),16);return[(n>>16)&255,(n>>8)&255,n&255].join(',');}
function sbFlick(t,sd){const a=Math.sin(t*23+sd)*Math.sin(t*7.1+sd*3);return a>.55||(Math.sin(t*.7+sd)>.92);}
function sbOn(s,t){if(s.off)return false;if(s.boff)return false;if((s.fl||s.bfl)&&sbFlick(t,s.u+s.z))return false;return true;}
function neonFace(b,k,Wp,h,t){const N0=b.neon,fl=b.floors,fh=((b.h0||h)-6)/fl,sd=b.id*31+k.charCodeAt(0),V=SBL.v;
 ctx.fillStyle='rgba(0,0,0,.25)';for(let i=1;i<fl;i++){const y=-6-i*fh;if(y>-h)ctx.fillRect(0,y,Wp,2);}
 for(let j=0;j<Wp/12;j++){const u=hash(sd,j,1)*Wp;ctx.fillStyle='rgba(0,0,0,.16)';ctx.fillRect(u,-h,2+hash(sd,j,2)*5,h*(.15+hash(sd,j,3)*.7));}
 for(let j=0;j<Wp/40;j++){const u=hash(sd,j,7)*Wp,v=-8-hash(sd,j,8)*Math.min(40,h-14);ctx.fillStyle=['rgba(255,60,200,.18)','rgba(60,220,255,.16)','rgba(255,255,255,.1)'][j%3];ctx.fillRect(u,v,6+hash(sd,j,9)*14,2);ctx.fillRect(u+2,v-3,4+hash(sd,j,10)*8,2);}
 if(N0.style==='cath'){sbCathFace(b,k,Wp,h,t,sd);return;}
 if(N0.style==='favela'){sbFavela(b,k,Wp,h,t,sd,fl,fh);if(V==='A')sbDamage(b,k,Wp,h,sd);return;}
 if(N0.style==='ware'){sbWare(b,k,Wp,h,t,sd,fl,fh);if(V==='A')sbDamage(b,k,Wp,h,sd);for(const q of N0.signs||[])if(q.k===k)sbSign(q,t);return;}
 if(N0.style){if(N0.style==='capsule'||N0.style==='mall'||N0.style==='office'||N0.style==='data')sbMidFace(b,k,Wp,h,t,sd,fl,fh);else sbTowerFace(b,k,Wp,h,t,sd,fl,fh);if(V==='A'&&N0.dmg!==0)sbDamage(b,k,Wp,h,sd);for(const q of N0.signs||[])if(q.k===k)sbSign(q,t);for(const q of N0.scr||[])if(q.k===k&&(!q.opt||q.opt===SBL.pc))sbScreen(q,t,sd);return;}
 const shop=N0.shop&&N0.shop[k],cw=Math.max(26,(N0.cw||14)*2),WW=15,f0=shop?1:0,gut=V==='A'&&N0.gut?N0.gut:0;
 for(let f=f0;f<fl;f++){const y0=-6-f*fh-fh*.8,wh=fh*.52;if(y0+wh<-h+2)break;if(y0<-h+3)continue;for(let u=8;u+WW<Wp-4;u+=cw){const r=hash(sd,f*97+u,5),lit=(N0.lit||.3)*(V==='B'?.35:1);let c=null;if(r<lit){const q=hash(sd,f*97+u,6);c=N0.warm?(q<.7?'#ffcf80':'#d8a060'):q<.32?'#55e6ff':q<.6?'#ff58d6':q<.85?'#9b74ff':'#ffb47c';}
  const dmg=V==='A'?hash(sd,f*97+u,13)*(N0.dmg===0?9:N0.ruin?.42:1):9;if(dmg<.12||(gut&&f>=gut)){ctx.fillStyle='#120e0c';ctx.fillRect(u-1,y0-1,WW+2,wh+2);if(gut&&f>=gut){ctx.fillStyle='#030205';ctx.fillRect(u-1,y0-1,WW+2,wh+2);const g=ctx.createLinearGradient(0,y0,0,y0-fh*.6);g.addColorStop(0,'rgba(0,0,0,.7)');g.addColorStop(1,'rgba(0,0,0,0)');ctx.fillStyle=g;ctx.fillRect(u-3,y0-fh*.6,WW+6,fh*.6);continue;}ctx.fillStyle='#6e5638';for(let p=0;p<3;p++){ctx.save();ctx.translate(u+WW/2,y0+wh*(.2+p*.3));ctx.rotate((hash(sd,u,p)-.5)*.5);ctx.fillRect(-WW*.6,-1.6,WW*1.2,3.2);ctx.restore();}continue;}if(dmg<.225){ctx.fillStyle='#050408';ctx.fillRect(u,y0,WW,wh);ctx.strokeStyle='rgba(200,220,255,.45)';ctx.lineWidth=.7;ctx.beginPath();ctx.moveTo(u,y0);ctx.lineTo(u+5,y0+wh*.4);ctx.lineTo(u+2,y0+wh*.7);ctx.moveTo(u+WW,y0+2);ctx.lineTo(u+WW-5,y0+wh*.3);ctx.stroke();ctx.fillStyle='rgba(0,0,0,.4)';ctx.beginPath();ctx.ellipse(u+4.5,y0-4,7,8,0,0,7);ctx.fill();continue;}ctx.fillStyle=c||'#0f0d16';ctx.fillRect(u,y0,WW,wh);if(c){ctx.fillStyle='rgba(0,0,0,.35)';for(let s=3;s<wh;s+=4)ctx.fillRect(u,y0+s,WW,1);ctx.fillRect(u+WW/2-.5,y0,1,wh);if(hash(sd,f*97+u,11)<.3){ctx.fillStyle='rgba(10,8,20,.85)';ctx.fillRect(u+2+hash(sd,u,12)*7,y0+wh*.35,4,wh*.65);}}else{ctx.fillStyle='rgba(120,140,200,.10)';ctx.fillRect(u,y0,4,wh);ctx.fillStyle='rgba(0,0,0,.3)';ctx.fillRect(u+WW/2-.5,y0,1,wh);}ctx.fillStyle='rgba(0,0,0,.5)';ctx.fillRect(u-1,y0+wh,WW+2,2);}}
 if(shop){const y0=-6-fh*.86,gh=fh*.8,c=NC[shop.c]||shop.c;if(shop.shut){ctx.fillStyle='#24222c';ctx.fillRect(shop.u,y0,shop.w,gh);ctx.fillStyle='rgba(0,0,0,.35)';for(let v=2;v<gh;v+=3)ctx.fillRect(shop.u,y0+v,shop.w,1);ctx.save();ctx.globalAlpha=.55;ctx.fillStyle=c;ctx.font='bold 9px Verdana';ctx.fillText(shop.tag||'',shop.u+4,y0+gh*.6);ctx.restore();}
  else{const g=ctx.createLinearGradient(0,y0,0,y0+gh);g.addColorStop(0,'rgba('+sbRGB(c)+',.85)');g.addColorStop(1,'rgba('+sbRGB(c)+',.35)');ctx.fillStyle=g;ctx.fillRect(shop.u,y0,shop.w,gh);ctx.fillStyle='rgba(10,8,18,.55)';for(let u=shop.u+2;u<shop.u+shop.w;u+=13)ctx.fillRect(u,y0,2,gh);ctx.fillRect(shop.u,y0+gh*.62,shop.w,2);
   for(let i=0;i<3;i++){const x=shop.u+8+hash(sd,i,20)*(shop.w-16);ctx.fillStyle='rgba(8,6,14,.8)';ctx.fillRect(x,y0+gh*.35,5,gh*.65);ctx.beginPath();ctx.arc(x+2.5,y0+gh*.3,3,0,7);ctx.fill();}}
  ctx.fillStyle='#0c0a12';ctx.fillRect(shop.u-2,y0-3,shop.w+4,3);}
 sbExtras(b,k,Wp,h,t,sd,fl,fh);sbHouseBits(b,k,Wp,h,t,sd,fl,fh);
 if(V==='A'&&N0.dmg!==0)sbDamage(b,k,Wp,h,sd);
 for(const s of N0.signs||[])if(s.k===k)sbSign(s,t);
 for(const s of N0.scr||[])if(s.k===k&&(!s.opt||s.opt===SBL.pc))sbScreen(s,t,sd);
 if(N0.trim){const c=NC[N0.trim];ctx.save();ctx.shadowColor=c;ctx.shadowBlur=8;ctx.fillStyle=c;ctx.fillRect(0,-h,2,h-4);ctx.fillRect(Wp-2,-h,2,h-4);ctx.restore();}
 if(b.cutTop){ctx.save();ctx.shadowColor='#3ff2ff';ctx.shadowBlur=6;ctx.fillStyle='rgba(63,242,255,.8)';ctx.fillRect(0,-h,Wp,1.5);ctx.restore();}}
function sbDamage(b,k,Wp,h,sd){
 for(let j=0;j<Math.max(1,Wp/60);j++){if(hash(sd,j,61)>.45)continue;const x=hash(sd,j,62)*Wp,y=-14-hash(sd,j,63)*(h-30);ctx.save();ctx.translate(x,y);ctx.scale(1,1.8);const g=ctx.createRadialGradient(0,-12,0,0,-12,30);g.addColorStop(0,'rgba(0,0,0,.75)');g.addColorStop(.6,'rgba(10,6,4,.35)');g.addColorStop(1,'rgba(0,0,0,0)');ctx.fillStyle=g;ctx.fillRect(-32,-44,64,48);ctx.restore();}
 ctx.strokeStyle='rgba(0,0,0,.55)';ctx.lineWidth=1;for(let j=0;j<Wp/50;j++){if(hash(sd,j,64)>.45)continue;let x=hash(sd,j,65)*Wp,y=-hash(sd,j,66)*h*.8-6;ctx.beginPath();ctx.moveTo(x,y);for(let i=0;i<6;i++){x+=(hash(sd,j*9+i,67)-.5)*12;y-=4+hash(sd,j*9+i,68)*8;ctx.lineTo(x,y);}ctx.stroke();}
 if(hash(b.id,4,69)<.41&&h>70){const right=hash(b.id,5,69)<.5,dw=Wp*(.18+hash(b.id,6,69)*.22),dh=Math.min(h*.45,40+hash(b.id,7,69)*70),x0=right?Wp-dw:0,P=[];P.push([right?Wp+1:-1,-h-1]);P.push([right?Wp+1:-1,-h+dh]);
  for(let i=1;i<8;i++){const f=i/8,xx=right?Wp-dw*f:dw*f,yy=-h+dh*(1-f)+(hash(b.id,i,70)-.5)*12;P.push([xx,yy]);}P.push([right?x0:dw,-h-1]);
  ctx.save();ctx.beginPath();ctx.moveTo(P[0][0],P[0][1]);for(const p of P)ctx.lineTo(p[0],p[1]);ctx.closePath();ctx.fillStyle='#0a0812';ctx.fill();ctx.clip();
  const fh=((b.h0||h)-6)/b.floors;ctx.fillStyle='#3a3640';for(let v=-6-fh;v>-h;v-=fh)ctx.fillRect(x0-2,v,dw+4,3);ctx.strokeStyle='#5a4a3a';ctx.lineWidth=.8;ctx.beginPath();for(let i=0;i<6;i++){const xx=x0+hash(b.id,i,71)*dw;ctx.moveTo(xx,-h+dh*.2);ctx.lineTo(xx+(hash(b.id,i,72)-.5)*6,-h-6);}ctx.stroke();ctx.restore();
  ctx.strokeStyle='rgba(90,80,100,.8)';ctx.lineWidth=1.2;ctx.beginPath();ctx.moveTo(P[1][0],P[1][1]);for(const p of P.slice(2,-1))ctx.lineTo(p[0],p[1]);ctx.stroke();}}
function sbSign(s,t){const c=NC[s.c]||s.c,on=sbOn(s,t),x=s.u,y=-s.z-s.h;
 ctx.fillStyle='#0b0911';ctx.fillRect(x,y,s.w,s.h);ctx.strokeStyle='#2a2634';ctx.lineWidth=1;ctx.strokeRect(x+.5,y+.5,s.w-1,s.h-1);
 ctx.save();if(on){ctx.shadowColor=c;ctx.shadowBlur=10;}ctx.strokeStyle=on?c:'rgba('+sbRGB(c)+',.22)';ctx.lineWidth=1.6;ctx.strokeRect(x+2.5,y+2.5,s.w-5,s.h-5);
 ctx.fillStyle=on?'#fff':'rgba('+sbRGB(c)+',.25)';if(on){ctx.shadowBlur=12;}
 if(s.vert){const n=s.t.length,fs=Math.min(s.w-6,(s.h-8)/n*.95);ctx.font='bold '+fs.toFixed(1)+'px Verdana';ctx.textAlign='center';for(let i=0;i<n;i++)ctx.fillText(s.t[i],x+s.w/2,y+6+fs*(i+.9)*1.02);}
 else{const fs=Math.min(s.h-7,s.w/(s.t.length*.68));ctx.font='bold '+fs.toFixed(1)+'px Verdana';ctx.textAlign='center';ctx.fillText(s.t,x+s.w/2,y+s.h/2+fs*.36);}
 if(on&&s.c2){ctx.fillStyle=NC[s.c2];ctx.shadowColor=NC[s.c2];ctx.fillRect(x+4,y+s.h-5,s.w-8,1.5);}
 ctx.restore();ctx.textAlign='left';}
function sbScreen(s,t,sd){const x=s.u,y=-s.z-s.h,w=s.w,h=s.h;ctx.fillStyle='#07060c';ctx.fillRect(x-2,y-2,w+4,h+4);ctx.save();ctx.beginPath();ctx.rect(x,y,w,h);ctx.clip();
 const on=!s.boff;if(!on){ctx.fillStyle='#0d0c14';ctx.fillRect(x,y,w,h);ctx.fillStyle='rgba(120,130,170,.08)';ctx.fillRect(x,y,w*.4,h);ctx.restore();return;}
 const ph=t*.25+sd;
 if(s.kind==='ad'){const g=ctx.createLinearGradient(x,y,x+w,y+h);g.addColorStop(0,'#2a0a4a');g.addColorStop(.5+.3*Math.sin(ph),'#c02aa0');g.addColorStop(1,'#1a2a7a');ctx.fillStyle=g;ctx.fillRect(x,y,w,h);
  const cx=x+w*.32,cy=y+h*.5,r=Math.min(w,h)*.28;ctx.strokeStyle='#ffe0fa';ctx.lineWidth=2;ctx.beginPath();ctx.arc(cx,cy,r,0,7);ctx.stroke();ctx.beginPath();ctx.arc(cx,cy,r*.55,ph*2,ph*2+4.2);ctx.stroke();
  ctx.fillStyle='#fff';ctx.font='bold '+(h*.2).toFixed(1)+'px Verdana';ctx.fillText(s.t||'NOVA',x+w*.56,y+h*.46);ctx.font=(h*.1).toFixed(1)+'px Verdana';ctx.fillStyle='rgba(255,230,250,.8)';ctx.fillText(s.t2||'FEEL NOTHING',x+w*.56,y+h*.64);}
 else if(s.kind==='glyph'){ctx.fillStyle='#03141a';ctx.fillRect(x,y,w,h);for(let c=0;c<w/6;c++){const sp=.6+hash(sd,c,3)*1.4,off=(t*sp*18+hash(sd,c,4)*h)%h;for(let r=0;r<h/7;r++){const yy=y+((r*7+off)%h),a=1-((r*7+off)%h)/h;if(hash(c,r,sd)<.55){ctx.fillStyle='rgba(60,240,255,'+(a*.9).toFixed(3)+')';ctx.fillRect(x+c*6+1,yy,4,4);}}}}
 else{const g=ctx.createLinearGradient(x,y,x,y+h);g.addColorStop(0,'#08203a');g.addColorStop(1,'#3a0838');ctx.fillStyle=g;ctx.fillRect(x,y,w,h);ctx.fillStyle='rgba(255,90,210,.9)';const bw=w/12;for(let i=0;i<12;i++){const v=.25+.7*Math.abs(Math.sin(t*2.1+i*.7+sd));ctx.fillRect(x+i*bw+1,y+h-v*h*.8,bw-2,v*h*.8);}ctx.fillStyle='#fff';ctx.font='bold '+(h*.16).toFixed(1)+'px Verdana';ctx.fillText(s.t||'LIVE',x+4,y+h*.2);}
 ctx.fillStyle='rgba(0,0,0,.28)';for(let v=0;v<h;v+=2)ctx.fillRect(x,y+v,w,1);
 if(Math.sin(t*1.3+sd)>.96){const gy=y+hash(Math.floor(t*20),sd,5)*h;ctx.fillStyle='rgba(255,255,255,.35)';ctx.fillRect(x,gy,w,2);}
 ctx.restore();}
function sbLights(b){const N0=b.neon,add=(s,c,z,hh,w)=>{const S=b.sd[s.k],L=S.L*32,f=(s.u+w/2)/L,x=S.a[0]+(S.b[0]-S.a[0])*f+S.n[0]*.25,y=S.a[1]+(S.b[1]-S.a[1])*f+S.n[1]*.25;SBL.L.push({x,y,z:z+hh/2,r:Math.min(90,Math.max(w,hh)*.75+22),c,s,n:S.n,w});};
 for(const s of N0.signs||[])add(s,NC[s.c]||s.c,s.z,s.h,s.w);for(const s of N0.scr||[])add(s,s.kind==='glyph'?NC.cyan:NC.pink,s.z,s.h,s.w);
 for(const k in N0.shop||{}){const sh=N0.shop[k];if(sh.shut)continue;const fh=(b.h-6)/b.floors;add({k,u:sh.u},NC[sh.c]||sh.c,6+fh*.06,fh*.8,sh.w);}}
const SB_FH=56;   // floor height, so one floor is a little taller than a person
function sbB(x1,y1,x2,y2,h,floors,neon,o){if(floors>=2&&!(o&&o.keepH))h=floors*SB_FH+6;const b=bld(Object.assign({x1,y1,x2,y2,h,floors,wall:'#2c2a33',roof:'#18161e',neon,noAC:1,noTag:1,name:'Building',ex:'A building in Sable City.'},o||{}));b.roof0=b.roof;if(h>150)b.h0=h;sbLights(b);return b;}
function sbCut(o){if(!SBL.cut){o.h=o.h0;o.cutTop=0;o.roof=o.roof0;return;}const dx=Math.max(o.x1-player.x,0,player.x-(o.x2+1)),dy=Math.max(o.y1-player.y,0,player.y-(o.y2+1)),d=Math.hypot(dx,dy);if(d<SBL.cutR&&o.h0>SBL.cutH){o.h=SBL.cutH;o.cutTop=1;o.roof='#100d18';}else{o.h=o.h0;o.cutTop=0;o.roof=o.roof0;}}
function sbProp(o,t){{const r=sbSubProp(o,t)||sbDockProp(o,t)||sbPlazaProp(o,t)||sbAlleyProp(o,t)||sbWaterProp(o,t)||sbPeopleProp(o,t)||sbZoneProp(o,t);if(r)return r;}const x=o.x1,y=o.y1,c=iso(x+.5,y+.5);
 if(o.type==='holo'){drawBox(x+.3,y+.3,x+.7,y+.7,0,7,['#1c1a24','#2a2834','#14121a']);const on=!o.boff,base=P3(x+.5,y+.5,8),top=P3(x+.5,y+.5,o.z||74),fl=.75+.25*Math.sin(t*31)*Math.sin(t*5);if(!on)return[c[0]-14,c[1]-20,28,24];
  ctx.save();ctx.globalCompositeOperation='lighter';const col=o.c||'63,242,255';const g=ctx.createLinearGradient(base[0],base[1],top[0],top[1]);g.addColorStop(0,'rgba('+col+',.5)');g.addColorStop(1,'rgba('+col+',0)');ctx.fillStyle=g;ctx.beginPath();ctx.moveTo(base[0]-2,base[1]);ctx.lineTo(top[0]-22,top[1]);ctx.lineTo(top[0]+22,top[1]);ctx.lineTo(base[0]+2,base[1]);ctx.fill();
  const R=20,a0=t*.9,pts=[];for(let i=0;i<4;i++){const a=a0+i*Math.PI/2;pts.push([top[0]+Math.cos(a)*R,top[1]+Math.sin(a)*R*.35]);}const T=[top[0],top[1]-30],Bt=[top[0],top[1]+26];
  const gl=Math.sin(t*2.3)>.9?(hash(Math.floor(t*30),1,2)-.5)*8:0;ctx.translate(gl,0);
  for(let i=0;i<4;i++){const p=pts[i],q=pts[(i+1)%4];const vis=(Math.sin(a0+i*Math.PI/2+Math.PI/4))>0;ctx.fillStyle='rgba('+col+','+((vis?.22:.08)*fl).toFixed(3)+')';ctx.strokeStyle='rgba('+col+','+(.85*fl).toFixed(3)+')';ctx.lineWidth=1;for(const A of[T,Bt]){ctx.beginPath();ctx.moveTo(p[0],p[1]);ctx.lineTo(q[0],q[1]);ctx.lineTo(A[0],A[1]);ctx.closePath();ctx.fill();ctx.stroke();}}
  ctx.strokeStyle='rgba(255,90,215,'+(.7*fl).toFixed(3)+')';ctx.beginPath();ctx.ellipse(top[0],top[1],34,9,Math.sin(t*.5)*.2,0,7);ctx.stroke();
  ctx.fillStyle='rgba('+col+','+(.9*fl).toFixed(3)+')';ctx.font='bold 10px Verdana';ctx.textAlign='center';ctx.fillText(o.t||'SABLE',top[0],top[1]-40);ctx.textAlign='left';
  ctx.fillStyle='rgba(0,0,0,.25)';for(let v=-44;v<34;v+=3)ctx.fillRect(top[0]-40,top[1]+v,80,1);ctx.restore();return[top[0]-30,top[1]-50,60,90];}
 if(o.type==='svent'){ell(c[0],c[1],12,6,'#16141c');ctx.strokeStyle='#3a3644';ctx.beginPath();for(let i=-8;i<=8;i+=4){ctx.moveTo(c[0]+i,c[1]-5+Math.abs(i)*.2);ctx.lineTo(c[0]+i,c[1]+5-Math.abs(i)*.2);}ctx.stroke();
  for(let k=0;k<7;k++){const ph=(t*.35+k/7)%1,p=[c[0]+Math.sin(t*.8+k*2)*6*ph+ph*10,c[1]-ph*70];ctx.fillStyle='rgba(200,180,235,'+(.16*(1-ph)*Math.min(1,ph*5)).toFixed(3)+')';ctx.beginPath();ctx.arc(p[0],p[1],6+ph*20,0,7);ctx.fill();}return[c[0]-12,c[1]-8,24,14];}
 if(o.type==='sbrub'){const x2=o.x2+1,y2=o.y2+1;for(let k=0;k<22;k++){const bx=x+.05+hash(o.id,k,1)*(x2-x-.5),by=y+.05+hash(o.id,k,2)*(y2-y-.5),w=.15+hash(o.id,k,3)*.4,d=.15+hash(o.id,k,4)*.4,zz=hash(o.id,k,5)<.3?5:0;const c=['#2e2b34','#3a3640','#26232c','#3e342c'][k%4];drawBox(bx,by,bx+w,by+d,zz,3+hash(o.id,k,6)*7,[shade(c,8),c,shade(c,-12)]);}ctx.strokeStyle='#7a5a40';ctx.lineWidth=1;ctx.beginPath();for(let k=0;k<5;k++){const p=P3(x+.3+hash(o.id,k,7)*(x2-x-.6),y+.3+hash(o.id,k,8)*(y2-y-.6),6);ctx.moveTo(p[0],p[1]);ctx.lineTo(p[0]+(hash(o.id,k,9)-.5)*14,p[1]-8-hash(o.id,k,10)*10);}ctx.stroke();return[c[0]-30,c[1]-20,60,30];}
 if(o.type==='sbcar'){const col=o.col||'#2a3040';drawBox(x+.1,y+.05,x+1.9,y+.95,0,14,[shade(col,10),col,shade(col,-14)]);drawBox(x+.5,y+.15,x+1.5,y+.85,14,10,['#101828','#18223a','#0c1220']);const tl=P3(x+1.95,y+.25,9),tr=P3(x+1.95,y+.75,9);circ(tl[0],tl[1],1.8,'#ff3f66');circ(tr[0],tr[1],1.8,'#ff3f66');return[c[0]-30,c[1]-26,60,34];}
 if(o.type==='sblamp'){const b0=P3(x+.5,y+.5,0),tp=P3(x+.5,y+.5,70);line(b0,tp,'#1a1820',3);line(tp,[tp[0]-12,tp[1]+4],'#1a1820',2);if(o.c==='off'){ctx.fillStyle='#2a2830';ctx.fillRect(tp[0]-16,tp[1]+3,9,2.5);return[tp[0]-16,tp[1],20,70];}ctx.save();ctx.shadowColor=NC[o.c||'cyan'];ctx.shadowBlur=10;ctx.fillStyle=NC[o.c||'cyan'];ctx.fillRect(tp[0]-16,tp[1]+3,9,2.5);ctx.restore();return[tp[0]-16,tp[1],20,70];}
 return[c[0]-10,c[1]-10,20,20];}
function sbAddLamp(x,y,c){const o=prop('sblamp',x,y,{sbp:1,block:false,name:'Streetlight',ex:'A streetlight with a strip of cold light.',c});SBL.L.push({x:x+.1,y:y+.6,z:64,r:60,c:NC[c||'cyan'],s:{},lamp:1});}
function sableLook(){SBL.LL=null;const oo=OFS;OFS=[0,0];tile.fill(VOID);block.fill(1);bmask.fill(0);objs.length=0;SBL.L=[];SBL.P=[];
 fillT(0,0,44,36,LOT);fillT(0,18,44,21,ROAD);fillT(0,15,44,17,SIDE);fillT(0,22,44,23,SIDE);fillT(24,0,27,36,ROAD);fillT(21,0,23,14,SIDE);fillT(28,0,29,14,SIDE);fillT(21,24,23,36,SIDE);fillT(28,24,29,36,SIDE);fillT(24,18,27,21,ROAD);
 for(let y=0;y<=36;y++)for(let x=0;x<=44;x++)block[y*N+XO+x]=0;
 const S=(k,u,z,w,h,c,t,o)=>Object.assign({k,u,z,w,h,c,t},o||{}),SC2=(k,u,z,w,h,kind,o)=>Object.assign({k,u,z,w,h,kind},o||{});
 // north side of the main street (faces S), west of the cross street
 sbB(2,1,9,6,540,30,{lit:.3,cw:11,trim:'purple',scr:[SC2('S',40,300,170,120,'ad',{t:'NOVA',t2:'FEEL NOTHING'})],signs:[S('S',18,430,22,90,'pink','HOTEL',{vert:1})]});
 sbB(12,0,19,5,440,24,{lit:.25,cw:12,trim:'cyan',scr:[SC2('S',30,260,90,130,'glyph',{boff:1})],signs:[S('S',150,330,70,20,'cyan','VOLTEX',{bfl:1})]});
 sbB(0,8,4,14,150,5,{lit:.35,shop:{S:{u:10,w:120,c:'amber',shut:1,tag:'NO SIGNAL'}},signs:[S('S',8,70,26,70,'pink','BAR',{vert:1,boff:1}),S('S',60,96,70,18,'purple','ROOMS 24H',{fl:1})]});
 sbB(5,10,9,14,100,3,{lit:.45,shop:{S:{u:12,w:130,c:'pink'}},signs:[S('S',22,66,110,22,'pink','NOODLES',{c2:'cyan',boff:1})]});
 sbB(11,7,15,14,190,6,{lit:.3,gut:5,shop:{S:{u:8,w:70,c:'cyan'},E:{u:120,w:90,c:'purple',shut:1,tag:'CLOSED'}},signs:[S('S',90,40,58,24,'cyan','CLINIC',{bfl:1}),S('S',104,110,24,72,'purple','DOC',{vert:1})],scr:[SC2('E',40,90,110,60,'eq',{t:'LIVE'})]});
 sbB(16,9,20,14,120,4,{lit:.4,shop:{S:{u:14,w:120,c:'purple'},E:{u:20,w:150,c:'cyan'}},signs:[S('S',30,82,100,22,'purple','LUCKY 8',{c2:'pink',bfl:1}),S('E',40,60,90,20,'cyan','PAWN',{}),S('E',160,40,26,60,'red','24H',{vert:1,fl:1})]});
 // north side east of the cross street
 sbB(30,9,34,14,130,4,{lit:.35,shop:{S:{u:20,w:110,c:'red',shut:1,tag:'SABLE 4 LIFE'}},signs:[S('S',30,80,90,20,'red','LIQUOR',{boff:1})]});
 sbB(36,5,40,14,230,8,{lit:.3,gut:7,shop:{S:{u:16,w:120,c:'cyan'}},signs:[S('S',12,120,26,100,'cyan','KARAOKE',{vert:1}),S('S',50,60,80,22,'pink','ARCADE',{bfl:1})],scr:[SC2('S',60,150,80,60,'eq',{t:'TONIGHT'})]});
 sbB(41,10,44,14,90,3,{lit:.4,shop:{S:{u:10,w:100,c:'amber'}},signs:[S('S',14,62,90,18,'amber','REPAIRS',{})]});
 sbB(33,0,40,3,620,34,{lit:.28,cw:10,trim:'pink',scr:[SC2('S',30,380,180,110,'ad',{t:'KAIZEN',t2:'BUY TOMORROW'})]});
 // south side
 sbB(0,25,7,33,70,2,{lit:.3,gut:1});sbB(9,25,20,31,80,2,{lit:.35,shop:{E:{u:30,w:120,c:'pink'}},signs:[S('E',50,52,100,18,'pink','MOTEL',{fl:1})]});
 const T4=sbB(31,25,37,31,480,26,{lit:.28,cw:11,trim:'cyan',scr:[SC2('S',40,220,110,90,'ad',{t:'NOVA',t2:'ALWAYS ON'})]});
 // street props
 prop('holo',22,16,{sbp:1,block:false,name:'Hologram',ex:'A projector bolted to the sidewalk. It sells something nobody can afford.',z:78,t:'SABLE'});SBL.L.push({x:22.5,y:16.5,z:70,r:70,c:NC.cyan,s:{},holo:1});
 prop('holo',29,24,{sbp:1,block:false,name:'Hologram',ex:'A cracked projector, still running.',z:70,t:'OPEN',c:'255,80,215',boff:1});SBL.L.push({x:29.5,y:24.5,z:64,r:60,c:NC.pink,s:{boff:1},holo:1});
 prop('svent',14,19,{sbp:1,block:false,name:'Steam vent',ex:'Steam from somewhere under the street.'});prop('svent',26,27,{sbp:1,block:false,name:'Steam vent',ex:'Steam from somewhere under the street.'});
 prop('sbcar',4,20,{sbp:1,x2:5,name:'Parked car',ex:'A car with its plates pulled off.',col:'#2c2440'});prop('sbcar',33,21,{sbp:1,x2:34,name:'Parked car',ex:'Somebody lives in this one.',col:'#1e3038'});
 for(const[x,y,c]of[[6,15,'cyan'],[18,15,'pink'],[31,15,'cyan'],[42,15,'purple'],[10,23,'pink'],[39,23,'cyan'],[21,26,'purple'],[28,8,'cyan']])sbAddLamp(x,y,c);
 prop('trash',13,15,{});prop('sbrub',11,15,{sbp:1,x2:12,name:'Rubble',ex:'Chunks of the building above. Nobody has come to clear it.'});prop('sbrub',8,24,{sbp:1,y2:25,block:false,name:'Rubble',ex:'Part of the wall came down here.'});prop('dumpster',10,14,{name:'Dumpster',ex:'A dumpster.'});prop('trash',35,15,{});
 for(let i=0;i<11;i++){const x=hash(i,1,77)*44,y=15+hash(i,2,77)*9;SBL.P.push([x,y,.5+hash(i,3,77)*1.2,.25+hash(i,4,77)*.5]);}
 for(let i=0;i<3;i++){const x=24+hash(i,5,77)*4,y=hash(i,6,77)*36;SBL.P.push([x,y,.6+hash(i,7,77),.3+hash(i,8,77)*.4]);}
 SBL.cab=[[9.9,14.9,92,9.9,23,70],[15.9,14.9,150,21,25.1,78],[4.9,14.9,120,0,25,62],[30,14.9,110,24,14.9,140],[36,14.9,170,31,25,200]];
 computeTcol();for(let y=0;y<=36;y++)for(let x=0;x<=44;x++){const i=y*N+XO+x,ty=tile[i],j=hash(x,y,5)*6;tcol[i]=ty===ROAD?'rgb('+(26+j|0)+','+(26+j|0)+','+(36+j|0)+')':ty===SIDE?'rgb('+(48+j|0)+','+(46+j|0)+','+(58+j|0)+')':'rgb('+(34+j|0)+','+(32+j|0)+','+(40+j|0)+')';}
 SC.sablelook={tile:tile.slice(),block:block.slice(),bmask:bmask.slice(),objs:objs.slice(),tcol:tcol.slice(),wn:[],ww:[],wy:14};SBL.LL=SBL.L.slice();SBL.LP=SBL.P.slice();SBL.LC=SBL.cab.slice();OFS=oo;}
function sableGround(t){const lt=SBL.L;if(scene==='sablecity'&&SBL.ABOX){const[a,b,c,d]=SBL.ABOX;poly(quad(a,b,c+1,d+1),'rgba(4,4,12,.28)');}sbWater(t);sbCathGround(t);ctx.save();
 for(const[x,y,r,a]of SBL.P){const c=iso(x,y);ctx.save();ctx.translate(c[0],c[1]);ctx.scale(1,KH*.5);ctx.fillStyle='rgba(14,16,34,'+(a+.2).toFixed(3)+')';ctx.beginPath();ctx.ellipse(0,0,r*26,r*22,hash(x|0,y|0,3),0,7);ctx.fill();ctx.restore();}
 ctx.globalCompositeOperation='lighter';
 for(const L of lt){if(L.s&&L.s.k&&!faceK(L.n[0],L.n[1]).vis)continue;if(L.s&&L.s.u!=null&&L.s.t&&!sbOn(L.s,t))continue;if(L.holo&&L.s.boff)continue;
  const m=P3(L.x+(L.n?L.n[0]*.6:0),L.y+(L.n?L.n[1]*.6:0),-L.z),w=Math.max(6,Math.min(40,(L.w||30)*.35)),hh=Math.min(160,L.z*KH*1.2),rgb=sbRGB(L.c);
  const g=ctx.createLinearGradient(m[0],m[1]-hh*.5,m[0],m[1]+hh*.5);g.addColorStop(0,'rgba('+rgb+',0)');g.addColorStop(.35,'rgba('+rgb+',.34)');g.addColorStop(.6,'rgba('+rgb+',.22)');g.addColorStop(1,'rgba('+rgb+',0)');ctx.fillStyle=g;
  for(let i=0;i<5;i++){const ox=(hash(i,L.x*7|0,L.y*7|0)-.5)*w,ww=1.5+hash(i,3,L.z|0)*3,sh=Math.sin(t*1.7+i*2+L.x)*1.5;ctx.fillRect(m[0]+ox+sh-ww/2,m[1]-hh*.5,ww,hh);}
  ctx.fillRect(m[0]-w*.3,m[1]-hh*.35,w*.6,hh*.7);}
 ctx.restore();}
function drawSableNight(t){const w=cv.width,h=cv.height;if(nightCv.width!==w||nightCv.height!==h){nightCv.width=w;nightCv.height=h;}const lc=nightCv.getContext('2d'),T=ctx.getTransform(),A=.4;
 lc.setTransform(1,0,0,1,0,0);lc.globalCompositeOperation='source-over';lc.clearRect(0,0,w,h);lc.fillStyle='rgba(8,14,40,'+(scene.slice(0,10)==='sablealley'?.52:A)+')';lc.fillRect(0,0,w,h);lc.setTransform(T);
 lc.globalCompositeOperation='destination-out';const hole=(p,r,a)=>{const gg=lc.createRadialGradient(p[0],p[1],0,p[0],p[1],r);gg.addColorStop(0,'rgba(0,0,0,'+a.toFixed(3)+')');gg.addColorStop(1,'rgba(0,0,0,0)');lc.fillStyle=gg;lc.beginPath();lc.arc(p[0],p[1],r,0,7);lc.fill();};
 const vis=[];for(const L of SBL.L){if(L.off)continue;if(L.s&&L.s.k&&!faceK(L.n[0],L.n[1]).vis)continue;if(L.s&&L.s.t&&L.s.u!=null&&!sbOn(L.s,t))continue;if(L.s&&L.s.kind&&L.s.boff)continue;if(L.holo&&L.s.boff)continue;vis.push(L);const p=P3(L.x,L.y,L.z);hole(p,L.r*1.1,.92);hole(P3(L.x,L.y,0),L.r*.9,.35);}
 hole(P3(player.x,player.y,26),56,.5);
 lc.globalCompositeOperation='source-over';ctx.save();ctx.setTransform(1,0,0,1,0,0);ctx.drawImage(nightCv,0,0);ctx.globalCompositeOperation='lighter';ctx.fillStyle='rgba(50,80,160,.12)';ctx.fillRect(0,0,w,h);ctx.restore();
 ctx.save();ctx.globalCompositeOperation='lighter';for(const L of vis){const p=P3(L.x,L.y,L.z),rgb=sbRGB(L.c),gg=ctx.createRadialGradient(p[0],p[1],0,p[0],p[1],L.r*1.3);gg.addColorStop(0,'rgba('+rgb+',.32)');gg.addColorStop(.4,'rgba('+rgb+',.12)');gg.addColorStop(1,'rgba('+rgb+',0)');ctx.fillStyle=gg;ctx.beginPath();ctx.arc(p[0],p[1],L.r*1.3,0,7);ctx.fill();
  const q=P3(L.x+(L.n?L.n[0]*1.2:0),L.y+(L.n?L.n[1]*1.2:0),0);ctx.save();ctx.translate(q[0],q[1]);ctx.scale(1,KH*.55);const g2=ctx.createRadialGradient(0,0,0,0,0,L.r*1.4);g2.addColorStop(0,'rgba('+rgb+',.16)');g2.addColorStop(1,'rgba('+rgb+',0)');ctx.fillStyle=g2;ctx.beginPath();ctx.arc(0,0,L.r*1.4,0,7);ctx.fill();ctx.restore();}
 ctx.restore();
 ctx.strokeStyle='#05040a';ctx.lineWidth=1.3;for(const[x1,y1,z1,x2,y2,z2]of SBL.cab){const a=P3(x1,y1,z1),b=P3(x2,y2,z2),m=[(a[0]+b[0])/2,(a[1]+b[1])/2+26];ctx.beginPath();ctx.moveTo(a[0],a[1]);ctx.quadraticCurveTo(m[0],m[1],b[0],b[1]);ctx.stroke();}
 ctx.save();ctx.setTransform(1,0,0,1,0,0);const sky=ctx.createLinearGradient(0,0,0,h*.45);sky.addColorStop(0,'rgba(40,50,110,.22)');sky.addColorStop(1,'rgba(0,0,0,0)');ctx.fillStyle=sky;ctx.fillRect(0,0,w,h*.45);
 const vg=ctx.createRadialGradient(w/2,h/2,Math.min(w,h)*.35,w/2,h/2,Math.max(w,h)*.75);vg.addColorStop(0,'rgba(0,0,0,0)');vg.addColorStop(1,'rgba(0,0,0,.3)');ctx.fillStyle=vg;ctx.fillRect(0,0,w,h);ctx.restore();}
addEventListener('keydown',e=>{if(scene.slice(0,5)!=='sable')return;if(e.key==='1')SBL.v='A';else if(e.key==='2')SBL.v='B';else if(e.key==='c'||e.key==='C')SBL.cut=!SBL.cut;else return;chat('Look '+SBL.v+', tall buildings: '+(SBL.cut?'cut off near you':'fade when in front of you')+'.','w');});

function sbUI(){if(document.getElementById('sbui'))return;const d=document.createElement('div');d.id='sbui';if(!document.getElementById('sbcutcss')){const st=document.createElement('style');st.id='sbcutcss';st.textContent='body.cut #sbui{display:none!important}';document.head.appendChild(st);}d.style.cssText='position:fixed;left:50%;top:8px;transform:translateX(-50%);z-index:70;display:flex;flex-wrap:wrap;justify-content:center;max-width:92vw;gap:6px;background:rgba(20,16,30,.85);border:1px solid #6a5a48;border-radius:6px;padding:6px';
 const B=[['CITY',()=>sbGo(4,40,'sablecity'),()=>scene==='sablecity'],['Street',()=>sbGo(25,17),()=>scene==='sablelook'],['Towers',()=>sbGo(24,22,'sabletowers'),()=>scene==='sabletowers'],['Middle ring',()=>sbGo(30,23,'sablemid'),()=>scene==='sablemid'],['Suburbs',()=>sbGo(22,24,'sablesub2'),()=>scene==='sablesub2'],['Docks',()=>sbGo(26,22,'sabledock'),()=>scene==='sabledock'],['Cathedral',()=>sbGo(28,44,'sablechurch'),()=>scene==='sablechurch'],['Plaza',()=>sbGo(21,26,'sableplaza'),()=>scene==='sableplaza'],['Back alleys',()=>sbGo(14,7,'sablealley'),()=>scene==='sablealley'],['Waterfront',()=>sbGo(18,22,'sablewater'),()=>scene==='sablewater'],['Visor faces',()=>{const c=document.getElementById('sbsheet');if(c)c.remove();else sbVisorSheet();},()=>!!document.getElementById('sbsheet')],['People sheet',()=>{const c=document.getElementById('sbsheet');if(c)c.remove();else sbPeopleSheet();},()=>!!document.getElementById('sbsheet')]];
 const paint=()=>{for(const[i,b]of[...d.children].entries())b.className='btn'+(B[i][2]()?' on':'');};
 for(const[n,f]of B){const b=document.createElement('button');b.className='btn';b.textContent=n;b.style.minWidth='64px';b.addEventListener('pointerdown',e=>{e.stopPropagation();});b.onclick=e=>{e.stopPropagation();f();paint();};d.appendChild(b);}
 document.body.appendChild(d);paint();}

function sbRoofDmg(b){if(b.house)return;if(SBL.v!=='A'||!b.neon||b.neon.dmg===0||b.cutTop||hash(b.id,8,80)>.375)return;const w=b.x2-b.x1+1,d=b.y2-b.y1+1,cx=b.x1+w*(.3+hash(b.id,9,80)*.4),cy=b.y1+d*(.3+hash(b.id,10,80)*.4),r=Math.min(w,d)*.17,h=b.h,P=[];
 for(let i=0;i<11;i++){const a=i/11*Math.PI*2,f=.55+.45*hash(b.id,i,81);P.push(P3(cx+Math.cos(a)*r*f,cy+Math.sin(a)*r*f,h));}
 poly(P,'#04030a','rgba(90,80,100,.7)');ctx.save();ctx.beginPath();ctx.moveTo(P[0][0],P[0][1]);for(const p of P)ctx.lineTo(p[0],p[1]);ctx.closePath();ctx.clip();
 ctx.strokeStyle='#3a3230';ctx.lineWidth=2;ctx.beginPath();for(let i=-2;i<=2;i++){const a=P3(cx-r,cy+i*r*.35,h-4),c=P3(cx+r,cy+i*r*.35+(hash(b.id,i+3,82)-.5)*.6,h-10-hash(b.id,i+3,83)*16);ctx.moveTo(a[0],a[1]);ctx.lineTo(c[0],c[1]);}ctx.stroke();
 const fl=P3(cx,cy,h-20),gg=ctx.createRadialGradient(fl[0],fl[1],0,fl[0],fl[1],r*16);gg.addColorStop(0,'rgba(255,120,60,.22)');gg.addColorStop(1,'rgba(255,120,60,0)');ctx.fillStyle=gg;ctx.beginPath();ctx.arc(fl[0],fl[1],r*16,0,7);ctx.fill();ctx.restore();
 for(let k=0;k<7;k++){const a=hash(b.id,k,84)*6.28,rr=r*(1.05+hash(b.id,k,85)*.5),q=P3(cx+Math.cos(a)*rr,cy+Math.sin(a)*rr,h);ctx.fillStyle=k%2?'#2a2730':'#36323c';ctx.fillRect(q[0]-3,q[1]-2,5+hash(b.id,k,86)*5,3);}}

/* ---- tower styles (step 3 preview) ---- */
const TWC=['#56e6ff','#ff58d6','#9b74ff','#dfe8ff'];
function sbTowerFace(b,k,Wp,h,t,sd,fl,fh){const st=b.neon.style,lit=b.neon.lit||.3;
 if(st==='glass'){const g=ctx.createLinearGradient(0,-h,Wp*.6,0);g.addColorStop(0,'#24304e');g.addColorStop(.5,'#121a30');g.addColorStop(1,'#1a1e34');ctx.fillStyle=g;ctx.fillRect(0,-h,Wp,h);
  for(let f=0;f<fl;f++){const y=-6-f*fh-fh*.86,hh=fh*.72;if(hash(sd,f,3)<lit*.9){const c=hash(sd,f,4)<.7?'rgba(200,225,255,':'rgba(120,240,255,';const u0=hash(sd,f,5)*Wp*.5,u1=u0+Wp*(.25+hash(sd,f,6)*.6);const gg=ctx.createLinearGradient(u0,0,u1,0);gg.addColorStop(0,c+'0)');gg.addColorStop(.2,c+'.55)');gg.addColorStop(.8,c+'.55)');gg.addColorStop(1,c+'0)');ctx.fillStyle=gg;ctx.fillRect(u0,y,u1-u0,hh);}}
  ctx.fillStyle='rgba(140,170,230,.16)';for(let u=0;u<Wp;u+=16)ctx.fillRect(u,-h,1,h);ctx.fillStyle='rgba(0,0,0,.35)';for(let f=0;f<fl;f++)ctx.fillRect(0,-6-f*fh,Wp,1.5);
  ctx.save();ctx.globalAlpha=.08;ctx.fillStyle='#cfe0ff';ctx.beginPath();ctx.moveTo(Wp*.15,-h);ctx.lineTo(Wp*.35,-h);ctx.lineTo(Wp*.05,0);ctx.lineTo(-Wp*.15,0);ctx.fill();ctx.restore();
  const c=NC[b.neon.trim||'cyan'];ctx.save();ctx.shadowColor=c;ctx.shadowBlur=10;ctx.fillStyle=c;ctx.fillRect(0,-h,2,h-6);ctx.fillRect(Wp-2,-h,2,h-6);ctx.fillRect(0,-h,Wp,2);ctx.restore();
  ctx.fillStyle='#0a0c16';ctx.fillRect(0,-fh*1.4,Wp,fh*1.4-2);ctx.fillStyle='rgba(120,240,255,.5)';for(let u=10;u<Wp-20;u+=34)ctx.fillRect(u,-fh*1.2,24,fh*1.05);return;}
 if(st==='stack'){ctx.fillStyle='rgba(0,0,0,.18)';for(let j=0;j<Wp/9;j++){const u=hash(sd,j,1)*Wp;ctx.fillRect(u,-h,1+hash(sd,j,2)*3,h*(.3+hash(sd,j,3)*.7));}
  for(let f=0;f<fl;f++){const yb=-6-f*fh;let u=4;let i=0;while(u<Wp-10){const w=13+Math.floor(hash(sd,f*31+i,7)*3)*5,y0=yb-fh*.82,wh=fh*.55,r=hash(sd,f*31+i,8);
    const c=r<lit?TWC[Math.floor(hash(sd,f*31+i,9)*3)]:(r<lit+.08?'#ffb47c':null);ctx.fillStyle=c||'#0e0c14';ctx.fillRect(u,y0,w,wh);
    if(hash(sd,f*31+i,10)<.25){ctx.fillStyle='#2a2830';ctx.fillRect(u-2,yb-fh*.24,w+4,3);ctx.strokeStyle='rgba(150,150,170,.5)';ctx.lineWidth=.6;ctx.beginPath();for(let x=u-2;x<=u+w+2;x+=2){ctx.moveTo(x,yb-fh*.24);ctx.lineTo(x,yb-fh*.24-5);}ctx.moveTo(u-2,yb-fh*.24-5);ctx.lineTo(u+w+2,yb-fh*.24-5);ctx.stroke();
     if(hash(sd,f*31+i,11)<.5){for(let q=0;q<3;q++){ctx.fillStyle=['#7a3a5a','#3a5a7a','#8a8a6a'][q];ctx.fillRect(u+q*(w/3),yb-fh*.24-4,w/3-1,3+hash(sd,q,f)*2);}}}
    if(hash(sd,f*31+i,12)<.18){ctx.fillStyle='#4a4852';ctx.fillRect(u+w+1,y0+wh*.4,5,4);ctx.fillStyle='#2a2830';ctx.beginPath();ctx.arc(u+w+3.5,y0+wh*.4+2,1.4,0,7);ctx.fill();}
    u+=w+8+Math.floor(hash(sd,f*31+i,13)*3)*4;i++;}}
  ctx.strokeStyle='rgba(20,18,26,.8)';ctx.lineWidth=1;for(let j=0;j<3;j++){const u=hash(sd,j,20)*Wp;ctx.beginPath();ctx.moveTo(u,-h);ctx.lineTo(u+(hash(sd,j,21)-.5)*6,0);ctx.stroke();}return;}
 if(st==='crown'){ctx.fillStyle='#1c1a26';ctx.fillRect(0,-h,Wp,h);const ch=Math.min(h*.18,120),body=h-ch;
  for(let f=0;f<fl;f++){const y=-6-f*fh;if(y-fh<-body)break;ctx.fillStyle='rgba(0,0,0,.3)';ctx.fillRect(0,y,Wp,2);for(let u=4;u<Wp-14;u+=18){const r=hash(sd,f*61+u,4);ctx.fillStyle=r<lit?'rgba(255,214,160,.8)':r<lit+.1?'rgba(255,90,214,.6)':'#121018';ctx.fillRect(u,y-fh*.8,13,fh*.6);}}
  for(let u=0;u<Wp;u+=18){ctx.fillStyle='#262434';ctx.fillRect(u,-body,4,body);}
  const c1=NC[b.neon.trim||'purple'],c2=NC.pink,gg=ctx.createLinearGradient(0,-h,0,-body);gg.addColorStop(0,c1);gg.addColorStop(1,'rgba('+sbRGB(c2)+',.35)');ctx.fillStyle='#0c0a14';ctx.fillRect(0,-h,Wp,ch);
  ctx.save();ctx.shadowColor=c1;ctx.shadowBlur=12;for(let u=4;u<Wp-3;u+=9){const fl2=.6+.4*Math.sin(t*1.2+u*.2);ctx.globalAlpha=fl2;ctx.fillStyle=gg;ctx.fillRect(u,-h+4,4,ch-8);}ctx.restore();
  if(b.neon.logo&&k===b.neon.logoK){ctx.save();ctx.font='bold '+(ch*.42).toFixed(0)+'px Verdana';ctx.textAlign='center';ctx.shadowColor=c2;ctx.shadowBlur=14;ctx.fillStyle='#fff';ctx.fillText(b.neon.logo,Wp/2,-h+ch*.62);ctx.restore();}
  ctx.fillStyle='rgba(0,0,0,.5)';ctx.fillRect(0,-body,Wp,3);return;}}
function sbRoofTop(b,t){const N0=b.neon;if(!N0||!N0.style||b.cutTop)return;if(N0.style==='cath'&&N0.tower){sbBelfry(b,t);return;}const cx=(b.x1+b.x2+1)/2,cy=(b.y1+b.y2+1)/2,h=b.h;
 if(N0.style==='glass'){const pc=P3(cx,cy,h);ctx.save();ctx.translate(pc[0],pc[1]);ctx.scale(1,KH*.5);ctx.strokeStyle='rgba(255,230,120,.7)';ctx.lineWidth=2;ctx.beginPath();ctx.arc(0,0,26,0,7);ctx.stroke();ctx.restore();ctx.fillStyle='rgba(255,230,120,.8)';ctx.font='bold 14px Verdana';ctx.textAlign='center';ctx.fillText('H',pc[0],pc[1]+5);ctx.textAlign='left';
  const m=P3(b.x2+.3,b.y1+.6,h),m2=[m[0],m[1]-90];line(m,m2,'#2a2a34',2.5);if(Math.sin(t*3)>0){circ(m2[0],m2[1],3,'#ff3f3f');ctx.save();ctx.globalCompositeOperation='lighter';circ(m2[0],m2[1],9,'rgba(255,60,60,.35)');ctx.restore();}}
 if(N0.style==='stack'){for(let i=0;i<5;i++){const x=b.x1+.4+hash(b.id,i,90)*(b.x2-b.x1),y=b.y1+.4+hash(b.id,i,91)*(b.y2-b.y1);drawBox(x,y,x+.6+hash(b.id,i,92)*.8,y+.5,h,10+hash(b.id,i,93)*24,['#3a3742','#46434e','#2e2c36']);}
  const wt=P3(b.x1+1,b.y2-.6,h);cyl(wt[0],wt[1]-16,10,20,'#4a3a30','#3a2c24');const ds=P3(b.x2-.3,b.y2-1.2,h+10);ell(ds[0],ds[1]-10,9,6,'#8a8a96');line([ds[0],ds[1]-10],[ds[0]+5,ds[1]-18],'#555',1.5);}
 if(N0.style==='crown'){const pc=P3(cx,cy,h),tp=[pc[0],pc[1]-150];ctx.fillStyle='#1c1a26';ctx.beginPath();ctx.moveTo(pc[0]-14,pc[1]);ctx.lineTo(pc[0]+14,pc[1]);ctx.lineTo(tp[0],tp[1]);ctx.fill();ctx.save();ctx.shadowColor=NC.pink;ctx.shadowBlur=10;ctx.strokeStyle=NC.pink;ctx.lineWidth=1.5;ctx.beginPath();ctx.moveTo(pc[0],pc[1]);ctx.lineTo(tp[0],tp[1]);ctx.stroke();ctx.restore();if(Math.sin(t*2.5)>0)circ(tp[0],tp[1],3,'#ff3f3f');}}
function sableTowers(){const oo=OFS;OFS=[0,0];tile.fill(VOID);block.fill(1);bmask.fill(0);objs.length=0;SBL.L=[];SBL.P=[];
 fillT(0,0,60,40,LOT);fillT(0,26,60,30,ROAD);fillT(0,24,60,25,SIDE);fillT(0,31,60,32,SIDE);for(let y=0;y<=40;y++)for(let x=0;x<=60;x++)block[y*N+XO+x]=0;
 // the core: glass and crown towers on the water side (east), stacked towers on the poorer side (west), heights varied
 const S=(k,u,z,w,h,c,t,o)=>Object.assign({k,u,z,w,h,c,t},o||{}),SC2=(k,u,z,w,h,kind,o)=>Object.assign({k,u,z,w,h,kind},o||{});
 sbB(2,13,8,20,330,18,{style:'stack',lit:.26,signs:[S('S',8,80,22,100,'pink','HOTEL',{vert:1}),S('E',40,120,70,18,'cyan','NOODLES',{bfl:1})]});
 sbB(10,15,15,20,240,13,{style:'stack',lit:.28,signs:[S('S',20,60,24,80,'purple','24H',{vert:1,fl:1})],scr:[SC2('S',60,150,70,50,'glyph')]});
 sbB(3,3,9,10,420,23,{style:'stack',lit:.24,signs:[S('S',30,240,70,18,'amber','CLINIC',{boff:1})]});
 sbB(18,12,25,20,520,28,{style:'glass',lit:.45,trim:'cyan',scr:[SC2('S',70,160,110,70,'ad',{t:'KAIZEN',t2:'BUY TOMORROW'})]});
 sbB(28,14,34,20,380,20,{style:'crown',lit:.35,trim:'pink',logo:'VOLT',logoK:'S'});
 sbB(14,2,21,9,1040,46,{style:'crown',lit:.35,trim:'purple',logo:'NOVA',logoK:'S'});
 sbB(26,3,33,10,860,40,{style:'glass',lit:.4,trim:'purple'});
 sbB(37,13,43,20,300,16,{style:'glass',lit:.5,trim:'cyan',scr:[SC2('S',30,120,100,60,'ad',{t:'NOVA',t2:'ALWAYS ON'})]});
 sbB(38,3,44,9,560,30,{style:'crown',lit:.3,trim:'cyan',logo:'KAIZEN',logoK:'S'});
 sbB(47,12,52,20,140,5,{lit:.35,shop:{S:{u:10,w:110,c:'cyan'}},signs:[S('S',16,70,90,20,'pink','BAR',{})]});
 for(const[x,y,c]of[[3,24,'cyan'],[12,24,'pink'],[21,24,'purple'],[31,24,'cyan'],[39,24,'pink'],[49,24,'cyan'],[58,24,'purple']])sbAddLamp(x,y,c);
 prop('holo',30,23,{sbp:1,block:false,name:'Hologram',ex:'A projector.',z:78,t:'SABLE'});SBL.L.push({x:30.5,y:23.5,z:70,r:70,c:NC.cyan,s:{},holo:1});
 for(let i=0;i<8;i++)SBL.P.push([hash(i,1,55)*60,24+hash(i,2,55)*8,.5+hash(i,3,55),.3+hash(i,4,55)*.4]);
 computeTcol();for(let y=0;y<=40;y++)for(let x=0;x<=60;x++){const i=y*N+XO+x,ty=tile[i],j=hash(x,y,5)*6;tcol[i]=ty===ROAD?'rgb('+(26+j|0)+','+(26+j|0)+','+(36+j|0)+')':ty===SIDE?'rgb('+(48+j|0)+','+(46+j|0)+','+(58+j|0)+')':'rgb('+(40+j|0)+','+(38+j|0)+','+(50+j|0)+')';}
 SC.sabletowers={tile:tile.slice(),block:block.slice(),bmask:bmask.slice(),objs:objs.slice(),tcol:tcol.slice(),wn:[],ww:[],wy:14};SBL.TL=SBL.L.slice();SBL.TP=SBL.P.slice();OFS=oo;}

/* ---- middle ring styles (step 3b preview) ---- */
function sbExtras(b,k,Wp,h,t,sd,fl,fh){const N0=b.neon;
 if(N0.brick){ctx.strokeStyle='rgba(0,0,0,.12)';ctx.beginPath();for(let v=4;v<h;v+=4){ctx.moveTo(0,-v);ctx.lineTo(Wp,-v);}ctx.stroke();ctx.fillStyle='rgba(200,190,170,.18)';ctx.fillRect(0,-h,Wp,4);}
 if(N0.panel){ctx.strokeStyle='rgba(0,0,0,.35)';ctx.lineWidth=1;ctx.beginPath();for(let u=0;u<Wp;u+=24){ctx.moveTo(u,0);ctx.lineTo(u,-h);}ctx.stroke();ctx.fillStyle='rgba(90,40,40,.12)';for(let j=0;j<Wp/30;j++)ctx.fillRect(hash(sd,j,31)*Wp,-h,6,h*hash(sd,j,32));}
 if(N0.fire&&N0.fire.includes(k)){const x0=Wp*.18,w=34;ctx.strokeStyle='#15131a';ctx.lineWidth=1.2;for(let f=1;f<fl;f++){const y=-6-f*fh+2;if(y<-h+8)break;ctx.fillStyle='#18161e';ctx.fillRect(x0,y,w,2.5);ctx.beginPath();for(let x=x0;x<=x0+w;x+=4){ctx.moveTo(x,y);ctx.lineTo(x,y-7);}ctx.moveTo(x0,y-7);ctx.lineTo(x0+w,y-7);if(f<fl-1){const ny=-6-(f+1)*fh+2;ctx.moveTo(f%2?x0+3:x0+w-3,y);ctx.lineTo(f%2?x0+w-3:x0+3,ny);}ctx.stroke();}}
 if(N0.balc&&N0.balc.includes(k)){for(let f=1;f<fl;f++){const y=-6-f*fh;if(y<-h+8)break;for(let u=8;u<Wp-24;u+=48){if(hash(sd,f*13+u,40)<.2)continue;ctx.fillStyle='#3a3842';ctx.fillRect(u,y-fh*.38,22,fh*.38);ctx.fillStyle='rgba(0,0,0,.35)';ctx.fillRect(u,y-fh*.38,22,2);const r=hash(sd,f*13+u,41);if(r<.3){ctx.fillStyle=['#6a3a5a','#3a6a7a','#9a8a5a'][Math.floor(r*10)%3];ctx.fillRect(u+3,y-fh*.38-4,8,4);}if(r>.85){ctx.fillStyle='rgba(255,90,214,.7)';ctx.fillRect(u+2,y-fh*.38-1,18,1.5);}}}}}
function sbMidFace(b,k,Wp,h,t,sd,fl,fh){const st=b.neon.style;
 if(st==='capsule'){ctx.fillStyle='#22202a';ctx.fillRect(0,-h,Wp,h);const MC=['#3a6a7a','#7a3a5a','#8a7a3a','#4a4a6a','#5a3a2a','#2e5a4a'];
  for(let f=0;f<fl;f++){const yb=-6-f*fh;for(let u=2,i=0;u<Wp-26;u+=29,i++){const c=MC[Math.floor(hash(sd,f*41+i,50)*MC.length)];ctx.fillStyle=c;ctx.fillRect(u,yb-fh+3,27,fh-4);ctx.fillStyle='rgba(0,0,0,.35)';ctx.fillRect(u,yb-fh+3,27,2);
   const lit=hash(sd,f*41+i,51);ctx.fillStyle=lit<.35?TWC[Math.floor(lit*9)%3]:'#0c0a12';ctx.beginPath();ctx.arc(u+13.5,yb-fh*.55,Math.min(7,fh*.2),0,7);ctx.fill();}
   ctx.fillStyle='#14121a';ctx.fillRect(0,yb-1,Wp,2);ctx.strokeStyle='rgba(160,160,180,.35)';ctx.lineWidth=.6;ctx.beginPath();ctx.moveTo(0,yb-5);ctx.lineTo(Wp,yb-5);ctx.stroke();}
  ctx.fillStyle='#1a1820';ctx.fillRect(Wp*.5-8,-h,16,h);ctx.strokeStyle='rgba(200,200,220,.3)';ctx.beginPath();for(let f=0;f<fl;f++){const y=-6-f*fh;ctx.moveTo(Wp*.5-8,y);ctx.lineTo(Wp*.5+8,y-fh);}ctx.stroke();return;}
 if(st==='mall'){ctx.fillStyle='#2c2a36';ctx.fillRect(0,-h,Wp,h);const sh=Math.min(36,h*.28);
  for(let j=0;j<Wp/60;j++){const u=10+j*60;if(u>Wp-50)break;ctx.fillStyle=['#3a2a4a','#2a3a4a','#4a2a3a'][j%3];ctx.fillRect(u,-h+sh+8,40,h-sh-60);ctx.fillStyle='rgba(255,255,255,.08)';ctx.fillRect(u+4,-h+sh+14,32,8);}
  const g=ctx.createLinearGradient(0,-48,0,-6);g.addColorStop(0,'rgba(255,200,140,.75)');g.addColorStop(1,'rgba(255,120,200,.35)');ctx.fillStyle=g;ctx.fillRect(6,-48,Wp-12,42);ctx.fillStyle='rgba(10,8,18,.6)';for(let u=6;u<Wp-6;u+=16)ctx.fillRect(u,-48,2,42);
  if(b.neon.logoK===k){ctx.fillStyle='#0c0a14';ctx.fillRect(0,-h,Wp,sh);ctx.save();ctx.shadowColor=NC[b.neon.trim||'cyan'];ctx.shadowBlur=12;ctx.fillStyle='#fff';ctx.font='bold '+(sh*.62).toFixed(0)+'px Verdana';ctx.textAlign='center';ctx.fillText(b.neon.logo,Wp/2,-h+sh*.75);ctx.restore();ctx.save();ctx.shadowColor=NC[b.neon.trim||'cyan'];ctx.shadowBlur=8;ctx.fillStyle=NC[b.neon.trim||'cyan'];ctx.fillRect(0,-h+sh-2,Wp,2);ctx.restore();}return;}
 if(st==='office'){ctx.fillStyle='#3a3842';ctx.fillRect(0,-h,Wp,h);for(let f=0;f<fl;f++){const yb=-6-f*fh,lit=hash(sd,f,60)<b.neon.lit;const g=ctx.createLinearGradient(0,0,Wp,0);g.addColorStop(0,lit?'rgba(190,220,255,.75)':'#101622');g.addColorStop(hash(sd,f,61),lit?'rgba(140,240,255,.6)':'#131a28');g.addColorStop(1,lit?'rgba(190,220,255,.4)':'#0e1420');ctx.fillStyle=g;ctx.fillRect(0,yb-fh*.78,Wp,fh*.5);ctx.fillStyle='rgba(0,0,0,.4)';for(let u=0;u<Wp;u+=20)ctx.fillRect(u,yb-fh*.78,1.5,fh*.5);}
  if(b.neon.logoK===k){ctx.save();ctx.shadowColor=NC[b.neon.trim||'pink'];ctx.shadowBlur=12;ctx.fillStyle='#fff';ctx.font='bold 18px Verdana';ctx.textAlign='center';ctx.fillText(b.neon.logo,Wp/2,-h+20);ctx.restore();}return;}
 if(st==='data'){ctx.fillStyle='#1c1e26';ctx.fillRect(0,-h,Wp,h);ctx.strokeStyle='rgba(0,0,0,.4)';ctx.beginPath();for(let u=0;u<Wp;u+=20){ctx.moveTo(u,0);ctx.lineTo(u,-h);}for(let v=0;v<h;v+=30){ctx.moveTo(0,-v);ctx.lineTo(Wp,-v);}ctx.stroke();
  for(let j=0;j<Wp/50;j++){const u=20+j*50;if(u>Wp-10)break;const p=.5+.5*Math.sin(t*2+j);ctx.save();ctx.shadowColor=NC.cyan;ctx.shadowBlur=8;ctx.fillStyle='rgba(63,242,255,'+(.35+.5*p).toFixed(3)+')';ctx.fillRect(u,-h+10,2,h-20);ctx.restore();}
  for(let j=0;j<Wp/70;j++){const u=34+j*70;if(u>Wp-30)break;ctx.fillStyle='#121218';ctx.fillRect(u,-40,24,26);ctx.strokeStyle='#2a2c36';ctx.beginPath();for(let v=-38;v<-14;v+=3){ctx.moveTo(u+1,v);ctx.lineTo(u+23,v);}ctx.stroke();}
  ctx.fillStyle='#ff3f3f';if(Math.sin(t*3)>0)ctx.fillRect(Wp-10,-h+6,3,3);return;}}
function sbMidRoof(b,t){const N0=b.neon;if(!N0)return;const h=b.h;
 if(N0.tank){const p=P3(b.x1+1.2,b.y1+1.2,h);ctx.strokeStyle='#2a2420';ctx.lineWidth=2;ctx.beginPath();for(const[dx,dy]of[[-8,0],[8,0],[-4,4],[4,-3]]){ctx.moveTo(p[0]+dx,p[1]+dy*KH);ctx.lineTo(p[0]+dx*.8,p[1]+dy*KH-14);}ctx.stroke();cyl(p[0],p[1]-14,10,20,'#5a4434','#4a3628');poly([[p[0]-11,p[1]-34],[p[0]+11,p[1]-34],[p[0],p[1]-46]],'#3f3833');}
 if(N0.style==='mall'){for(let i=0;i<6;i++){const x=b.x1+.6+hash(b.id,i,70)*(b.x2-b.x1-.5),y=b.y1+.6+hash(b.id,i,71)*(b.y2-b.y1-.5);drawBox(x,y,x+.7,y+.5,h,8,['#4a4852','#56545e','#3e3c46']);}}
 if(N0.style==='data'){for(let i=0;i<8;i++){const x=b.x1+.5+(i%4)*1.4,y=b.y1+.6+Math.floor(i/4)*2;if(x>b.x2||y>b.y2)continue;drawBox(x,y,x+1,y+1,h,6,['#2a2c36','#34363f','#24262e']);const c=P3(x+.5,y+.5,h+6);ell(c[0],c[1],8,4,'#14161c');}}}
function sableMid(){const oo=OFS;OFS=[0,0];tile.fill(VOID);block.fill(1);bmask.fill(0);objs.length=0;SBL.L=[];SBL.P=[];
 fillT(0,0,66,40,LOT);fillT(0,26,66,30,ROAD);fillT(0,24,66,25,SIDE);fillT(0,31,66,32,SIDE);for(let y=0;y<=40;y++)for(let x=0;x<=66;x++)block[y*N+XO+x]=0;
 const S=(k,u,z,w,h,c,t,o)=>Object.assign({k,u,z,w,h,c,t},o||{});
 // A: brick tenements with fire escapes + a big-box store with a parking lot
 sbB(1,14,6,20,200,7,{lit:.35,brick:1,fire:'SE',tank:1,shop:{S:{u:12,w:120,c:'amber'}},signs:[S('S',140,90,20,60,'pink','BAR',{vert:1})]},{wall:'#4e3028',roof:'#2a1e1c'});
 sbB(7,15,11,20,170,6,{lit:.3,brick:1,fire:'S',tank:1,shop:{S:{u:8,w:100,c:'cyan',shut:1,tag:'CASH 4 GOLD'}}},{wall:'#5a3a2e',roof:'#2a1e1c'});
 sbB(13,10,20,20,110,2,{style:'mall',logo:'MEGAMART',logoK:'S',trim:'cyan'},{wall:'#2c2a36'});
 // B: concrete housing slabs with balconies + an office block
 sbB(23,13,31,20,260,10,{lit:.3,panel:1,balc:'SE',shop:{S:{u:20,w:110,c:'purple'}}},{wall:'#5a5a60',roof:'#2a2a30'});
 sbB(33,12,39,20,300,12,{style:'office',lit:.5,logo:'HALVERSEN',logoK:'S',trim:'pink'},{wall:'#3a3842'});
 // C: stacked capsule housing + a data centre
 sbB(43,13,49,20,240,10,{style:'capsule'},{wall:'#22202a'});
 sbB(51,11,60,20,140,3,{style:'data'},{wall:'#1c1e26'});
 for(const[x,y,c]of[[3,24,'pink'],[12,24,'cyan'],[21,24,'purple'],[31,24,'cyan'],[41,24,'pink'],[50,24,'cyan'],[61,24,'purple']])sbAddLamp(x,y,c);
 for(const[x,y,c]of[[13,21,'#2c2440'],[16,21,'#1e3038'],[18,22,'#3a2a2a']])prop('sbcar',x,y,{sbp:1,x2:x+1,name:'Parked car',ex:'A parked car.',col:c});
 for(let i=0;i<6;i++)SBL.P.push([hash(i,1,57)*66,24+hash(i,2,57)*8,.5+hash(i,3,57),.3+hash(i,4,57)*.4]);
 computeTcol();for(let y=0;y<=40;y++)for(let x=0;x<=66;x++){const i=y*N+XO+x,ty=tile[i],j=hash(x,y,5)*6;tcol[i]=ty===ROAD?'rgb('+(26+j|0)+','+(26+j|0)+','+(36+j|0)+')':ty===SIDE?'rgb('+(48+j|0)+','+(46+j|0)+','+(58+j|0)+')':'rgb('+(40+j|0)+','+(38+j|0)+','+(50+j|0)+')';}
 SC.sablemid={tile:tile.slice(),block:block.slice(),bmask:bmask.slice(),objs:objs.slice(),tcol:tcol.slice(),wn:[],ww:[],wy:14};SBL.ML=SBL.L.slice();SBL.MP=SBL.P.slice();OFS=oo;}

/* ---- outer suburbs (step 3c preview) ---- */
function sbHouseBits(b,k,Wp,h,t,sd,fl,fh){const N0=b.neon;
 if(N0.sid){ctx.strokeStyle='rgba(0,0,0,.16)';ctx.beginPath();for(let v=5;v<h;v+=5){ctx.moveTo(0,-v);ctx.lineTo(Wp,-v);}ctx.stroke();}
 if(N0.porch&&N0.porch===k){for(let f=0;f<fl;f++){const yb=-f*fh-(f?6:0),pw=Wp*.62,x0=Wp*.06;ctx.fillStyle='rgba(0,0,0,.45)';ctx.fillRect(x0,yb-fh+2,pw,fh-4);ctx.fillStyle='#8a7c68';ctx.fillRect(x0,yb-3,pw,3);ctx.fillStyle='#9a8c76';for(let x=x0;x<=x0+pw;x+=pw/3)ctx.fillRect(x-1.5,yb-fh+2,3,fh-4);ctx.strokeStyle='#a89a84';ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(x0,yb-fh*.35);ctx.lineTo(x0+pw,yb-fh*.35);for(let x=x0;x<=x0+pw;x+=3){ctx.moveTo(x,yb-3);ctx.lineTo(x,yb-fh*.35);}ctx.stroke();ctx.fillStyle='rgba(0,0,0,.35)';ctx.fillRect(x0,yb-fh+2,pw,4);}}
 if(N0.bars){ctx.strokeStyle='rgba(30,28,34,.9)';ctx.lineWidth=1;const y0=-6-fh*.8,wh=fh*.52;ctx.beginPath();for(let u=8;u+15<Wp-4;u+=Math.max(26,(N0.cw||14)*2)){for(let x=u+2;x<u+15;x+=3){ctx.moveTo(x,y0);ctx.lineTo(x,y0+wh);}}ctx.stroke();}
 if(b.door&&b.door.side===k){const d=b.door,dw=d.w||14,dh=Math.min(36,fh*.72),x=d.u*32-dw/2;ctx.fillStyle=d.col||'#2a2622';ctx.fillRect(x,-dh-2,dw,dh);ctx.fillStyle=d.boarded?'#5a4a36':'rgba(255,190,120,.7)';ctx.fillRect(x+2,-dh-1,dw-4,4);ctx.fillStyle='rgba(0,0,0,.4)';ctx.fillRect(x-2,-dh-4,dw+4,2);}}
function sbSubProp(o,t){const x=o.x1,y=o.y1;
 if(o.type==='sbfence'){const ew=!!o.ew,L=ew?(o.x2-o.x1+1):(o.y2-o.y1+1),H=24;const a=ew?P3(x,y+.95,0):P3(x+.95,y,0),b=ew?P3(x+L,y+.95,0):P3(x+.95,y+L,0);ctx.strokeStyle='rgba(150,155,170,.5)';ctx.lineWidth=.7;ctx.beginPath();const n=L*6;for(let i=0;i<=n;i++){const f=i/n,p=[a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f];const q=[a[0]+(b[0]-a[0])*Math.min(1,f+1/n),a[1]+(b[1]-a[1])*Math.min(1,f+1/n)];ctx.moveTo(p[0],p[1]);ctx.lineTo(q[0],q[1]-H*KH);ctx.moveTo(p[0],p[1]-H*KH);ctx.lineTo(q[0],q[1]);}ctx.stroke();ctx.strokeStyle='#5a5e6a';ctx.lineWidth=1.5;ctx.beginPath();for(let i=0;i<=L;i++){const f=i/L,p=[a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f];ctx.moveTo(p[0],p[1]);ctx.lineTo(p[0],p[1]-H*KH-2);}ctx.moveTo(a[0],a[1]-H*KH);ctx.lineTo(b[0],b[1]-H*KH);ctx.stroke();return[Math.min(a[0],b[0]),Math.min(a[1],b[1])-H,Math.abs(b[0]-a[0])+4,H+10];}
 if(o.type==='sbstoop'){drawBox(x+.2,y,x+.8,y+.8,0,6,['#5a4a42','#6a5a50','#4a3c36']);drawBox(x+.2,y,x+.8,y+.45,6,6,['#5a4a42','#6a5a50','#4a3c36']);const c=iso(x+.5,y+.4);return[c[0]-14,c[1]-16,28,22];}
 if(o.type==='sbdish'){const c=P3(x+.5,y+.5,o.z||0);ctx.save();ctx.translate(c[0],c[1]);ctx.rotate(-.5);ctx.fillStyle='#9a9aa4';ctx.beginPath();ctx.ellipse(0,0,7,4,0,0,7);ctx.fill();ctx.restore();line(c,[c[0]+5,c[1]+6],'#555',1.5);return[c[0]-8,c[1]-6,16,14];}
 return null;}
function sableSub(){const oo=OFS;OFS=[0,0];tile.fill(VOID);block.fill(1);bmask.fill(0);objs.length=0;SBL.L=[];SBL.P=[];
 fillT(0,0,70,40,DIRT);fillT(0,26,70,29,ROAD);fillT(0,24,70,25,SIDE);fillT(0,30,70,31,SIDE);for(let y=0;y<=40;y++)for(let x=0;x<=70;x++)block[y*N+XO+x]=0;
 for(let y=0;y<=23;y++)for(let x=0;x<=70;x++)if(hash(x,y,88)<.55)tile[y*N+XO+x]=GRASS;
 const S=(k,u,z,w,h,c,t,o)=>Object.assign({k,u,z,w,h,c,t},o||{});
 // A: brownstone row with stoops, a corner bodega
 const BR=['#5a3428','#4e2e26','#62382c','#563226'];
 for(let i=0;i<6;i++){const x=1+i*3;sbB(x,17,x+2,22,150,3,{lit:.4,brick:1,cw:13,dmg:i===3?1:undefined},{wall:BR[i%4],roof:'#24201e',house:1,ridge:'y',rh:24,door:{side:'S',u:1.5,w:14,col:['#2a3a2a','#5a2a22','#2a2a3a'][i%3],boarded:i===3}});prop('sbstoop',x+1,23,{sbp:1,block:false,name:'Stoop',ex:'Brownstone steps.'});}
 sbB(19,18,21,22,110,2,{lit:.4,brick:1,shop:{S:{u:6,w:80,c:'amber'}},signs:[S('S',8,72,80,18,'pink','BODEGA',{fl:1})]},{wall:'#4a2e26',roof:'#24201e'});
 // B: small detached houses, chain-link fences, junk yards, dishes
 const HC=['#6a6e74','#7a6a58','#5a6a62','#6e5a5a'];
 for(let i=0;i<3;i++){const x=25+i*7;sbB(x+1,15,x+4,19,70,1,{lit:.35,bars:1,sid:1,cw:16},{wall:HC[i],roof:'#2a2826',house:1,ridge:'x',rh:22,door:{side:'S',u:2,w:14,col:'#2a2622'}});
  prop('sbfence',x,23,{sbp:1,x2:x+5,ew:1,block:false,name:'Chain-link fence',ex:'Chain-link, cut and patched.'});prop('sbdish',x+3,16,{sbp:1,block:false,z:78,name:'Dish',ex:'A satellite dish.'});
  if(i===0)prop('blocks',x+5,20,{name:'Car on blocks',ex:'No wheels.'});if(i===1){prop('tire',x+1,21,{});prop('tire',x+4,21,{});}if(i===2)prop('bare',x+5,17,{name:'Dead tree',ex:'A dead tree.'});}
 // C: triple-deckers with stacked porches, a corner liquor store
 const TC=['#5a6a7a','#7a6a5a','#6a5a6e','#5e6e5e'];
 for(let i=0;i<3;i++){const x=48+i*5;sbB(x,14,x+3,21,150,3,{lit:.4,sid:1,porch:'S',cw:15},{wall:TC[i],roof:'#2a2826',house:1,ridge:'y',rh:22,door:{side:'S',u:3.2,w:12,col:'#2a2622'}});}
 sbB(63,17,67,22,90,2,{lit:.35,bars:1,shop:{S:{u:10,w:120,c:'red'}},signs:[S('S',20,58,110,18,'red','LIQUOR',{bfl:1}),S('E',30,40,24,40,'cyan','ATM',{vert:1})]},{wall:'#3e3a40'});
 for(const[x,y,c]of[[4,24,'amber'],[17,24,'pink'],[28,24,'cyan'],[42,24,'purple'],[52,24,'cyan'],[66,24,'pink']])sbAddLamp(x,y,c);
 for(const[x,y,c]of[[8,26,'#3a2a2a'],[37,28,'#2c2440'],[58,26,'#1e3038']])prop('sbcar',x,y,{sbp:1,x2:x+1,name:'Parked car',ex:'A parked car.',col:c});
 for(let i=0;i<5;i++)SBL.P.push([hash(i,1,58)*70,24+hash(i,2,58)*7,.5+hash(i,3,58),.3+hash(i,4,58)*.4]);
 computeTcol();for(let y=0;y<=40;y++)for(let x=0;x<=70;x++){const i=y*N+XO+x,ty=tile[i],j=hash(x,y,5)*6;tcol[i]=ty===ROAD?'rgb('+(26+j|0)+','+(26+j|0)+','+(36+j|0)+')':ty===SIDE?'rgb('+(48+j|0)+','+(46+j|0)+','+(58+j|0)+')':ty===GRASS?'rgb('+(30+j|0)+','+(40+j|0)+','+(34+j|0)+')':'rgb('+(40+j|0)+','+(36+j|0)+','+(36+j|0)+')';}
 SC.sablesub={tile:tile.slice(),block:block.slice(),bmask:bmask.slice(),objs:objs.slice(),tcol:tcol.slice(),wn:[],ww:[],wy:14};SBL.SL=SBL.L.slice();SBL.SP=SBL.P.slice();OFS=oo;}

/* ---- suburbs v2: dead, warm light only, favela stacks ---- */
function sbFavela(b,k,Wp,h,t,sd,fl,fh){const P=['#7a5a46','#6a6e5a','#8a6a5a','#5a6a7a','#9a8a6a','#6a4a3e','#7a7a6e','#4e5a52'];
 let v=0,lvl=0;while(v<h-4){const hh=Math.min(h-v,40+hash(sd,lvl,1)*10);let u=0,i=0;while(u<Wp){const w=Math.min(Wp-u,30+hash(sd,lvl*17+i,2)*40);ctx.fillStyle=P[Math.floor(hash(sd,lvl*17+i,3)*P.length)];ctx.fillRect(u,-v-hh,w,hh);
   ctx.fillStyle='rgba(0,0,0,.25)';ctx.fillRect(u,-v-hh,1.5,hh);ctx.fillRect(u,-v-2,w,2);
   const lit=hash(sd,lvl*17+i,4);ctx.fillStyle=lit<.06?'#ffcf80':'#0e0c10';const wx=u+w*.3,wy=-v-hh*.72;ctx.fillRect(wx,wy,Math.min(14,w*.4),hh*.45);if(lit>=.06&&lit<.3){ctx.fillStyle='#4a3a2a';ctx.fillRect(wx,wy,Math.min(14,w*.4),hh*.45);}
   if(hash(sd,lvl*17+i,5)<.3){ctx.fillStyle='#4a4e56';ctx.fillRect(u-2,-v-hh-3,w+4,3);ctx.strokeStyle='rgba(0,0,0,.3)';ctx.beginPath();for(let x=u;x<u+w;x+=3){ctx.moveTo(x,-v-hh-3);ctx.lineTo(x,-v-hh);}ctx.stroke();}
   if(hash(sd,lvl*17+i,6)<.15){ctx.fillStyle=['#7a3a3a','#3a5a6a','#8a8a6a'][i%3];for(let q=0;q<3;q++)ctx.fillRect(u+4+q*5,-v-hh+2,4,4+hash(sd,q,lvl)*3);}
   u+=w;i++;}
  if(lvl>0&&hash(sd,lvl,7)<.5){ctx.strokeStyle='#2a2620';ctx.lineWidth=1.4;const sx=hash(sd,lvl,8)*Wp*.7;ctx.beginPath();ctx.moveTo(sx,-v);ctx.lineTo(sx+16,-v-hh*.8);ctx.stroke();}
  v+=hh;lvl++;}
 ctx.strokeStyle='rgba(15,12,10,.8)';ctx.lineWidth=.8;ctx.beginPath();for(let j=0;j<3;j++){const y=-h*(.3+j*.2);ctx.moveTo(0,y);ctx.quadraticCurveTo(Wp/2,y+8,Wp,y-4);}ctx.stroke();}
function sbFavRoof(b,t){if(!b.neon||b.neon.style!=='favela')return;const h=b.h;for(let i=0;i<3;i++){const x=b.x1+.3+hash(b.id,i,95)*(b.x2-b.x1+.4),y=b.y1+.3+hash(b.id,i,96)*(b.y2-b.y1+.4);const p=P3(x,y,h);if(i===0&&hash(b.id,1,98)<.5){cyl(p[0],p[1]-8,5,9,'#3a5a8a','#2e4a72');}else if(hash(b.id,i,99)<.4){drawBox(x,y,x+.5,y+.4,h,5+hash(b.id,i,97)*6,['#6a5a4a','#7a6a56','#5a4a3e']);}}
 }
function sbAddLamp2(x,y,on){prop('sblamp',x,y,{sbp:1,block:false,name:'Streetlight',ex:on?'A streetlight. One of the few still working.':'A dead streetlight.',c:on?'warm':'off'});if(on)SBL.L.push({x:x+.1,y:y+.6,z:64,r:50,c:'#ffcf80',s:{},lamp:1});}
function sbFavCluster(X1,Y1,X2,Y2,sd){const RF=['#3a3632','#4a3a2e','#36383c','#4e4234'];for(let y=Y1;y<=Y2;y+=2)for(let x=X1;x<=X2;x+=2){const r=hash(x,y,sd*7);if(r<.12)continue;const w=r<.5?1:0,d=hash(x,y,sd*7+1)<.5?1:0,x2=Math.min(X2,x+w),y2=Math.min(Y2,y+d),near=(y2>=Y2-1&&sd===1)||(y<=Y1+1&&sd===2),fl=near?2+Math.floor(hash(x,y,sd*7+2)*2):2+Math.floor(hash(x,y,sd*7+2)*4);
 sbB(x,y,x2,y2,fl*34+6,fl,{style:'favela'},{wall:'#6a5a4a',roof:RF[Math.floor(hash(x,y,sd*7+3)*4)],name:'Stacked homes',ex:'Rooms built on rooms, wherever there was space.'});}}
function sableSub2(){const oo=OFS;OFS=[0,0];tile.fill(VOID);block.fill(1);bmask.fill(0);objs.length=0;SBL.L=[];SBL.P=[];
 fillT(0,0,72,44,DIRT);fillT(0,24,72,27,ROAD);fillT(0,22,72,23,SIDE);fillT(0,28,72,29,SIDE);fillT(34,0,36,44,ROAD);fillT(32,0,33,21,SIDE);fillT(37,0,38,21,SIDE);fillT(32,30,33,44,SIDE);fillT(37,30,38,44,SIDE);fillT(34,24,36,27,ROAD);
 for(let y=0;y<=44;y++)for(let x=0;x<=72;x++){block[y*N+XO+x]=0;if(tile[y*N+XO+x]===DIRT&&hash(x,y,88)<.4)tile[y*N+XO+x]=GRASS;}
 const R={ruin:1,warm:1,lit:.12,dmg:1},HC=['#6a6e74','#7a6a58','#5a6a62','#6e5a5a','#5e5a52'],TC=['#5a6a7a','#7a6a5a','#6a5a6e','#5e6e5e'];
 // north-west: detached houses and triple-deckers mixed, one burnt shell, a collapsed lot
 sbB(1,14,4,18,70,1,Object.assign({bars:1,sid:1,cw:16},R),{wall:HC[0],roof:'#2a2826',house:1,ridge:'x',rh:22,door:{side:'S',u:2,w:14,col:'#2a2622',boarded:1}});prop('sbfence',0,21,{sbp:1,x2:5,ew:1,block:false,name:'Chain-link fence',ex:'Chain-link, cut and patched.'});
 sbB(7,13,10,20,150,3,Object.assign({sid:1,porch:'S',cw:15,gut:2},R),{wall:TC[1],roof:'#2a2826',house:1,ridge:'y',rh:22,door:{side:'S',u:3.2,w:12,col:'#2a2622'}});
 prop('sbrub',12,16,{sbp:1,x2:14,y2:19,name:'Collapsed house',ex:'A house that came down. Nobody cleared it.'});prop('bare',13,14,{name:'Dead tree',ex:'A dead tree.'});
 // favela stack crowding up the slope
 sbFavCluster(16,8,30,20,1);
 // a capsule stack and a data centre: the only cyberpunk out here
 sbB(40,12,45,20,220,9,{style:'capsule'},{wall:'#22202a',name:'Capsule stack',ex:'Rented sleeping pods, stacked nine high.'});
 sbB(48,10,58,20,130,3,{style:'data'},{wall:'#1c1e26',name:'Data centre',ex:'No windows. It hums.'});
 // south side: triple-deckers, detached houses, more favela
 sbB(2,31,5,38,150,3,Object.assign({sid:1,porch:'N',cw:15},R),{wall:TC[2],roof:'#2a2826',house:1,ridge:'y',rh:22});
 sbB(8,31,11,35,70,1,Object.assign({bars:1,sid:1,cw:16,gut:1},R),{wall:HC[3],roof:'#2a2826',house:1,ridge:'x',rh:22});
 sbFavCluster(14,31,25,41,2);
 sbB(40,31,43,38,150,3,Object.assign({sid:1,porch:'N',cw:15,gut:3},R),{wall:TC[0],roof:'#2a2826',house:1,ridge:'y',rh:22});sbB(46,31,49,35,70,1,Object.assign({bars:1,sid:1,cw:16},R),{wall:HC[1],roof:'#2a2826',house:1,ridge:'x',rh:22});
 sbB(52,31,55,38,150,3,Object.assign({sid:1,porch:'N',cw:15},R),{wall:TC[3],roof:'#2a2826',house:1,ridge:'y',rh:22});
 sbB(60,12,63,20,150,3,Object.assign({sid:1,porch:'S',cw:15},R),{wall:TC[2],roof:'#2a2826',house:1,ridge:'y',rh:22});sbB(65,15,68,19,70,1,Object.assign({bars:1,sid:1,cw:16},R),{wall:HC[2],roof:'#2a2826',house:1,ridge:'x',rh:22});
 prop('blocks',6,21,{name:'Car on blocks',ex:'No wheels.'});prop('tire',46,21,{});prop('tire',57,30,{});prop('bare',47,36,{name:'Dead tree',ex:'A dead tree.'});prop('bare',3,29,{name:'Dead tree',ex:'A dead tree.'});prop('sbrub',58,31,{sbp:1,x2:59,y2:33,block:false,name:'Rubble',ex:'Bricks and a door frame.'});
 for(const[x,y,on]of[[3,22,0],[12,22,1],[22,22,0],[31,22,0],[39,22,1],[50,22,0],[62,22,0],[8,29,0],[27,29,1],[45,29,0],[66,29,0]])sbAddLamp2(x,y,on);
 for(let i=0;i<4;i++)SBL.P.push([hash(i,1,59)*72,22+hash(i,2,59)*7,.5+hash(i,3,59),.3+hash(i,4,59)*.4]);
 computeTcol();for(let y=0;y<=44;y++)for(let x=0;x<=72;x++){const i=y*N+XO+x,ty=tile[i],j=hash(x,y,5)*6;tcol[i]=ty===ROAD?'rgb('+(30+j|0)+','+(30+j|0)+','+(34+j|0)+')':ty===SIDE?'rgb('+(52+j|0)+','+(50+j|0)+','+(52+j|0)+')':ty===GRASS?'rgb('+(36+j|0)+','+(38+j|0)+','+(30+j|0)+')':'rgb('+(44+j|0)+','+(40+j|0)+','+(36+j|0)+')';}
 SC.sablesub2={tile:tile.slice(),block:block.slice(),bmask:bmask.slice(),objs:objs.slice(),tcol:tcol.slice(),wn:[],ww:[],wy:14};SBL.S2L=SBL.L.slice();SBL.S2P=SBL.P.slice();OFS=oo;}

/* ---- industrial, docks, waterfront (step 3d preview) ---- */
function sbWare(b,k,Wp,h,t,sd,fl,fh){ctx.fillStyle=b.wall;ctx.fillRect(0,-h,Wp,h);ctx.fillStyle='rgba(0,0,0,.22)';for(let u=0;u<Wp;u+=4)ctx.fillRect(u,-h,1.5,h);
 for(let j=0;j<Wp/20;j++){ctx.fillStyle='rgba(110,60,30,.22)';ctx.fillRect(hash(sd,j,1)*Wp,-h,3+hash(sd,j,2)*5,h*(.2+hash(sd,j,3)*.7));}
 const dw=56,dh=Math.min(80,h*.6);for(let u=24;u+dw<Wp-10;u+=dw+44){const open=hash(sd,u,4)<.25;ctx.fillStyle=open?'#0a0806':'#4a4a50';ctx.fillRect(u,-dh,dw,dh);if(!open){ctx.fillStyle='rgba(0,0,0,.3)';for(let v=3;v<dh;v+=4)ctx.fillRect(u,-dh+v,dw,1);}else{ctx.fillStyle='rgba(255,170,80,.25)';ctx.fillRect(u+4,-dh*.4,dw-8,dh*.4);}ctx.fillStyle='#ffd23f';ctx.fillRect(u-3,-dh-3,dw+6,2);}
 for(let u=16;u<Wp-20;u+=40){const lit=hash(sd,u,5)<.3;ctx.fillStyle=lit?'rgba(255,200,120,.7)':'#121014';ctx.fillRect(u,-h+12,24,10);}
 if(b.neon.num&&b.neon.numK===k){ctx.save();ctx.globalAlpha=.55;ctx.fillStyle='#e8e0d0';ctx.font='bold 44px Verdana';ctx.fillText(b.neon.num,12,-h+70);ctx.restore();}}
function sbDockProp(o,t){const x=o.x1,y=o.y1;
 if(o.type==='sbcont2')return sbStack(o);if(o.type==='sbcrane2')return sbSTS(o,t);if(o.type==='sbcont'){const C=['#8a3a2a','#2a5a7a','#6a6a2a','#3a6a4a','#7a5a2a','#5a3a6a','#4a4e56'];const x2=o.x2+1,y2=o.y2+1;for(let i=0;i<(o.n||1);i++){const c=C[Math.floor(hash(o.id,i,1)*C.length)],z=i*46;drawBox(x+.05,y+.05,x2-.05,y2-.05,z,45,[shade(c,8),c,shade(c,-16)]);const a=P3(x+.05,y2-.05,z),b=P3(x2-.05,y2-.05,z);ctx.strokeStyle='rgba(0,0,0,.25)';ctx.lineWidth=1;ctx.beginPath();const n=Math.round((x2-x)*6);for(let k=1;k<n;k++){const p=[a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n];ctx.moveTo(p[0],p[1]);ctx.lineTo(p[0],p[1]-45*KH);}ctx.stroke();}const c=iso((x+x2)/2,(y+y2)/2);return[c[0]-40,c[1]-30-(o.n||1)*46*KH,80,40+(o.n||1)*46*KH];}
 if(o.type==='sbcrane'){const H=o.H||300,L=o.L||6,P=(a,b,z)=>P3(a,b,z);ctx.strokeStyle='#c8a030';ctx.lineWidth=3;const legs=[[x,y],[x,y+2],[x+3,y],[x+3,y+2]];ctx.beginPath();for(const[a,b]of legs){const p=P(a,b,0),q=P(a,b,H);ctx.moveTo(p[0],p[1]);ctx.lineTo(q[0],q[1]);}ctx.stroke();
  ctx.lineWidth=1.2;ctx.beginPath();for(const[a,b]of[[x,y],[x,y+2]]){for(let z=0;z<H;z+=40){const p=P(a,b,z),q=P(a+3,b,z+40);ctx.moveTo(p[0],p[1]);ctx.lineTo(q[0],q[1]);}}ctx.stroke();
  ctx.fillStyle='#b8902a';for(const yy of[y,y+2]){const a=P(x-2,yy,H),b=P(x+3+L,yy,H);ctx.beginPath();ctx.moveTo(a[0],a[1]);ctx.lineTo(b[0],b[1]);ctx.lineTo(b[0],b[1]-10);ctx.lineTo(a[0],a[1]-10);ctx.fill();}
  drawBox(x+.4,y+.6,x+1.4,y+1.6,H-36,30,['#d0a838','#b8902a','#8a6a1e']);const cab=P(x+1.6,y+1.1,H-20);ctx.fillStyle='rgba(255,210,140,.8)';ctx.fillRect(cab[0]-6,cab[1]-4,8,5);
  const hk=P(x+3+L*.7,y+1,H-10),hb=P(x+3+L*.7,y+1,H*.45);line(hk,hb,'#222',1.2);drawBox(x+2.6+L*.7,y+.6,x+3.6+L*.7,y+1.4,H*.45-46,46,['#2a5a7a','#2a5a7a','#1e4258']);
  const tp=P(x+3+L,y+1,H+6);if(Math.sin(t*2.5)>0){circ(tp[0],tp[1],3,'#ff3f3f');ctx.save();ctx.globalCompositeOperation='lighter';circ(tp[0],tp[1],10,'rgba(255,60,60,.3)');ctx.restore();}const c=P(x+1.5,y+1,0);return[c[0]-50,c[1]-H*KH,100,H*KH];}
 if(o.type==='sbboll'){drawBox(x+.4,y+.4,x+.6,y+.6,0,8,['#3a3a40','#4a4a50','#2a2a30']);const c=iso(x+.5,y+.5);return[c[0]-6,c[1]-10,12,12];}
 if(o.type==='sbboat'){const L=o.L||3,W=o.W||1,HH=o.HH||14,c=P3(x,y,0),e=P3(x+L,y,0),f=P3(x+L+W*.7,y+W/2,0),g=P3(x+L,y+W,0),h=P3(x,y+W,0);poly([c,e,f,g,h],'#2a2a30','#000');poly([c,e,f,g,h].map(p=>[p[0],p[1]-HH*KH]),'#5a3e34');drawBox(x+L*.12,y+W*.2,x+L*.32,y+W*.8,HH,HH*2.2,['#7a7a80','#8a8a90','#5a5a60']);const w=P3(x+L*.22,y+W*.2,HH*2.6);ctx.fillStyle='rgba(255,200,120,.7)';ctx.fillRect(w[0]-4,w[1]-3,6,3);return[c[0]-10,c[1]-40,(e[0]-c[0])+30,50];}
 if(o.type==='sbchim'){const c=P3(x+.5,y+.5,0),H=o.H||420;cyl(c[0],c[1]-H*KH/2,12,H*KH,'#4a4248','#3a3238');for(let k=1;k<4;k++){const p=P3(x+.5,y+.5,H*k/4);if(Math.sin(t*2+k)>0)circ(p[0]+10,p[1],2.5,'#ff3f3f');}for(let k=0;k<8;k++){const ph=(t*.12+k/8)%1,p=[c[0]+ph*60+Math.sin(t+k)*6,c[1]-H*KH-ph*120];ctx.fillStyle='rgba(120,110,130,'+(.25*(1-ph)).toFixed(3)+')';ctx.beginPath();ctx.arc(p[0],p[1],10+ph*30,0,7);ctx.fill();}return[c[0]-14,c[1]-H*KH,28,H*KH];}
 return null;}
function sbWater(t){if(!SBL.W)return;const[x0,y0,x1,y1]=SBL.W;for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){const i=y*N+XO+x;if(tile[i]!==WATER)continue;const g=[iso(x,y),iso(x+1,y),iso(x+1,y+1),iso(x,y+1)];const j=hash(x,y,3)*.04;poly(g,'rgb('+Math.round(12+j*80)+','+Math.round(18+j*80)+','+Math.round(32+j*80)+')');ctx.strokeStyle='rgba(12,18,32,1)';ctx.stroke();}
 ctx.save();ctx.strokeStyle='rgba(120,150,220,.10)';ctx.lineWidth=1;for(let k=0;k<60;k++){const x=x0+hash(k,1,61)*(x1-x0),y=y0+hash(k,2,61)*(y1-y0),ph=(t*.3+hash(k,3,61))%1,p=iso(x+ph*.5,y);ctx.beginPath();ctx.moveTo(p[0]-8,p[1]);ctx.lineTo(p[0]+8,p[1]);ctx.stroke();}ctx.restore();
 if(SBL.rails)for(const[ax,ay,bx,by]of SBL.rails){for(const off of[-.25,.25]){const a=iso(ax,ay+off),b=iso(bx,by+off);line(a,b,'#6a6058',1.5);}const n=Math.round(Math.hypot(bx-ax,by-ay)*2);for(let k=0;k<=n;k++){const f=k/n,p=iso(ax+(bx-ax)*f,ay+(by-ay)*f-.35),q=iso(ax+(bx-ax)*f,ay+(by-ay)*f+.35);line(p,q,'#3a3028',2);}}}
function sableDock(){const oo=OFS;OFS=[0,0];tile.fill(VOID);block.fill(1);bmask.fill(0);objs.length=0;SBL.L=[];SBL.P=[];
 fillT(0,0,62,58,LOT);fillT(43,0,62,58,WATER);fillT(23,0,25,58,ROAD);fillT(21,0,22,58,SIDE);fillT(26,0,27,58,SIDE);
 for(let y=0;y<=58;y++)for(let x=0;x<=42;x++)block[y*N+XO+x]=0;for(let y=0;y<=58;y++)for(let x=43;x<=62;x++)block[y*N+XO+x]=1;
 fillT(28,0,42,27,SIDE);
 fillT(36,31,42,58,BRIDGE);for(const py of[37,49]){fillT(43,py,49,py+1,BRIDGE);for(let y=py;y<=py+1;y++)for(let x=43;x<=49;x++)block[y*N+XO+x]=0;}
 const S=(k,u,z,w,h,c,t,o)=>Object.assign({k,u,z,w,h,c,t},o||{});
 sbB(2,2,9,10,0,3,{style:'ware',num:'12',numK:'S'},{wall:'#4a4440',roof:'#2e2a28',name:'Warehouse',ex:'Warehouse 12. The roll-up doors are chained.'});
 sbB(12,3,19,10,0,4,{style:'ware',num:'7',numK:'S',signs:[S('S',120,150,70,18,'amber','HALVERSEN',{bfl:1})]},{wall:'#3e4446',roof:'#2a2e30',name:'Warehouse',ex:'Halversen Freight. Lights on, nobody home.'});
 prop('sbchim',10,6,{sbp:1,name:'Smokestack',ex:'Something is still burning in there.',H:620});SBL.rails=[[0,13,42,13],[34,0,34,27],[40,0,40,27]];
 sbB(2,16,9,22,0,3,{style:'ware',num:'3',numK:'S'},{wall:'#544a3e',roof:'#2e2a28',name:'Warehouse',ex:'A warehouse.'});
 // container yard: 40-foot boxes lying along the quay, in blocks with lanes between
 for(const bx of[28,30,32])for(const by of[0,8,16]){const r=hash(bx,by,9);if(r<.12)continue;prop('sbcont2',bx,by+1,{sbp:1,x2:bx+1,y2:by+6,n:1+Math.floor(hash(bx,by,10)*4),name:'Shipping containers',ex:'Forty-foot containers, stacked. Some have air holes cut in the sides.'});}
 for(const by of[2,14])prop('sbcont2',37,by,{sbp:1,x2:38,y2:by+5,n:1+Math.floor(hash(37,by,10)*2),name:'Shipping containers',ex:'Waiting for a ship that is not coming.'});
 prop('sbcrane2',34,7,{sbp:1,block:false,name:'Ship-to-shore crane',ex:'A container crane, painted red once. Its boom reaches out over the water.',G:6,W:4,H:620,back:6,out:16,carry:1});
 SBL.L.push({x:42,y:9,z:600,r:100,c:'#ffd090',s:{},lamp:1});SBL.L.push({x:48,y:9,z:600,r:100,c:'#ffd090',s:{},lamp:1});
 prop('sbboat',45,2,{sbp:1,L:14,W:5,HH:60,name:'Freighter',ex:'A rusting freighter. Lights in the wheelhouse.'});
 for(const[bx,by]of[[49,3],[52,3],[49,5],[55,3],[52,5]])prop('sbcont2',bx,by,{sbp:1,x2:bx+2,y2:by+1,n:1+Math.floor(hash(bx,by,11)*2),z:60,name:'Containers on deck',ex:'Containers lashed to the deck.'});
 for(const yy of[1,8,16,24])prop('sbboll',42,yy,{sbp:1,block:false,name:'Bollard',ex:'A mooring bollard.'});
 sbB(14,32,20,38,0,3,{lit:.35,shop:{E:{u:20,w:120,c:'pink'}},signs:[S('E',30,100,110,22,'pink','THE ANCHOR',{bfl:1}),S('E',170,40,24,60,'cyan','BAR',{vert:1})]},{wall:'#3a3238',roof:'#22202a',name:'The Anchor',ex:'A bar on the waterfront.'});
 sbB(14,41,20,46,0,2,{lit:.3,shop:{E:{u:16,w:100,c:'amber',shut:1,tag:'BAIT'}},signs:[S('E',20,70,90,18,'amber','BAIT & ICE',{boff:1})]},{wall:'#40463a',roof:'#22202a',name:'Bait shop',ex:'Closed. Maybe for good.'});
 sbB(14,49,20,55,0,4,{lit:.3,shop:{E:{u:30,w:120,c:'purple'}},signs:[S('E',40,150,24,90,'purple','ROOMS',{vert:1}),S('E',90,70,90,20,'cyan','PIER 9',{})]},{wall:'#2e3440',roof:'#22202a',name:'Pier 9',ex:'Rooms by the hour above a bar.'});
 for(let i=0;i<10;i++){const yy=32+i*2.5|0;prop('sbboll',42,yy,{sbp:1,block:false,name:'Post',ex:'A boardwalk post.'});}
 prop('sbboat',45,41,{sbp:1,L:3,W:1.2,HH:16,name:'Boat',ex:'A small boat, half full of water.'});
 for(const[x,y,c]of[[27,30,'cyan'],[27,36,'pink'],[27,44,'purple'],[27,52,'cyan'],[20,14,'warm'],[27,4,'warm'],[27,20,'warm']])sbAddLamp(x,y,c);
 SBL.W=[43,0,62,58];for(let i=0;i<4;i++)SBL.P.push([21+hash(i,1,62)*6,hash(i,2,62)*58,.5+hash(i,3,62),.3+hash(i,4,62)*.4]);
 computeTcol();for(let y=0;y<=58;y++)for(let x=0;x<=62;x++){const i=y*N+XO+x,ty=tile[i],j=hash(x,y,5)*6;tcol[i]=ty===ROAD?'rgb('+(26+j|0)+','+(26+j|0)+','+(36+j|0)+')':ty===SIDE?'rgb('+(52+j|0)+','+(50+j|0)+','+(54+j|0)+')':ty===BRIDGE?'rgb('+(70+j|0)+','+(54+j|0)+','+(40+j|0)+')':'rgb('+(40+j|0)+','+(38+j|0)+','+(42+j|0)+')';}
 SC.sabledock={tile:tile.slice(),block:block.slice(),bmask:bmask.slice(),objs:objs.slice(),tcol:tcol.slice(),wn:[],ww:[],wy:14};SBL.DL=SBL.L.slice();SBL.DP=SBL.P.slice();SBL.DW=SBL.W;SBL.DR=SBL.rails;SBL.W=null;SBL.rails=null;OFS=oo;}

/* ---- realistic containers and a ship-to-shore crane ---- */
function sbFaces(x0,y0,x1,y1,z,h,fn){const g=quad(x0,y0,x1,y1,z);for(const[a,b,nx,ny]of EDGES){const f=faceK(nx,ny);if(!f.vis)continue;let A=g[a],B=g[b];if(B[0]<A[0]){const T=A;A=B;B=T;}const L=(nx?Math.abs(y1-y0):Math.abs(x1-x0)),Wp=L*32;ctx.save();ctx.transform((B[0]-A[0])/Wp,(B[1]-A[1])/Wp,0,KH,A[0],A[1]);fn(nx,ny,Wp,h,f.k);ctx.restore();}}
const CONT=[['#8e3b2c','KAIZEN LINES'],['#2e5672','NOVA CARGO'],['#5c6a3a','HALVERSEN'],['#a8622a','ORIENT BAY'],['#6a6e74',''],['#3a5a4c','SABLE PORT'],['#7a2e34',''],['#c8b88a','']];
function sbContainer(x0,y0,x1,y1,z,id){const H=48,[col,txt]=CONT[Math.floor(hash(id,1,1)*CONT.length)],long=Math.abs(y1-y0)>Math.abs(x1-x0);
 drawBox(x0,y0,x1,y1,z,H,[shade(col,10),col,shade(col,-18)]);
 sbFaces(x0,y0,x1,y1,z,H,(nx,ny,Wp,h,k)=>{const isLong=long?nx!==0:ny!==0;
  ctx.fillStyle='rgba(0,0,0,.28)';ctx.fillRect(0,-h,Wp,2.5);ctx.fillRect(0,-3,Wp,3);ctx.fillRect(0,-h,3,h);ctx.fillRect(Wp-3,-h,3,h);
  ctx.fillStyle='rgba(0,0,0,.45)';for(const u of[0,Wp-5])for(const v of[-h,-6]){ctx.fillRect(u,v,5,6);}
  if(isLong){ctx.fillStyle='rgba(0,0,0,.16)';for(let u=5;u<Wp-5;u+=5)ctx.fillRect(u,-h+3,2,h-6);ctx.fillStyle='rgba(255,255,255,.05)';for(let u=7;u<Wp-5;u+=5)ctx.fillRect(u,-h+3,1,h-6);
   for(let j=0;j<Wp/40;j++){const u=hash(id,j,5)*Wp;ctx.fillStyle='rgba(90,40,20,.25)';ctx.fillRect(u,-h+3,2+hash(id,j,6)*3,h*(.3+hash(id,j,7)*.6));}
   if(txt&&hash(id,2,3)<.85){ctx.save();ctx.globalAlpha=.55;ctx.fillStyle='#e8e2d4';ctx.font='bold 13px Verdana';ctx.fillText(txt,Wp*.12,-h*.45);ctx.font='8px Verdana';ctx.fillText((''+(1e6+Math.floor(hash(id,3,4)*8e6))).slice(0,7)+' 45G1',Wp*.12,-h*.2);ctx.restore();}}
  else{ctx.fillStyle='rgba(0,0,0,.25)';ctx.fillRect(Wp/2-.5,-h+3,1.5,h-6);ctx.strokeStyle='rgba(20,20,20,.7)';ctx.lineWidth=1.2;ctx.beginPath();for(const u of[Wp*.2,Wp*.38,Wp*.62,Wp*.8]){ctx.moveTo(u,-h+4);ctx.lineTo(u,-4);}ctx.stroke();ctx.fillStyle='rgba(30,30,30,.8)';for(const u of[Wp*.2,Wp*.38,Wp*.62,Wp*.8])ctx.fillRect(u-2,-h*.5,4,3);ctx.fillStyle='rgba(0,0,0,.4)';for(const v of[-h*.8,-h*.2]){ctx.fillRect(4,v,3,4);ctx.fillRect(Wp-7,v,3,4);}}});
 const g=quad(x0,y0,x1,y1,z+H);ctx.strokeStyle='rgba(0,0,0,.3)';ctx.lineWidth=1;ctx.beginPath();const n=Math.round((long?Math.abs(y1-y0):Math.abs(x1-x0))*3);for(let i=1;i<n;i++){const f=i/n;const a=long?[g[0][0]+(g[3][0]-g[0][0])*f,g[0][1]+(g[3][1]-g[0][1])*f]:[g[0][0]+(g[1][0]-g[0][0])*f,g[0][1]+(g[1][1]-g[0][1])*f],b=long?[g[1][0]+(g[2][0]-g[1][0])*f,g[1][1]+(g[2][1]-g[1][1])*f]:[g[3][0]+(g[2][0]-g[3][0])*f,g[3][1]+(g[2][1]-g[3][1])*f];ctx.moveTo(a[0],a[1]);ctx.lineTo(b[0],b[1]);}ctx.stroke();}
function sbStack(o){const n=o.n||1,z0=o.z||0;for(let i=0;i<n;i++)sbContainer(o.x1+.08,o.y1+.06,o.x2+.92,o.y2+.94,z0+i*48,o.id*7+i);const c=iso((o.x1+o.x2+1)/2,(o.y1+o.y2+1)/2);return[c[0]-50,c[1]-30-n*48*KH,100,40+n*48*KH];}
function sbSTS(o,t){const x=o.x1,y=o.y1,G=o.G||6,W=o.W||3,H=o.H||520,back=o.back||7,out=o.out||14,RED='#a8342a',RED2='#7e261e',RED3='#c8463a',WH='#d8d4cc';
 const beam=(ax,ay,bx,by,z,th,c)=>drawBox(Math.min(ax,bx),Math.min(ay,by),Math.max(ax,bx),Math.max(ay,by),z,th,c||[RED3,RED,RED2]);
 const legs=[[x,y],[x,y+W],[x+G,y],[x+G,y+W]];
 for(const[a,b]of legs){drawBox(a-.25,b-.5,a+.25,b+.5,0,18,['#3a3a40','#4a4a50','#2a2a30']);}
 const legOrder=legs.slice().sort((p,q)=>(p[0]+p[1])-(q[0]+q[1]));
 for(const[a,b]of legOrder)beam(a-.22,b-.22,a+.22,b+.22,18,H-18);
 for(const b of[y,y+W]){beam(x,b-.2,x+G,b+.2,60,22);beam(x,b-.2,x+G,b+.2,H*.62,26);const p=P3(x,b,70),q=P3(x+G,b,H*.6),p2=P3(x+G,b,70),q2=P3(x,b,H*.6);ctx.strokeStyle=RED2;ctx.lineWidth=2;ctx.beginPath();ctx.moveTo(p[0],p[1]);ctx.lineTo(q[0],q[1]);ctx.moveTo(p2[0],p2[1]);ctx.lineTo(q2[0],q2[1]);ctx.stroke();}
 for(const a of[x,x+G])beam(a-.2,y,a+.2,y+W,H*.62,22);
 for(const b of[y+.1,y+W-.5])beam(x-back,b,x+G+out,b+.4,H,30,[WH,'#bab6ae','#8a8680']);
 for(let k=0;k<=Math.floor((G+back+out)/2);k++){const xx=x-back+k*2;for(const b of[y+.3,y+W-.3]){const p=P3(xx,b,H),q=P3(xx+1,b,H+30),r=P3(xx+2,b,H);ctx.strokeStyle='#8a8680';ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(p[0],p[1]);ctx.lineTo(q[0],q[1]);ctx.lineTo(r[0],r[1]);ctx.stroke();}}
 drawBox(x-back+.3,y-.2,x-back+3.5,y+W+.2,H+30,70,['#d8d4cc','#bab6ae','#8a8680']);const mh=P3(x-back+1.9,y+W+.2,H+80);ctx.fillStyle='rgba(0,0,0,.5)';ctx.font='bold 11px Verdana';ctx.fillText('SP-04',mh[0]-14,mh[1]);
 const apx=x+G-.3;for(const b of[y+.2,y+W-.2]){const p=P3(apx-1.5,b,H+30),q=P3(apx,b,H+230),r=P3(apx+1.5,b,H+30);ctx.strokeStyle=RED;ctx.lineWidth=4;ctx.beginPath();ctx.moveTo(p[0],p[1]);ctx.lineTo(q[0],q[1]);ctx.lineTo(r[0],r[1]);ctx.stroke();
  const tip=P3(x+G+out,b,H+30),bk=P3(x-back,b,H+30);ctx.strokeStyle='#2a2a2e';ctx.lineWidth=1.2;ctx.beginPath();ctx.moveTo(q[0],q[1]);ctx.lineTo(tip[0],tip[1]);ctx.moveTo(q[0],q[1]);ctx.lineTo(P3(x+G+out*.55,b,H+30)[0],P3(x+G+out*.55,b,H+30)[1]);ctx.moveTo(q[0],q[1]);ctx.lineTo(bk[0],bk[1]);ctx.stroke();}
 const tx=x+G+out*(.45+.15*Math.sin(t*.15));drawBox(tx-.8,y+.1,tx+.8,y+W-.1,H-26,26,['#d8d4cc','#bab6ae','#8a8680']);const cab=P3(tx,y+W-.1,H-14);ctx.fillStyle='rgba(255,214,150,.85)';ctx.fillRect(cab[0]-4,cab[1]-4,7,5);
 const sz=H*.38;for(const dy of[.6,W-.6]){const a=P3(tx,y+dy,H-26),b=P3(tx,y+dy,sz+70);line(a,b,'#1a1a1e',1);}drawBox(tx-.9,y+.3,tx+.9,y+W-.3,sz+56,8,['#e0c040','#c8a830','#9a8020']);if(o.carry)sbContainer(tx-1,y+.4,tx+1,y+W-.4,sz,o.id*13+5);
 const tp=P3(apx,y+W/2,H+240);if(Math.sin(t*2.2)>0){circ(tp[0],tp[1],3.5,'#ff3f3f');ctx.save();ctx.globalCompositeOperation='lighter';circ(tp[0],tp[1],12,'rgba(255,60,60,.35)');ctx.restore();}
 for(const fx of[x+G+2,x+G+8]){const fl=P3(fx,y+W,H-4);ctx.save();ctx.globalCompositeOperation='lighter';const g=ctx.createRadialGradient(fl[0],fl[1],0,fl[0],fl[1],22);g.addColorStop(0,'rgba(255,210,140,.8)');g.addColorStop(1,'rgba(255,210,140,0)');ctx.fillStyle=g;ctx.beginPath();ctx.arc(fl[0],fl[1],22,0,7);ctx.fill();ctx.restore();}
 const c=P3(x+G/2,y+W/2,0);return[c[0]-80,c[1]-H*KH,160,H*KH];}

/* ---- the cathedral with pixel-screen windows ---- */
SBL.cm='ads';
function sbPix(mode,u,v,t,sd){const hsl=(hh,s2,l)=>'hsl('+((hh%360+360)%360|0)+','+s2+'%,'+l+'%)';
 if(mode==='glitch'){const r=hash(u,v,sd+Math.floor(t*6)%5);if(hash(u,v,sd)<.35)return'#060508';if(hash(Math.floor(t*4),v,sd)<.06)return r<.5?'#e8e8f0':'#202028';const base=sbPix('saints',u,v,t,sd);return r<.12?'#ff3fd0':r<.18?'#3ff2ff':base;}
 if(mode==='ads'){return sbPix('saints',u,v,t,sd);const cyc=(t+sd*3)%14;if(cyc>11){const k=(u+v+Math.floor(t*3))%6;return v<3?(k<3?'#ff3fd0':'#ff8ae8'):(hash(u,v,7)<.5?'#3ff2ff':'#1a0a2a');}return sbPix('saints',u,v,t,sd);}
 if(mode==='abstract'){const a=Math.sin(u*.5+t*.7+sd)+Math.sin(v*.35-t*.5)+Math.sin((u+v)*.25+t*.3);return hsl(200+a*60+t*8,70,28+a*9);}
 // saints: a simple robed figure with a halo, framed by a border, colours slowly shifting
 const W=7,H=16,cx=3,hue=(t*6+sd*40);if(u===0||u===W-1||v===0)return hsl(hue+40,60,30);
 if(Math.hypot(u-cx,v-3)<2.2&&Math.hypot(u-cx,v-3)>1.2)return hsl(48,90,62);if(Math.hypot(u-cx,v-3.2)<1.3)return hsl(25,40,55);
 if(v>=5&&v<=13&&Math.abs(u-cx)<=Math.min(2.5,(v-3)*.35))return hsl(hue+(v>9?200:0),70,40);if(v>=14)return hsl(hue+120,50,22);return hsl(hue+220,55,18+((u+v)%2)*4);}
function sbLancet(x,y,w,hh){ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(x,y-hh+w*.6);ctx.quadraticCurveTo(x,y-hh,x+w/2,y-hh-w*.2);ctx.quadraticCurveTo(x+w,y-hh,x+w,y-hh+w*.6);ctx.lineTo(x+w,y);ctx.closePath();}
function sbScreenFill(x,y,w,hh,t,sd,cols,rows,fg){const cw=w/cols,ch=(hh+w*.2)/rows,WM=fg?sbFrontMode(fg,t):SBL.cm==='ads'?sbWinMode(sd,t):{m:SBL.cm};for(let i=0;i<cols;i++)for(let j=0;j<rows;j++){const c=WM.m==='ad'?sbAdPix(WM.ad,WM.ph,i,j):sbPix(WM.m,i,j,t,sd);ctx.fillStyle=c;ctx.fillRect(x+i*cw,y-hh-w*.2+j*ch,cw+.4,ch+.4);}ctx.fillStyle='rgba(0,0,0,.25)';for(let i=1;i<cols;i++)ctx.fillRect(x+i*cw-.3,y-hh-w*.2,.6,hh+w*.2);for(let j=1;j<rows;j++)ctx.fillRect(x,y-hh-w*.2+j*ch-.3,w,.6);}
function sbCathFace(b,k,Wp,h,t,sd){ctx.fillStyle=b.wall;ctx.fillRect(0,-h,Wp,h);ctx.strokeStyle='rgba(0,0,0,.14)';ctx.lineWidth=1;ctx.beginPath();for(let v=8;v<h;v+=8){ctx.moveTo(0,-v);ctx.lineTo(Wp,-v);}ctx.stroke();
 for(let j=0;j<Wp/10;j++){ctx.fillStyle='rgba(0,0,0,.12)';ctx.fillRect(hash(sd,j,1)*Wp,-h,2+hash(sd,j,2)*4,h*(.2+hash(sd,j,3)*.8));}
 const bay=64;for(let u=0;u<=Wp;u+=bay){ctx.fillStyle='rgba(0,0,0,.28)';ctx.fillRect(u-5,-h,10,h);ctx.fillStyle='rgba(255,255,255,.05)';ctx.fillRect(u-5,-h,2,h);}
 const tall=b.neon.tower?h*.18:h*.55,ww=b.neon.tower?16:24;
 const BLK=((b.neon.blk&&b.neon.blk[k])||[]).concat(b.neon.door===k?[[Wp/2-30,Wp/2+30]]:[]);
 for(let u=bay/2-ww/2,i=0;u+ww<Wp-4;u+=bay,i++){if(BLK.some(q=>u+ww>q[0]-10&&u<q[1]+10))continue;const y0=-(b.neon.tower?h*.62:h*.14);ctx.save();sbLancet(u,y0,ww,tall);ctx.fillStyle='#1a1612';ctx.fill();ctx.clip();sbScreenFill(u,y0,ww,tall,t,sd+i*3,7,16);ctx.restore();ctx.strokeStyle='#2a2622';ctx.lineWidth=2.5;sbLancet(u,y0,ww,tall);ctx.stroke();ctx.lineWidth=1;}
 if(b.neon.rose===k){const cx=Wp/2,cy=-h*.62,r=Math.min(30,Wp*.2);ctx.save();ctx.beginPath();ctx.arc(cx,cy,r,0,7);ctx.fillStyle='#1a1612';ctx.fill();ctx.clip();sbScreenFill(cx-r,cy+r,2*r,2*r*.85,t,sd+77,12,12);ctx.restore();ctx.strokeStyle='#2a2622';ctx.lineWidth=3;ctx.beginPath();ctx.arc(cx,cy,r,0,7);ctx.stroke();ctx.lineWidth=1;}
 if(b.neon.door===k){for(const[wi,ww2,yb,hh2]of[[1,26,-h*.24,h*.3],[2,20,-h*.64,h*.12]]){const u=Wp/2-ww2/2;ctx.save();sbLancet(u,yb,ww2,hh2);ctx.fillStyle='#1a1612';ctx.fill();ctx.clip();sbScreenFill(u,yb,ww2,hh2,t,sd+wi*11,7,16,wi);ctx.restore();ctx.strokeStyle='#2a2622';ctx.lineWidth=2.5;sbLancet(u,yb,ww2,hh2);ctx.stroke();ctx.lineWidth=1;}}
 if(b.neon.door===k){const cx=Wp/2,dw=40,dh=74;ctx.fillStyle='#14100c';ctx.beginPath();ctx.moveTo(cx-dw/2,0);ctx.lineTo(cx-dw/2,-dh+16);ctx.quadraticCurveTo(cx-dw/2,-dh,cx,-dh-6);ctx.quadraticCurveTo(cx+dw/2,-dh,cx+dw/2,-dh+16);ctx.lineTo(cx+dw/2,0);ctx.fill();ctx.fillStyle='#5a4632';for(const p of[-.6,-.3,0])ctx.fillRect(cx-dw*.6,-dh*(.5+p*.6)-3,dw*1.2,5);ctx.save();ctx.globalAlpha=.6;ctx.fillStyle='#c83a5a';ctx.font='bold 11px Verdana';ctx.fillText('NO GOD',cx+dw*.62,-46);ctx.fillText('HERE',cx+dw*.62,-32);ctx.restore();}
 if(SBL.v==='A')sbDamage(b,k,Wp,h,sd);}
function sbCathGround(t){if(!SBL.CW)return;if(SBL.CWW){sbFloorPix(SBL.CWW,t);return;}ctx.save();ctx.globalCompositeOperation='lighter';for(const w of SBL.CW){if(!faceK(w.n[0],w.n[1]).vis)continue;const cols=4,rows=6;for(let i=0;i<cols;i++)for(let j=0;j<rows;j++){const c=sbPix(SBL.cm,i*2,j*2+2,t,w.sd);const px=w.x+w.n[0]*(.2+j*.35)+(w.n[1]?(i-1.5)*.18:0),py=w.y+w.n[1]*(.2+j*.35)+(w.n[0]?(i-1.5)*.18:0);const q=quad(px,py,px+.2,py+.3);ctx.globalAlpha=.55*(1-j/rows);poly(q,c);}}ctx.restore();}
function sableChurch(){const oo=OFS;OFS=[0,0];tile.fill(VOID);block.fill(1);bmask.fill(0);objs.length=0;SBL.L=[];SBL.P=[];SBL.CW=[];
 fillT(0,0,60,60,DIRT);for(let y=0;y<=60;y++)for(let x=0;x<=60;x++){block[y*N+XO+x]=0;if(hash(x,y,88)<.5)tile[y*N+XO+x]=GRASS;}fillT(0,46,60,49,ROAD);fillT(0,44,60,45,SIDE);fillT(0,50,60,51,SIDE);fillT(26,36,30,43,PLAZA);
 const cath=(x1,y1,x2,y2,h,fl,o,n)=>sbB(x1,y1,x2,y2,h,fl,Object.assign({style:'cath'},n||{}),Object.assign({wall:'#5e5a54',roof:'#2e2c2e',noAC:1,noTag:1,name:'St Gall Cathedral',ex:'A cathedral. The windows are screens now. Nobody turned them off.',keepH:1},o||{}));
 const nave=cath(25,14,29,26,210,1,{gable:70});
 cath(21,17,24,20,180,1,{gable:56});cath(30,17,33,20,180,1,{gable:56});
 sbB(26,27,28,29,400,1,{style:'cath',tower:1,door:'S'},{wall:'#5a5650',roof:'#2e2c2e',noAC:1,noTag:1,keepH:1,name:'St Gall Cathedral',ex:'The bell is gone. Something hums where it used to hang.',rest:1,restSc:'sablenave',doorTile:[27,30]});SBL.L.push({x:27.5,y:28.5,z:440,r:70,c:'#3ff2ff',s:{},holo:1});
 sbCathBlock();sbCathWins();
 for(let y=15;y<=25;y+=2){if(y>=16&&y<=20)continue;SBL.CW.push({x:25,y:y+.5,n:[-1,0],sd:hash(y,1,5)*9});SBL.CW.push({x:30,y:y+.5,n:[1,0],sd:hash(y,2,5)*9});}
 for(const w of SBL.CW)SBL.L.push({x:w.x+w.n[0]*.3,y:w.y,z:110,r:34,c:'#b8a8ff',s:{k:w.n[0]<0?'W':'E'},n:w.n,w:24});
 prop('sbrub',21,24,{sbp:1,x2:23,y2:26,block:false,name:'Rubble',ex:'Fallen stone from the roof.'});prop('sbrub',31,23,{sbp:1,x2:32,y2:25,block:false,name:'Rubble',ex:'Stone and lead from the gutters.'});
 for(const[x,y]of[[16,30],[40,22],[14,12],[42,34],[20,40]])prop('bare',x,y,{name:'Dead tree',ex:'A dead tree.'});
 for(let x=10;x<=46;x++)if(x<26||x>30)prop('sbfence',x,42,{sbp:1,x2:x,ew:1,block:false,name:'Iron railing',ex:'Railings, most bent.'});
 for(const[x,y,on]of[[12,44,0],[28,44,1],[44,44,0]])sbAddLamp2(x,y,on);
 sbFavCluster(2,30,12,41,3);sbFavCluster(44,28,56,41,4);
 computeTcol();for(let y=0;y<=60;y++)for(let x=0;x<=60;x++){const i=y*N+XO+x,ty=tile[i],j=hash(x,y,5)*6;tcol[i]=ty===ROAD?'rgb('+(30+j|0)+','+(30+j|0)+','+(34+j|0)+')':ty===SIDE||ty===PLAZA?'rgb('+(52+j|0)+','+(50+j|0)+','+(52+j|0)+')':ty===GRASS?'rgb('+(36+j|0)+','+(38+j|0)+','+(30+j|0)+')':'rgb('+(44+j|0)+','+(40+j|0)+','+(36+j|0)+')';}
 SC.sablechurch={tile:tile.slice(),block:block.slice(),bmask:bmask.slice(),objs:objs.slice(),tcol:tcol.slice(),wn:[],ww:[],wy:14};SBL.CL=SBL.L.slice();SBL.CP=SBL.P.slice();SBL.CWS=SBL.CW;SBL.CW=null;OFS=oo;}

/* ads in the cathedral windows: mostly saints, some windows glitched; every 30 s a glitched window scrolls an ad from the city */
const PF={A:'0111010001111111000110001',B:'1111010001111101000111110',E:'1111110000111101000011111',F:'1111110000111101000010000',G:'0111110000100111000101111',H:'1000110001111111000110001',I:'0111000100001000010001110',K:'1000110010111001001010001',L:'1000010000100001000011111',M:'1000111011101011000110001',N:'1000111001101011001110001',O:'0111010001100011000101110',R:'1111010001111101001010001',S:'0111110000011100000111110',T:'1111100100001000010000100',U:'1000110001100011000101110',V:'1000110001100010101000100',W:'1000110001101011101110001',Y:'1000101010001000010000100',Z:'1111100010001000100011111',' ':'0000000000000000000000000'};
const CADS=['NOVA FEEL NOTHING','KAIZEN BUY TOMORROW','NOVA ALWAYS ON','MEGAMART','HALVERSEN','VOLT','KAIZEN LINES'];
function sbWinMode(id,t){if(SBL.naveAd&&id===SBL.naveAd.id){const ph=(performance.now()-SBL.naveAd.t0)/1000;if(ph>=0)return{m:'ad',ad:SBL.naveAd.ad,ph};}if(SBL.forceAd&&Math.floor(id)%2===0)return{m:'ad',ad:CADS[Math.floor(id)%CADS.length],ph:SBL.forceAd};const glitched=hash(id,5,5)<.4;if(!glitched)return{m:'saints'};const slot=Math.floor(t/30),ph=t-slot*30;if(ph<9&&hash(slot,7,Math.round(id*13))<.12)return{m:'ad',ad:CADS[Math.floor(hash(slot,8,Math.round(id))*CADS.length)],ph};return{m:'glitch'};}
function sbAdPix(ad,ph,u,v){const rows=ad.length*6,off=Math.floor(ph*7)-16;const r=v+off;if(r<0||r>=rows||u<1||u>5)return(u+v+Math.floor(ph*4))%5===0?'#2a0a3a':'#14061e';const li=Math.floor(r/6),lr=r%6,ch=PF[ad[li]]||PF[' '];if(lr===5)return'#14061e';return ch[lr*5+(u-1)]==='1'?(li%2?'#3ff2ff':'#ff4fd8'):'#1e0830';}

/* hide windows wherever another part of the cathedral stands against that wall */
function sbCathBlock(){const parts=objs.filter(o=>o.kind==='b'&&o.neon&&o.neon.style==='cath');
 for(const p of parts){p.neon.blk={};for(const k of'NESW'){const S=p.sd[k],dx=S.b[0]-S.a[0],dy=S.b[1]-S.a[1],L=Math.hypot(dx,dy),ux=dx/L,uy=dy/L,out=[];
  for(const q of parts){if(q===p)continue;const touch=k==='E'?q.x1===p.x2+1:k==='W'?q.x2+1===p.x1:k==='S'?q.y1===p.y2+1:q.y2+1===p.y1;if(!touch)continue;
   const c=k==='E'||k==='W'?[[S.a[0],q.y1],[S.a[0],q.y2+1]]:[[q.x1,S.a[1]],[q.x2+1,S.a[1]]];const us=c.map(pt=>((pt[0]-S.a[0])*ux+(pt[1]-S.a[1])*uy)*32);const u0=Math.max(0,Math.min(...us)),u1=Math.min(L*32,Math.max(...us));if(u1>u0)out.push([u0,u1]);}
  p.neon.blk[k]=out;}}}

/* the two front windows over the door: always glitching, and every 30 s one of them scrolls an ad (they take turns) */
function sbFrontMode(wi,t){const slot=Math.floor(t/30),ph=t-slot*30;if((slot%2)+1===wi&&ph>=10&&ph<19)return{m:'ad',ad:CADS[slot%CADS.length],ph:ph-10};if(SBL.forceAd&&wi===1)return{m:'ad',ad:CADS[1],ph:SBL.forceAd};return{m:'glitch'};}

/* open belfry on the bell tower, with a hologram bell inside, then the spire */
function sbBelfry(b,t){const h=b.h,x0=b.x1,y0=b.y1,x1=b.x2+1,y1=b.y2+1,BH=130,ST=['#6a665e','#7a766c','#56524c'];
 const posts=[[x0,y0],[x1-.24,y0],[x1-.24,y1-.24],[x0,y1-.24]].map(p=>({p,d:toView(p[0]+.12,p[1]+.12).reduce((a,c)=>a+c)})).sort((a,c)=>a.d-c.d);
 drawBox(x0-.08,y0-.08,x1+.08,y1+.08,h,8,ST);
 const post=q=>{drawBox(q.p[0],q.p[1],q.p[0]+.24,q.p[1]+.24,h+8,BH-8,ST);};
 post(posts[0]);post(posts[1]);
 // the hologram bell, swinging a little
 const cx=(x0+x1)/2,cy=(y0+y1)/2,top=P3(cx,cy,h+BH*.58),sw=Math.sin(t*1.3)*.16,fl=.75+.25*Math.sin(t*29)*Math.sin(t*7);
 ctx.save();ctx.globalCompositeOperation='lighter';ctx.translate(top[0],top[1]);ctx.rotate(sw);const H=58,R=30;
 const bell=()=>{ctx.beginPath();ctx.moveTo(-5,0);ctx.bezierCurveTo(-R*.4,H*.08,-R*.5,H*.28,-R*.58,H*.5);ctx.bezierCurveTo(-R*.66,H*.74,-R,H*.88,-R-2,H);ctx.lineTo(R+2,H);ctx.bezierCurveTo(R,H*.88,R*.66,H*.74,R*.58,H*.5);ctx.bezierCurveTo(R*.5,H*.28,R*.4,H*.08,5,0);ctx.closePath();};
 const g=ctx.createLinearGradient(0,0,0,H);g.addColorStop(0,'rgba(63,242,255,'+(.18*fl).toFixed(3)+')');g.addColorStop(1,'rgba(63,242,255,'+(.42*fl).toFixed(3)+')');bell();ctx.fillStyle=g;ctx.fill();
 ctx.strokeStyle='rgba(140,250,255,'+(.9*fl).toFixed(3)+')';ctx.lineWidth=1.3;bell();ctx.stroke();
 ctx.strokeStyle='rgba(63,242,255,'+(.45*fl).toFixed(3)+')';ctx.lineWidth=.8;for(const k of[.35,.6,.82]){const y=H*k,wd=6+(R-4)*Math.pow(k,1.6);ctx.beginPath();ctx.ellipse(0,y,wd,wd*.28,0,0,7);ctx.stroke();}
 ctx.beginPath();ctx.ellipse(0,H,R+2,(R+2)*.3,0,0,7);ctx.stroke();ctx.fillStyle='rgba(255,90,215,'+(.8*fl).toFixed(3)+')';ctx.beginPath();ctx.arc(Math.sin(t*1.3+1)*4,H+4,3,0,7);ctx.fill();
 ctx.fillStyle='rgba(0,0,0,.22)';for(let v=0;v<H+4;v+=3)ctx.fillRect(-R-4,v,2*R+8,1);
 const ph=(t%4)/4;if(ph<.6){ctx.strokeStyle='rgba(63,242,255,'+(.4*(1-ph/.6)).toFixed(3)+')';ctx.lineWidth=1.2;ctx.beginPath();ctx.ellipse(0,H,R+4+ph*70,(R+4+ph*70)*.3,0,0,7);ctx.stroke();}
 ctx.restore();ctx.save();ctx.globalCompositeOperation='lighter';const gg=ctx.createRadialGradient(top[0],top[1]+30,0,top[0],top[1]+30,60);gg.addColorStop(0,'rgba(63,242,255,.18)');gg.addColorStop(1,'rgba(63,242,255,0)');ctx.fillStyle=gg;ctx.beginPath();ctx.arc(top[0],top[1]+30,60,0,7);ctx.fill();ctx.restore();
 post(posts[2]);post(posts[3]);
 // arches between the posts on the near sides
 for(const[a,c2,nx,ny]of EDGES){const f=faceK(nx,ny);if(!f.vis)continue;const g2=quad(x0,y0,x1,y1,h+BH-26),p=g2[a],q=g2[c2],m=[(p[0]+q[0])/2,(p[1]+q[1])/2-14*KH];ctx.strokeStyle=f.k<0?'#7a766c':'#56524c';ctx.lineWidth=5;ctx.beginPath();ctx.moveTo(p[0],p[1]);ctx.quadraticCurveTo(m[0],m[1]-6,q[0],q[1]);ctx.stroke();ctx.lineWidth=1;}
 drawBox(x0-.12,y0-.12,x1+.12,y1+.12,h+BH,10,ST);
 // the spire
 const ap=P3(cx,cy,h+BH+190),g3=quad(x0+.05,y0+.05,x1-.05,y1-.05,h+BH+10);for(const[a,c2,nx,ny]of EDGES){const f=faceK(nx,ny);if(!f.vis)continue;poly([g3[a],g3[c2],ap],f.k<0?'#4a4640':'#36322e','rgba(0,0,0,.45)');}
 line(ap,[ap[0],ap[1]-18],'#8a7a50',2);line([ap[0]-6,ap[1]-12],[ap[0]+6,ap[1]-12],'#8a7a50',2);}

/* ---------- St Gall Cathedral inside: the same sit-down visit as St Columba's ----------
   same footprint as St Columba's so the walk up the aisle (chapIn) and the sit at (18,15) work unchanged */
function sableNave(){const oo=OFS;OFS=[0,0];tile.fill(VOID);block.fill(1);bmask.fill(0);objs.length=0;const LL=SBL.L;SBL.L=[];
 fillT(16,12,23,23,CFLOOR);fillT(19,24,20,24,CFLOOR);for(let y=12;y<=23;y++)for(let x=16;x<=23;x++)block[y*N+XO+x]=0;block[24*N+XO+19]=0;block[24*N+XO+20]=0;
 const CW={wall:'#4e4a46',roof:'#1c1a1e',noAC:1,noTag:1,keepH:1,name:'Cathedral wall',ex:'Stone. The screens set into it are still running.'};
 const wn=sbB(15,11,24,11,230,1,{style:'cath',dmg:0},Object.assign({},CW)),ww=sbB(15,12,15,24,230,1,{style:'cath',dmg:0},Object.assign({},CW));
 for(const b of[wn,ww]){delete b.h0;b.neon.blk={N:[[0,9999]],E:[],W:[[0,9999]],S:[]};}
 ww.neon.blk.S=[[0,9999]];wn.neon.blk.E=[[0,9999]];wn.neon.blk.W=[[0,9999]];ww.neon.blk.N=[[0,9999]];
 bld(Object.assign({x1:16,y1:24,x2:18,y2:24,h:10,low:1},CW));bld(Object.assign({x1:21,y1:24,x2:24,y2:24,h:10,low:1},CW));bld(Object.assign({x1:24,y1:12,x2:24,y2:23,h:10,low:1},CW));
 prop('altar',18,12,{x2:21,name:'Altar',ex:'The altar. Somebody took the cloth and the candlesticks a long time ago.'});
 for(const y of[15,17,19,21]){prop('pew',16,y,{x2:18,block:false,kb:1.2,name:'Pew',ex:'A pew. The screen light moves across it all night.',sit:y===15?1:0,sx:18,sy:15});for(let x=16;x<=18;x++)if(!(y===15&&x===18))block[y*N+XO+x]=1;}
 for(const y of[15,19,21])prop('pew',21,y,{x2:23,kb:1.2,sk:y===19?.22:0,name:'Pew',ex:y===19?'Knocked out of line. Nobody came back to fix it.':'A pew, gritty with plaster dust.'});
 prop('sbrub',21,17,{sbp:1,x2:23,y2:17,block:false,name:'Rubble',ex:'Stone from the roof.'});prop('plaster',17,23,{block:false,name:'Plaster',ex:'Plaster from the ceiling.'});prop('plaster',22,13,{block:false,name:'Plaster',ex:'Plaster and broken glass.'});
 prop('xdoor',19,24,{name:'Door',stand:[19,23],ex:'The tower door. The street is outside.'});
 computeTcol();SC.sablenave={tile:tile.slice(),block:block.slice(),bmask:bmask.slice(),objs:objs.slice(),tcol:tcol.slice()};
 // the screen windows on the two standing walls, for the light they throw
 SBL.NW=[];for(const[b,k,d]of[[wn,'S',[.18,1]],[ww,'E',[1,.22]]]){const S=b.sd[k],L=S.L*32,sd=b.id*31+k.charCodeAt(0),h=b.h,tall=h*.55,w=24,z0=h*.14;
  for(let u=32-w/2,i=0;u+w<L-4;u+=64,i++){const a=S.a,bb=S.b,at=v=>[a[0]+(bb[0]-a[0])*v/L,a[1]+(bb[1]-a[1])*v/L];SBL.NW.push({p0:at(u),p1:at(u+w),z0,z1:z0+tall+w*.2,sd:sd+i*3,d,n:S.n,s:k==='S'?.6:.55});}}
 SBL.NL=SBL.L;SBL.L=LL;OFS=oo;}
function sbWinPix(sd,i,j,t){const WM=sbWinMode(sd,t);return WM.m==='ad'?sbAdPix(WM.ad,WM.ph,i,j):sbPix(WM.m,i,j,t,sd);}
const SB_DUST=Array.from({length:110},(_,i)=>({w:i,s:hash(i,1,81),u:hash(i,2,82),v:hash(i,3,83),sp:.04+hash(i,4,84)*.1,ph:hash(i,5,85)*7}));
function drawNaveLight(t){
 ctx.save();ctx.setTransform(DPR,0,0,DPR,0,0);const vg=ctx.createRadialGradient(W/2,H/2,Math.min(W,H)*.2,W/2,H/2,Math.max(W,H)*.75);vg.addColorStop(0,'rgba(6,8,20,.45)');vg.addColorStop(1,'rgba(2,2,8,.9)');ctx.fillStyle=vg;ctx.fillRect(0,0,W,H);ctx.restore();
 ctx.save();ctx.globalCompositeOperation='lighter';
 // street light through the open door
 {const q=[P3(19,25,0),P3(21,25,0),P3(21.3,22,0),P3(18.7,22,0)],c0=P3(20,25,0),c1=P3(20,22,0),g=ctx.createLinearGradient(c0[0],c0[1],c1[0],c1[1]);g.addColorStop(0,'rgba(120,150,255,.16)');g.addColorStop(1,'rgba(120,150,255,0)');poly(q,g);}
 sbShafts(SBL.NW,t,1);sbFloorPix(SBL.NW,t);
 // dust turning in the beams
 for(const d of SB_DUST){const w=SBL.NW[d.w%SBL.NW.length];if(!faceK(w.n[0],w.n[1]).vis)continue;const s=(d.s+t*d.sp*.12)%1,u=(d.u+Math.sin(t*d.sp+d.ph)*.08+1)%1,v=(d.v+Math.cos(t*d.sp*.8+d.ph)*.06+1)%1;
  const x0=w.p0[0]+(w.p1[0]-w.p0[0])*u,y0=w.p0[1]+(w.p1[1]-w.p0[1])*u,z0=w.z0+(w.z1-w.z0)*v,f=fHit(x0,y0,z0,w.d,w.s),p=P3(x0+(f[0]-x0)*s,y0+(f[1]-y0)*s,z0*(1-s)),tw=.3+.3*Math.sin(t*1.7+d.ph*3);circ(p[0],p[1],.7+d.sp*4,'rgba(225,215,255,'+tw.toFixed(3)+')');}
 ctx.restore();if(hoverO&&hoverO.kind==='p'&&canAct(hoverO)){outlineObj(hoverO,t);propBody(hoverO,t);}}
// one screen scrolls an ad while you sit, so every visit gets one
function sbNaveSit(now){const w=SBL.NW[2];if(w)SBL.naveAd={id:w.sd,ad:CADS[Math.floor(Math.random()*CADS.length)],t0:now+900};}
try{SBL.gallDay=localStorage.getItem('marlowe-sable-gall')||'';}catch(_){SBL.gallDay='';}
function sbNaveOut(c){SBL.naveAd=null;sbGo(c.door[0],c.door[1],'sablechurch');setAng(c.ang);zoom=c.zoom;player.sit=false;player.run=c.run;cine=null;if(savedPitch!==null){setPitch(savedPitch);savedPitch=null;}restorePitch=false;camW.x=player.x;camW.y=player.y;chap=null;document.body.classList.remove('cut');
 perkOn.clear();nv=lvl('nerve');renderPerks();renderBars();let msg;if(SBL.gallDay!==dayKey()){const g=lvl('nerve')*10;addXp('nerve',g);SBL.gallDay=dayKey();try{localStorage.setItem('marlowe-sable-gall',SBL.gallDay);}catch(_){}msg='You gain '+g+' Nerve XP. You can gain more here tomorrow.';}else msg="You've already gained Nerve XP here today. More in "+untilReset()+'.';renderSkills();save();
 setTimeout(()=>dialog([{who:'narr',title:'ST GALL CATHEDRAL',text:'You sit in St Gall\'s for a while. The screens run their saints over the empty pews, and now and then one of them tries to sell you something. Nobody has switched them off. The quiet steadies you all the same. Your nerve is fully restored. '+msg}]),900);setTimeout(()=>{fadeTo=0;},250);}

/* every screen window throws its own picture as light: coloured shafts (split in 3 strips) and coloured squares on the ground */
const SBC=new Map();
function sbC3(c){let v=SBC.get(c);if(v)return v;if(c[0]==='#'){const h=c.length===4?c.slice(1).split('').map(x=>x+x).join(''):c.slice(1),n=parseInt(h,16);v=[(n>>16)&255,(n>>8)&255,n&255];}
 else{const m=c.match(/[\d.]+/g).map(Number),H=m[0]/360,S=m[1]/100,L=m[2]/100,q=L<.5?L*(1+S):L+S-L*S,p=2*L-q,f=tt=>{tt=(tt+1)%1;return tt<1/6?p+(q-p)*6*tt:tt<.5?q:tt<2/3?p+(q-p)*(2/3-tt)*6:p;};v=[f(H+1/3),f(H),f(H-1/3)].map(x=>Math.round(x*255));}
 SBC.set(c,v);return v;}
function sbWPx(w,i,j,t){const WM=w.fg?sbFrontMode(w.fg,t):sbWinMode(w.sd,t);return WM.m==='ad'?sbAdPix(WM.ad,WM.ph,i,j):sbPix(WM.m,i,j,t,w.sd);}
function sbWPt(w,u,z){return[w.p0[0]+(w.p1[0]-w.p0[0])*u,w.p0[1]+(w.p1[1]-w.p0[1])*u,z];}
function sbShafts(L,t,k){ctx.save();ctx.globalCompositeOperation='lighter';const C=7,R=16,ST=[[0,2],[2,5],[5,7]];
 for(const w of L){if(!faceK(w.n[0],w.n[1]).vis)continue;const fl=p=>fHit(p[0],p[1],p[2],w.d,w.s);
  for(const[c0,c1]of ST){let r=0,g=0,b=0,n=0,wt=0,mx=0,ls=0;for(let i=c0;i<c1;i++)for(let j=1;j<R;j+=2){const q=sbC3(sbWPx(w,i,j,t)),hi=Math.max(...q),lo=Math.min(...q),sw=(hi-lo)/255*hi/255+.02;r+=q[0]*sw;g+=q[1]*sw;b+=q[2]*sw;wt+=sw;ls+=hi/255;n++;}r/=wt;g/=wt;b/=wt;const lum=ls/n;mx=Math.max(r,g,b,1);
   const K=235/mx,rgb=[r*K|0,g*K|0,b*K|0].join(','),a=(.01+.065*Math.min(1,lum*1.6))*(k||1);
   const W4=[sbWPt(w,c0/C,w.z1),sbWPt(w,c1/C,w.z1),sbWPt(w,c1/C,w.z0),sbWPt(w,c0/C,w.z0)],W3=W4.map(p=>P3(p[0],p[1],p[2])),F3=W4.map(fl).map(p=>P3(p[0],p[1],0));
   const wc=[(W3[0][0]+W3[2][0])/2,(W3[0][1]+W3[2][1])/2],fc=[(F3[0][0]+F3[2][0])/2,(F3[0][1]+F3[2][1])/2],gg=ctx.createLinearGradient(wc[0],wc[1],fc[0],fc[1]);
   gg.addColorStop(0,'rgba('+rgb+','+a.toFixed(3)+')');gg.addColorStop(.6,'rgba('+rgb+','+(a*.55).toFixed(3)+')');gg.addColorStop(1,'rgba('+rgb+',0)');const hp=hull(W3.concat(F3)),cx=hp.reduce((q,p)=>q+p[0],0)/hp.length,cy=hp.reduce((q,p)=>q+p[1],0)/hp.length;for(const[sc,al]of[[.7,.34],[.85,.26],[1,.2],[1.16,.12],[1.34,.08]]){ctx.globalAlpha=al*1.15;poly(hp.map(p=>[cx+(p[0]-cx)*sc,cy+(p[1]-cy)*sc]),gg);}ctx.globalAlpha=1;}}
 ctx.restore();}
function sbFloorPix(L,t){ctx.save();ctx.globalCompositeOperation='lighter';const C=7,R=8;
 for(const w of L){if(!faceK(w.n[0],w.n[1]).vis)continue;const fl=p=>fHit(p[0],p[1],p[2],w.d,w.s);
  for(let i=0;i<C;i++)for(let j=0;j<R;j++){const c=sbWPx(w,i,j*2+1,t),q3=sbC3(c);if(q3[0]+q3[1]+q3[2]<40)continue;const z1=w.z1-(w.z1-w.z0)*j/R,z2=w.z1-(w.z1-w.z0)*(j+1)/R,u1=i/C,u2=(i+1)/C;
   const q=[sbWPt(w,u1,z1),sbWPt(w,u2,z1),sbWPt(w,u2,z2),sbWPt(w,u1,z2)].map(fl).map(p=>P3(p[0],p[1],0));ctx.globalAlpha=.16*(1-j/R*.45);poly(q,c);const qc=[(q[0][0]+q[2][0])/2,(q[0][1]+q[2][1])/2];ctx.globalAlpha=.06*(1-j/R*.45);poly(q.map(p=>[qc[0]+(p[0]-qc[0])*1.9,qc[1]+(p[1]-qc[1])*1.9]),c);}}
 ctx.restore();}
/* the outside windows, in the same places sbCathFace draws them */
function sbCathWins(){SBL.CWW=[];for(const p of objs){if(p.kind!=='b'||!p.neon||p.neon.style!=='cath')continue;const h=p.h,tw=p.neon.tower;
 for(const k of'NESW'){const S=p.sd[k],L=S.L*32,sd=p.id*31+k.charCodeAt(0),at=v=>[S.a[0]+(S.b[0]-S.a[0])*v/L,S.a[1]+(S.b[1]-S.a[1])*v/L],d=S.n,s=.55;
  const tall=tw?h*.18:h*.55,ww=tw?16:24,z0=tw?h*.62:h*.14,sc=z=>Math.min(.55,2.6*32/z),BLK=((p.neon.blk&&p.neon.blk[k])||[]).concat(p.neon.door===k?[[L/2-30,L/2+30]]:[]);
  for(let u=32-ww/2,i=0;u+ww<L-4;u+=64,i++){if(BLK.some(q=>u+ww>q[0]-10&&u<q[1]+10))continue;SBL.CWW.push({p0:at(u),p1:at(u+ww),z0,z1:z0+tall+ww*.2,sd:sd+i*3,d,n:S.n,s:sc(z0+tall+ww*.2)});}
  if(p.neon.door===k)for(const[wi,w2,yb,hh]of[[1,26,-h*.24,h*.3],[2,20,-h*.64,h*.12]]){const u=L/2-w2/2;SBL.CWW.push({p0:at(u),p1:at(u+w2),z0:-yb,z1:-yb+hh+w2*.2,sd:sd+wi*11,fg:wi,d,n:S.n,s:sc(-yb+hh+w2*.2)});}}}}

/* ---------- the plaza (step: plaza preview) ----------
   busiest spot in the city: market stalls, shop fronts, signs and screens all round.
   Four centrepiece options, switched with SBL.pc: A hologram statue, B giant screen, C dead fountain, D metro entrance */
SBL.pc='A';
const STALLS=[['NOODLES','pink','#7a2a5a',1],['CHIPS·MODS','cyan','#1e4a5a',0],['DUMPLINGS','amber','#6a4a1e',1],['PHONES','purple','#3e2a6a',0],['SKEWERS','red','#6a2222',1],['PARTS','cyan','#24404e',0],['RAMEN','pink','#6a2450',1],['BATTERIES','amber','#5a4a20',0],['TEA','cyan','#1e4a4a',1],['KNOCKOFFS','purple','#4a2a5a',0],['BAO','amber','#6a4a1e',1],['REPAIRS','cyan','#24404e',0]];
function sbStall(x,y,i,ss){const d=STALLS[i%STALLS.length],nm=d[0][0]+d[0].slice(1).toLowerCase().replace('·',' & ');const o=prop('sbstall',x,y,{sbp:1,x2:x+1,y2:y,name:ss===2?'Wrecked stall':ss===1?'Empty stall':nm+' stall',ex:ss===2?'A stall somebody took apart. Or something did.':ss===1?'Nobody has worked this stall in a while. The lights are dead.':d[3]?'Food under a tarp. It smells better than it looks.':'Tables of second-hand everything.',st:d,sd:i*7+x,ss:ss||0});if(!ss)SBL.L.push({x:x+1,y:y+.5,z:40,r:46,c:NC[d[1]],s:{}});return o;}
function sbPlazaProp(o,t){const x=o.x1,y=o.y1;
 if(o.type==='sbstall'&&o.ss===2){const x2=x+2,y2=y+1,sd=o.sd;
  drawBox(x+.15,y+.25,x+1.1,y2-.2,0,9,['#241f1c','#302a26','#1a1614']);drawBox(x+1.2,y+.3,x2-.15,y2-.25,0,5,['#241f1c','#302a26','#1a1614']);
  drawBox(x+.1,y+.15,x+.16,y+.21,0,46,['#3a3a40','#4a4a50','#2a2a30']);const lp=P3(x2-.13,y+.18,0),lt=P3(x2-.5,y+.4,38);line(lp,lt,'#4a4a50',2);
  poly([P3(x-.05,y+.05,48),P3(x+.9,y+.05,46),P3(x+1.2,y2,2),P3(x-.05,y2+.1,0)],shade(o.st[2],-.35),'rgba(0,0,0,.5)');
  ctx.fillStyle='rgba(0,0,0,.35)';for(let k=0;k<3;k++){const p=P3(x+.3+k*.25,y+.5+k*.1,20-k*6);ctx.fillRect(p[0]-3,p[1],6,9);}
  for(let i=0;i<7;i++){const gx=x+hash(sd,i,5)*2,gy=y-.3+hash(sd,i,6)*1.8,p=P3(gx,gy,0);ctx.fillStyle=['#3a2e26','#2e3640','#40302e','#353a2e','#55504a'][i%5];ctx.save();ctx.translate(p[0],p[1]);ctx.rotate(hash(sd,i,7)*3);ctx.fillRect(-4,-2,6+hash(sd,i,8)*6,3);ctx.restore();}
  const c=iso(x+1,y+.5);return[c[0]-36,c[1]-40,72,50];}
 if(o.type==='sbstall'){const d=o.st,dead=o.ss===1,col=dead?'#2a2830':NC[d[1]],tarp=dead?shade(d[2],-.3):d[2],x2=x+2,y2=y+1;
  drawBox(x+.1,y+.15,x2-.1,y2-.15,0,16,['#2a2622','#3a342c','#1e1a18']);
  // goods on the counter
  if(!dead)for(let i=0;i<5;i++){const gx=x+.25+i*.34,gy=y+.3+hash(o.sd,i,3)*.3;drawBox(gx,gy,gx+.18,gy+.2,16,3+hash(o.sd,i,4)*6,[['#5a4a3a','#3a4a5a','#5a3a4a','#4a5a3a'][i%4],'#6a6a6a','#2a2a2a']);}
  for(const[px,py]of[[x+.1,y+.15],[x2-.16,y+.15],[x+.1,y2-.2],[x2-.16,y2-.2]])drawBox(px,py,px+.06,py+.06,0,46,['#3a3a40','#4a4a50','#2a2a30']);
  // sloped tarp
  const q=[P3(x-.05,y+.05,50),P3(x2+.05,y+.05,50),P3(x2+.05,y2+.05,40),P3(x-.05,y2+.05,40)];poly(q,tarp,'rgba(0,0,0,.4)');
  ctx.fillStyle='rgba(0,0,0,.18)';for(let i=1;i<6;i++){const a=P3(x-.05+(x2-x+.1)*i/6,y+.05,50),b=P3(x-.05+(x2-x+.1)*i/6,y2+.05,40);line(a,b,'rgba(0,0,0,.2)',1);}
  // neon strip under the front edge and a little sign
  const fl=dead||(sbFlick(t,o.sd)&&o.sd%3===0);ctx.save();if(!dead)ctx.globalCompositeOperation='lighter';line(P3(x,y2+.05,39),P3(x2,y2+.05,39),fl?'rgba(255,255,255,.08)':col,2);
  for(let i=0;i<7;i++){const p=P3(x+.15+i*.28,y2+.05,37);circ(p[0],p[1]+Math.sin(i)*1.5,1.3,fl?'rgba(255,255,255,.1)':'rgba(255,240,200,.9)');}ctx.restore();
  const sp=P3(x+1,y2+.05,56);ctx.fillStyle='#0b0911';ctx.fillRect(sp[0]-22,sp[1]-9,44,11);ctx.save();ctx.shadowColor=col;ctx.shadowBlur=8;if(dead)ctx.shadowBlur=0;ctx.fillStyle=dead?'rgba(120,120,140,.25)':fl?'rgba(255,255,255,.25)':'#fff';ctx.font='bold 7px Verdana';ctx.textAlign='center';ctx.fillText(d[0],sp[0],sp[1]-1);ctx.restore();ctx.textAlign='left';
  if(d[3]&&!dead){for(let k=0;k<5;k++){const ph=(t*.4+k/5+o.sd*.13)%1,p=P3(x+1+Math.sin(t+k)*.15,y+.5,20+ph*50);circ(p[0]+ph*6,p[1],2+ph*5,'rgba(220,220,235,'+(.14*(1-ph)).toFixed(3)+')');}}
  const c=iso(x+1,y+.5);return[c[0]-36,c[1]-50,72,60];}
 if(o.type==='sbstatue'){const cx=x+1.5,cy=y+1.5;drawBox(x+.2,y+.2,x+2.8,y+2.8,0,10,['#3a3844','#4a4854','#2a2834']);drawBox(x+.7,y+.7,x+2.3,y+2.3,10,26,['#44424e','#54525e','#34323e']);
  const b=P3(cx,cy,36),fl=.8+.2*Math.sin(t*29)*Math.sin(t*6),gl=Math.sin(t*1.7)>.93?(hash(Math.floor(t*25),2,3)-.5)*14:0,turn=Math.cos(t*.25);
  ctx.save();ctx.globalCompositeOperation='lighter';const col='63,242,255';
  const g0=ctx.createRadialGradient(b[0],b[1],0,b[0],b[1],60);g0.addColorStop(0,'rgba('+col+',.35)');g0.addColorStop(1,'rgba('+col+',0)');ctx.fillStyle=g0;ctx.beginPath();ctx.ellipse(b[0],b[1],60,20,0,0,7);ctx.fill();
  ctx.translate(b[0]+gl,b[1]);ctx.scale(.55+.45*Math.abs(turn),1);
  const H=270,fig=()=>{ctx.beginPath();ctx.moveTo(-30,0);ctx.lineTo(-20,-H*.55);ctx.lineTo(-16,-H*.78);ctx.lineTo(-8,-H*.84);ctx.lineTo(8,-H*.84);ctx.lineTo(18,-H*.78);ctx.lineTo(30,-H*.62);ctx.lineTo(44,-H*.86);ctx.lineTo(52,-H*.84);ctx.lineTo(36,-H*.56);ctx.lineTo(22,-H*.52);ctx.lineTo(30,0);ctx.closePath();};
  const g=ctx.createLinearGradient(0,0,0,-H);g.addColorStop(0,'rgba('+col+','+(.3*fl).toFixed(3)+')');g.addColorStop(1,'rgba('+col+','+(.12*fl).toFixed(3)+')');fig();ctx.fillStyle=g;ctx.fill();ctx.strokeStyle='rgba(150,250,255,'+(.85*fl).toFixed(3)+')';ctx.lineWidth=1.4;fig();ctx.stroke();
  ctx.beginPath();ctx.arc(0,-H*.9,11,0,7);ctx.fillStyle='rgba('+col+','+(.22*fl).toFixed(3)+')';ctx.fill();ctx.stroke();
  ctx.strokeStyle='rgba('+col+','+(.35*fl).toFixed(3)+')';ctx.lineWidth=.8;for(const k of[.2,.4,.6]){ctx.beginPath();ctx.moveTo(-28+k*14,-H*k);ctx.lineTo(28-k*10,-H*k);ctx.stroke();}
  // the orb in the raised hand
  const op=[48,-H*.9];ctx.fillStyle='rgba(255,90,215,'+(.9*fl).toFixed(3)+')';ctx.beginPath();ctx.arc(op[0],op[1],6,0,7);ctx.fill();const og=ctx.createRadialGradient(op[0],op[1],0,op[0],op[1],26);og.addColorStop(0,'rgba(255,90,215,.4)');og.addColorStop(1,'rgba(255,90,215,0)');ctx.fillStyle=og;ctx.beginPath();ctx.arc(op[0],op[1],26,0,7);ctx.fill();
  ctx.fillStyle='rgba(0,0,0,.25)';for(let v=-H-14;v<4;v+=3)ctx.fillRect(-60,v,120,1);ctx.restore();
  const pl=P3(cx,y+2.8,22);ctx.save();ctx.fillStyle='rgba(63,242,255,.8)';ctx.shadowColor='#3ff2ff';ctx.shadowBlur=6;ctx.font='bold 6px Verdana';ctx.textAlign='center';ctx.fillText('A. SABLE · FOUNDER',pl[0],pl[1]);ctx.restore();ctx.textAlign='left';
  const c=iso(cx,cy);return[c[0]-50,c[1]-240,100,250];}
 if(o.type==='sbfount'){const cx=x+1.5,cy=y+1.5,R=1.45,ring=(r,z,fill,st)=>{ctx.beginPath();for(let i=0;i<=24;i++){const a=i/24*Math.PI*2,p=P3(cx+Math.cos(a)*r,cy+Math.sin(a)*r,z);i?ctx.lineTo(p[0],p[1]):ctx.moveTo(p[0],p[1]);}ctx.closePath();if(fill){ctx.fillStyle=fill;ctx.fill();}if(st){ctx.strokeStyle=st;ctx.lineWidth=1.2;ctx.stroke();}};
  ring(R,0,'#2a2832');ring(R,14,'#4a4854','#5a5864');ring(R-.18,14,'#0c0b12');ring(R-.18,6,'#0a0910');
  for(let i=0;i<14;i++){const a=hash(i,1,9)*7,r=hash(i,2,9)*(R-.35),p=P3(cx+Math.cos(a)*r,cy+Math.sin(a)*r,6);ctx.fillStyle=['#4a3a2a','#3a4a5a','#6a6a5a','#5a2a3a'][i%4];ctx.fillRect(p[0]-2,p[1]-1,4+hash(i,3,9)*4,2);}
  for(let k=0;k<3;k++){const p=P3(cx+Math.sin(t*.2+k*2)*.6,cy+Math.cos(t*.17+k)*.6,6);ctx.fillStyle='rgba(120,140,200,.08)';ctx.beginPath();ctx.ellipse(p[0],p[1],8,3,0,0,7);ctx.fill();}
  drawBox(cx-.22,cy-.22,cx+.22,cy+.22,6,40,['#3a3844','#4a4854','#2a2834']);ring(.6,46,'#3a3844','#5a5864');ring(.48,46,'#0c0b12');
  // the jets are holograms now, and mostly dead
  const on=Math.sin(t*.9)>.55&&hash(Math.floor(t*12),4,5)>.25;if(on){ctx.save();ctx.globalCompositeOperation='lighter';for(let i=0;i<6;i++){const a=i/6*Math.PI*2+t*.2,p0=P3(cx,cy,48),p1=P3(cx+Math.cos(a)*1.05,cy+Math.sin(a)*1.05,14);ctx.strokeStyle='rgba(63,242,255,.45)';ctx.lineWidth=1.2;ctx.beginPath();ctx.moveTo(p0[0],p0[1]);ctx.quadraticCurveTo((p0[0]+p1[0])/2,p0[1]-30,p1[0],p1[1]);ctx.stroke();}ctx.restore();}
  const c=iso(cx,cy);return[c[0]-50,c[1]-70,100,90];}
 if(o.type==='sbmetro'){const x2=x+2,y2=y+3;poly(quad(x,y,x2,y2,0),'#05040a');
  for(let i=0;i<7;i++){const yy=y+.2+i*.4,z=-6-i*7,a=P3(x+.15,yy,z),b=P3(x2-.15,yy,z);line(a,b,'rgba(170,180,220,'+(.6-i*.07).toFixed(3)+')',1.6);}
  ctx.save();ctx.globalCompositeOperation='lighter';const fl=.75+.25*Math.sin(t*17)*Math.sin(t*3),gp=P3(x+1,y+2.4,-30),gg=ctx.createRadialGradient(gp[0],gp[1],0,gp[0],gp[1],50);gg.addColorStop(0,'rgba(200,220,255,'+(.6*fl).toFixed(3)+')');gg.addColorStop(1,'rgba(200,220,255,0)');ctx.fillStyle=gg;ctx.save();ctx.beginPath();const q=quad(x,y,x2,y2,0);ctx.moveTo(q[0][0],q[0][1]);for(const p of q)ctx.lineTo(p[0],p[1]);ctx.closePath();ctx.clip();ctx.fillRect(gp[0]-60,gp[1]-60,120,120);ctx.restore();ctx.restore();
  // railings on three sides
  const rail=(a,b)=>{line(P3(a[0],a[1],22),P3(b[0],b[1],22),'#8a8c96',1.6);for(let i=0;i<=4;i++){const px=a[0]+(b[0]-a[0])*i/4,py=a[1]+(b[1]-a[1])*i/4;line(P3(px,py,0),P3(px,py,22),'#6a6c76',1.2);}};
  rail([x,y],[x2,y]);rail([x,y],[x,y2]);rail([x2,y],[x2,y2]);
  // the sign pylon
  drawBox(x2+.1,y-.3,x2+.35,y-.05,0,70,['#2a2834','#3a3844','#1a1824']);const sp=P3(x2+.22,y-.17,86);ctx.fillStyle='#0b0911';ctx.fillRect(sp[0]-16,sp[1]-16,32,32);ctx.save();ctx.shadowColor='#ffcf40';ctx.shadowBlur=10;ctx.strokeStyle='#ffcf40';ctx.lineWidth=2;ctx.strokeRect(sp[0]-13,sp[1]-13,26,26);ctx.fillStyle='#fff';ctx.font='bold 18px Verdana';ctx.textAlign='center';ctx.fillText('M',sp[0],sp[1]+7);ctx.restore();
  const tp=P3(x+1,y-.02,30);ctx.fillStyle='#0b0911';ctx.fillRect(tp[0]-38,tp[1]-8,76,10);ctx.save();ctx.fillStyle='#ffcf40';ctx.shadowColor='#ffcf40';ctx.shadowBlur=6;ctx.font='bold 6.5px Verdana';ctx.textAlign='center';ctx.fillText('LINE 3 · SABLE CENTRAL',tp[0],tp[1]);ctx.restore();ctx.textAlign='left';
  const c=iso(x+1,y+1.5);return[c[0]-50,c[1]-110,100,130];}
 if(o.type==='sbbench'){drawBox(x+.1,y+.35,x+.9,y+.65,0,10,['#3a3430','#4a443e','#2a2420']);drawBox(x+.1,y+.6,x+.9,y+.68,10,10,['#3a3430','#4a443e','#2a2420']);const c=iso(x+.5,y+.5);return[c[0]-16,c[1]-20,32,26];}
 return null;}
function sbPlazaOpt(k){SBL.pc=k;const sl=SC.sableplaza;if(!sl)return;for(const o of sl.objs){if(o.opt)o.hidden=o.opt!==k;if(o.neon)for(const q of o.neon.scr||[])if(q.opt)q.boff=q.opt===k?0:1;}for(const L of SBL.PL)if(L.opt)L.off=L.opt!==k;}
function sablePlaza(){const oo=OFS;OFS=[0,0];tile.fill(VOID);block.fill(1);bmask.fill(0);objs.length=0;SBL.L=[];SBL.P=[];
 fillT(-6,0,46,42,LOT);fillT(1,0,4,42,ROAD);fillT(-1,0,0,42,SIDE);fillT(5,0,6,42,SIDE);fillT(7,8,36,32,PLAZA);fillT(7,8,36,8,SIDE);fillT(37,8,38,32,SIDE);fillT(7,33,38,33,SIDE);
 for(let y=0;y<=42;y++)for(let x=-6;x<=46;x++)block[y*N+XO+x]=0;
 const S=(k,u,z,w,h,c,t,o)=>Object.assign({k,u,z,w,h,c,t},o||{}),SC2=(k,u,z,w,h,kind,o)=>Object.assign({k,u,z,w,h,kind},o||{});
 // north side, facing the plaza: shop fronts and one tall tower that carries the giant screen in option B
 sbB(7,1,11,7,170,6,{lit:.5,shop:{S:{u:10,w:130,c:'pink'}},signs:[S('S',20,70,100,22,'pink','KARAOKE',{c2:'cyan'}),S('S',134,60,22,80,'cyan','OPEN',{vert:1,fl:1})]});
 sbB(12,0,15,7,280,10,{lit:.45,cw:12,shop:{S:{u:8,w:110,c:'cyan'}},signs:[S('S',10,70,100,20,'cyan','NEUROTECH',{bfl:1}),S('S',20,200,24,70,'purple','CLINIC',{vert:1})]});
 sbB(16,0,27,6,620,22,{lit:.4,cw:11,trim:'pink',shop:{S:{u:20,w:300,c:'amber'}},signs:[S('S',30,70,140,24,'amber','HALVERSEN ARCADE',{c2:'pink'})],scr:[SC2('S',40,180,280,190,'ad',{t:'NOVA',t2:'BE SOMEONE ELSE'}),SC2('S',110,420,120,60,'eq',{t:'LIVE'})]});
 sbB(28,1,32,7,200,7,{lit:.5,shop:{S:{u:10,w:120,c:'purple'}},signs:[S('S',14,70,90,22,'purple','LUCKY 8',{c2:'pink'}),S('S',118,100,24,90,'red','HOTEL',{vert:1,fl:1})]});
 sbB(33,2,38,7,150,5,{lit:.5,shop:{S:{u:12,w:140,c:'cyan'}},signs:[S('S',16,66,120,22,'cyan','NOODLES 24H',{c2:'pink'})]});
 // west side of the avenue, facing the plaza
 sbB(-6,2,-2,10,240,8,{lit:.45,shop:{E:{u:10,w:200,c:'pink'}},signs:[S('E',20,70,120,22,'pink','PACHINKO',{c2:'amber',bfl:1}),S('E',200,120,24,90,'cyan','BAR',{vert:1})],scr:[SC2('E',40,160,160,80,'glyph')]});
 sbB(-6,12,-2,20,190,6,{lit:.45,shop:{E:{u:10,w:220,c:'amber'}},signs:[S('E',30,70,140,22,'amber','GOLD · CASH · PHONES',{})]});
 sbB(-6,22,-2,30,320,11,{lit:.4,cw:12,shop:{E:{u:20,w:200,c:'cyan'}},signs:[S('E',30,74,120,22,'cyan','CAPSULE HOTEL',{c2:'purple'})],scr:[SC2('E',60,200,130,90,'eq',{t:'SABLE FM'})]});
 sbB(-6,32,-2,40,160,5,{lit:.5,shop:{E:{u:10,w:200,c:'red'}},signs:[S('E',30,70,110,22,'red','LIQUOR',{fl:1})]});
 // east side and the south edge (kept low so they don't hide the square)
 sbB(40,8,45,18,120,3,{lit:.4,shop:{W:{u:20,w:200,c:'pink'}},signs:[S('W',30,74,120,22,'pink','VOLTEX',{})]});
 sbB(40,20,45,32,120,3,{lit:.45,shop:{W:{u:20,w:240,c:'cyan'}},signs:[S('W',40,74,140,22,'cyan','SYNTH SHOP',{})]});
 sbB(8,35,16,40,80,2,{lit:.5,shop:{N:{u:20,w:200,c:'amber'}}});sbB(18,35,26,40,90,2,{lit:.5,shop:{N:{u:20,w:200,c:'pink'}}});sbB(28,35,37,40,80,2,{lit:.5,shop:{N:{u:20,w:200,c:'cyan'}}});
 // market stalls: scattered, about half working, some dark and abandoned, some wrecked; the middle is left open for the benches and the screen
 {const taken=new Set(),free=(x,y)=>{for(let yy=y-1;yy<=y+2;yy++)for(let xx=x-1;xx<=x+3;xx++)if(taken.has(xx+','+yy))return false;return true;};let i=0,tries=0;
  while(i<25&&tries<4000){tries++;const x=8+Math.floor(hash(tries,1,201)*26),y=9+Math.floor(hash(tries,2,201)*22);if(x+1>35||y>31)continue;if(x>=16&&x<=27&&y>=19&&y<=25)continue;if(!free(x,y))continue;
   const r=hash(tries,3,201),ss=r<.2?2:r<.42?1:0;sbStall(x,y,i++,ss);for(let yy=y;yy<=y;yy++)for(let xx=x;xx<=x+1;xx++)taken.add(xx+','+yy);}}
 for(const[x,y,tx]of[[14,17,'SALE'],[29,24,'NOVA']])prop('holo',x,y,{sbp:1,block:false,name:'Hologram',ex:'A hologram ad, turning on its post.',t:tx,c:x<20?'255,90,215':'63,242,255'});
 for(const[x,y]of[[18,21],[20,21],[22,21],[24,21],[18,23],[20,23],[22,23],[24,23]])prop('sbbench',x,y,{sbp:1,name:'Bench',ex:'A bench facing the big screen.'});
 for(const[x,y,c]of[[7,9,'pink'],[19,9,'cyan'],[27,9,'purple'],[37,9,'pink'],[7,32,'cyan'],[18,32,'pink'],[27,32,'cyan'],[37,32,'purple'],[5,16,'pink'],[5,26,'cyan']])sbAddLamp(x,y,c);
 for(const[x,y,c]of[[2,6,'#2c2440'],[3,19,'#1e3038'],[2,31,'#3a2a2a']])prop('sbcar',x,y,{sbp:1,y2:y+1,name:'Parked car',ex:'A parked car.',col:c});
 for(const[x,y]of[[8,20],[36,13],[15,33]])prop('svent',x,y,{sbp:1,block:false,name:'Steam vent',ex:'Steam from somewhere underneath.'});
 sbPeopleAdd();
 for(let k=0;k<4;k++)SBL.P.push([2+hash(k,1,61)*30,10+hash(k,2,61)*22,.5+hash(k,3,61)*.6,.3+hash(k,4,61)*.3]);
 computeTcol();for(let y=0;y<=42;y++)for(let x=-6;x<=46;x++){const i2=y*N+XO+x,ty=tile[i2],j=hash(x,y,5)*6;tcol[i2]=ty===ROAD?'rgb('+(26+j|0)+','+(26+j|0)+','+(36+j|0)+')':ty===SIDE?'rgb('+(48+j|0)+','+(46+j|0)+','+(58+j|0)+')':ty===PLAZA?((x+y)%2?'rgb('+(58+j|0)+','+(54+j|0)+','+(66+j|0)+')':'rgb('+(50+j|0)+','+(47+j|0)+','+(60+j|0)+')'):'rgb('+(40+j|0)+','+(38+j|0)+','+(50+j|0)+')';}
 SC.sableplaza={tile:tile.slice(),block:block.slice(),bmask:bmask.slice(),objs:objs.slice(),tcol:tcol.slice()};SBL.PL=SBL.L.slice();SBL.PP=SBL.P.slice();OFS=oo;}

/* ---------- back alleys (preview): a maze of lanes opening into small courtyards ----------
   back-door neon, trash and camps, overhead cables and laundry; a bit darker than the streets */
const ALLEY_R=[[0,0,5,8],[8,0,14,3],[17,0,22,8],[25,0,30,5],[33,0,39,7],[28,7,30,11],[8,8,10,12],[33,9,39,14],[13,10,19,16],[21,10,24,14],[0,11,5,17],[27,13,30,16],[8,15,10,20],[37,16,39,20],[0,19,5,25],[13,19,17,24],[21,19,26,22],[31,19,33,25],[36,22,39,28],[8,24,11,29],[19,25,24,29],[0,27,5,33],[27,27,32,33],[14,28,16,33],[35,30,39,33],[8,32,13,33],[19,32,24,33]];
function sbAlleyProp(o,t){const x=o.x1,y=o.y1;
 if(o.type==='sbburn'){drawBox(x+.3,y+.3,x+.7,y+.7,0,20,['#3a2a22','#4a3428','#2a1e18']);const c=P3(x+.5,y+.5,20);ell(c[0],c[1],9,4,'#140c08');
  ctx.save();ctx.globalCompositeOperation='lighter';for(let k=0;k<5;k++){const ph=(t*1.6+k/5)%1,fx=c[0]+Math.sin(t*7+k*2)*3,fy=c[1]-ph*22;ctx.fillStyle='rgba(255,'+(140+k*20)+',60,'+(.5*(1-ph)).toFixed(3)+')';ctx.beginPath();ctx.ellipse(fx,fy,5*(1-ph)+1,8*(1-ph)+1,0,0,7);ctx.fill();}
  for(let k=0;k<4;k++){const ph=(t*.5+k/4+o.x1*.1)%1;circ(c[0]+Math.sin(k*3+t)*6*ph,c[1]-20-ph*40,1,'rgba(255,190,90,'+(.8*(1-ph)).toFixed(3)+')');}ctx.restore();return[c[0]-12,c[1]-30,24,40];}
 if(o.type==='sbmatt'){const x2=o.x2+1,y2=o.y2+1;drawBox(x+.1,y+.1,x2-.1,y2-.15,0,4,['#6a6458','#7a7466','#4a463e']);const c=iso(x+(x2-x)/2,y+(y2-y)/2);ctx.fillStyle='rgba(60,40,20,.35)';ctx.beginPath();ctx.ellipse(c[0]+4,c[1]-4,8,3,.3,0,7);ctx.fill();if(o.bl){drawBox(x+.2,y+.2,x+.7,y+.5,4,3,['#3a4a5a','#4a5a6a','#2a3a4a']);}return[c[0]-24,c[1]-12,48,20];}
 if(o.type==='sbtent'){const x2=o.x2+1,y2=o.y2+1,col=o.col||'#3a4a6a';const a=P3(x+.1,y+.1,0),b=P3(x2-.1,y+.1,0),c2=P3(x2-.1,y2-.1,0),d=P3(x+.1,y2-.1,0),r1=P3(x+.1,(y+y2)/2,26),r2=P3(x2-.1,(y+y2)/2,26);
  poly([a,b,r2,r1],shade(col,-.25),'rgba(0,0,0,.5)');poly([d,c2,r2,r1],col,'rgba(0,0,0,.5)');poly([b,c2,r2],shade(col,-.4));const c=iso((x+x2)/2,(y+y2)/2);return[c[0]-30,c[1]-30,60,40];}
 if(o.type==='sbcrates'){for(let i=0;i<3;i++)drawBox(x+.1+i*.28,y+.2+hash(x,i,3)*.3,x+.38+i*.28,y+.5+hash(x,i,3)*.3,i===1?12:0,12,['#5a4a32','#6a5a3e','#3a2e1e']);const c=iso(x+.5,y+.5);return[c[0]-18,c[1]-30,36,36];}
 return null;}
function sbOverhead(t){if(!SBL.OH)return;ctx.save();for(const w of SBL.OH){const a=P3(w.a[0],w.a[1],w.a[2]),b=P3(w.b[0],w.b[1],w.b[2]),sag=w.sag||14,m=[(a[0]+b[0])/2,(a[1]+b[1])/2+sag+Math.sin(t*.8+w.a[0])*1.2];
  ctx.strokeStyle=w.k==='laundry'?'#3a3a40':'#0a0a0e';ctx.lineWidth=w.k==='laundry'?.8:1.3;ctx.beginPath();ctx.moveTo(a[0],a[1]);ctx.quadraticCurveTo(m[0],m[1],b[0],b[1]);ctx.stroke();
  const pt=u=>[(1-u)*(1-u)*a[0]+2*(1-u)*u*m[0]+u*u*b[0],(1-u)*(1-u)*a[1]+2*(1-u)*u*m[1]+u*u*b[1]];
  if(w.k==='laundry'){for(let i=1;i<8;i++){const p=pt(i/8),sw=Math.sin(t*1.3+i)*1.5;ctx.fillStyle=['#7a6a5a','#4a5a7a','#8a8a86','#6a3a3a','#5a6a4a'][(i+Math.round(w.a[0]))%5];ctx.fillRect(p[0]-4+sw,p[1],8,10+(i%3)*3);}}
  if(w.k==='lights'){ctx.globalCompositeOperation='lighter';for(let i=1;i<12;i++){const p=pt(i/12),on=hash(i,Math.round(w.a[0]),7)>.25;if(!on)continue;circ(p[0],p[1]+2,1.6,'rgba(255,210,140,.95)');const g=ctx.createRadialGradient(p[0],p[1]+2,0,p[0],p[1]+2,9);g.addColorStop(0,'rgba(255,190,110,.25)');g.addColorStop(1,'rgba(255,190,110,0)');ctx.fillStyle=g;ctx.fillRect(p[0]-9,p[1]-7,18,18);}ctx.globalCompositeOperation='source-over';}}
 ctx.restore();}
function sableAlley(K,nm){K=K||1;nm=nm||'sablealley';const S2=v=>Math.round(v*K),R2=ALLEY_R.map(r=>[S2(r[0]),S2(r[1]),S2(r[0])+r[2]-r[0],S2(r[1])+r[3]-r[1]]),inB=(x,y,m)=>R2.some(r=>x>=r[0]-(m||0)&&x<=r[2]+(m||0)&&y>=r[1]-(m||0)&&y<=r[3]+(m||0)),EX=Math.ceil(41*K),EY=Math.ceil(35*K);const oo=OFS;OFS=[0,0];tile.fill(VOID);block.fill(1);bmask.fill(0);objs.length=0;SBL.L=[];SBL.P=[];SBL.OH=[];
 fillT(-2,-2,EX,EY,LOT);for(let y=-2;y<=EY;y++)for(let x=-2;x<=EX;x++)block[y*N+XO+x]=0;
 const S=(k,u,z,w,h,c,t,o)=>Object.assign({k,u,z,w,h,c,t},o||{});
 const WALL=['#4e3028','#5a3a2e','#4a2e2a','#3e3a3e','#46424a','#52342c'];
 // back-door neon: building index -> [side, sign text, colour]
 const BD={0:['E','DOC','cyan'],2:['S','BAR','pink'],8:['S','ROOMS','purple'],9:['E','CASH','amber'],12:['E','OPEN','red'],14:['S','NO NAME','cyan'],16:['S','TATTOO','pink'],19:['S','CLINIC','cyan'],21:['E','BAR','amber']};
 R2.forEach((r,i)=>{const[x1,y1,x2,y2]=r,fl=hash(i,1,77)<.7?2:3,brick=hash(i,2,77)<.6,bd=BD[i],k=bd&&bd[0],L=k==='E'||k==='W'?(y2-y1+1)*32:(x2-x1+1)*32,u=Math.max(8,Math.min(L-40,L*.35));
  const nn={lit:.22,cw:13,fire:brick&&hash(i,3,77)<.5?(hash(i,4,77)<.5?'S':'E'):undefined,brick:brick?1:0,panel:brick?0:1,tank:brick&&hash(i,5,77)<.4?1:0};
  if(bd){nn.signs=[S(k,u+22,56,bd[1].length>4?14:24,bd[1].length>4?60:38,bd[2],bd[1],{vert:1,fl:hash(i,6,77)<.4?1:0})];}
  const o2={wall:WALL[i%WALL.length],roof:'#221c1c',name:'Building',ex:'The back of somewhere.'};if(bd)o2.door={side:k,u:u/32+.3,w:14,col:'#1e1a18'};
  sbB(x1,y1,x2,y2,0,fl,nn,o2);});
 // trash, camps, fires
 const P=(t,x,y,o)=>{x=S2(x);y=S2(y);if(o&&o.x2!==undefined){const w=o.x2-(o.x2|0)===0?o.x2:o.x2;}if(inB(x,y)||(o&&o.x2!==undefined&&inB(x+1,y))||(o&&o.y2!==undefined&&o.y2>y-1&&inB(x,y+1)))return;if(o&&o.x2!==undefined)o.x2=x+1;if(o&&o.y2!==undefined)o.y2=o.y2>=0&&o.y2!==o.y1?y+1:y;return prop(t,x,y,Object.assign({sbp:1},o));},PP=(t,x,y,o)=>{x=S2(x);y=S2(y);if(inB(x,y))return;return prop(t,x,y,o);};
 for(const[x,y]of[[6,9],[16,0],[23,6],[11,13],[20,17],[26,24],[7,26],[34,15],[30,19],[12,30]])PP('dumpster',x,y,{name:'Dumpster',ex:'A dumpster. It has not been emptied in a long time.'});
 for(const[x,y]of[[7,4],[15,9],[25,13],[18,27],[34,26],[2,18],[23,23]])PP('trash',x,y,{block:false,name:'Trash bags',ex:'Bags of trash, split open.'});
 for(const[x,y,c]of[[12,6,'#3a4a6a'],[28,21,'#5a3a2e'],[29,24,'#3a5a4a'],[15,26,'#4a3a5a']])P('sbtent',x,y,{x2:x+1,y2:y+1,col:c,name:'Tent',ex:'Somebody lives here.'});
 for(const[x,y,b]of[[14,4,1],[11,8,0],[27,18,1],[16,25,1],[33,21,0]])P('sbmatt',x,y,{x2:x+1,y2:y,bl:b,block:false,name:'Mattress',ex:'A mattress on the ground.'});
 for(const[x,y]of[[13,7],[29,22],[13,26]]){if(P('sbburn',x,y,{name:'Burn barrel',ex:'A fire in a drum. People gather round it.'}))SBL.L.push({x:S2(x)+.5,y:S2(y)+.5,z:24,r:58,c:'#ff9a48',s:{}});}
 for(const[x,y]of[[22,10],[31,7],[6,22],[25,30]])P('sbcrates',x,y,{name:'Crates',ex:'Crates, nothing worth taking left in them.'});
 for(const[x,y]of[[7,14],[23,16],[19,31]])PP('svent',x,y,{sbp:1,block:false,name:'Steam vent',ex:'Steam from somewhere underneath.'});
 // a couple of dim lamps; the rest of the light comes from doors and fires
 for(const[x,y,c]of[[6,0,'purple'],[31,15,'cyan'],[18,23,'pink']]){if(!inB(S2(x),S2(y)))sbAddLamp(S2(x),S2(y),c);}
 // overhead: cables across lanes, laundry in the courtyards, string lights over the camps
 const OH=(a,b,k,sag)=>SBL.OH.push({a:[a[0]*K,a[1]*K,a[2]],b:[b[0]*K,b[1]*K,b[2]],k,sag});
 OH([6,3,110],[8,3,82],'cable',10);OH([6,6,104],[8,5.5,93],'cable',8);OH([15,4,99],[17,6,121],'cable',16);OH([11,4,88],[11,8,77],'laundry',14);OH([13,4,82],[13,10,93],'laundry',18);
 OH([23,2,110],[25,2,104],'cable',8);OH([23,9,99],[27,9,88],'cable',14);OH([31,6,104],[33,6,115],'cable',9);OH([12,14,82],[13,14,93],'cable',6);
 OH([27,17,88],[30,17,82],'lights',12);OH([27,20,82],[31,20,93],'laundry',16);OH([26,23,77],[31,23,82],'cable',12);OH([20,18,66],[21,19,82],'cable',8);
 OH([12,25,71],[18,25,77],'laundry',16);OH([12,27,66],[19,27,71],'lights',14);OH([6,21,93],[8,21,82],'cable',8);OH([33,15,99],[37,15,110],'cable',12);
 for(let k=0;k<5;k++)SBL.P.push([(2+hash(k,1,63)*36)*K,(2+hash(k,2,63)*30)*K,.4+hash(k,3,63)*.5,.3+hash(k,4,63)*.3]);
 computeTcol();for(let y=-2;y<=EY;y++)for(let x=-2;x<=EX;x++){const i2=y*N+XO+x,j=hash(x,y,5)*6;tcol[i2]='rgb('+(32+j|0)+','+(30+j|0)+','+(38+j|0)+')';}
 SC[nm]={tile:tile.slice(),block:block.slice(),bmask:bmask.slice(),objs:objs.slice(),tcol:tcol.slice()};SBL[nm]={L:SBL.L.slice(),P:SBL.P.slice(),OH:SBL.OH};if(nm==='sablealley'){SBL.AL=SBL.L.slice();SBL.AP=SBL.P.slice();SBL.AOH=SBL.OH;}SBL.OH=null;OFS=oo;}

/* ---------- run-down waterfront (preview) ----------
   boardwalk along the shore with a few bars still lit, rotting piers off it (one collapsed),
   an old fish market hall at the south end, houseboats, fishing spots, oil and floating junk */
function sbWaterProp(o,t){const x=o.x1,y=o.y1;
 if(o.type==='sbhboat'){const L=o.L||4,W=o.W||2,bob=Math.sin(t*.9+x)*1.2,z0=-4+bob,c=o.col||'#4a3a2e';
  const hull=[P3(x,y,z0),P3(x+L,y,z0),P3(x+L+.4,y+W/2,z0),P3(x+L,y+W,z0),P3(x,y+W,z0)];poly(hull.map(p=>[p[0],p[1]+10]),'#141418');poly(hull,shade(c,-.2),'rgba(0,0,0,.5)');
  drawBox(x+.3,y+.25,x+L*.7,y+W-.25,z0,34,['#5a4a3a','#6a5a46','#3e3228']);
  const wp=P3(x+L*.7,y+W*.5,z0+20);ctx.fillStyle=o.lit?'rgba(255,200,120,.9)':'#1a1612';ctx.fillRect(wp[0]-5,wp[1]-4,8,6);
  poly([P3(x+.2,y+.15,z0+34),P3(x+L*.72,y+.15,z0+34),P3(x+L*.72,y+W-.15,z0+40),P3(x+.2,y+W-.15,z0+40)],o.tarp||'#2e4a5a','rgba(0,0,0,.4)');
  const sp=P3(x+L*.3,y+W*.3,z0+40);line(sp,[sp[0],sp[1]-12],'#3a3a3a',2);if(o.lit)for(let k=0;k<3;k++){const ph=(t*.25+k/3)%1;circ(sp[0]+ph*8,sp[1]-14-ph*24,2+ph*5,'rgba(170,170,190,'+(.12*(1-ph)).toFixed(3)+')');}
  if(o.wash){const a=P3(x+L*.75,y+.3,z0+30),b=P3(x+L,y+W-.3,z0+24);line(a,b,'#3a3a40',.8);for(let i=1;i<5;i++){const p=[a[0]+(b[0]-a[0])*i/5,a[1]+(b[1]-a[1])*i/5];ctx.fillStyle=['#7a6a5a','#4a5a7a','#8a8a86','#6a3a3a'][i%4];ctx.fillRect(p[0]-3,p[1],6,8);}}
  const c2=iso(x+L/2,y+W/2);return[c2[0]-50,c2[1]-50,100,60];}
 if(o.type==='sbfish'){const c=P3(x+.5,y+.5,-6);ctx.save();ctx.strokeStyle='rgba(170,200,240,.35)';ctx.lineWidth=1;for(let k=0;k<3;k++){const ph=(t*.5+k/3)%1;ctx.globalAlpha=1-ph;ctx.beginPath();ctx.ellipse(c[0],c[1],4+ph*18,(4+ph*18)*.45,0,0,7);ctx.stroke();}ctx.restore();
  if(Math.sin(t*.7+x)>.97){const ph=(t*3)%1;circ(c[0]+ph*10,c[1]-Math.sin(ph*Math.PI)*12,2,'#9aa4b0');}return[c[0]-18,c[1]-10,36,20];}
 if(o.type==='sbjunk'){const b=Math.sin(t*1.1+x*3+y)*1.5,c=P3(x+.5,y+.5,-6),k=o.k||0;ctx.save();ctx.translate(c[0],c[1]+b);ctx.rotate(Math.sin(t*.4+x)*.2);
  if(k===0){ctx.fillStyle='#5a4a3a';ctx.fillRect(-9,-2,18,4);}else if(k===1){ctx.fillStyle='#3a5a7a';ctx.beginPath();ctx.ellipse(0,0,4,3,0,0,7);ctx.fill();ctx.fillStyle='#2a3a4a';ctx.fillRect(-1,-5,2,3);}else{ctx.fillStyle='#6a6a6a';ctx.fillRect(-5,-3,10,6);ctx.fillStyle='#2a2a2a';ctx.fillRect(-5,-3,10,1.5);}ctx.restore();return[c[0]-10,c[1]-6,20,12];}
 if(o.type==='sboil'){const c=P3(x+.5,y+.5,-6);ctx.save();ctx.globalCompositeOperation='lighter';for(let i=0;i<4;i++){ctx.strokeStyle='hsla('+((t*20+i*60+x*40)%360|0)+',70%,55%,.08)';ctx.lineWidth=3;ctx.beginPath();ctx.ellipse(c[0]+Math.sin(t*.3+i)*3,c[1],22-i*4,(22-i*4)*.4,0,0,7);ctx.stroke();}ctx.restore();return null;}
 if(o.type==='sbpost'){const c=P3(x+.5,y+.5,0);drawBox(x+.42,y+.42,x+.58,y+.58,-14,(o.h||14)+14,['#3a2e24','#4a3a2c','#2a201a']);return[c[0]-6,c[1]-20,12,26];}
 if(o.type==='sbplank'){const a=P3(x+.1,y+.3,-8),b=P3(x+1.6,y+.7,10);ctx.strokeStyle='#5a4432';ctx.lineWidth=7;ctx.beginPath();ctx.moveTo(a[0],a[1]);ctx.lineTo(b[0],b[1]);ctx.stroke();ctx.lineWidth=1;return null;}
 if(o.type==='sbhall'){const x2=o.x2+1,y2=o.y2+1,H=84;
  const posts=[];for(let px=x;px<=x2;px+=2)for(const py of[y,y2])posts.push([px,py]);for(let py=y+2;py<y2;py+=2)for(const px of[x,x2])posts.push([px,py]);
  for(const[px,py]of posts)drawBox(px-.08,py-.08,px+.08,py+.08,0,H,['#4a4a50','#5a5a60','#3a3a40']);
  SBL.hallRoof=o;const c=iso((x+x2)/2,(y+y2)/2);return[c[0]-120,c[1]-60,240,80];}
 return null;}
function sbHallRoof(t){const o=scene==='sablewater'&&SBL.hallRoof;if(!o)return;const x=o.x1,y=o.y1,x2=o.x2+1,y2=o.y2+1,H=84;ctx.save();ctx.globalAlpha=.88;
  const ym=(y+y2)/2,c1=P3(x-.2,y-.2,H),c2=P3(x2+.2,y-.2,H),r1=P3(x-.2,ym,H+30),r2=P3(x2+.2,ym,H+30),c3=P3(x2+.2,y2+.2,H),c4=P3(x-.2,y2+.2,H);
  poly([c1,c2,r2,r1],'#3a3e44','rgba(0,0,0,.5)');poly([c4,c3,r2,r1],'#4a4e54','rgba(0,0,0,.5)');
  for(let i=0;i<5;i++){const hx=x+1+hash(i,1,91)*(x2-x-2),hy=hash(i,2,91)<.5?y+.6:y2-.8;const a=P3(hx,hy,H+10),b=P3(hx+.7,hy+.3,H+14);poly([a,b,[b[0],b[1]+6],[a[0],a[1]+6]],'#0c0c12');}
  ctx.strokeStyle='rgba(0,0,0,.25)';for(let px=x;px<=x2;px+=.5){const a=P3(px,y2+.2,H),b=P3(px,ym,H+30);line(a,b,'rgba(0,0,0,.18)',1);}
  const sp=P3((x+x2)/2,y2+.2,H-8);ctx.fillStyle='#14121a';ctx.fillRect(sp[0]-50,sp[1]-12,100,14);ctx.fillStyle='rgba(200,190,160,.35)';ctx.font='bold 9px Verdana';ctx.textAlign='center';ctx.fillText('SABLE FISH MARKET',sp[0],sp[1]-1);ctx.textAlign='left';ctx.restore();}
function sableWater(){const oo=OFS;OFS=[0,0];tile.fill(VOID);block.fill(1);bmask.fill(0);objs.length=0;SBL.L=[];SBL.P=[];
 const X1=62,Y1=52;fillT(-2,-2,X1,Y1,WATER);fillT(-2,-2,14,Y1,LOT);fillT(1,-2,4,Y1,ROAD);fillT(5,-2,6,Y1,SIDE);fillT(15,-2,21,Y1,BRIDGE);
 for(let y=-2;y<=Y1;y++)for(let x=-2;x<=21;x++)block[y*N+XO+x]=0;
 // piers off the boardwalk; the one at y 26 has collapsed in places
 const pier=(y,len,gaps)=>{for(let x=22;x<22+len;x++){if(gaps&&gaps.includes(x))continue;for(let yy=y;yy<=y+1;yy++){tile[yy*N+XO+x]=BRIDGE;block[yy*N+XO+x]=0;}}for(let x=22;x<=22+len;x+=2)for(const yy of[y-.4,y+1.4])prop('sbpost',x,Math.round(yy),{sbp:1,block:false,h:10,name:'Pier post',ex:'A pier post, black with rot.'});};
 pier(6,13);pier(16,9);pier(26,15,[27,28,32,33,34]);pier(36,11);
 prop('sbplank',27,26,{sbp:1,block:false,name:'Broken planks',ex:'The pier gave way here.'});prop('sbplank',32,27,{sbp:1,block:false,name:'Broken planks',ex:'Planks hanging into the water.'});
 for(let y=-1;y<=Y1;y+=3)prop('sbpost',21,y,{sbp:1,block:false,h:16,name:'Boardwalk post',ex:'A boardwalk post.'});
 const S=(k,u,z,w,h,c,t,o)=>Object.assign({k,u,z,w,h,c,t},o||{});
 // the strip: a few bars still lit, the rest dead
 sbB(7,0,13,6,0,3,{lit:.3,shop:{E:{u:20,w:140,c:'pink'}},signs:[S('E',30,100,110,22,'pink','THE ANCHOR',{bfl:1}),S('E',180,40,24,60,'cyan','BAR',{vert:1})]},{wall:'#3a3238',roof:'#22202a',name:'The Anchor',ex:'A bar on the waterfront. Still open.'});
 sbB(7,8,13,12,0,2,{lit:.08,warm:1,shop:{E:{u:16,w:100,c:'amber',shut:1,tag:'BAIT'}},signs:[S('E',20,70,90,18,'amber','BAIT & ICE',{boff:1})]},{wall:'#40463a',roof:'#22202a',name:'Bait shop',ex:'Closed. Maybe for good.'});
 sbB(7,14,13,20,0,2,{lit:.05,warm:1,shop:{E:{u:16,w:150,c:'purple',shut:1,tag:'NO GAMES'}},signs:[S('E',30,74,120,22,'purple','FUNLAND ARCADE',{boff:1})]},{wall:'#4a3a4e',roof:'#22202a',name:'Funland Arcade',ex:'The arcade. The machines are long gone.'});
 sbB(7,22,13,27,0,4,{lit:.3,shop:{E:{u:30,w:120,c:'cyan'}},signs:[S('E',40,150,24,90,'purple','ROOMS',{vert:1}),S('E',90,70,90,20,'cyan','PIER 9',{})]},{wall:'#2e3440',roof:'#22202a',name:'Pier 9',ex:'Rooms by the hour above a bar.'});
 sbB(7,29,13,34,0,2,{lit:.05,warm:1,shop:{E:{u:16,w:120,c:'red',shut:1,tag:'FRIED'}},signs:[S('E',20,70,100,18,'red','CLAM SHACK',{boff:1})]},{wall:'#5a4a3e',roof:'#22202a',name:'Clam shack',ex:'Boarded up. The sign still says OPEN in the window.'});
 sbB(7,36,13,39,0,2,{lit:.2,shop:{E:{u:16,w:90,c:'amber'}},signs:[S('E',20,64,70,18,'amber','LUCKY\'S',{fl:1})]},{wall:'#3e3a34',roof:'#22202a',name:'Lucky\'s',ex:'A dive bar. The light in the window flickers.'});
 // the old fish market hall at the south end, on the boardwalk
 prop('sbhall',8,42,{sbp:1,x2:19,y2:49,block:false,name:'Sable Fish Market',ex:'The fish market. The roof leaks and the stalls are empty, mostly.'});
 [[9,43,1],[12,43,2],[15,43,1],[9,46,1],[13,47,0],[16,46,2]].forEach(([x,y,ss],i)=>sbStall(x,y,i*3+2,ss));
 // houseboats lashed off the piers, and one moored on its own
 prop('sbhboat',36,4,{sbp:1,L:4,W:1.6,lit:1,wash:1,col:'#4a3a2e',tarp:'#2e4a5a',name:'Houseboat',ex:'Someone lives on this. There is a light on.'});
 prop('sbhboat',36,8.4,{sbp:1,L:3.4,W:1.5,lit:0,col:'#3a4a3e',tarp:'#5a3a2e',name:'Houseboat',ex:'Lashed to the one beside it.'});
 prop('sbhboat',32,13,{sbp:1,L:4,W:1.6,lit:1,col:'#5a4a3a',tarp:'#3a3a5a',name:'Houseboat',ex:'A houseboat with a stovepipe going.'});
 prop('sbhboat',35,37.5,{sbp:1,L:3.6,W:1.6,lit:1,wash:1,col:'#3e3a4a',tarp:'#4a5a3a',name:'Houseboat',ex:'Laundry on the line. A dog barks inside.'});
 prop('sbhboat',44,22,{sbp:1,L:3.4,W:1.4,lit:0,col:'#2e3a3a',tarp:'#3a2e2e',name:'Houseboat',ex:'Dark. Moored on its own.'});
 for(const[x,y]of[[37,4],[33,13],[36,38]])SBL.L.push({x:x+2,y:y+.8,z:20,r:44,c:'#ffc070',s:{}});
 // fishing spots off the pier ends
 for(const[x,y]of[[35,7],[31,17],[33,37],[38,27]])prop('sbfish',x,y,{sbp:1,block:false,name:'Fishing spot',ex:'The water moves here.'});
 // oil and floating junk
 for(let i=0;i<14;i++){const x=24+Math.floor(hash(i,1,93)*34),y=Math.floor(hash(i,2,93)*50);if(tile[y*N+XO+x]!==WATER)continue;prop('sbjunk',x,y,{sbp:1,block:false,k:i%3,name:'Floating junk',ex:'Something floating. Better not to look.'});}
 for(let i=0;i<6;i++){const x=24+Math.floor(hash(i,3,93)*30),y=Math.floor(hash(i,4,93)*48);if(tile[y*N+XO+x]!==WATER)continue;prop('sboil',x,y,{sbp:1,block:false,name:'Oil',ex:'An oil sheen on the water.'});}
 for(const[x,y]of[[16,3],[18,13],[17,30],[19,38]])prop('trash',x,y,{block:false,name:'Trash',ex:'Trash on the boardwalk.'});
 for(const[x,y]of[[14,10],[14,24],[14,35]])prop('sbbench',x,y,{sbp:1,name:'Bench',ex:'A boardwalk bench, facing the water.'});
 for(const[x,y,c]of[[20,2,'pink'],[6,24,'cyan']])sbAddLamp(x,y,c);for(const[x,y,on]of[[20,12,1],[20,22,0],[20,32,1],[20,40,0],[6,8,0],[6,36,1]])sbAddLamp2(x,y,on);
 SBL.W=[-2,-2,X1,Y1];for(let i=0;i<3;i++)SBL.P.push([2+hash(i,1,64)*10,hash(i,2,64)*50,.5+hash(i,3,64),.3+hash(i,4,64)*.3]);
 computeTcol();for(let y=-2;y<=Y1;y++)for(let x=-2;x<=X1;x++){const i=y*N+XO+x,ty=tile[i],j=hash(x,y,5)*6;tcol[i]=ty===ROAD?'rgb('+(26+j|0)+','+(26+j|0)+','+(36+j|0)+')':ty===SIDE?'rgb('+(52+j|0)+','+(50+j|0)+','+(54+j|0)+')':ty===BRIDGE?'rgb('+(62+j|0)+','+(48+j|0)+','+(36+j|0)+')':'rgb('+(40+j|0)+','+(38+j|0)+','+(42+j|0)+')';}
 SC.sablewater={tile:tile.slice(),block:block.slice(),bmask:bmask.slice(),objs:objs.slice(),tcol:tcol.slice()};SBL.WFL=SBL.L.slice();SBL.WFP=SBL.P.slice();SBL.WFW=SBL.W;SBL.W=null;OFS=oo;}

/* ---------- Sable City people (preview) ----------
   same body as Marlowe's people, much darker clothes, hoods up, and eyes that glow in the city's light colours */
const SB_EYE={pink:'#ff4fd8',cyan:'#3ff2ff',purple:'#a86bff',amber:'#ffb347',red:'#ff3b4a',green:'#5dff9a',white:'#e8f0ff'};
function sbHood(g,L,back){if(back&&L._band){}const c=L.hoodC||L.topC,d=shade(c,-22);g.fillStyle=c;g.beginPath();g.arc(-.6,-41.8,7.7,0,7);g.fill();
 g.fillStyle=d;g.beginPath();g.moveTo(-8,-40);g.lineTo(-7.5,-34.5);g.lineTo(7.4,-34.5);g.lineTo(7.4,-37);g.closePath();g.fill();
 if(!back){g.fillStyle='#09080d';g.beginPath();g.ellipse(2.9,-40.4,3.9,4.7,0,0,7);g.fill();g.strokeStyle=shade(c,18);g.lineWidth=.8;g.beginPath();g.ellipse(2.9,-40.4,4.3,5.1,0,-1.9,1.9);g.stroke();}
 else{g.strokeStyle=d;g.lineWidth=.7;g.beginPath();g.moveTo(-.6,-49.3);g.lineTo(-.6,-36);g.stroke();}g.lineWidth=1;}
function sbEyes(g,L){if(L._band)sbBandana(g,L,false);let a=SB_EYE[L.eyes[0]]||L.eyes[0],b=SB_EYE[L.eyes[1]||L.eyes[0]]||L.eyes[1];
 // always on, but now and then they flicker out for a moment or glitch (jump, swap colours, flash)
 if(L._sd===undefined)L._sd=Math.random()*1000;const t=performance.now()/1000+L._sd,sl=Math.floor(t*12),fl=hash(sl,1,Math.floor(L._sd))<.035||(Math.sin(t*.9)>.985&&sl%2),gl=hash(sl,2,Math.floor(L._sd))<.04;
 let dx=0,k=1;if(fl)k=.15;if(gl){dx=hash(sl,3,7)<.5?-.8:.8;if(hash(sl,4,7)<.5){const c=a;a=b;b=c;}if(hash(sl,5,7)<.3){a='#ffffff';b='#ffffff';}}
 g.globalAlpha=k;g.fillStyle=a;g.fillRect(1.4+dx,-41.3,1.7,1.2);g.fillStyle=b;g.fillRect(4.1+dx,-41.3,1.4,1.2);g.globalAlpha=1;if(fl)return;
 const T=g.getTransform();(SBL.eyeQ=SBL.eyeQ||[]).push([T.a*2.25+T.c*-40.7+T.e,T.b*2.25+T.d*-40.7+T.f,a],[T.a*4.8+T.c*-40.7+T.e,T.b*4.8+T.d*-40.7+T.f,b]);}
// glows drawn after the night overlay so the eyes stay bright in the dark
function sbEyeGlow(){const Q=SBL.eyeQ;if(!Q||!Q.length)return;ctx.save();ctx.setTransform(1,0,0,1,0,0);ctx.globalCompositeOperation='lighter';
 for(const[x,y,c]of Q){const r=7*DPR*Math.min(2,zoom),gg=ctx.createRadialGradient(x,y,0,x,y,r),rgb=sbRGB(c);gg.addColorStop(0,'rgba('+rgb+',.42)');gg.addColorStop(.25,'rgba('+rgb+',.17)');gg.addColorStop(1,'rgba('+rgb+',0)');ctx.fillStyle=gg;ctx.fillRect(x-r,y-r,r*2,r*2);ctx.fillStyle='rgba(255,255,255,.4)';ctx.fillRect(x-.6*DPR,y-.4*DPR,1.2*DPR,.8*DPR);}
 ctx.restore();SBL.eyeQ=[];}
const DK=(o)=>Object.assign({skin:'#8a6a54',hair:'buzz',hairC:'#141214',beard:'none',beardC:'#141214',legs:'jeans',legC:'#1e2028',shoes:'boots',shoeC:'#121014',hat:'none',hatC:'#1a1a1e',chain:0,shades:0,hood:1},o);
const SB_PEOPLE=[
 ['Residents',[
  DK({top:'hoodie',topC:'#2a3030',top2:'#1e2424',legC:'#22262e',eyes:['amber']}),
  DK({top:'puffer',topC:'#33302a',top2:'#26231e',hoodC:'#2a2722',legs:'cargo',legC:'#2a2620',eyes:['cyan','pink'],skin:'#5e4434'}),
  DK({top:'flannel',topC:'#3a2a2e',top2:'#2a1e22',hoodC:'#24262c',legC:'#1c2230',shoes:'sneakers',shoeC:'#2a2a30',eyes:['purple']}),
  DK({top:'denim',topC:'#252c38',top2:'#1c2230',hood:0,hat:'beanie',hatC:'#2e2226',beard:'full',beardC:'#2a2422',legs:'cargo',legC:'#26241e',eyes:['amber','green'],skin:'#a07858'}),
 ]],
 ['Corporate security',[
  DK({top:'bomber',topC:'#1a2030',top2:'#2e4a6a',hood:0,helm:{c:'#232a36',f:['cyan','pink'],face:'human'},legs:'cargo',legC:'#181c26'}),
  DK({top:'bomber',topC:'#1a2030',top2:'#2e4a6a',hood:0,helm:{c:'#232a36',f:['cyan','pink'],face:'corp'},legs:'cargo',legC:'#181c26',skin:'#c09478'}),
  DK({top:'field',topC:'#1e2430',top2:'#2e4a6a',hood:0,helm:{c:'#2a3024',f:['white','red'],face:'skull'},legs:'cargo',legC:'#181c26',skin:'#6a4a38'}),
  DK({top:'bomber',topC:'#1a2030',top2:'#2e4a6a',hood:0,helm:{c:'#232a36',f:['red','amber'],face:'oni'},legs:'cargo',legC:'#181c26',skin:'#9a7058'}),
 ]],
 ['Dealers & fixers',[
  DK({top:'leather',topC:'#221c1e',top2:'#140f10',hoodC:'#1a1416',chain:1,legC:'#1a1a20',shoes:'sneakers',shoeC:'#1e1e24',eyes:['pink','amber']}),
  DK({top:'blazer',topC:'#2a2230',top2:'#3a2e44',hood:0,hair:'slick',hairC:'#100e12',beard:'goatee',beardC:'#100e12',legC:'#1c1a22',eyes:['purple','pink'],skin:'#b08060'}),
  DK({top:'track',topC:'#1e2a26',top2:'#3a5a4a',hoodC:'#1a2420',legs:'trackp',legC:'#1a221e',shoes:'hightops',shoeC:'#2a2e2c',eyes:['green']}),
 ]],
 ['Ninth Street (gang)',[
  DK({top:'varsity',topC:'#2a1418',top2:'#5a1e26',hoodC:'#26121a',legs:'ripped',legC:'#1e1e24',shoes:'hightops',shoeC:'#3a1418',eyes:['red'],gang:{c:'#b0242e',mark:'9'},wpn:'bat'}),
  DK({top:'hoodie',topC:'#3a161c',top2:'#2a1014',legs:'ripped',legC:'#1e1e24',shoes:'hightops',shoeC:'#3a1418',eyes:['red','pink'],skin:'#5a3e30',gang:{c:'#b0242e',mark:'9'}}),
  DK({top:'leather',topC:'#24161a',top2:'#160e10',hood:0,hat:'back',hatC:'#7a1a22',legs:'ripped',legC:'#1e1e24',shoes:'hightops',shoeC:'#3a1418',eyes:['red'],skin:'#8a6248',gang:{c:'#b0242e',mark:'9'},wpn:'pipe'}),
 ]],
 ['Harbor Rats (gang)',[
  DK({top:'puffer',topC:'#14302e',top2:'#102624',hoodC:'#122a28',legs:'cargo',legC:'#1c2222',eyes:['cyan','amber'],gang:{c:'#c88a2a',mark:'rat'}}),
  DK({top:'bomber',topC:'#162a2a',top2:'#c88a2a',hoodC:'#122424',legs:'jeans',legC:'#1c2028',eyes:['amber'],skin:'#a88062',gang:{c:'#c88a2a',mark:'rat'},wpn:'rebar'}),
  DK({top:'denim',topC:'#18282a',top2:'#102022',hood:0,hat:'beanie',hatC:'#1a3a38',legs:'cargo',legC:'#1c2222',eyes:['cyan'],skin:'#6a4c3a',gang:{c:'#c88a2a',mark:'rat'}}),
 ]]];
function sbPeopleProp(o,t){if(o.type!=='sbnpc')return null;const p=P3(o.x1+(o.ox||.5),o.y1+(o.oy||.5),0);ctx.save();ctx.translate(p[0],p[1]);ell(0,1,9,4,'rgba(0,0,0,.3)');ctx.scale(o.face||1,1);drawAvatar(ctx,o.look,{back:!!o.back,sw:o.walk?Math.sin(t*6+o.sd)*3:0,eq:o.look.wpn?{weapon:{id:o.look.wpn}}:{}});ctx.restore();return[p[0]-10,p[1]-56,20,58];}
// a picture sheet of every look, big, on a dark background (for the preview images)
function sbPeopleSheet(){let cv2=document.getElementById('sbsheet');if(!cv2){cv2=document.createElement('canvas');cv2.id='sbsheet';cv2.style.cssText='position:fixed;inset:0;z-index:999;width:100vw;height:100vh';document.body.appendChild(cv2);}
 const W2=cv2.width=innerWidth,H2=cv2.height=innerHeight,g=cv2.getContext('2d'),gr=g.createLinearGradient(0,0,0,H2);gr.addColorStop(0,'#0c1024');gr.addColorStop(1,'#05050c');g.fillStyle=gr;g.fillRect(0,0,W2,H2);
 const S=3.4,colW=W2/SB_PEOPLE.reduce((a,gp)=>a+gp[1].length+.6,0);let x=colW*.5;const save=ctx;
 SB_PEOPLE.forEach(([name,looks])=>{g.fillStyle='#ffd65a';g.font='bold 15px Verdana';g.textAlign='left';g.fillText(name,x-colW*.35,110);
  looks.forEach((L,i)=>{const cx=x+colW*.45;g.save();g.translate(cx,H2*.5);g.scale(S,S);g.fillStyle='rgba(0,0,0,.35)';g.beginPath();g.ellipse(0,1,10,4,0,0,7);g.fill();SBL.eyeQ=[];drawAvatar(g,L,{eq:L.wpn?{weapon:{id:L.wpn}}:{}});const Q=SBL.eyeQ;g.restore();
   g.save();g.globalCompositeOperation='lighter';for(const[ex,ey,c]of Q){const r=16,gg=g.createRadialGradient(ex,ey,0,ex,ey,r),rgb=sbRGB(c);gg.addColorStop(0,'rgba('+rgb+',.4)');gg.addColorStop(.3,'rgba('+rgb+',.15)');gg.addColorStop(1,'rgba('+rgb+',0)');g.fillStyle=gg;g.fillRect(ex-r,ey-r,r*2,r*2);}g.restore();
   g.save();g.translate(cx,H2*.5+250);g.scale(S*.8,S*.8);SBL.eyeQ=[];drawAvatar(g,L,{back:1,eq:L.wpn?{weapon:{id:L.wpn}}:{}});g.restore();SBL.eyeQ=[];
   x+=colW;});x+=colW*.6;});
 g.fillStyle='rgba(255,255,255,.4)';g.font='12px Verdana';g.fillText('Front (top) and back (bottom). Eyes use the city light colours: pink, cyan, purple, amber, red, green.',20,H2-16);}
function sbPeopleAdd(){const all=SB_PEOPLE.flatMap(g=>g[1]);const spots=[[12,18],[15,21],[24,13],[27,16],[31,22],[19,28],[23,29],[11,26],[34,12],[29,29],[17,15],[25,24],[9,14],[33,26],[20,12]];
 spots.forEach(([x,y],i)=>{if(block[y*N+XO+x]||objs.some(o=>o.kind==='p'&&o.x1<=x&&(o.x2??o.x1)>=x&&o.y1<=y&&(o.y2??o.y1)>=y))return;prop('sbnpc',x,y,{sbp:1,block:false,h:50,look:all[i%all.length],face:hash(i,1,5)<.5?-1:1,back:hash(i,2,5)<.3,sd:i,name:'Stranger',ex:'They watch you go past. Their eyes catch the light.'});});}

/* ---- gang markings and security helmets (Cam, round 3) ----
   gangs: bandana over the lower face in the gang colour, an armband, and the gang mark painted big on the back
   security: a military helmet whose whole visor is a pixel face in the city colours (blinks, glitches) */
function sbGang(g,L,back,st){const G=L.gang,sw=(st&&st.sw)||0;
 // armband on the near arm
 g.fillStyle=G.c;g.fillRect(5,-29+sw*.4,4,2.2);g.fillStyle='rgba(0,0,0,.25)';g.fillRect(5,-27.2+sw*.4,4,.5);
 if(back){ // the mark on the back of the jacket
  g.save();if(g.getTransform().a<0)g.scale(-1,1);g.fillStyle=G.c;g.globalAlpha=.9;if(G.mark==='9'){g.font='bold 11px Verdana';g.textAlign='center';g.fillText('9',0,-20.5);g.fillRect(-5,-32,10,1.3);}
  else{g.beginPath();g.ellipse(0,-26,4.5,3,0,0,7);g.fill();g.beginPath();g.arc(-3.6,-29,1.6,0,7);g.arc(3.6,-29,1.6,0,7);g.fill();g.strokeStyle=G.c;g.lineWidth=1;g.beginPath();g.moveTo(0,-23);g.quadraticCurveTo(4,-19,1,-17);g.stroke();g.fillStyle=L.topC;g.fillRect(-2.4,-27.2,1.4,1.2);g.fillRect(1,-27.2,1.4,1.2);}
  g.restore();g.textAlign='left';}
 L._band=G.c;if(back&&!L.hood)sbBandana(g,L,true);}
function sbBandana(g,L,back){const c=L._band;if(!c)return;if(!back){g.fillStyle=c;g.beginPath();g.moveTo(-1.2,-39.8);g.lineTo(6.9,-39.8);g.lineTo(6.6,-36.4);g.quadraticCurveTo(3,-33.8,-1.2,-36.2);g.closePath();g.fill();
  g.strokeStyle='rgba(0,0,0,.35)';g.lineWidth=.5;g.beginPath();g.moveTo(.5,-38.6);g.lineTo(5.5,-37.4);g.moveTo(.5,-37.3);g.lineTo(4.8,-36.3);g.stroke();g.lineWidth=1;}
 else{g.fillStyle=c;g.fillRect(-6.4,-39.6,12.8,2.4);g.beginPath();g.moveTo(-.6,-38);g.lineTo(-2.6,-33.5);g.lineTo(.6,-34.2);g.closePath();g.fill();}}
const SB_FACES={calm:['......','.X..X.','......','......','.XXXX.','......'],stern:['......','XX..XX','......','......','.XXXX.','......'],grin:['......','.X..X.','......','X....X','.XXXX.','......']};
function sbHelm(g,L,back){const H=L.helm,c=H.c||'#2a3024',d=shade(c,-25);
 g.fillStyle=c;g.beginPath();g.arc(-.4,-42.6,7.6,Math.PI*1.02,-.02);g.fill();g.fillRect(-8,-43,15.2,3);g.fillStyle=d;g.fillRect(-8.4,-40.6,16,1.6);g.fillRect(-7.6,-40,2.6,6);
 g.strokeStyle=shade(c,14);g.lineWidth=.6;g.beginPath();g.arc(-.4,-42.6,6.4,Math.PI*1.15,Math.PI*1.7);g.stroke();g.lineWidth=1;
 if(back){g.fillStyle=H.f[0]==='cyan'?'#3ff2ff':'#ff4fd8';g.globalAlpha=.6+.4*Math.sin(performance.now()/300);g.fillRect(-7.9,-42,1.2,1.2);g.globalAlpha=1;return;}
 // the visor: a screen showing a detailed pixel face
 const x0=-.6,y0=-45.6;g.fillStyle='#07060c';g.beginPath();if(g.roundRect)g.roundRect(x0-.3,y0-.3,8.4,9.8,1.2);else g.rect(x0-.3,y0-.3,8.4,9.8);g.fill();sbVisor(g,L,x0,y0,7.8,9.2);}

/* ---- detailed visor faces (Cam, round 4): 12x14 pixels, shaded, with blinking, looking around, scanlines and glitches ----
   . off   1 dim colour 1   2 colour 1   3 colour 2 (accent)   w bright white   d dark */
const SB_VIS={
 human:{eyes:[5],r:[
  '...111111...',
  '..12222221..',
  '.1222222221.',
  '.2222222222.',
  '.2ddd22ddd2.',
  '.2dw3ddw3d2.',
  '.22dd22dd22.',
  '.2222dd2222.',
  '.1222dd2221.',
  '.122d22d221.',
  '..12333321..',
  '..12d33d21..',
  '...122221...',
  '....1111....']},
 skull:{eyes:[6],r:[
  '...222222...',
  '..22222222..',
  '.2222222222.',
  '.2122222212.',
  '.2..2222..2.',
  '.2...22...2.',
  '.2.3.22.3.2.',
  '.2222..2222.',
  '..222..222..',
  '...222222...',
  '..2w2w2w2w..',
  '..22222222..',
  '...2.2.2.2..',
  '....2222....']},
 oni:{eyes:[5],r:[
  '3..........3',
  '33..1111..33',
  '.3312222133.',
  '.1222222221.',
  '.d33d22d33d.',
  '.2dw3223wd2.',
  '.1222222221.',
  '.122dddd221.',
  '.1222222221.',
  '.d33333333d.',
  '.3w2222222w3',
  '..3d3333d3..',
  '...111111...',
  '....1111....']},
 corp:{eyes:[5],r:[
  '..11111111..',
  '.1223333221.',
  '.1223..3221.',
  '.1222332221.',
  '.1222222221.',
  '.12ww22ww21.',
  '.1222222221.',
  '.1222222221.',
  '.1222dd2221.',
  '.1222222221.',
  '.1222222221.',
  '.12dddddd21.',
  '..11111111..',
  '.3.3.3.3.3.3']}};
function sbVisor(g,L,x0,y0,W,H2){const H=L.helm,F=SB_VIS[H.face]||SB_VIS.human,c1=SB_EYE[H.f[0]],c2=SB_EYE[H.f[1]||H.f[0]];
 if(L._sd===undefined)L._sd=Math.random()*1000;const t=performance.now()/1000+L._sd,sl=Math.floor(t*12),seed=Math.floor(L._sd);
 const blink=(t%4.3)<.13,look=Math.sin(t*.45)>.6?1:Math.sin(t*.45)<-.6?-1:0,glRow=hash(sl,2,seed)<.06?Math.floor(hash(sl,3,seed)*14):-1,flip=hash(sl,4,seed)<.04,scan=Math.floor((t*6)%18);
 const cw=W/12,ch=H2/14,rgb1=sbRGB(c1),T=g.getTransform();
 for(let j=0;j<14;j++){let row=F.r[j].padEnd(12,'.').slice(0,12);
  if(F.eyes.includes(j)){if(blink)row=row.replace(/[w3]/g,'1');else if(look){const a=row.split('');for(let i=0;i<12;i++){if(a[i]==='w'&&a[i+look]==='3'){a[i]='3';a[i+look]='w';i++;}}row=a.join('');}}
  const off=j===glRow?(hash(sl,5,seed)<.5?-1:1):0;
  for(let i=0;i<12;i++){let ch2=row[(i-off+12)%12];if(flip&&hash(i,j,sl)<.15)ch2=ch2==='.'?'1':'.';
   let col=ch2==='2'?c1:ch2==='3'?c2:ch2==='w'?'#f4f8ff':ch2==='1'?'rgba('+rgb1+',.42)':ch2==='d'?'#05040a':((i+j+sl)%9===0?'#120a1e':'#0a0712');
   g.fillStyle=col;g.fillRect(x0+i*cw,y0+j*ch,cw-.12,ch-.12);
   if(j===scan&&ch2!=='.'&&ch2!=='d'){g.fillStyle='rgba(255,255,255,.25)';g.fillRect(x0+i*cw,y0+j*ch,cw-.12,ch-.12);}}
  if(F.eyes.includes(j)&&!blink){for(let i=0;i<12;i++)if(row[i]==='w'){const px=x0+i*cw+cw/2,py=y0+j*ch+ch/2;(SBL.eyeQ=SBL.eyeQ||[]).push([T.a*px+T.c*py+T.e,T.b*px+T.d*py+T.f,c1]);}}}
 g.fillStyle='rgba(0,0,0,.18)';for(let j=1;j<14;j+=2)g.fillRect(x0,y0+j*ch+ch*.75,W,ch*.18);
 g.fillStyle='rgba(255,255,255,.07)';g.fillRect(x0,y0,W*.25,H2);}
// a close-up sheet of the four visor faces, each shown three times (normal, a blink, a glitch) for the preview
function sbVisorSheet(){let cv2=document.getElementById('sbsheet');if(!cv2){cv2=document.createElement('canvas');cv2.id='sbsheet';cv2.style.cssText='position:fixed;inset:0;z-index:999;width:100vw;height:100vh';document.body.appendChild(cv2);}
 const W2=cv2.width=innerWidth,H2=cv2.height=innerHeight,g=cv2.getContext('2d');g.fillStyle='#07070f';g.fillRect(0,0,W2,H2);
 const names={human:'A  Human face',skull:'B  Skull',oni:'C  Oni mask',corp:'D  Company face'},cols=[['cyan','pink'],['white','red'],['red','amber'],['cyan','pink']];
 Object.keys(SB_VIS).forEach((k,n)=>{const x=40+n*(W2-60)/4;g.fillStyle='#ffd65a';g.font='bold 16px Verdana';g.fillText(names[k],x,40);
  const L={helm:{face:k,f:cols[n]},_sd:0};
  g.save();g.translate(x,70);g.scale(22,22);g.fillStyle='#232a36';g.beginPath();if(g.roundRect)g.roundRect(-.5,-.5,13.6,15.6,1.5);g.fill();sbVisor(g,L,0,0,12.6,14.6);g.restore();
  const D=Object.assign({},DK({top:'bomber',topC:'#1a2030',top2:'#2e4a6a',hood:0,legs:'cargo',legC:'#181c26'}),{helm:{c:'#232a36',f:cols[n],face:k}});
  g.save();g.translate(x+140,H2-60);g.scale(3.2,3.2);SBL.eyeQ=[];drawAvatar(g,D,{});g.restore();SBL.eyeQ=[];});}

/* ---------- SABLE CITY, full map (build step 1: ground and roads from the approved layout A, v8) ----------
   . land  ~ water  p pier  b boardwalk  A avenue  r street  a alley  = rail  P plaza ; zones c core m mid o outer i industrial d docks w waterfront */
const SBMAP=["...........................................................................................AAA.......~~~~~~~~~~~", "...........................................................................................AAA.......~~~~~~~~~~~", "...........................................rr............rr............rr..................AAA.......~~~~~~~~~~~", "...........................................rr............rr............rr..................AAA.......~~~~~~~~~~~", "...........................................rr............rr............rr..................AAA.......~~~~~~~~~~~", "...........................................rr............rr............rrrrrrrrrrrrrrrrrrrrrrrrr......~~~~~~~~~~", "...........................................rr............rr............rrrrrrrrrrrrrrrrrrrrrrrrr....pppppppppp~~", "====================================================================================================pppppppppp~~", "=====================================================================================================.~~~~~~~~~~", "...........................................rr............rr............rr...................AAA.......~~~~~~~~~~", ".......................rrrrrrrrrrrrrrrr....rr............rr............rr...................AAA.......~~~~~~~~~~", "rr................rrrrrrrrrrrrrrrrrrrrrrrrrrr............rr............rr...................AAA.......~~~~~~~~~~", "rrrrrrrrrrrrrrrrrrrrrrr...............rrrrrrr............rr............rr...................AAA.......~~~~~~~~~~", "..rrrrrrrrrrrrrrrr.rr......................rr............rr............rr...................AAA.....pppppppppp~~", "......rr...........rr.........rrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrAA.....pppppppppp~~", "......rr..........rr..........rrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrAA.......~~~~~~~~~~", "......rr..........rr...........rr.........................rrr...rrr.........................AAA.......~~~~~~~~~~", "......rr..........rr...........rr.........................rr.....rrr........................AAA.......~~~~~~~~~~", "......rr..........rrrrrrrrrrrr.rr........................rr.......rrr.......................AAA.......~~~~~~~~~~", "......rr.......rrrrrrrrrrrrrrrrrr.......................rr.........rrr......................AAA.......~~~~~~~~~~", "......rr....rrrrrrrr..........rrrrrr...................rrr..........rrr.....................AAA.....pppppppppp~~", "......rr..rrrrr...rr..........rr.rrrrrr...rr...........rr............rrr....................AAA.....pppppppppp~~", "rrrrrrrrrrrrr.....rr..........rr...rrrrrrrrrrrrr......rr..............rrr...................AAA.......~~~~~~~~~~", "rrrrrrrrrr........rr..........rr......rrrr..rrrrrr...rrr...............rrr............AAAAAAAAA.......~~~~~~~~~~", ".......rr.........rr..........rr................rrrr.rr.................rrr.....AAAAArrAAAAAAAA.......~~~~~~~~~~", ".......rr.........rr..........rr..................rrrrr..................rrr..AAAAAAArrAAAAAAAA.......~~~~~~~~~~", ".......rrr.........rr.........rr....................rrrrr.................rrrAAAAAAAArrAAAAAAAA.......~~~~~~~~~~", "........rr.........rr.........rr...................rrrrrrrr................rrAAAA....rr.....AAA.....pppppppppp~~", "........rr.........rr.........rr...................rr...rrrrr.............AArrA......rr.....AAA.....pppppppppp~~", "........rr.rrrrrrrrrrrrr......rr...................rr.....rrrrr..........AAAAA.......rr.....AAA.......~~~~~~~~~~", "........rrrrrrrrrrrrrrrrrrr...rr..................rr.........rrrrr.......AAA.........rr.....AAA.......~~~~~~~~~~", "......rrrrrr........rr..rrrrr..rr.................rr...........rrrrrr...AAAA.........rr.....AAA.......~~~~~~~~~~", "...rrrrrrrr.........rr....rrrrrrr.................rr.............rrrrrrAAAA..........rr.....AAA.......~~~~~~~~~~", "rrrrrr...rr.........rr.......rrrrrrrrrrrrrrrrr....rr.................rrAAA...........rr.....AAA.......~~~~~~~~~~", "rrr......rr.........rr.........rrrrrrrrrrrrrrrrrrrr...................AAAA...........rr.....AAA.......~~~~~~~~~~", "..........rr.........rr........rrr............rrrrrrrrrrrrPPPPPP......AAA............rr.....AAA.......~~~~~~~~~~", "..........rr.........rr.........rr...............rrrrrrrPPPPPPPPPPrr..AAA............rr.....AAA.......~~~~~~~~~~", "..........rr.........rr.........rr...............rr.....PPPPPPPPPPrrrrrrA............rr.....AAA......~~~~~~~~~~~", "..........rr.........rr.......AAAAAAAAAAAAAAAAAAAAAAAAAPPPPPPPPPPPPAAAAAAAAAAAAAAAAAAAAAAAAAAAA......~~~~~~~~~~~", "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPPPPPPPPPPPPAAAAAAAAAAAAAAAAAAAAAAAAAAAA......~~~~~~~~~~~", "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPPPPPPPPPPPPAAAAAAAAAAAAAAAAAAAAAAAAAAAA......~~~~~~~~~~~", "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPPPPPPPPPPPPAAAAAAAAAAAAAAAAAAAAAAAAAAAA......~~~~~~~~~~~", "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAA...rr..............rr.....PPPPPPPPPPrrrrrrA............rr.....AAA.....~~~~~~~~~~~~", "rr........rr........rrrrrr.......rr..rrrrrrrrrrrrrrrrrrrPPPPPPPPPPrr..AAA............rr.....AAA.....~~~~~~~~~~~~", "..........rr..........rrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrPPPPPP......AAA............rr.....AAA.....~~~~~~~~~~~~", "..........rr..........rr.rrrrrrrrrrrrr...........rr...................AAAA...........rr.....AAA.....~~~~~~~~~~~~", "..........rr..........rr..........rr..............rr...................AAA...........rr.....AAA.....~~~~~~~~~~~~", ".........rr...........rr..........rr..............rr..................AAAAA..........rr.....AAA....~~~~~~~~~~~~~", ".........rr...........rr..........rr..............rr................AAAAAAAA.........rr.....AAA..bbb~~~~~~~~~~~~", ".........rr...........rr..........rr..............rr.....aaaa.....AAAAAA.AAA.........rr.....AAA..bbb~~~~~~~~~~~~", ".........rr...........rr..........rr...............rr..aaaaaa...AAAAAAA..AAAAA.......rr.....AAA..bbb~~~~~~~~~~~~", "rrrrrrrrrrr..........rr...........rr...rr..........rrr.aa.....AAAAAAA.....AArrA......rr.....AAA..bbb~~~~~~~~~~~~", "rrrrrrrrrrrrrr.......rr...........rrrrrrrrrrrrrrrrrrrr.aa...AAAAAAA..aa....rrAAAA....rr.....AAA..bbb~~~~~~~~~~~~", "........rr.rrrrr.....rr...........rrrrrr.rrrrrrrrrrrrr....AAAAAAA.aaaaa...rrrAAAAAAAArrAAAAAAAA..bbb~~~~~~~~~~~~", "........rr...rrrrrr..rr........rrrrrr...............rrr..AAAAAA...aaaaa..rrr..AAAAAAArrAAAAAAAA..bbbbbbbb~~~~~~~", "........rr......rrrrrrrrrrrrrrrrrrrr.................rrAAAAAA...........rrr.....AAAAArrAAAAAAAA..bbb~~~~~~~~~~~~", ".......rr.....rr...rrrrrrrrrrrr..rr..................AAAAAA..aaaaaa....rrr............AAAAAAAAA..bbb~~~~~~~~~~~~", ".......rr.....rrr...rr...........rr................AAAAAA....aaaaaa...rrr...................AAA..bbb~~~~~~~~~~~~", ".......rr......rrrr.rr...........rr..............AAAAAArr.....aa.aa..rrr....................AAA..bbb~~~~~~~~~~~~", ".......rr........rrrrr...........rr............AAAAAAA.rrr....aaaaa.rrr..aaaaa..............AAA..bbb~~~~~~~~~~~~", "......rrr.........rrr............rr............AAAAA....rr....aaa...rr..aaaaaa.............AAA...bbb~~~~~~~~~~~~", "......rr...........rr...........rr...........rrrAA.......rr...aa...rr.aaaaa................AAA...bbb~~~~~~~~~~~~", "rrrr..rr...........rr...........rrrrrrrrrrrrrrr...........rr......rr..aaaaa................AAA...bbb~~~~~~~~~~~~", "rrrrrrrr...........rr.........rrrrrrrrrrrrrrrr............rrr....rr...aaaaaaaaaa...........AAA...bbb~~~~~~~~~~~~", "....rrrrrr.........rr......rrrrrrrr........................rrr..rrr.aaaaaaaaaaaa...........AAA...bbb~~~~~~~~~~~~", "......rrrrrrr.....rr....rrrrrr.rrrrr...................aa....rrrrr..aaaaaaaaaa.............AAA...bbb~~~~~~~~~~~~", "......rr.rrrrrrrrrrrrrrrrrrr...rr.rrr..................aa.....rrr...aaaaaaa................AAA....bbbbbbbb~~~~~~", "......rr....rrrrrrrrrrrrr......rr...rr.................aa....rrrrr..aaaaaaa................AAA....bbb~~~~~~~~~~~", "......rr..........rr...........rr...rrr................aa...rrr.rrrr....aa.................AAA....bbb~~~~~~~~~~~", "......rr..........rr..........rrr....rrrr...................rr....rrrr.....................AAA....bbb~~~~~~~~~~~", "......rr..........rr..........rr.......rrr..................rr.....rrrrrrr.................AAA....bbb~~~~~~~~~~~", "......rr..........rr..........rr........rr.................rr........rrrrrrrrrrrrrrrrrrrrrrrrr....bbb~~~~~~~~~~~", ".......rr.........rr..........rr..........................rrr.............rrrrrrrrrrrrrrrrrrrr....bbb~~~~~~~~~~~", ".......rr.........rr......rrrrrrrrrrrrr.................rrrr...............................AAA....bbb~~~~~~~~~~~", "r......rr.........rr...rrrrrrrrrrrrrrrrrrr...........rrrrr.................................AAA....bbb~~~~~~~~~~~", "rrr....rr.........rr.rrrrrr...rr......rrrrrrrrrrrrrrrrrrr..................................AAA....bbb~~~~~~~~~~~", "rrrrrr.rr.........rrrrrr......rr..........rrrrrrrrrrr......................................AAA....bbb~~~~~~~~~~~", "...rrrrrrrrrrrrrrrrrr.........rr...........................................................AAA....bbb~~~~~~~~~~~", "......rrrrrrrrrrrr.rr.........rr...........................................................AAA......~~~~~~~~~~~~", "..........................................................................................AAA.......~~~~~~~~~~~~"],SBZONE=["ooooooooooooooooooooooooooooooooooiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiooooooddddd           ", "ooooooooooooooooooooooooooooooooooiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiooooooddddd           ", "ooooooooooooooooooooooooooooooooooiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiooooooddddd           ", "ooooooooooooooooooooooooooooooooooiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiooooooddddd           ", "ooooooooooooooooooooooooooooooooooiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiooooooddddd           ", "ooooooooooooooooooooooooooooooooooiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiioooooooddddd          ", "ooooooooooooooooooooooooooooooooooiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiimmmmmooddd            ", "ooooooooooooooooooooooooooooooooooiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiimmmmmmmddd            ", "ooooooooooooooooooooooooooooooooooiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiimmmmmmmddddd          ", "ooooooooooooooooooooooooooooooooooiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiimmmmmmmddddd          ", "ooooooooooooooooooooooooooooooooooiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiimmmmmmmddddd          ", "ooooooooooooooooooooooooooooooooooiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiimmmmmmmddddd          ", "ooooooooooooooooooooooooooooooooooiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiimmmmmmmddddd          ", "ooooooooooooooooooooooooooooooooooiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiimmmmmmmddd            ", "ooooooooooooooooooooooooooooooooooiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiimmmmmmmddd            ", "ooooooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmddddd          ", "oooooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmddddd          ", "oooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmddddd          ", "oooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmddddd          ", "ooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmddddd          ", "oooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmddd            ", "ooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmddd            ", "oooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmddddd          ", "oooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmddddd          ", "ooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmddddd          ", "oooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmddddd          ", "oooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmcccccccccccmmmmmddddd          ", "ooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmcccccccccccccccccmmddd            ", "ooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmcccccccccccccccccccmddd            ", "ooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmccccccccccccccccccccccddddd          ", "oooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmcccccccccccccccccccccccddddd          ", "oooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmccccccccccccccccccccccccddddd          ", "oooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmcccccccccccccccccccccccccddddd          ", "ooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmcccccccccccccccccccccccccddddd          ", "ooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmccccccccccccccccccccccccccddddd          ", "ooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmccccccccccccccccccccccccccddddd          ", "ooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmcccccccccccccccccccccccccccddddd          ", "ooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmccccccccccccccccccccccccccddddd           ", "ooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmccccccccccccccccccccccccccccccc           ", "ooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmccccccccccccccccccccccccccccccc           ", "ooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmccccccccccccccccccccccccccccccc           ", "ooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmccccccccccccccccccccccccccccccc           ", "ooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmcccccccccccccccccccccccccccccc            ", "ooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmcccccccccccccccccccccccccccccc            ", "ooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmcccccccccccccccccccccccccwwwww            ", "ooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmccccccccccccccccccccccccwwwww            ", "ooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmccccccccccccccccccccccccwwwww            ", "ooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmccccccccccccccccccccccwwwww             ", "oooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmccccccccccccccccccccccwww               ", "oooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmcccccccccccccccccccccwww               ", "oooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmccccccccccccccccccccwww               ", "ooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmcccccccccccccccccccwww               ", "ooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmcccccccccccccccccwww               ", "ooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmccccccccccccccccwww               ", "oooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmcccccccccccmmwww               ", "oooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmwww               ", "ooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmwww               ", "oooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmwww               ", "oooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmwww               ", "ooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmwww               ", "oooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmwww               ", "ooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmwww               ", "oooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmwww               ", "oooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmwww               ", "oooooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmwww               ", "ooooooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmwww               ", "oooooooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmwww              ", "ooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmwww              ", "ooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmwww              ", "oooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmwww              ", "oooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmwww              ", "oooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmwww              ", "ooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmwww              ", "oooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmwww              ", "oooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmwww              ", "ooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooowww              ", "ooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooowww              ", "ooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooowww              ", "ooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooowwwww            ", "ooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooowwwww            "];

const ZNAME={c:'THE TOWERS',m:'MIDDLE RING',o:'THE SUBURBS',i:'INDUSTRIAL',d:'THE DOCKS',w:'WATERFRONT'};
function sbZoneProp(o,t){if(o.type!=='sbzone')return null;const p=iso(o.x1+.5,o.y1+.5);ctx.save();ctx.translate(p[0],p[1]);ctx.scale(1,.5);ctx.rotate(-.46);ctx.fillStyle='rgba(255,214,90,.16)';ctx.font='bold '+(o.sz||40)+'px Verdana';ctx.textAlign='center';ctx.fillText(o.t,0,0);ctx.restore();ctx.textAlign='left';return null;}
function sableCity(){const oo=OFS;OFS=[0,0];tile.fill(VOID);block.fill(1);bmask.fill(0);objs.length=0;SBL.L=[];SBL.P=[];
 const H=SBMAP.length,W=SBMAP[0].length,PZ=[52,31,68,48],inPZ=(x,y)=>x>=PZ[0]&&x<=PZ[2]&&y>=PZ[1]&&y<=PZ[3]&&!(y>=38&&y<=41),inAB=(x,y)=>x>=50&&x<=78&&y>=46&&y<=64,at=(x,y)=>(y>=0&&y<H&&x>=0&&x<W)?(inPZ(x,y)?'P':(y>=38&&y<=41&&SBMAP[y][x]==='P')?'A':(inAB(x,y)&&'ra'.includes(SBMAP[y][x]))?'.':SBMAP[y][x]):'~';
 const T={'.':LOT,'~':WATER,p:BRIDGE,b:BRIDGE,A:ROAD,r:ROAD,a:LOT,'=':GRAVEL,P:PLAZA};
 for(let y=0;y<H;y++)for(let x=0;x<W;x++){const c=at(x,y),i=y*N+XO+x;let ty=T[c];
  if(c==='.'){const z=SBZONE[y][x];if([[1,0],[-1,0],[0,1],[0,-1]].some(([dx,dy])=>'Ar'.includes(at(x+dx,y+dy))))ty=SIDE;else if(z==='o')ty=hash(x,y,9)<.55?DIRT:GRASS;}
  tile[i]=ty;block[i]=c==='~'?1:0;}
 // rail line along the north
 const rail=[];for(let y=0;y<H;y++){let x0=-1;for(let x=0;x<=W;x++){const r=at(x,y)==='=';if(r&&x0<0)x0=x;if(!r&&x0>=0){if(x-x0>6)rail.push([x0,y+.5,x-1,y+.5]);x0=-1;}}}SBL.rails=rail;
 // streetlights along the avenues, every 7 tiles on the sidewalk
 for(let y=0;y<H;y++)for(let x=0;x<W;x++){if(tile[y*N+XO+x]!==SIDE||(x*7+y*3)%23)continue;if(![[1,0],[-1,0],[0,1],[0,-1]].some(([dx,dy])=>at(x+dx,y+dy)==='A'))continue;const z=SBZONE[y][x];if(z==='o')sbAddLamp2(x,y,hash(x,y,4)<.3);else sbAddLamp(x,y,['cyan','pink','purple'][(x+y)%3]);}
 // zone names written faintly on the ground, so you can find your way while the districts are empty
 for(const[x,y,t,sz]of[[86,40,'THE TOWERS',46],[61,40,'PLAZA',30],[66,58,'BACK ALLEYS',30],[96,20,'THE DOCKS',36],[96,62,'WATERFRONT',36],[60,8,'INDUSTRIAL',40],[50,28,'MIDDLE RING',34],[18,40,'THE SUBURBS',54],[24,66,'CATHEDRAL',28]])prop('sbzone',x,y,{sbp:1,block:false,t,sz,name:t,ex:'A district of Sable City. Not built yet.'});
 sableCityTowers();sableCityPlaza();sableCityMid();sableCityAlleys();sableCityIndustrial();
 SBL.W=[90,0,W-1,H-1];
 computeTcol();const ZT={c:[34,32,44],m:[40,38,48],o:[46,44,40],i:[44,40,36],d:[42,42,46],w:[44,40,42]};
 for(let y=0;y<H;y++)for(let x=0;x<W;x++){const i=y*N+XO+x,ty=tile[i],j=hash(x,y,5)*6,z=ZT[SBZONE[y][x]]||[40,38,44];
  if(ty===ROAD)tcol[i]='rgb('+(26+j|0)+','+(26+j|0)+','+(36+j|0)+')';else if(ty===SIDE)tcol[i]='rgb('+(50+j|0)+','+(48+j|0)+','+(58+j|0)+')';else if(ty===LOT)tcol[i]=at(x,y)==='a'?'rgb('+(24+j|0)+','+(22+j|0)+','+(28+j|0)+')':'rgb('+(z[0]+j|0)+','+(z[1]+j|0)+','+(z[2]+j|0)+')';else if(ty===BRIDGE)tcol[i]='rgb('+(62+j|0)+','+(48+j|0)+','+(36+j|0)+')';else if(ty===PLAZA)tcol[i]=(x+y)%2?'rgb('+(58+j|0)+','+(54+j|0)+','+(66+j|0)+')':'rgb('+(50+j|0)+','+(47+j|0)+','+(60+j|0)+')';else if(ty===GRAVEL)tcol[i]='rgb('+(48+j|0)+','+(44+j|0)+','+(40+j|0)+')';}
 SC.sablecity={tile:tile.slice(),block:block.slice(),bmask:bmask.slice(),objs:objs.slice(),tcol:tcol.slice()};SBL.CTL=SBL.L.slice();SBL.CTP=SBL.P.slice();SBL.CTW=SBL.W;SBL.CTR=SBL.rails;SBL.CTOH=SBL.OH;SBL.OH=null;SBL.W=null;SBL.rails=null;OFS=oo;}

/* build step 2: the towers (core by the water). Glass and crown towers toward the water, stacked concrete on the west side, two landmarks (NOVA crown 46 floors, a 40-floor glass tower) */
function sableCityTowers(){const S=(k,u,z,w,h,c,t,o)=>Object.assign({k,u,z,w,h,c,t},o||{}),SC2=(k,u,z,w,h,kind,o)=>Object.assign({k,u,z,w,h,kind},o||{});
 // north-west block
 sbB(77,31,83,36,1040,46,{style:'crown',lit:.35,trim:'purple',logo:'NOVA',logoK:'S',scr:[SC2('S',30,140,150,80,'ad',{t:'NOVA',t2:'FEEL NOTHING'})],signs:[S('E',20,60,24,90,'pink','LOBBY',{vert:1})]},{name:'NOVA Tower',ex:'NOVA Tower. Forty-six floors. You cannot see the top from here.'});
 sbB(75,33,76,36,0,20,{style:'stack',lit:.26,signs:[S('S',6,80,22,90,'pink','HOTEL',{vert:1})]},{name:'Stack tower',ex:'Concrete, stacked high. Every window a different life.'});
 sbB(81,28,83,30,0,18,{style:'glass',lit:.45,trim:'cyan',scr:[SC2('S',8,100,80,50,'glyph')]},{name:'Glass tower',ex:'Glass and steel.'});
 // north-east strip by the harbour road
 sbB(88,28,90,31,0,24,{style:'glass',lit:.5,trim:'cyan',signs:[S('E',20,70,70,18,'cyan','KAIZEN',{})]},{name:'Kaizen building',ex:'Kaizen. Lights on every floor, nobody at the windows.'});
 sbB(88,33,90,36,0,30,{style:'crown',lit:.3,trim:'pink',logo:'VOLT',logoK:'E'},{name:'Volt tower',ex:'VOLT on the crown. Power company, or what is left of one.'});
 // south-west block
 sbB(77,43,83,48,860,40,{style:'glass',lit:.4,trim:'purple',scr:[SC2('S',40,160,130,80,'ad',{t:'KAIZEN',t2:'BUY TOMORROW'})],signs:[S('S',10,60,90,20,'purple','HALVERSEN',{})]},{name:'Halversen Glass',ex:'Forty floors of glass. The top is lost in the haze.'});
 sbB(75,43,76,46,0,22,{style:'stack',lit:.24,signs:[S('S',8,120,24,80,'amber','24H',{vert:1,fl:1})]},{name:'Stack tower',ex:'Concrete, stacked high.'});
 sbB(81,49,83,51,0,16,{style:'stack',lit:.28,scr:[SC2('S',10,90,70,50,'eq',{t:'LIVE'})]},{name:'Stack tower',ex:'Laundry on the balconies, twenty floors up.'});
 // south-east strip
 sbB(88,43,90,46,0,28,{style:'crown',lit:.3,trim:'cyan',logo:'NOVA',logoK:'E'},{name:'NOVA annex',ex:'NOVA again.'});
 sbB(88,48,90,51,0,20,{style:'glass',lit:.45,trim:'pink',signs:[S('E',20,70,24,90,'pink','HOTEL',{vert:1,bfl:1})]},{name:'Glass tower',ex:'A hotel, once.'});
 // street level: hologram ads and steam in the towers' streets
 for(const[x,y,t,c]of[[86,27,'SABLE','63,242,255'],[86,52,'NOVA','255,90,215'],[92,37,'KAIZEN','63,242,255'],[74,37,'VOLT','255,90,215']]){prop('holo',x,y,{sbp:1,block:false,name:'Hologram',ex:'A hologram ad, turning on its post.',t,c});SBL.L.push({x:x+.5,y:y+.5,z:70,r:60,c:'#'+c.split(',').map(v=>(+v).toString(16).padStart(2,'0')).join(''),s:{},holo:1});}
 for(const[x,y]of[[84,30],[84,47],[87,40],[91,33]])prop('svent',x,y,{sbp:1,block:false,name:'Steam vent',ex:'Steam from somewhere underneath.'});
 for(let i=0;i<6;i++)SBL.P.push([72+hash(i,1,71)*22,26+hash(i,2,71)*28,.5+hash(i,3,71)*.6,.3+hash(i,4,71)*.3]);
 // the zone label is no longer needed here
 const zl=objs.find(o=>o.type==='sbzone'&&o.t==='THE TOWERS');if(zl)objs.splice(objs.indexOf(zl),1);}

/* build step 3: the plaza, 17x18 tiles across the main avenue (Cam: medium size, the avenue cuts through).
   North half: the Halversen Arcade tower with the giant NOVA screen and benches facing it. Both halves: scattered stalls (some dark, some wrecked), holograms, people. */
function sableCityPlaza(){const S=(k,u,z,w,h,c,t,o)=>Object.assign({k,u,z,w,h,c,t},o||{}),SC2=(k,u,z,w,h,kind,o)=>Object.assign({k,u,z,w,h,kind},o||{});
 const zl=objs.find(o=>o.type==='sbzone'&&o.t==='PLAZA');if(zl)objs.splice(objs.indexOf(zl),1);
 sbB(56,31,64,33,620,22,{lit:.4,cw:11,trim:'pink',shop:{S:{u:20,w:240,c:'amber'}},signs:[S('S',30,70,140,24,'amber','HALVERSEN ARCADE',{c2:'pink'})],scr:[SC2('S',30,180,230,170,'ad',{t:'NOVA',t2:'BE SOMEONE ELSE'}),SC2('S',90,420,110,60,'eq',{t:'LIVE'})]},{name:'Halversen Arcade',ex:'The arcade tower. The screen never goes dark.'});
 for(const x of[56,58,60,62,64])for(const y of[35,36])prop('sbbench',x,y,{sbp:1,name:'Bench',ex:'A bench facing the big screen.'});
 const taken=new Set(),mark=(x,y,w,h)=>{for(let yy=y-1;yy<=y+h;yy++)for(let xx=x-1;xx<=x+w;xx++)taken.add(xx+','+yy);};mark(56,31,9,3);mark(56,35,10,2);
 const free=(x,y)=>{for(let yy=y;yy<=y;yy++)for(let xx=x;xx<=x+1;xx++){if(taken.has(xx+','+yy))return false;const c=SBMAP[yy]&&true;if(!(xx>=52&&xx<=68&&yy>=31&&yy<=48)||(yy>=37&&yy<=42))return false;}return true;};
 let n=0,tries=0;while(n<16&&tries<3000){tries++;const x=52+Math.floor(hash(tries,1,301)*16),y=31+Math.floor(hash(tries,2,301)*18);if(!free(x,y))continue;const r=hash(tries,3,301),ss=r<.2?2:r<.42?1:0;sbStall(x,y,n++,ss);mark(x,y,2,1);}
 for(const[x,y,t,c]of[[53,33,'SALE','255,90,215'],[67,46,'EAT','63,242,255'],[53,46,'LUCKY','255,90,215']]){if(taken.has(x+','+y))continue;prop('holo',x,y,{sbp:1,block:false,name:'Hologram',ex:'A hologram ad, turning on its post.',t,c});mark(x,y,1,1);}
 for(const[x,y]of[[60,44],[66,33]])if(!taken.has(x+','+y))prop('svent',x,y,{sbp:1,block:false,name:'Steam vent',ex:'Steam from somewhere underneath.'});
 // people standing around the square
 const all=SB_PEOPLE.flatMap(g=>g[1]);let k=0;for(let i=0;i<60&&k<14;i++){const x=52+Math.floor(hash(i,7,303)*17),y=31+Math.floor(hash(i,8,303)*18);if(taken.has(x+','+y)||(y>=38&&y<=41))continue;prop('sbnpc',x,y,{sbp:1,block:false,h:50,look:all[k%all.length],face:hash(i,1,5)<.5?-1:1,back:hash(i,2,5)<.3,sd:i,name:'Stranger',ex:'They watch you go past. Their eyes catch the light.'});taken.add(x+','+y);k++;}
 for(const[x,y,c]of[[52,31,'pink'],[68,31,'cyan'],[52,48,'purple'],[68,48,'pink'],[60,42,'cyan']])sbAddLamp(x,y,c);}

/* build step 4: the middle ring. Packed blocks of buildings on every free middle-ring lot:
   brick tenements on the poorer (outer) side, concrete slabs and capsule stacks nearer the towers, businesses (big-box, office, data centre) mixed in,
   the odd empty lot or rubble. The back-alley block (x 53-75, y 48-62) is left for its own step. */
function sableCityMid(){const S=(k,u,z,w,h,c,t,o)=>Object.assign({k,u,z,w,h,c,t},o||{});
 const used=new Set(),key=(x,y)=>x+','+y,ok=(x,y)=>{if(used.has(key(x,y)))return false;if(SBZONE[y]&&SBZONE[y][x]!=='m')return false;if(x>=53&&x<=75&&y>=48&&y<=62)return false;const i=y*N+XO+x;return tile[i]===LOT&&!block[i]&&!objs.some(o=>o.kind==='b'&&x>=o.x1&&x<=o.x2&&y>=o.y1&&y<=o.y2);};
 const SHOPS2=[['BAR','pink'],['LAUNDRY','cyan'],['CHECKS CASHED','amber'],['PHO','red'],['PAWN','purple'],['LIQUOR','red'],['NAILS','pink'],['DELI','amber'],['REPAIR','cyan'],['NOODLES','pink']];
 const BRICK=['#4e3028','#5a3a2e','#4a2e2a','#52342c','#5e3c30'],CONC=['#5a5a60','#4e5056','#62605c','#55565c'];
 let n=0;for(let y=0;y<80;y++)for(let x=0;x<112;x++){if(!ok(x,y))continue;
  let w=3+Math.floor(hash(x,y,401)*4),h=3+Math.floor(hash(x,y,402)*4);const fits=(w,h)=>{for(let yy=y;yy<y+h;yy++)for(let xx=x;xx<x+w;xx++)if(!ok(xx,yy))return false;return true;};
  while(!fits(w,h)&&(w>2||h>2)){if(w>=h)w--;else h--;}if(!fits(w,h)||w*h<6)continue;
  for(let yy=y;yy<y+h;yy++)for(let xx=x;xx<x+w;xx++)used.add(key(xx,yy));
  const gx=w>3&&hash(x,y,403)<.4?1:0,gy=h>3&&hash(x,y,404)<.4?1:0,x2=x+w-1-gx,y2=y+h-1-gy,bw=x2-x+1,bh=y2-y+1,d=Math.hypot(x+bw/2-86,(y+bh/2-40)*1.15),r=hash(x,y,405),sd=n++;
  if(r<.08){prop('sbrub',x,y,{sbp:1,x2,y2,block:false,name:'Empty lot',ex:'A building used to stand here.'});continue;}
  const sh=SHOPS2[sd%SHOPS2.length],L=bw*32,shop=hash(x,y,406)<.55?{S:{u:8,w:Math.max(30,L-20),c:sh[1],shut:hash(x,y,407)<.35?1:0,tag:'CLOSED'}}:undefined,sign=shop&&!shop.S.shut?[S('S',10,70,Math.min(L-20,sh[0].length*11+20),20,sh[1],sh[0],{bfl:hash(x,y,408)<.3?1:0})]:[];
  if(bw*bh>=16&&r<.26){const k=Math.floor(hash(x,y,409)*3);
   if(k===0)sbB(x,y,x2,y2,0,2,{style:'mall',logo:['MEGAMART','SAVE-U','KWIK MART'][sd%3],logoK:'S',trim:'cyan'},{wall:'#2c2a36',name:'Big-box store',ex:'A warehouse store. Half the lights are out.'});
   else if(k===1)sbB(x,y,x2,y2,0,8+Math.floor(hash(x,y,410)*5),{style:'office',lit:.5,logo:['HALVERSEN','KAIZEN','VOLT'][sd%3],logoK:'S',trim:'pink'},{wall:'#3a3842',name:'Office block',ex:'Offices. Somebody is always working late.'});
   else sbB(x,y,x2,y2,0,3,{style:'data'},{wall:'#1c1e26',name:'Data centre',ex:'A data centre. It hums.'});
   continue;}
  const poor=x+bw/2<68||d>30;
  if(!poor&&hash(x,y,411)<.3)sbB(x,y,x2,y2,0,8+Math.floor(hash(x,y,412)*5),{style:'capsule'},{wall:'#22202a',name:'Capsule stack',ex:'Sleeping pods stacked like crates.'});
  else if(!poor)sbB(x,y,x2,y2,0,6+Math.floor(hash(x,y,413)*6),{lit:.3,panel:1,balc:'SE',shop,signs:sign},{wall:CONC[sd%CONC.length],roof:'#2a2a30',name:'Housing slab',ex:'Concrete panels, balconies full of junk.'});
  else sbB(x,y,x2,y2,0,4+Math.floor(hash(x,y,414)*4),{lit:.32,brick:1,fire:hash(x,y,415)<.5?'S':'E',tank:hash(x,y,416)<.5?1:0,shop,signs:sign},{wall:BRICK[sd%BRICK.length],roof:'#2a1e1c',name:'Tenement',ex:'A brick tenement. Fire escapes and a water tank.'});}
 const zl=objs.find(o=>o.type==='sbzone'&&o.t==='MIDDLE RING');if(zl)objs.splice(objs.indexOf(zl),1);}

/* build step 6: industrial and the rail line (north edge, zone i). Warehouses, a few factories with smokestacks,
   container yards by the rail, fenced empty lots. Dark: few lit windows, sodium lamps, most dead. */
function sableCityIndustrial(){const S=(k,u,z,w,h,c,t,o)=>Object.assign({k,u,z,w,h,c,t},o||{});
 const used=new Set(),key=(x,y)=>x+','+y,ok=(x,y)=>{if(used.has(key(x,y)))return false;if(!SBZONE[y]||SBZONE[y][x]!=='i')return false;const i=y*N+XO+x;return tile[i]===LOT&&!block[i]&&!objs.some(o=>o.kind==='b'&&x>=o.x1&&x<=o.x2&&y>=o.y1&&y<=o.y2);};
 const CO=[['HALVERSEN FREIGHT','amber'],['KAIZEN LOGISTICS','cyan'],['NOVA COLD STORAGE','purple'],['SABLE STEEL','red'],['ORIENT BAY','amber'],['VOLT PARTS','cyan']];
 const WALL=['#4a4440','#3e4446','#544a3e','#48403a','#3a3e42','#50463c'];let n=0,yards=0,facs=0;
 for(let y=0;y<16;y++)for(let x=0;x<112;x++){if(!ok(x,y))continue;
  let w=6+Math.floor(hash(x,y,601)*7),h=4+Math.floor(hash(x,y,602)*3);const fits=(w,h)=>{for(let yy=y;yy<y+h;yy++)for(let xx=x;xx<x+w;xx++)if(!ok(xx,yy))return false;return true;};
  while(!fits(w,h)&&(w>2||h>2)){if(w>=h)w--;else h--;}if(!fits(w,h)||w*h<6)continue;
  for(let yy=y;yy<y+h;yy++)for(let xx=x;xx<x+w;xx++)used.add(key(xx,yy));
  const gx=w>4&&hash(x,y,603)<.5?1:0,x2=x+w-1-gx,y2=y+h-1,bw=x2-x+1,bh=y2-y+1,r=hash(x,y,604),sd=n++,co=CO[sd%CO.length];
  const nearRail=[y-1,y2+1].some(yy=>SBMAP[yy]&&SBMAP[yy][x]==='=');
  if((nearRail&&r<.45)||(r>.86&&bw>=6)){yards++;// container yard: rows of 40-foot boxes, chain-link along the street side
   const CX={sbp:1,name:'Shipping containers',ex:'Containers waiting for a train that does not come.'};
   if(bw>=bh){for(let yy=y;yy+1<=y2;yy+=3)for(let xx=x;xx+2<=x2;xx+=7){if(hash(xx,yy,605)<.15)continue;prop('sbcont2',xx,yy,Object.assign({x2:Math.min(xx+5,x2),y2:yy+1,n:1+Math.floor(hash(xx,yy,606)*3)},CX));}}
   else{for(let xx=x;xx+1<=x2;xx+=3)for(let yy=y;yy+2<=y2;yy+=7){if(hash(xx,yy,605)<.15)continue;prop('sbcont2',xx,yy,Object.assign({x2:xx+1,y2:Math.min(yy+5,y2),n:1+Math.floor(hash(xx,yy,606)*3)},CX));}}
   prop('sbfence',x,y2,{sbp:1,x2,ew:1,block:false,name:'Chain-link fence',ex:'Chain-link, cut and patched.'});continue;}
  if(r<.55||bw*bh<12){// empty lot, fenced, rubble and the odd burn barrel
   if(r<.5&&!nearRail){prop('sbrub',x,y,{sbp:1,x2,y2,block:false,name:'Empty lot',ex:'A factory stood here once. Concrete slab and weeds.'});prop('sbfence',x,y2,{sbp:1,x2,ew:1,block:false,name:'Chain-link fence',ex:'Chain-link, cut and patched.'});
    if(hash(x,y,607)<.3){prop('sbburn',x+1,y+1,{sbp:1,block:false,name:'Burn barrel',ex:'Someone keeps this going.'});SBL.L.push({x:x+1.5,y:y+1.5,z:20,r:55,c:'#ff9a40',s:{},lamp:1});}continue;}}
  const fac=bw>=6&&hash(x,y,608)<.35&&facs<4;let bx2=x2;
  if(fac){facs++;bx2=x2-1;prop('sbchim',x2,y+Math.floor(bh/2),{sbp:1,name:'Smokestack',ex:'Something is still burning in there.',H:420+Math.floor(hash(x,y,609)*260)});}
  const lit=hash(x,y,610)<.3,sign=hash(x,y,611)<.45?[S('S',16,Math.min(150,bh*30),Math.min((bx2-x+1)*32-30,co[0].length*9+20),18,co[1],co[0],{boff:lit?0:1,bfl:lit&&hash(x,y,612)<.3?1:0})]:[];
  sbB(x,y,bx2,y2,0,fac?3:2+Math.floor(hash(x,y,614)*2),{style:'ware',num:String(1+sd*3%47),numK:'S',signs:sign},{wall:WALL[sd%WALL.length],roof:'#2a2826',name:fac?'Factory':'Warehouse',ex:fac?'A plant. The stack still smokes; nobody goes in the front.':lit?'Lights on, nobody home.':'Roll-up doors chained shut.'});
  if(lit)SBL.L.push({x:(x+bx2)/2+.5,y:y2+1.2,z:90,r:70,c:'#ffc070',s:{},lamp:1});}
 // sodium lamps along the industrial streets, most dead
 for(let y=0;y<16;y++)for(let x=34;x<92;x++){const i=y*N+XO+x;if(tile[i]!==SIDE||SBZONE[y][x]!=='i'||(x*5+y*7)%19||objs.some(o=>o.x===x&&o.y===y))continue;sbAddLamp2(x,y,hash(x,y,615)<.4);}
 // pallets and crates left out in the open yards
 for(let y=0;y<16;y++)for(let x=34;x<92;x++){const i=y*N+XO+x;if(tile[i]!==LOT||block[i]||SBZONE[y][x]!=='i'||SBMAP[y][x]!=='.'||hash(x,y,616)>.07)continue;prop('sbcrates',x,y,{sbp:1,block:false,name:'Pallets',ex:'Pallets and crates. Whatever was in them is gone.'});}
 for(const[x,y]of[[50,4],[66,11],[80,2]])prop('svent',x,y,{sbp:1,block:false,name:'Steam vent',ex:'Steam from somewhere underneath.'});
 const zl=objs.find(o=>o.type==='sbzone'&&o.t==='INDUSTRIAL');if(zl)objs.splice(objs.indexOf(zl),1);SBL.IND={n,yards,facs};}

/* build step 5: the back alleys (south of the plaza, between the diagonal avenues). Tiny 2-3 floor buildings packed tight,
   the layout's alley tiles left open as lanes, back doors with small neon, trash and camps, burn barrels, cables and laundry overhead. */
function sableCityAlleys(){const S=(k,u,z,w,h,c,t,o)=>Object.assign({k,u,z,w,h,c,t},o||{});SBL.OH=[];
 // Cam: tighten it. The side streets inside the block are gone (see inAB in sableCity); the land between the two diagonal avenues
 // is carved into a maze of 1-tile lanes with a few small courtyards, and everything else is packed with small buildings.
 const X0=50,X1=78,Y0=46,Y1=64,key=(x,y)=>x+','+y,cand=(x,y)=>{if(x<X0||x>X1||y<Y0||y>Y1)return false;const i=y*N+XO+x;return tile[i]===LOT&&!block[i];};
 const lane=new Set(),seen=new Set(),rnd=(()=>{let k=7;return()=>(k=(k*16807)%2147483647)/2147483647;})();
 const cells=[];for(let y=Y0+1;y<=Y1;y+=3)for(let x=X0+1;x<=X1;x+=3)if(cand(x,y))cells.push([x,y]);
 for(const c0 of cells){if(seen.has(key(...c0)))continue;const st=[c0];seen.add(key(...c0));lane.add(key(...c0));
  while(st.length){const[cx,cy]=st[st.length-1],nb=[[3,0],[-3,0],[0,3],[0,-3]].map(([dx,dy])=>[cx+dx,cy+dy,cx+Math.sign(dx),cy+Math.sign(dy),cx+2*Math.sign(dx),cy+2*Math.sign(dy)]).filter(([x,y,mx,my,m2x,m2y])=>cand(x,y)&&cand(mx,my)&&cand(m2x,m2y)&&!seen.has(key(x,y)));
   if(!nb.length){st.pop();continue;}const[nx,ny,mx,my,m2x,m2y]=nb[Math.floor(rnd()*nb.length)];seen.add(key(nx,ny));lane.add(key(nx,ny));lane.add(key(mx,my));lane.add(key(m2x,m2y));st.push([nx,ny]);}}
 // a few extra openings so it is a maze with loops, not one long corridor, and small courtyards
 for(let i=0;i<40;i++){const x=X0+1+Math.floor(rnd()*(X1-X0)),y=Y0+1+Math.floor(rnd()*(Y1-Y0));if(cand(x,y)&&!lane.has(key(x,y))){for(const[dx,dy]of[[1,0],[0,1]]){if(lane.has(key(x-dx,y-dy))&&cand(x+dx,y+dy)&&lane.has(key(x+2*dx,y+2*dy))&&hash(x,y,515)<.5){lane.add(key(x,y));lane.add(key(x+dx,y+dy));break;}}}}
 const yards=[];for(let i=0;i<60&&yards.length<4;i++){const x=X0+1+Math.floor(rnd()*(X1-X0-3)),y=Y0+1+Math.floor(rnd()*(Y1-Y0-3));let ok=true;for(let yy=y;yy<y+3;yy++)for(let xx=x;xx<x+3;xx++)if(!cand(xx,yy))ok=false;if(!ok||yards.some(([a,b])=>Math.abs(a-x)<6&&Math.abs(b-y)<6))continue;yards.push([x,y]);for(let yy=y;yy<y+3;yy++)for(let xx=x;xx<x+3;xx++)lane.add(key(xx,yy));}
 // every lane must reach the street: flood from lanes that touch a sidewalk or road, then dig short tunnels for any part that is cut off
 const outside=(x,y)=>{const i=y*N+XO+x;return !cand(x,y)&&!block[i]&&(tile[i]===SIDE||tile[i]===ROAD||tile[i]===PLAZA);};
 for(let pass=0;pass<12;pass++){const reach=new Set(),q=[];for(const s2 of lane){const[x,y]=s2.split(',').map(Number);if([[1,0],[-1,0],[0,1],[0,-1]].some(([dx,dy])=>outside(x+dx,y+dy))){reach.add(s2);q.push([x,y]);}}
  while(q.length){const[x,y]=q.pop();for(const[dx,dy]of[[1,0],[-1,0],[0,1],[0,-1]]){const k3=key(x+dx,y+dy);if(lane.has(k3)&&!reach.has(k3)){reach.add(k3);q.push([x+dx,y+dy]);}}}
  const cut=[...lane].filter(s2=>!reach.has(s2));if(!cut.length)break;let dug=false;
  for(const s2 of cut){const[x,y]=s2.split(',').map(Number);for(const[dx,dy]of[[1,0],[-1,0],[0,1],[0,-1]]){const path=[];let ok=false;for(let st=1;st<=4;st++){const xx=x+dx*st,yy=y+dy*st,k3=key(xx,yy);if(reach.has(k3)||outside(xx,yy)){ok=true;break;}if(!cand(xx,yy))break;path.push(k3);}
    if(ok){for(const p of path)lane.add(p);dug=true;break;}}if(dug)break;}if(!dug)break;}
 // pack the rest with small buildings
 const WALL=['#4e3028','#5a3a2e','#4a2e2a','#3e3a3e','#46424a','#52342c'],BDS=[['DOC','cyan'],['BAR','pink'],['ROOMS','purple'],['CASH','amber'],['OPEN','red'],['NO NAME','cyan'],['TATTOO','pink'],['CLINIC','cyan'],['PAWN','amber']];
 const used=new Set(),free=(x,y)=>cand(x,y)&&!lane.has(key(x,y))&&!used.has(key(x,y)),blds=[];let n=0;
 for(let y=Y0;y<=Y1;y++)for(let x=X0;x<=X1;x++){if(!free(x,y))continue;let w=2+Math.floor(hash(x,y,501)*2),h=2+Math.floor(hash(x,y,502)*2);const fits=(w,h)=>{for(let yy=y;yy<y+h;yy++)for(let xx=x;xx<x+w;xx++)if(!free(xx,yy))return false;return true;};
  while(!fits(w,h)&&(w>1||h>1)){if(w>=h)w--;else h--;}if(!fits(w,h))continue;for(let yy=y;yy<y+h;yy++)for(let xx=x;xx<x+w;xx++)used.add(key(xx,yy));
  const x2=x+w-1,y2=y+h-1,brick=hash(x,y,503)<.6,fl=hash(x,y,504)<.65?2:3,faceS=lane.has(key(x,y2+1)),faceE=lane.has(key(x2+1,y)),k=faceS?'S':faceE?'E':null,bd=k&&hash(x,y,505)<.35?BDS[n%BDS.length]:null,L=(k==='S'?w:h)*32;
  const nn={lit:.2,cw:13,brick:brick?1:0,panel:brick?0:1,fire:brick&&k&&hash(x,y,507)<.35?k:undefined,tank:brick&&hash(x,y,508)<.3?1:0};
  if(bd&&L>=32)nn.signs=[S(k,Math.max(4,L-22),56,bd[0].length>4?14:18,bd[0].length>4?56:34,bd[1],bd[0],{vert:1,fl:hash(x,y,509)<.4?1:0})];
  const o2={wall:WALL[n%WALL.length],roof:'#221c1c',name:'Building',ex:'The back of somewhere.'};if(bd&&L>=32)o2.door={side:k,u:.3,w:12,col:'#1e1a18'};
  blds.push(sbB(x,y,x2,y2,0,fl,nn,o2));n++;}
 // things in the courtyards and dead ends (never blocking a lane)
 const dead=[...lane].map(s2=>s2.split(',').map(Number)).filter(([x,y])=>[[1,0],[-1,0],[0,1],[0,-1]].filter(([dx,dy])=>lane.has(key(x+dx,y+dy))).length===1);
 const P=(t,x,y,o)=>prop(t,x,y,Object.assign({sbp:1,block:false},o));let k2=0;
 for(const[x,y]of yards){P('sbburn',x+1,y+1,{name:'Burn barrel',ex:'A fire in a drum. People gather round it.'});SBL.L.push({x:x+1.5,y:y+1.5,z:24,r:58,c:'#ff9a48',s:{}});P('sbmatt',x,y,{x2:x+1,y2:y,bl:1,name:'Mattress',ex:'A mattress on the ground.'});P('sbtent',x+2,y+2,{x2:x+2,y2:y+2,col:['#3a4a6a','#5a3a2e','#3a5a4a','#4a3a5a'][k2++%4],name:'Tent',ex:'Somebody lives here.'});}
 dead.forEach(([x,y],i)=>{const r=hash(x,y,513);if(r<.35)prop('dumpster',x,y,{block:false,name:'Dumpster',ex:'A dumpster. It has not been emptied in a long time.'});else if(r<.6)prop('trash',x,y,{block:false,name:'Trash bags',ex:'Bags of trash, split open.'});else if(r<.75)P('sbcrates',x,y,{name:'Crates',ex:'Crates, nothing worth taking left in them.'});});
 for(const s2 of lane){const[x,y]=s2.split(',').map(Number);if(hash(x,y,514)<.05)prop('trash',x,y,{block:false,name:'Trash bags',ex:'Bags of trash, split open.'});}
 // cables and laundry across the lanes
 const top=b=>b.h-8;let c=0;for(const a of blds)for(const b of blds){if(a===b||c>40)continue;const dx=b.x1-(a.x2+1),dy=b.y1-(a.y2+1);
  if(dx===1&&b.y1<=a.y2&&b.y2>=a.y1&&hash(a.x1,b.y1,521)<.35){const yy=Math.max(a.y1,b.y1)+.5;SBL.OH.push({a:[a.x2+1,yy,top(a)],b:[b.x1,yy+.3,top(b)],k:['cable','laundry','cable','lights'][c%4],sag:8});c++;}
  if(dy===1&&b.x1<=a.x2&&b.x2>=a.x1&&hash(a.y1,b.x1,522)<.35){const xx=Math.max(a.x1,b.x1)+.5;SBL.OH.push({a:[xx,a.y2+1,top(a)],b:[xx+.3,b.y1,top(b)],k:['laundry','cable','lights','cable'][c%4],sag:8});c++;}}
 SBL.ABOX=[X0,Y0,X1,Y1];
 const zl=objs.find(o=>o.type==='sbzone'&&o.t==='BACK ALLEYS');if(zl)objs.splice(objs.indexOf(zl),1);}
