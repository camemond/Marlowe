"""p73 (18 Dec 2026): Innolugu's server racks (Cam picked rack B, 230 tris, blender/innolugu/build_rack.py) in the cave, behind his
80% spot INNO_RIG (27,13), backs to the north-east wall, fronts turned to the middle of the cave (21,16), lights blinking.
The game blocks the four floor tiles under them (28,12 28,13 29,12 29,13) so nobody walks through. Cam: "2" (18 Dec)."""
import re
def sub(p, pairs):
    h = open(p, encoding='utf-8').read()
    for a, b in pairs:
        assert h.count(a) == 1, (p, a[:70]); h = h.replace(a, b)
    open(p, 'w', encoding='utf-8').write(h)
sub('3d-test/template.html', [
 ("const WIRED_GLB = '__WIRED_GLB__';", "const RACK_GLB = '__RACK_GLB__';   /* p73: Innolugu's server racks (rack B) */\nconst WIRED_GLB = '__WIRED_GLB__';"),
 ("const CV={inno:null,mx:null,acts:{},cur:null,atk:0,punch:0,bar:null,fx:[],dead:0,mk:[-1,-1]};",
  "const CV={inno:null,mx:null,acts:{},cur:null,atk:0,punch:0,bar:null,fx:[],dead:0,mk:[-1,-1],rack:null,leds:[]};\n"
  "/* p73: rack B stands behind his 80% spot (27,13): front 0.95 tiles out from it, away from the middle (21,16), facing the middle */\n"
  "const RACK_AT=(()=>{const dx=27-21,dy=13-16,l=Math.hypot(dx,dy),ax=dx/l,ay=dy/l;return {x:27.5+ax*.95,y:13.5+ay*.95,ry:Math.atan2(-ax,-ay)};})();\n"
  "function caveRack(){if(CV.rack||!RACK_GLB||RACK_GLB[0]==='_')return;CV.rack=1;\n"
  "  new GLTFLoader().parse(b64buf(RACK_GLB),'',g=>{const o=g.scene;o.position.set(RACK_AT.x*S,0,RACK_AT.y*S).add(CHOFF);o.rotation.y=RACK_AT.ry;\n"
  "    o.traverse(m=>{if(m.isMesh){m.castShadow=m.receiveShadow=true;const ms=Array.isArray(m.material)?m.material:[m.material];for(const q of ms){q.roughness=1;q.metalness=0;if(q.map)q.map.colorSpace=THREE.SRGBColorSpace;\n"
  "      if(q.emissiveMap){q.emissiveMap.colorSpace=THREE.SRGBColorSpace;q.emissive.set('#ffffff');CV.leds.push(q);}}}});\n"
  "    o.visible=!!(CH.on&&CH.d&&CH.d.walk);scene.add(o);CV.rack=o;window.__k3drack={o,leds:CV.leds,at:RACK_AT};},e=>{console.warn('rack',e);});}"),
 ("function caveFrame(dt,now){const d=CH.d,f=d.foe;",
  "function caveFrame(dt,now){const d=CH.d,f=d.foe;caveRack();if(CV.rack&&CV.rack!==1){CV.rack.visible=true;for(const q of CV.leds)q.emissiveIntensity=.55+.45*Math.sin(now*.011+q.id)*Math.sin(now*.0037);}"),
 ("function caveEnd(){if(CV.inno)CV.inno.visible=false;", "function caveEnd(){if(CV.inno)CV.inno.visible=false;if(CV.rack&&CV.rack!==1)CV.rack.visible=false;"),
])
sub('3d-test/build.py', [
 (".replace('__WIRED_GLB__',", ".replace('__RACK_GLB__', base64.b64encode(open(os.path.join(here, 'innolugu', 'rack_B.glb'), 'rb').read()).decode()).replace('__WIRED_GLB__',"),
])
sub('index.html', [
 ("for(const[x,y]of[[13,15],[29,15],[19,25],[23,25],[21,8]])prop('torch',x,y,{name:'Torch',ex:'Somebody keeps these lit.'});\n}",
  "for(const[x,y]of[[13,15],[29,15],[19,25],[23,25],[21,8]])prop('torch',x,y,{name:'Torch',ex:'Somebody keeps these lit.'});\n"
  " for(const[x,y]of[[28,12],[28,13],[29,12],[29,13]])block[y*N+XO+x]=1;   /* p73: Innolugu's server racks stand here (drawn by the 3D page) */\n}"),
])
print('p73 ok')
