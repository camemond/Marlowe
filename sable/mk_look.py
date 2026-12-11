import re,sys
s=open('/home/claude/marlowe/index.html').read()
J=open('/home/claude/work/sable/look.js').read()
def rep(o,n):
    global s;assert s.count(o)==1,o[:70];s=s.replace(o,n)
rep("SAVE='marlowe-save-0.22';","SAVE='marlowe-save-sabletest';")
rep("ctx.setTransform(DPR,0,0,DPR,0,0);ctx.fillStyle='#14130f';ctx.fillRect(0,0,W,H);","ctx.setTransform(DPR,0,0,DPR,0,0);ctx.fillStyle=scene.slice(0,5)==='sable'?'#07050d':'#14130f';ctx.fillRect(0,0,W,H);")
rep("function propBody0(o,t){","function propBody0(o,t){if(o.sbp)return sbProp(o,t);")
rep("function faceDecor(b,k,Wp,h,t){const fh=b.fh||(h-6)/b.floors,L=Wp/32;\n","function faceDecor(b,k,Wp,h,t){const fh=b.fh||(h-6)/b.floors,L=Wp/32;if(b.neon){neonFace(b,k,Wp,h,t);return;}\n")
rep("if(o.kind==='b'){const g=quad(o.x1,o.y1,o.x2+1,o.y2+1),hl=","if(o.kind==='b'){if(o.h0)sbCut(o);const g=quad(o.x1,o.y1,o.x2+1,o.y2+1),hl=")
rep("else if(ROOMS[scene])drawRoomNight(t);","else if(scene==='sablenave')drawNaveLight(t);else if(scene.slice(0,5)==='sable'){sbHallRoof(t);drawSableNight(t);if(SBL.CW&&SBL.CWW)sbShafts(SBL.CWW,t);sbOverhead(t);sbEyeGlow();}else if(ROOMS[scene])drawRoomNight(t);")
rep("function chapOut(){const c=chap;","function chapOut(){const c=chap;if(c.sc==='sablenave'){sbNaveOut(c);return;}")
rep("function chapIn(){setScene(chap.sc);","function chapIn(){if(chap.sc==='sablenave'){sbGo(19,24,'sablenave');}else setScene(chap.sc);")
rep("chap.st='sit';chap.t=now;","chap.st='sit';chap.t=now;if(chap.sc==='sablenave')sbNaveSit(now);")
rep("now-chap.t>5600","now-chap.t>(chap.sc==='sablenave'?9500:5600)")
rep("if(b.crem)cremDeco(b,t,1);","if(b.neon){sbRoofDmg(b);sbRoofTop(b,t);sbMidRoof(b,t);sbFavRoof(b,t);}if(b.crem)cremDeco(b,t,1);")
rep("if(!back){R(1.5,-41.5,1.5,1.6,'#2a1f1a');R(4.2,-41.5,1.2,1.6,'#2a1f1a');","if(L.gang)sbGang(g,L,back,st);if(L.hood)sbHood(g,L,back);if(L.helm)sbHelm(g,L,back);if(!back&&!L.helm){if(L.eyes)sbEyes(g,L);else{R(1.5,-41.5,1.5,1.6,'#2a1f1a');R(4.2,-41.5,1.2,1.6,'#2a1f1a');}")
rep("pick=[];drawGround(t,bx0,by0,bx1,by1);","pick=[];drawGround(t,bx0,by0,bx1,by1);if(scene.slice(0,5)==='sable')sableGround(t);")
rep("houseRoom('h1',",J+"\nsableLook();sableTowers();sableMid();sableSub();sableSub2();sableDock();sableChurch();sableNave();sablePlaza();sableAlley();sableWater();sableCity();\nhouseRoom('h1',")
GO=r"""
function sbGo(x,y,sc){sc=sc||'sablelook';setScene(sc);if(sc==='sabletowers'){SBL.L=SBL.TL;SBL.P=SBL.TP;SBL.cab=[];}else if(sc==='sablemid'){SBL.L=SBL.ML;SBL.P=SBL.MP;SBL.cab=[];}else if(sc==='sablesub'){SBL.L=SBL.SL;SBL.P=SBL.SP;SBL.cab=[];}else if(sc==='sablesub2'){SBL.L=SBL.S2L;SBL.P=SBL.S2P;SBL.cab=[];}else if(sc==='sabledock'){SBL.L=SBL.DL;SBL.P=SBL.DP;SBL.cab=[];}else{SBL.L=SBL.LL;SBL.P=SBL.LP;SBL.cab=SBL.LC;}SBL.W=sc==='sabledock'?SBL.DW:null;SBL.CW=sc==='sablechurch'?SBL.CWS:null;if(sc==='sablechurch'){SBL.L=SBL.CL;SBL.P=SBL.CP;SBL.cab=[];}SBL.OH=sc==='sablealley'?SBL.AOH:sc==='sablecity'?SBL.CTOH:null;if(sc==='sablecity'){SBL.L=SBL.CTL;SBL.P=SBL.CTP;SBL.W=SBL.CTW;SBL.rails=SBL.CTR;SBL.cab=[];}if(sc==='sablewater'){SBL.L=SBL.WFL;SBL.P=SBL.WFP;SBL.W=SBL.WFW;SBL.cab=[];}if(sc==='sablealley'){SBL.L=SBL.AL;SBL.P=SBL.AP;SBL.cab=[];}if(sc==='sableplaza'){SBL.L=SBL.PL;SBL.P=SBL.PP;SBL.cab=[];}if(sc==='sablenave'){SBL.L=SBL.NL||[];SBL.P=[];SBL.cab=[];SBL.CW=null;SBL.W=null;}SBL.rails=sc==='sabledock'?SBL.DR:sc==='sablecity'?SBL.CTR:null;player.fl=0;player.tx=x;player.ty=y;player.x=x+.5;player.y=y+.5;player.path=[];player.route=[];action=null;camW.x=player.x;camW.y=player.y;}
setTimeout(()=>{try{tutActive=false;tutDone=true;cine=null;dlgClose();try{tourUI(null);}catch(_){}document.body.classList.remove('tour','cin','cut','tut');sbGo(70,40,'sablecity');
 const st=document.createElement('style');st.textContent='#chat,#tabs,#mini,#bars,#job,#run,#svb,#bugb,#setb,#wmb,#hover,#area{display:none!important}';document.head.appendChild(st);}catch(e){console.error(e);}},1500);
"""
k=s.rindex('}\n</script>');s=s[:k]+GO+s[k:]
open('/home/claude/out/Sable City look test.html','w').write(s)
b=max(re.findall(r'<script>(.*?)</script>',s,re.S),key=len);open('/tmp/sb.js','w').write(b)
open('/home/claude/work/q/sb.html','w').write(s[:k]+'window.__qa=e=>eval(e);'+s[k:])
print('ok')
