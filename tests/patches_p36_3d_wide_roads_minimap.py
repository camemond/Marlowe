"""Minimap in 3D shows the wider streets (17 Dec 2026, with p35). K3W (= 3d-test/widen.json, written here by build.py) gives
the cut lines; in 3D the minimap image is the game's own minimap picture with the extra rows and columns copied in (mc3, rebuilt
with mc), drawn in 3D coordinates round the 3D player's position (K3V); objects on the game's grid are moved onto it with k3wT.
The game's own pigeons are not drawn in 3D (the 3D page has its own birds).
  python3 tests/patches_p36_3d_wide_roads_minimap.py index.html"""
import sys, json, os
def rep(s, a, b):
    assert s.count(a) == 1, (s.count(a), a[:90]); return s.replace(a, b)
f = sys.argv[1]; s = open(f).read()
spec = json.dumps({k: v for k, v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(f)), '3d-test', 'widen.json'))).items() if k != 'note'}, separators=(',', ':'))
s = rep(s, "function buildMc(){const g=mc.getContext('2d');", "function buildMc(){mc3=null;const g=mc.getContext('2d');")
s = rep(s, "let K3V=null;const k3dMini=()=>", """const K3W=%s;   /* p36: the 3D map's extra road rows/columns (3d-test/widen.json; build.py keeps this line in step) */
const k3wOff=(v,cuts)=>{let d=0;for(const [L,n,s2] of cuts){if(s2<0&&v<L)d-=n;if(s2>0&&v>=L)d+=n;}return v+d;};
const k3wInv=(V,cuts)=>{for(let v=V-8;v<=V+8;v++)if(k3wOff(v,cuts)===V)return v;for(const [L,n] of cuts){const a=k3wOff(L-1,cuts);if(V>a&&V<=a+n)return L-1;}return V;};
const k3wT=(x,y)=>[k3wOff(Math.floor(x),K3W.cols)+x-Math.floor(x),k3wOff(Math.floor(y),K3W.rows)+y-Math.floor(y)];
var mc3=null,mc3o=null;function buildMc3(){const X0=k3wOff(XL,K3W.cols),X1=k3wOff(XR-1,K3W.cols),Y0=k3wOff(0,K3W.rows),Y1=k3wOff(N-1,K3W.rows),w=X1-X0+1,h=Y1-Y0+1;
 const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d'),src=mc.getContext('2d').getImageData(0,0,N,N).data,img=g.createImageData(w,h),d=img.data;
 const sx=[],sy=[];for(let X=0;X<w;X++)sx.push(k3wInv(X+X0,K3W.cols)+XO);for(let Y=0;Y<h;Y++)sy.push(k3wInv(Y+Y0,K3W.rows));
 for(let Y=0;Y<h;Y++)for(let X=0;X<w;X++){const i=(sy[Y]*N+sx[X])*4,o=(Y*w+X)*4;d[o]=src[i];d[o+1]=src[i+1];d[o+2]=src[i+2];d[o+3]=src[i+3];}
 g.putImageData(img,0,0);mc3=c;mc3o=[X0,Y0];}
let K3V=null;const k3dMini=()=>""" % spec)
s = rep(s, " const pc=k3dMini()?miniP(K3V.x,K3V.y):miniP(player.x,player.y),o=miniP(-XO,0),e1=miniP(1-XO,0),e2=miniP(-XO,1);mctx.imageSmoothingEnabled=false;\n mctx.setTransform((e1[0]-o[0])*MS,(e1[1]-o[1])*MS,(e2[0]-o[0])*MS,(e2[1]-o[1])*MS,MCX+(o[0]-pc[0])*MS,MCY+(o[1]-pc[1])*MS);mctx.drawImage(mc,0,0);mctx.setTransform(1,0,0,1,0,0);\n const toM=(x,y)=>{const p=miniP(x,y);return[MCX+(p[0]-pc[0])*MS,MCY+(p[1]-pc[1])*MS];};\n for(const p of pigeons){",
 " const k3m=k3dMini();if(k3m&&!mc3)buildMc3();const ox=k3m?mc3o[0]:-XO,oy=k3m?mc3o[1]:0;\n const pc=k3m?miniP(K3V.x,K3V.y):miniP(player.x,player.y),o=miniP(ox,oy),e1=miniP(ox+1,oy),e2=miniP(ox,oy+1);mctx.imageSmoothingEnabled=false;\n mctx.setTransform((e1[0]-o[0])*MS,(e1[1]-o[1])*MS,(e2[0]-o[0])*MS,(e2[1]-o[1])*MS,MCX+(o[0]-pc[0])*MS,MCY+(o[1]-pc[1])*MS);mctx.drawImage(k3m?mc3:mc,0,0);mctx.setTransform(1,0,0,1,0,0);\n const toM=(x,y)=>{if(k3m)[x,y]=k3wT(x,y);const p=miniP(x,y);return[MCX+(p[0]-pc[0])*MS,MCY+(p[1]-pc[1])*MS];};   /* p36: game-grid positions onto the wider 3D map */\n if(!k3m)for(const p of pigeons){")
open(f, 'w').write(s); print('ok')
