"""p84: Innolugu's falling boulders drawn in 3D (Cam picked boulder A at 80 triangles with the shadow-grows warning
("A 80", "shadow grows"), then "actually lets do B round boulder": B, the round boulder, 80 triangles, smooth). The rules already drop them in phases 1 and 3 (p69: your tile + more,
land in 3 ticks); until now nothing was drawn, so they hit you unseen. Designed by Claude, no reference
(preview: blender/innolugu/rock_viewer, viewer b1f9b523-3ed5-4d32-b804-18e6e786a387).
Page: rkFrame reads marlowe3dUG.rocks [id, ticks left, tiles]; each tile gets a shadow that grows and darkens, the
boulder drops out of the roof for the last .55 s, lands when the rules land it (the id leaves the list), breaks into
tumbling pieces with a dust puff, and is cleared. Hook window.__k3drk.
python3 tests/patches_p84_inno_rocks.py"""
import os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
def rep(p, pairs):
    s = open(p, encoding='utf-8').read()
    for a, b in pairs:
        n = s.count(a); assert n == 1, (p, n, a[:90]); s = s.replace(a, b)
    open(p, 'w', encoding='utf-8').write(s)
PAGE = r'''/* p84: Innolugu's falling boulders (Cam picked B round boulder, 80 tris, shadow grows; designed by Claude, no reference) */
const RK={live:new Map(),fx:[],geo:null,frag:[],mats:null,sh:null,dust:null,TICK:.6,FALL:.55,H:6};
function rkRock(det,rad,cut,sd,smooth){let s=sd;const r=()=>{s=(s*16807)%2147483647;return (s-1)/2147483646;};
  const g=new THREE.IcosahedronGeometry(rad,det),p=g.attributes.position,v=new THREE.Vector3(),d=new THREE.Vector3();
  const pl=[];for(let i=0;i<cut;i++)pl.push([new THREE.Vector3(r()-.5,r()-.5,r()-.5).normalize(),rad*(.55+r()*.25)]);
  const bu=[];for(let i=0;i<6;i++)bu.push([new THREE.Vector3(r()-.5,r()-.5,r()-.5).normalize(),(r()-.5)*.25]);
  for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i);d.copy(v).normalize();let q=rad;for(const [n,a] of bu)q*=1+a*Math.max(0,d.dot(n))**2;v.copy(d).multiplyScalar(q);
    for(const [n,o] of pl){const k=v.dot(n);if(k>o)v.addScaledVector(n,o-k);}p.setXYZ(i,v.x,v.y*.82,v.z);}
  g.deleteAttribute('uv');g.deleteAttribute('normal');const m=smooth?mergeVertices(g):g;m.computeVertexNormals();return m;}
function rkTex(a,b,col){const c=document.createElement('canvas');c.width=c.height=128;const x=c.getContext('2d'),gr=x.createRadialGradient(64,64,64*a,64,64,64*b);gr.addColorStop(0,col);gr.addColorStop(1,'rgba(0,0,0,0)');x.fillStyle=gr;x.fillRect(0,0,128,128);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return t;}
function rkInit(){if(RK.geo)return;RK.geo=rkRock(1,.46,0,23,true);RK.gmat=['#4a4640','#3e3a35','#55504a','#46423c'].map(c=>new THREE.MeshStandardMaterial({color:c,roughness:1,metalness:0}));for(let i=0;i<6;i++)RK.frag.push(rkRock(0,.12+.02*(i%4),3,107+i*7));
  RK.mats=['#4a4640','#3e3a35','#55504a','#46423c'].map(c=>new THREE.MeshStandardMaterial({color:c,roughness:1,metalness:0,flatShading:true}));
  RK.sh=rkTex(.25,1,'rgba(0,0,0,0.85)');RK.dust=rkTex(0,1,'rgba(190,170,140,0.9)');}
function rkDrop(x,y,t0){const pos=ftPos(x,y+UGY);
  const sh=new THREE.Mesh(new THREE.PlaneGeometry(S*1.1,S*1.1),new THREE.MeshBasicMaterial({map:RK.sh,transparent:true,depthWrite:false,opacity:0}));sh.rotation.x=-Math.PI/2;sh.position.copy(pos);sh.position.y+=.015;sh.renderOrder=2;scene.add(sh);
  const b=new THREE.Mesh(RK.geo,RK.gmat[(x+y)&3]);b.scale.set(1,1.1,.95);b.rotation.set(Math.random()*3,Math.random()*6,Math.random()*3);b.castShadow=true;b.visible=false;scene.add(b);
  return {pos,sh,b,spin:new THREE.Vector3(Math.random()-.5,Math.random()-.5,0).multiplyScalar(4)};}
function rkLand(d){d.b.visible=false;scene.remove(d.b);const fr=[];
  for(let i=0;i<6;i++){const m=new THREE.Mesh(RK.frag[i],RK.mats[i&3].clone());m.material.transparent=true;m.castShadow=true;m.position.copy(d.pos);m.position.y+=.15;scene.add(m);
    const a=Math.random()*Math.PI*2,v=.8+Math.random()*1.4;fr.push({m,v:new THREE.Vector3(Math.cos(a)*v,1.2+Math.random()*1.5,Math.sin(a)*v),w:new THREE.Vector3(Math.random()*8,Math.random()*8,0),y0:d.pos.y});}
  const pf=[];for(let i=0;i<9;i++){const s=new THREE.Sprite(new THREE.SpriteMaterial({map:RK.dust,transparent:true,depthWrite:false,opacity:0,color:'#b8ad9c'}));const a=i/9*Math.PI*2+Math.random()*.4;s.userData={dx:Math.cos(a),dz:Math.sin(a),sp:.9+Math.random()*.8,s0:.35+Math.random()*.25};scene.add(s);pf.push(s);}
  RK.fx.push({u:0,fr,pf,sh:d.sh,pos:d.pos});}
function rkFrame(dt){const L=(UG.on&&UG.d&&UG.d.rocks)||[],seen=new Set();if(L.length)rkInit();
  for(const [id,t,tiles] of L){seen.add(id);let r=RK.live.get(id);
    if(!r){r={id,land:t*RK.TICK,age:0,d:tiles.map(([x,y])=>rkDrop(x,y))};RK.live.set(id,r);}
    else r.land=Math.min(r.land,r.age+t*RK.TICK);}
  for(const [id,r] of RK.live){r.age+=dt;const left=seen.has(id)?Math.max(0,r.land-r.age):0,k=Math.min(1,r.age/(r.age+left||1));
    for(const d of r.d){d.sh.material.opacity=.25+.65*k*k;const s=.35+.75*k;d.sh.scale.set(s,s,1);
      if(left<RK.FALL&&seen.has(id)){const f=1-left/RK.FALL;d.b.visible=true;d.b.position.copy(d.pos);d.b.position.y+=.42+(RK.H-.42)*(1-f*f);d.b.rotation.x+=d.spin.x*dt;d.b.rotation.y+=d.spin.y*dt;}}
    if(!seen.has(id)){for(const d of r.d)rkLand(d);RK.live.delete(id);}}
  for(let i=RK.fx.length-1;i>=0;i--){const e=RK.fx[i];e.u+=dt;const u=e.u;e.sh.material.opacity=Math.max(0,.9-u*2.5);
    for(const f of e.fr){f.v.y-=9.8*dt;f.m.position.addScaledVector(f.v,dt);if(f.m.position.y<f.y0+.06){f.m.position.y=f.y0+.06;f.v.multiplyScalar(.45);f.v.y=Math.abs(f.v.y)*.3;}
      if(f.v.length()>.2){f.m.rotation.x+=f.w.x*dt;f.m.rotation.y+=f.w.y*dt;}if(u>1.1)f.m.material.opacity=Math.max(0,1-(u-1.1)/.6);}
    for(const c of e.pf){const q=c.userData,z=1-Math.exp(-u*3);c.position.set(e.pos.x+q.dx*q.sp*z,e.pos.y+.25+u*.35,e.pos.z+q.dz*q.sp*z);const ss=q.s0+u*.9;c.scale.set(ss,ss,1);c.material.opacity=u<.08?u/.08*.55:Math.max(0,.55*(1-(u-.08)/1.3));}
    if(u>1.8){scene.remove(e.sh,...e.pf);for(const f of e.fr){scene.remove(f.m);f.m.material.dispose();}for(const c of e.pf)c.material.dispose();e.sh.material.dispose();e.sh.geometry.dispose();RK.fx.splice(i,1);}}}
function rkClear(){for(const r of RK.live.values())for(const d of r.d){scene.remove(d.sh,d.b);}RK.live.clear();for(const e of RK.fx){scene.remove(e.sh,...e.pf);for(const f of e.fr)scene.remove(f.m);}RK.fx.length=0;}
window.__k3drk=RK;
function caveFrame(dt,now){rkFrame(dt);'''
rep('3d-test/template.html', [
 ("function caveFrame(dt,now){", PAGE),
 ("import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';", "import { mergeGeometries, mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';"),
 ("function ugLeave(){if(!UG.on)return;UG.on=false;caveEnd();", "function ugLeave(){if(!UG.on)return;UG.on=false;caveEnd();rkClear();"),
])
print('p84 ok')
