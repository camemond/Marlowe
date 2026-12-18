// Nerve shield icons (designed by Claude, no reference). ovhDraw(x,kind,style,S): kind 'smel'|'srng'|'scyb', style 'A'|'B'|'C'
function ovhDraw(x,kind,style,S){
  const C={smel:['#d9573f','#7a2418'],srng:['#5fd47a','#1f6e35'],scyb:['#38e8ff','#b24bff']}[kind];
  x.save();x.clearRect(0,0,S,S);x.scale(S/64,S/64);x.lineJoin='round';x.lineCap='round';
  const glyph=(col,ol)=>{x.save();
    if(kind==='smel'){ // clenched fist, knuckles forward
      const P=()=>{x.beginPath();x.moveTo(20,26);x.quadraticCurveTo(20,20,25,20);x.lineTo(43,20);x.quadraticCurveTo(48,20,48,26);x.lineTo(48,38);x.quadraticCurveTo(48,46,40,47);x.lineTo(40,53);x.lineTo(26,53);x.lineTo(26,47);x.quadraticCurveTo(20,45,20,38);x.closePath();};
      if(ol){P();x.lineWidth=6;x.strokeStyle=ol;x.stroke();}P();x.fillStyle=col;x.fill();
      x.strokeStyle='rgba(0,0,0,.45)';x.lineWidth=1.6;for(const k of [27.5,34,40.5]){x.beginPath();x.moveTo(k,21);x.lineTo(k,31);x.stroke();}
      x.beginPath();x.moveTo(21,32);x.quadraticCurveTo(30,30,38,33);x.lineTo(38,37);x.stroke();
    }else if(kind==='srng'){ // arrow, point up-right, goose fletching
      x.translate(32,32);x.rotate(-Math.PI/4);
      const P=()=>{x.beginPath();x.moveTo(0,-26);x.lineTo(8,-14);x.lineTo(2.6,-14);x.lineTo(2.6,14);x.lineTo(9,24);x.lineTo(9,28);x.lineTo(0,21);x.lineTo(-9,28);x.lineTo(-9,24);x.lineTo(-2.6,14);x.lineTo(-2.6,-14);x.lineTo(-8,-14);x.closePath();};
      if(ol){P();x.lineWidth=6;x.strokeStyle=ol;x.stroke();}P();x.fillStyle=col;x.fill();
    }else{ // eye chip: square chip with pins, an eye in the middle
      const P=()=>{x.beginPath();x.roundRect(19,19,26,26,3);};
      if(ol){x.lineWidth=6;x.strokeStyle=ol;P();x.stroke();for(let i=0;i<4;i++){const q=23+i*6;for(const [a,b,c,d] of [[q,13,q,19],[q,45,q,51],[13,q,19,q],[45,q,51,q]]){x.beginPath();x.moveTo(a,b);x.lineTo(c,d);x.stroke();}}}
      x.lineWidth=2.6;x.strokeStyle=col;for(let i=0;i<4;i++){const q=23+i*6;for(const [a,b,c,d] of [[q,13,q,19],[q,45,q,51],[13,q,19,q],[45,q,51,q]]){x.beginPath();x.moveTo(a,b);x.lineTo(c,d);x.stroke();}}
      P();x.fillStyle=col;x.fill();
      x.beginPath();x.moveTo(22,32);x.quadraticCurveTo(32,23,42,32);x.quadraticCurveTo(32,41,22,32);x.fillStyle='#10141a';x.fill();
      const g=x.createLinearGradient(28,0,36,0);g.addColorStop(0,'#38e8ff');g.addColorStop(1,'#b24bff');x.beginPath();x.arc(32,32,4,0,7);x.fillStyle=kind==='scyb'?g:col;x.fill();
    }
    x.restore();};
  if(style==='A'){ // heater shield badge: dark plate, coloured rim, glyph
    const P=()=>{x.beginPath();x.moveTo(32,3);x.lineTo(57,10);x.lineTo(57,30);x.quadraticCurveTo(56,50,32,61);x.quadraticCurveTo(8,50,7,30);x.lineTo(7,10);x.closePath();};
    P();x.fillStyle='#1b1d22';x.fill();x.lineWidth=3.5;x.strokeStyle=kind==='scyb'?(()=>{const g=x.createLinearGradient(7,0,57,0);g.addColorStop(0,C[0]);g.addColorStop(1,C[1]);return g;})():C[0];x.stroke();
    x.save();x.translate(32,32);x.scale(.72,.72);x.translate(-32,-31);glyph(kind==='scyb'?'#cfd6de':C[0]);x.restore();
  }else if(style==='B'){ // round token: coloured disc, light glyph
    x.beginPath();x.arc(32,32,28,0,7);x.fillStyle=kind==='scyb'?(()=>{const g=x.createLinearGradient(4,4,60,60);g.addColorStop(0,'#2a9fb4');g.addColorStop(1,'#7a35b0');return g;})():C[1];x.fill();
    x.lineWidth=3;x.strokeStyle='#e6e9ee';x.stroke();
    x.save();x.translate(32,32);x.scale(.74,.74);x.translate(-32,-32);glyph('#eef1f4');x.restore();
  }else{ // glyph only, coloured, dark outline
    glyph(kind==='scyb'?'#9fe9f5':C[0],'#121418');
  }
  x.restore();}
if(typeof module!=='undefined')module.exports={ovhDraw};
