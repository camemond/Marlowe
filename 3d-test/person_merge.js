/* p106: each person drawn as few pieces as possible (FPS fix 5). A person was ~15-24 skinned pieces, each its own draw call
   (and its own skeleton). After dressing, every shown skinned piece that uses the same bones is baked into one piece per kind
   of material: plain-colour pieces become one piece with the colours stored per vertex (like the p98 copies), pieces with a
   picture are merged with the pieces sharing that same picture and colour. Shape keys in use (Fit_<top>, Female, Heavy, Hat_)
   are baked in, so a merged person can't be re-dressed: only for people who are never re-dressed (the same ones as p105).
   Returns how many pieces it took out (0 = left as it was). */
const PM={n:0,made:0,skip:{},on:true,mats:{}};
/* the plain pieces' own roughness and metalness ride along per vertex (aRM), so pieces that differ only in shine share one
   material; all merged plain pieces of the same kind share it across people (one shader) */
function pmMat(src){const k=[src.side,src.transparent?1:0,src.opacity,src.alphaTest,src.emissive.getHexString(),src.emissiveIntensity,src.flatShading?1:0,src.depthWrite?1:0,src.fog?1:0].join('|');
  if(PM.mats[k])return PM.mats[k];const m=src.clone();m.color.set(1,1,1);m.vertexColors=true;m.map=null;m.roughness=1;m.metalness=0;m.name='merged';
  m.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec2 aRM;\nvarying vec2 vRM;').replace('#include <begin_vertex>','#include <begin_vertex>\nvRM=aRM;');
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec2 vRM;').replace('#include <roughnessmap_fragment>','float roughnessFactor=vRM.x;').replace('#include <metalnessmap_fragment>','float metalnessFactor=vRM.y;');};
  m.customProgramCacheKey=()=>'pmRM';return PM.mats[k]=m;}
function personMerge(root){if(!PM.on)return root;root.updateMatrixWorld(true);
  const list=[];root.traverseVisible(o=>{if(o.isSkinnedMesh&&!o.userData.noMerge)list.push(o);});if(list.length<2)return root;
  const ref=list.find(o=>o.name==='Head'||(o.parent&&o.parent.name==='Head'))||list[0];
  const bones=ref.skeleton.bones,inv=ref.skeleton.boneInverses,bIdx=new Map(bones.map((b,i)=>[b,i]));
  /* the bind matrix itself, not bindMatrixInverse: in three's default (attached) mode that follows the person's current place and scale */
  const refBI=new THREE.Matrix4().copy(ref.bindMatrix).invert(),A=new THREE.Matrix4().copy(ref.matrixWorld).multiply(ref.bindMatrixInverse);
  const eq=(a,b,e)=>{for(let i=0;i<16;i++)if(Math.abs(a.elements[i]-b.elements[i])>e)return false;return true;};
  const skip=w=>{PM.skip[w]=(PM.skip[w]||0)+1;};
  const dflt=THREE.Material.prototype.onBeforeCompile;
  const groups=new Map(),_m=new THREE.Matrix4(),_t=new THREE.Matrix4(),_n=new THREE.Matrix3(),_v=new THREE.Vector3();
  for(const o of list){const m=o.material,g=o.geometry;
    if(Array.isArray(m)){skip('multi');continue;}
    if(!m.isMeshStandardMaterial||m.onBeforeCompile!==dflt||m.envMap||m.lightMap||m.aoMap||m.bumpMap||m.displacementMap||m.morphTargets){skip('material');continue;}
    if(!g.attributes.skinIndex||!g.attributes.skinWeight||!g.attributes.normal){skip('attrs');continue;}
    const map=new Int32Array(o.skeleton.bones.length);let ok=true;
    for(let i=0;i<o.skeleton.bones.length;i++){const j=bIdx.get(o.skeleton.bones[i]);if(j===undefined||!eq(o.skeleton.boneInverses[i],inv[j],1e-4)){ok=false;break;}map[i]=j;}
    if(!ok){skip('bones');continue;}
    _m.copy(o.matrixWorld).multiply(o.bindMatrixInverse);if(!eq(_m,A,1e-4)){skip('place');continue;}
    const tex=!!(m.map||m.normalMap||m.roughnessMap||m.metalnessMap||m.emissiveMap||m.alphaMap);
    if(tex&&!g.attributes.uv){skip('uv');continue;}
    const key=[tex?'T'+[m.map,m.normalMap,m.roughnessMap,m.metalnessMap,m.emissiveMap,m.alphaMap].map(x=>x?x.uuid:'-').join('/')+'|'+m.color.getHexString()+'|'+(m.normalScale?m.normalScale.x+','+m.normalScale.y:''):'C',
      m.side,m.transparent?1:0,m.opacity,m.alphaTest,tex?m.roughness:'',tex?m.metalness:'',m.emissive.getHexString(),m.emissiveIntensity,m.flatShading?1:0,m.depthWrite?1:0,m.depthTest?1:0,m.toneMapped?1:0,m.fog?1:0,m.shadowSide,m.wireframe?1:0,m.premultipliedAlpha?1:0,m.blending].join('|');
    let G=groups.get(key);if(!G){G={key,tex,mat:m,items:[]};groups.set(key,G);}
    G.items.push({o,map,T:_t.copy(refBI).multiply(o.bindMatrix).clone()});}
  const gone=[],add=[];
  for(const G of groups.values()){if(G.items.length<2)continue;
    let nv=0,ni=0;for(const it of G.items){const g=it.o.geometry;nv+=g.attributes.position.count;ni+=g.index?g.index.count:g.attributes.position.count;}
    const P=new Float32Array(nv*3),N=new Float32Array(nv*3),SI=new Uint16Array(nv*4),SW=new Float32Array(nv*4),UV=G.tex?new Float32Array(nv*2):null,C=G.tex?null:new Float32Array(nv*3),RM=G.tex?null:new Float32Array(nv*2),I=new Uint32Array(ni);
    let v0=0,i0=0,rcv=false,cast=false;
    for(const it of G.items){const o=it.o,g=o.geometry,pa=g.attributes.position,na=g.attributes.normal,n=pa.count,m=o.material;rcv=rcv||o.receiveShadow;cast=cast||o.castShadow;
      const mp=g.morphAttributes.position,mn=g.morphAttributes.normal,w=o.morphTargetInfluences,rel=g.morphTargetsRelative;
      _n.getNormalMatrix(it.T);
      for(let v=0;v<n;v++){let x=pa.getX(v),y=pa.getY(v),z=pa.getZ(v),nx=na.getX(v),ny=na.getY(v),nz=na.getZ(v);
        if(w&&mp)for(let k=0;k<w.length;k++){const f=w[k];if(!f||!mp[k])continue;const d=mp[k];
          if(rel){x+=f*d.getX(v);y+=f*d.getY(v);z+=f*d.getZ(v);}else{x+=f*(d.getX(v)-pa.getX(v));y+=f*(d.getY(v)-pa.getY(v));z+=f*(d.getZ(v)-pa.getZ(v));}
          if(mn&&mn[k]){const e=mn[k];if(rel){nx+=f*e.getX(v);ny+=f*e.getY(v);nz+=f*e.getZ(v);}else{nx+=f*(e.getX(v)-na.getX(v));ny+=f*(e.getY(v)-na.getY(v));nz+=f*(e.getZ(v)-na.getZ(v));}}}
        _v.set(x,y,z).applyMatrix4(it.T);const q=(v0+v)*3;P[q]=_v.x;P[q+1]=_v.y;P[q+2]=_v.z;
        _v.set(nx,ny,nz).applyMatrix3(_n).normalize();N[q]=_v.x;N[q+1]=_v.y;N[q+2]=_v.z;}
      const si=g.attributes.skinIndex,sw=g.attributes.skinWeight;
      for(let v=0;v<n;v++)for(let k=0;k<4;k++){SI[(v0+v)*4+k]=it.map[si.getComponent(v,k)];SW[(v0+v)*4+k]=sw.getComponent(v,k);}
      if(UV){const ua=g.attributes.uv;for(let v=0;v<n;v++){UV[(v0+v)*2]=ua.getX(v);UV[(v0+v)*2+1]=ua.getY(v);}}
      if(C){const ca=m.vertexColors&&g.attributes.color;for(let v=0;v<n;v++){let r=m.color.r,gg=m.color.g,b=m.color.b;if(ca){r*=ca.getX(v);gg*=ca.getY(v);b*=ca.getZ(v);}C[(v0+v)*3]=r;C[(v0+v)*3+1]=gg;C[(v0+v)*3+2]=b;RM[(v0+v)*2]=m.roughness;RM[(v0+v)*2+1]=m.metalness;}}
      if(g.index){const ix=g.index;for(let k=0;k<ix.count;k++)I[i0+k]=ix.getX(k)+v0;i0+=ix.count;}else{for(let k=0;k<n;k++)I[i0+k]=v0+k;i0+=n;}
      (G.src=G.src||[]).push([o.name+'|'+(o.parent&&o.parent.name),v0,n]);v0+=n;gone.push(o);}
    const B=new THREE.BufferGeometry();B.setAttribute('position',new THREE.BufferAttribute(P,3));B.setAttribute('normal',new THREE.BufferAttribute(N,3));
    B.setAttribute('skinIndex',new THREE.BufferAttribute(SI,4));B.setAttribute('skinWeight',new THREE.BufferAttribute(SW,4));
    if(UV)B.setAttribute('uv',new THREE.BufferAttribute(UV,2));if(C){B.setAttribute('color',new THREE.BufferAttribute(C,3));B.setAttribute('aRM',new THREE.BufferAttribute(RM,2));}
    B.setIndex(new THREE.BufferAttribute(nv>65535?I:new Uint16Array(I),1));
    const mat=G.tex?G.mat:pmMat(G.mat);
    const M=new THREE.SkinnedMesh(B,mat);M.name='Merged_'+(G.tex?G.mat.name:'colours');M.castShadow=cast;M.receiveShadow=rcv;M.frustumCulled=false;M.userData.src=G.src;
    M.position.copy(ref.position);M.quaternion.copy(ref.quaternion);M.scale.copy(ref.scale);add.push(M);}
  if(!add.length)return root;
  for(const M of add){ref.parent.add(M);M.bind(ref.skeleton,ref.bindMatrix);PM.made++;}
  for(const o of gone)if(o.parent)o.parent.remove(o);PM.n+=gone.length-add.length;return root;}
window.__k3dpm=PM;
