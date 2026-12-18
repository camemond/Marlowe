// Nerve perk icons (18 Dec 2026, Cam: "give all nerves an icon that matches what their boost does"; style C, the symbol
// alone with a dark outline, Cam's pick for the shields). Designed by Claude, no reference. Drawn in code on a 64-unit
// square, so the same picture serves the Nerve book (index.html) and the shield above your head (3D page).
// nvDraw(ctx, id, size): thick, grit, steady, wind, iron, bad, dead, scyb, srng, smel
function nvDraw(x,id,S){
  const OL='#121418';x.save();x.clearRect(0,0,S,S);x.scale(S/64,S/64);x.lineJoin='round';x.lineCap='round';
  // fill a path with an outline under it: P draws the path
  const fo=(P,col,w=6)=>{P();x.lineWidth=w;x.strokeStyle=OL;x.stroke();P();x.fillStyle=col;x.fill();};
  const so=(P,col,w)=>{P();x.lineWidth=w+5;x.strokeStyle=OL;x.stroke();P();x.lineWidth=w;x.strokeStyle=col;x.stroke();};
  const line=(pts)=>()=>{x.beginPath();x.moveTo(pts[0],pts[1]);for(let i=2;i<pts.length;i+=2)x.lineTo(pts[i],pts[i+1]);};
  if(id==='thick'){   // thick skin: a stitched leather patch
    fo(()=>{x.beginPath();x.roundRect(12,14,40,36,7);},'#b0844f');
    x.setLineDash([3.5,3]);x.lineWidth=2.2;x.strokeStyle='#5b3d1c';x.beginPath();x.roundRect(17,19,30,26,4);x.stroke();x.setLineDash([]);
    x.strokeStyle='rgba(255,255,255,.18)';x.lineWidth=2;x.beginPath();x.moveTo(21,25);x.quadraticCurveTo(30,23,40,27);x.stroke();
  }else if(id==='iron'){   // iron jaw: a steel jaw bone with teeth
    so(()=>{x.beginPath();x.moveTo(14,20);x.lineTo(16,38);x.quadraticCurveTo(19,52,32,52);x.quadraticCurveTo(45,52,48,38);x.lineTo(50,20);},'#a9b3bd',8);
    for(const [tx,ty] of [[17,30],[20,39],[25,45],[32,47],[39,45],[44,39],[47,30]])fo(()=>{x.beginPath();x.roundRect(tx-2.8,ty-6,5.6,6.5,1.5);},'#e6ebef',3.5);
    x.strokeStyle='rgba(0,0,0,.35)';x.lineWidth=1.5;x.beginPath();x.moveTo(17,22);x.lineTo(18.5,36);x.stroke();
  }else if(id==='grit'){   // grit: gritted teeth between lips
    fo(()=>{x.beginPath();x.moveTo(8,32);x.quadraticCurveTo(20,18,32,21);x.quadraticCurveTo(44,18,56,32);x.quadraticCurveTo(44,46,32,44);x.quadraticCurveTo(20,46,8,32);x.closePath();},'#c8463a');
    x.beginPath();x.moveTo(14,32);x.quadraticCurveTo(24,25,32,26.5);x.quadraticCurveTo(40,25,50,32);x.quadraticCurveTo(40,39,32,38);x.quadraticCurveTo(24,39,14,32);x.closePath();x.fillStyle='#f1eee6';x.fill();
    x.strokeStyle='#6b6a66';x.lineWidth=1.4;x.beginPath();x.moveTo(15,32);x.lineTo(49,32);for(const k of [20,26,32,38,44]){x.moveTo(k,26.5+Math.abs(k-32)*.22);x.lineTo(k,38-Math.abs(k-32)*.22);}x.stroke();
  }else if(id==='bad'){   // bad intent: brass knuckles (four finger rings over a palm grip)
    fo(()=>{x.beginPath();x.moveTo(12,33);x.lineTo(52,33);x.quadraticCurveTo(52,46,40,48);x.lineTo(24,48);x.quadraticCurveTo(12,46,12,33);x.closePath();},'#b8862e');
    const R=()=>{x.beginPath();for(const k of [15.5,26.5,37.5,48.5]){x.moveTo(k+6.8,25);x.arc(k,25,6.8,0,7);}};fo(R,'#d6a845',5);
    x.strokeStyle='#8a6420';x.lineWidth=1.2;for(const k of [21,32,43]){x.beginPath();x.moveTo(k,20);x.lineTo(k,30);x.stroke();}
    for(const k of [15.5,26.5,37.5,48.5]){x.beginPath();x.arc(k,25,3.6,0,7);x.fillStyle=OL;x.fill();}
    x.strokeStyle='rgba(255,255,255,.3)';x.lineWidth=1.6;x.beginPath();x.moveTo(16,37);x.lineTo(48,37);x.stroke();
  }else if(id==='steady'){   // steady hand: an open hand held flat and still, with a level line under it
    fo(()=>{x.beginPath();x.roundRect(19,28,25,20,6);for(const [fx,fy,h] of [[20,14,17],[26.5,10,20],[33,12,18],[39.5,17,14]])x.roundRect(fx,fy,5.6,h,2.8);
      x.moveTo(43,40);x.lineTo(52,31);x.lineTo(55,34);x.lineTo(46,46);x.closePath();},'#8fd49a');
    so(line([10,55,54,55]),'#5fd47a',3);
  }else if(id==='dead'){   // dead eye: an eye in a crosshair
    so(()=>{x.beginPath();x.arc(32,32,20,0,7);},'#5fd47a',3.2);
    for(const [a,b,c,d] of [[32,6,32,16],[32,48,32,58],[6,32,16,32],[48,32,58,32]])so(line([a,b,c,d]),'#5fd47a',3.2);
    fo(()=>{x.beginPath();x.moveTo(18,32);x.quadraticCurveTo(32,20,46,32);x.quadraticCurveTo(32,44,18,32);x.closePath();},'#eef1ea',4);
    x.beginPath();x.arc(32,32,5,0,7);x.fillStyle='#1f6e35';x.fill();x.beginPath();x.arc(32,32,2,0,7);x.fillStyle=OL;x.fill();
  }else if(id==='wind'){   // second wind: a heart with a gust of air through it
    fo(()=>{x.beginPath();x.moveTo(32,52);x.bezierCurveTo(10,38,8,22,20,17);x.bezierCurveTo(26,15,31,19,32,24);x.bezierCurveTo(33,19,38,15,44,17);x.bezierCurveTo(56,22,54,38,32,52);x.closePath();},'#d8566c');
    x.lineWidth=3;x.strokeStyle='#f6eef0';x.beginPath();x.moveTo(8,30);x.lineTo(36,30);x.quadraticCurveTo(44,30,43,24);x.moveTo(12,37);x.lineTo(40,37);x.quadraticCurveTo(50,37,49,44);x.stroke();
  }else if(id==='smel'){   // shield melee: a clenched fist
    const P=()=>{x.beginPath();x.moveTo(20,26);x.quadraticCurveTo(20,20,25,20);x.lineTo(43,20);x.quadraticCurveTo(48,20,48,26);x.lineTo(48,38);x.quadraticCurveTo(48,46,40,47);x.lineTo(40,53);x.lineTo(26,53);x.lineTo(26,47);x.quadraticCurveTo(20,45,20,38);x.closePath();};
    fo(P,'#d9573f');x.strokeStyle='rgba(0,0,0,.45)';x.lineWidth=1.6;for(const k of [27.5,34,40.5]){x.beginPath();x.moveTo(k,21);x.lineTo(k,31);x.stroke();}
    x.beginPath();x.moveTo(21,32);x.quadraticCurveTo(30,30,38,33);x.lineTo(38,37);x.stroke();
  }else if(id==='srng'){   // shield ranged: an arrow
    x.save();x.translate(32,32);x.rotate(-Math.PI/4);
    fo(()=>{x.beginPath();x.moveTo(0,-26);x.lineTo(8,-14);x.lineTo(2.6,-14);x.lineTo(2.6,14);x.lineTo(9,24);x.lineTo(9,28);x.lineTo(0,21);x.lineTo(-9,28);x.lineTo(-9,24);x.lineTo(-2.6,14);x.lineTo(-2.6,-14);x.lineTo(-8,-14);x.closePath();},'#5fd47a');
    x.restore();
  }else if(id==='scyb'){   // shield cybernetics: Innolugu's eye chip
    const pins=()=>{x.beginPath();for(let i=0;i<4;i++){const q=23+i*6;for(const [a,b,c,d] of [[q,13,q,19],[q,45,q,51],[13,q,19,q],[45,q,51,q]]){x.moveTo(a,b);x.lineTo(c,d);}}};
    so(pins,'#9fe9f5',2.6);fo(()=>{x.beginPath();x.roundRect(19,19,26,26,3);},'#9fe9f5');
    x.beginPath();x.moveTo(22,32);x.quadraticCurveTo(32,23,42,32);x.quadraticCurveTo(32,41,22,32);x.fillStyle='#10141a';x.fill();
    const g=x.createLinearGradient(28,0,36,0);g.addColorStop(0,'#38e8ff');g.addColorStop(1,'#b24bff');x.beginPath();x.arc(32,32,4,0,7);x.fillStyle=g;x.fill();
  }
  x.restore();}
if(typeof module!=='undefined')module.exports={nvDraw};
