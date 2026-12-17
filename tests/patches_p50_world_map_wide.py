"""p50 (17 Dec 2026, Cam's 2D removal plan, Part 2 step 1: "world map redrawn with the wide streets").
The world map (Map, next to Run) drew the game's own grid, with the old narrow streets. It now draws the same wider
map the 3D town and the minimap use: the map picture is widened with the same copied road rows and columns
(k3wWiden, shared with the minimap's buildMc3), and the labels and your dot are moved onto it (k3wT; in 3D your dot
is the 3D view's own position, K3V). The game's grid, saves and story are unchanged."""
import sys
P=sys.argv[1] if len(sys.argv)>1 else 'index.html'
h=open(P,encoding='utf-8').read()
def rep(a,b):
    global h
    n=h.count(a);assert n==1,(n,a[:90]);h=h.replace(a,b)
rep("var mc3=null,mc3o=null;function buildMc3(){const X0=k3wOff(XL,K3W.cols),X1=k3wOff(XR-1,K3W.cols),Y0=k3wOff(0,K3W.rows),Y1=k3wOff(N-1,K3W.rows),w=X1-X0+1,h=Y1-Y0+1;\n"
    " const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d'),src=mc.getContext('2d').getImageData(0,0,N,N).data,img=g.createImageData(w,h),d=img.data;",
    "/* p50: a map picture on the game's grid (N x N, x+XO) -> the wider 3D map: [canvas, X0, Y0] (shared by the minimap and the world map) */\n"
    "function k3wWiden(srcCv){const X0=k3wOff(XL,K3W.cols),X1=k3wOff(XR-1,K3W.cols),Y0=k3wOff(0,K3W.rows),Y1=k3wOff(N-1,K3W.rows),w=X1-X0+1,h=Y1-Y0+1;\n"
    " const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d'),src=srcCv.getContext('2d').getImageData(0,0,N,N).data,img=g.createImageData(w,h),d=img.data;")
rep(" g.putImageData(img,0,0);mc3=c;mc3o=[X0,Y0];}",
    " g.putImageData(img,0,0);return [c,X0,Y0];}\n"
    "var mc3=null,mc3o=null;function buildMc3(){const r=k3wWiden(mc);mc3=r[0];mc3o=[r[1],r[2]];}")
# world map
rep("q.fillRect(x+XO,y,1,1);}wc.ok=ok;}",
    "q.fillRect(x+XO,y,1,1);}wc.ok=ok;WC3=k3wWiden(wc);}\n"
    " let WC3=null;   /* p50: the map picture with the wide 3D streets */\n"
    " const wmMe=()=>scene!=='world'?null:K3V&&document.getElementById('k3dw')&&!chap?[K3V.x,K3V.y]:k3wT(player.x,player.y);   /* where you are on the wide map */")
rep("  return L;}\n function size(){",
    "  for(const l of L)[l.x3,l.y3]=k3wT(l.x,l.y);   /* p50: onto the wide map */\n  return L;}\n function size(){")
rep("function draw(){raf=0;cx=Math.max(XL,Math.min(XR,cx));cy=Math.max(0,Math.min(N,cy));",
    "function draw(){raf=0;if(wc.ok!==sableOK()||!WC3)wmBuild();cx=Math.max(WC3[1],Math.min(WC3[1]+WC3[0].width,cx));cy=Math.max(WC3[2],Math.min(WC3[2]+WC3[0].height,cy));")
rep("g.imageSmoothingEnabled=false;if(wc.ok!==sableOK())wmBuild();g.drawImage(wc,ox-XO*S,oy,N*S,N*S);",
    "g.imageSmoothingEnabled=false;g.drawImage(WC3[0],ox+WC3[1]*S,oy+WC3[2]*S,WC3[0].width*S,WC3[0].height*S);")
rep("for(const l of LBL){const px=ox+l.x*S,py=oy+l.y*S;",
    "for(const l of LBL){const px=ox+l.x3*S,py=oy+l.y3*S;")
rep("const inW=scene==='world',px=ox+(inW?player.x:player.x)*S,py=oy+(inW?player.y:player.y)*S;\n  if(inW){",
    "const me3=wmMe(),inW=!!me3,px=inW?ox+me3[0]*S:0,py=inW?oy+me3[1]*S:0;\n  if(inW){")
rep("const me=()=>{cx=scene==='world'?player.x:10;cy=scene==='world'?player.y:25;req();};",
    "const me=()=>{const p=wmMe()||k3wT(10,25);cx=p[0];cy=p[1];req();};")
open(P,'w',encoding='utf-8').write(h);print('p50 ok')
