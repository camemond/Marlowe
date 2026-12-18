"""p74b (18 Dec 2026): Innolugu's eyes give off light below 30% (Cam: "his eyes should emit a glow"): a soft additive halo on each eye
and a small coloured point light (cyan right, purple left) on the head bone, flickering with the eye, no shadows."""
def sub(p, pairs):
    h = open(p, encoding='utf-8').read()
    for a, b in pairs:
        assert h.count(a) == 1, (p, a[:70]); h = h.replace(a, b)
    open(p, 'w', encoding='utf-8').write(h)
sub('3d-test/template.html', [
 ("const IV={g:null,eyes:[],shades:[],floor:null,glass:0};",
  "const IV={g:null,eyes:[],shades:[],floor:null,glass:0,glow:[],EG:window.__innoEG={halo:.12,op:.85,light:.3,dist:2.5}};\n"
  "function eyeHaloTex(){const c=document.createElement('canvas');c.width=c.height=64;const x=c.getContext('2d'),g=x.createRadialGradient(32,32,0,32,32,32);\n"
  "  g.addColorStop(0,'rgba(255,255,255,1)');g.addColorStop(.25,'rgba(255,255,255,.55)');g.addColorStop(.6,'rgba(255,255,255,.12)');g.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=g;x.fillRect(0,0,64,64);\n"
  "  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return t;}"),
 ("      o.material.emissive.set('#38e8ff');mL.emissive.set('#b24bff');o.material.emissiveIntensity=mL.emissiveIntensity=0;IV.eyes=[o.material,mL];}});}",
  "      o.material.emissive.set('#38e8ff');mL.emissive.set('#b24bff');o.material.emissiveIntensity=mL.emissiveIntensity=0;IV.eyes=[o.material,mL];\n"
  "      /* p74b: halo + light on each eye, hung on the head bone at the eye's middle */\n"
  "      const hb=o.skeleton.bones.find(b=>b.name==='head'),k=o.skeleton.bones.indexOf(hb);if(hb){const M=o.skeleton.boneInverses[k].clone().multiply(o.bindMatrix),tex=eyeHaloTex();\n"
  "        [[gR,'#38e8ff'],[gL,'#b24bff']].forEach(([gg,col])=>{const ii=gg.index.array,c=new THREE.Vector3();for(const v of ii)c.add(new THREE.Vector3(P.getX(v),P.getY(v),P.getZ(v)));c.multiplyScalar(1/ii.length);const cf=c.clone().add(new THREE.Vector3(0,-.25,.55)).applyMatrix4(M);c.applyMatrix4(M);\n"
  "          const sp=new THREE.Sprite(new THREE.SpriteMaterial({map:tex,color:col,blending:THREE.AdditiveBlending,transparent:true,depthWrite:false,opacity:0}));sp.position.copy(c);sp.renderOrder=6;\n"
  "          const lt=new THREE.PointLight(col,0,IV.EG.dist,2);lt.position.copy(cf);   /* the light sits 55 cm in front of the eyes and a little lower, so it lights what he looks at, not his own hair and suit */lt.castShadow=false;hb.add(sp);hb.add(lt);IV.glow.push({sp,lt});});}}});}"),
 ("    IV.eyes[1].emissiveIntensity=on?Math.max(0,1.6+.9*Math.sin(now*.0077+1)*Math.sin(now*.0027)+(Math.random()<.03?-1.5:0)):0;}}",
  "    IV.eyes[1].emissiveIntensity=on?Math.max(0,1.6+.9*Math.sin(now*.0077+1)*Math.sin(now*.0027)+(Math.random()<.03?-1.5:0)):0;\n"
  "    IV.glow.forEach((q,i)=>{const f=IV.eyes[i].emissiveIntensity/1.6,E=IV.EG;q.sp.visible=on;q.sp.material.opacity=Math.min(1,E.op*f);q.sp.scale.setScalar(E.halo*(.85+.15*f));q.lt.intensity=on?E.light*f:0;q.lt.distance=E.dist;});}}"),
])
print('p74b ok')
