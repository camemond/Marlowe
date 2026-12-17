"""p51: Lenny sits on an upturned milk crate in 3D (Cam: "Option A crate", then "Crate C blue", 17 Dec).
Crate C: plain block, 12 triangles, 0.40 x 0.385 x 0.36 m (made 5.5 cm taller than first shown so his feet stay on the ground), blue #2f4a6a (designed by Claude, no reference).
He plays SitLoop; his origin moves .95 forward (the clip puts the hips behind it) so he sits on the crate .55 in front."""
import sys
P='3d-test/template.html'
s=open(P,encoding='utf-8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]);s=s.replace(a,b)
rep("lenny:{top:'#4a4a3a',top2:'#3a3a2e',leg:'#3a3226',skin:'#c99a76',shoe:'#5a5248',face:'E',",
    "lenny:{top:'#4a4a3a',top2:'#3a3a2e',leg:'#3a3226',skin:'#c99a76',shoe:'#5a5248',face:'E',sit:{f:.95,y:-.03,crate:.55,c:'#2f4a6a'},")
rep("const mx=new THREE.AnimationMixer(n);if(relaxed){const a=mx.clipAction(relaxed);a.time=rnd(p.x1,p.y1)*1;a.play();}NPCMIX.push(mx);}\n  heldSetup();",
    "const mx=new THREE.AnimationMixer(n);const sc=L.sit&&gltf.animations.find(c=>c.name==='SitLoop');\n"
    "    if(sc){const fx=Math.sin(n.rotation.y),fz=Math.cos(n.rotation.y),b=n.position.clone();   /* p51: sits on his crate (Cam, 17 Dec) */\n"
    "      n.position.set(b.x+fx*L.sit.f,b.y+L.sit.y,b.z+fz*L.sit.f);const a=mx.clipAction(sc);a.time=rnd(p.x1,p.y1)*sc.duration;a.play();\n"
    "      const cr=new THREE.Mesh(new THREE.BoxGeometry(.40,.385,.36).translate(0,.1925,0),new THREE.MeshStandardMaterial({color:L.sit.c,roughness:1,metalness:0}));\n"
    "      cr.position.set(b.x+fx*L.sit.crate,b.y,b.z+fz*L.sit.crate);cr.rotation.y=n.rotation.y+Math.PI/2;cr.castShadow=cr.receiveShadow=true;cr.name='lennyCrate';if(p.fl)F2OBJ.push(cr);scene.add(cr);}\n"
    "    else if(relaxed){const a=mx.clipAction(relaxed);a.time=rnd(p.x1,p.y1)*1;a.play();}NPCMIX.push(mx);}\n  heldSetup();")
open(P,'w',encoding='utf-8').write(s);print('p51 ok')
