"""p63 (17 Dec 2026, Cam: "add destination tile highlighting when walking to a tile, and also highlight the hovered tile.
add a soft subtle glow around buildings and objects and npcs when you click on them").
Cam picked (17 Dec): tile look A, a thin outline (yellow where you walk to, faint white under the mouse, ground only), and glow 2:
a soft halo on the ground round the thing plus a light fading up its sides, the side light 50% more subtle than the preview; then "make the glow thinner, and increase opacity by 25%" (halo 0.35 m, not 0.6); then "glow 50% thinner, increase opacity by another 25%" (0.175 m); then "width 75% thinner ... i meant to make it more see through" (0.044 m; halo .28 and side .045, i.e. the first picks made 25% more see-through twice); then "feather it a bunch" (a soft fade both ways from the edge, sigma 0.1 m).
Props and buildings are merged meshes, so the glow follows each thing's pick footprint (a building's whole plot + 0.6 m), not its outline.
Designed by Claude, no reference."""
P = '3d-test/template.html'; h = open(P, encoding='utf-8').read()
def rep(a, b):
    global h
    assert h.count(a) == 1, a[:80]
    h = h.replace(a, b)

# --- the highlight code, right after the old walk marker
a = "m.visible=false;scene.add(m);return m;})();\n"
rep(a, a + r"""/* p63: tile highlights and click glow (Cam, 17 Dec 2026; designed by Claude, no reference) */
const HL={G:null};window.__hl=HL;   /* Cam picked A (thin outline) and glow 2 with the side light 50% more subtle */
const hlTex=(()=>{const c=document.createElement('canvas');c.width=c.height=128;const x=c.getContext('2d');x.strokeStyle='#fff';x.lineWidth=7;x.strokeRect(7,7,114,114);
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=4;return t;})();
const hlGeo=new THREE.PlaneGeometry(S,S).rotateX(-Math.PI/2);
const hlMat=(col,op)=>new THREE.MeshBasicMaterial({map:hlTex,color:col,transparent:true,opacity:op,depthWrite:false,fog:false,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2});
marker.geometry.dispose();marker.geometry=hlGeo;marker.material=hlMat('#ffd23c',.95);marker.renderOrder=6;   /* the destination tile (was a yellow ring) */
const hovTile=new THREE.Mesh(hlGeo,hlMat('#ffffff',.38));hovTile.visible=false;hovTile.renderOrder=5;scene.add(hovTile);
function hlHover(pk){const g=pk&&!pk.obj&&pk.ground;if(!g){hovTile.visible=false;return;}
  const tx=Math.floor(g.x/S),ty=Math.floor(g.z/S),f=CAL2&&tx===22&&ty===34?1:pk.gfl;
  hovTile.position.set((tx+.5)*S,posH(tx,ty,f)+.035,(ty+.5)*S);hovTile.visible=true;}
/* the glow: a soft rounded halo on the ground round the footprint (a distance field, so the falloff is the same size on a
   bin and a building), and for a faint light fading up the sides. Additive, no depth write, about 1.4 s. */
const hlVS=`varying vec2 vP;varying float vY;void main(){vP=position.xz;vY=uv.y;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`;
function hlHalo(w,d){const pad=.36,r=Math.min(.45,Math.min(w,d)*.45);
  const m=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,uniforms:{uH:{value:new THREE.Vector2(w/2,d/2)},uR:{value:r},uPad:{value:pad},uA:{value:0},uC:{value:new THREE.Color('#ffd98a')}},
    vertexShader:hlVS,fragmentShader:`uniform vec2 uH;uniform float uR,uPad,uA;uniform vec3 uC;varying vec2 vP;
void main(){vec2 q=abs(vP)-uH+uR;float d=length(max(q,0.))+min(max(q.x,q.y),0.)-uR;
float a=.28*exp(-d*d/.02);gl_FragColor=vec4(uC*a*uA,1.);}`});
  const o=new THREE.Mesh(new THREE.PlaneGeometry(w+2*pad,d+2*pad).rotateX(-Math.PI/2),m);o.renderOrder=7;return o;}
function hlSide(w,d,hh){const g=new THREE.CylinderGeometry(Math.SQRT1_2,Math.SQRT1_2,1,4,1,true).rotateY(Math.PI/4).translate(0,.5,0);
  const m=new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:THREE.DoubleSide,blending:THREE.AdditiveBlending,uniforms:{uA:{value:0},uC:{value:new THREE.Color('#ffd98a')}},
    vertexShader:hlVS,fragmentShader:`uniform float uA;uniform vec3 uC;varying float vY;void main(){float a=.045*pow(1.-vY,2.);gl_FragColor=vec4(uC*a*uA,1.);}`});
  const o=new THREE.Mesh(g,m);o.scale.set(w+.06,hh,d+.06);o.renderOrder=7;return o;}
function hlGlow(p){if(!p||!p.box)return;hlGlowOff();const B=p.building,b=B?new THREE.Box3(new THREE.Vector3(B.x1*S-.6,0,B.y1*S-.6),new THREE.Vector3((B.x2+1)*S+.6,p.box.max.y,(B.y2+1)*S+.6)):p.box,   /* a building's pick is its door face: glow round all of it */w=Math.max(.5,b.max.x-b.min.x),d=Math.max(.5,b.max.z-b.min.z);
  const G={p,b,t:0,grp:new THREE.Group(),ms:[]};const ha=hlHalo(w,d);G.grp.add(ha);G.ms.push(ha.material);
  {const s=hlSide(w,d,Math.min(1.5,Math.max(.6,b.max.y-Math.max(0,b.min.y))));G.grp.add(s);G.ms.push(s.material);}
  scene.add(G.grp);HL.G=G;hlGlowAt(G);}
function hlGlowOff(){const G=HL.G;if(!G)return;scene.remove(G.grp);G.grp.traverse(o=>{if(o.isMesh){o.geometry.dispose();o.material.dispose();}});HL.G=null;}
function hlGlowAt(G){const b=G.b,cx=(b.min.x+b.max.x)/2,cz=(b.min.z+b.max.z)/2;const f=G.p.fl||0,X=[b.min.x-.3,cx,b.max.x+.3],Z=[b.min.z-.3,cz,b.max.z+.3];let y=-1e9;   /* the highest ground round it (pavement beside a shop) */
  for(const x of X)for(const z of Z)if(x!==cx||z!==cz||!G.p.building)y=Math.max(y,posH(Math.floor(x/S),Math.floor(z/S),f));G.grp.position.set(cx,y+.05,cz);}
function hlFrame(dt){const G=HL.G;if(!G)return;G.t+=dt;const t=G.t,a=t<.15?t/.15:t<.8?1:Math.max(0,1-(t-.8)/.6);
  if(a<=0&&t>.8){hlGlowOff();return;}hlGlowAt(G);for(const m of G.ms)m.uniforms.uA.value=a;}
""")

# --- hover: the tile under the mouse (not over a thing; mouse only)
rep("let obj=null,v=null;if(!off){obj=pickAt(cx,cy,!!U).obj;v=hoverVerb(obj);}",
    "let obj=null,v=null,pk=null;if(!off){pk=pickAt(cx,cy,!!U);obj=pk.obj;v=hoverVerb(obj);}hlHover(off?null:pk);   /* p63 */")
rep("cv.addEventListener('pointerup',up);", "cv.addEventListener('pointerup',up);cv.addEventListener('pointerleave',()=>{hovTile.visible=false;});   /* p63 */")

# --- the glow on a click: left click (walkToObj), Use, Attack and the prop/building menu options
rep("function walkToObj(o,use){OBJ.ut=use?o:null;", "function walkToObj(o,use){OBJ.ut=use?o:null;hlGlow(o);   /* p63 */")
rep("function useClick(p){if(!p||FT.dead)return;", "function useClick(p){if(!p||FT.dead)return;hlGlow(p);   /* p63 */")
rep("function ftAttack(q){if(FT.dead)return;const f=q.foe;if(!f||f.dead)return;", "function ftAttack(q){if(FT.dead)return;const f=q.foe;if(!f||f.dead)return;hlGlow(q);   /* p63 */")
rep("L.forEach(([v,n,c],i)=>opts.push([v,n||p.name,c||'cy',()=>objClick(ok,i,v)]));", "L.forEach(([v,n,c],i)=>opts.push([v,n||p.name,c||'cy',()=>{if(i>=0&&v!=='Examine ')hlGlow(p);objClick(ok,i,v);}]));   /* p63: glow */")

# --- each frame
rep("  for(const t of POLES)t.offset.y=(t.offset.y+dt*.35)%1;\n", "  for(const t of POLES)t.offset.y=(t.offset.y+dt*.35)%1;\n  hlFrame(dt);   /* p63 */\n")
rep("window.__dbg={FT,", "window.__dbg={hlGlow,hovTile,marker,FT,")
open(P, 'w', encoding='utf-8').write(h); print('p63 ok')
