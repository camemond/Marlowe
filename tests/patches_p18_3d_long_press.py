"""Long press on a phone in 3D (12 Dec 2026, Cam: "Long press to right click on phone not working").
3D only opened the menu when you let go, and only if the press survived to the release: a phone that cancels a long
touch (or a finger that drifts a few pixels) got nothing. Now it works like the 2D game: hold 520 ms without dragging
and the menu opens under your finger; letting go then does nothing, so you pick an option with a tap. The page also
turns off the phone's own long-press callout.
Run: python3 -I tests/patches_p18_3d_long_press.py   then   python3 3d-test/build.py"""
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rep(path,a,b):
    s=open(path,encoding='utf-8').read();assert s.count(a)==1,(path,a[:70],s.count(a));open(path,'w',encoding='utf-8').write(s.replace(a,b))
T=os.path.join(R,'3d-test','template.html')
rep(T,"touch-action:none;user-select:none;-webkit-user-select:none}","touch-action:none;user-select:none;-webkit-user-select:none;-webkit-touch-callout:none}")
rep(T,"const ptr=new Map();let drag=null,pinch=null;const cv=renderer.domElement;",
      "const ptr=new Map();let drag=null,pinch=null,lpT=0;const cv=renderer.domElement;")
rep(T,"  if(ptr.size===1)drag={x:e.clientX,y:e.clientY,sx:e.clientX,sy:e.clientY,moved:false,btn:e.button,t0:performance.now()};\n"
      "  if(ptr.size===2){const [a,b]=[...ptr.values()];pinch={d:Math.hypot(a.x-b.x,a.y-b.y),dist:cam.dist};drag=null;}});",
      "  if(ptr.size===1)drag={x:e.clientX,y:e.clientY,sx:e.clientX,sy:e.clientY,moved:false,btn:e.button,t0:performance.now()};\n"
      "  /* touch: hold still for 520 ms and the menu opens under your finger (same as the 2D game) */\n"
      "  clearTimeout(lpT);if(ptr.size===1&&e.pointerType!=='mouse')lpT=setTimeout(()=>{if(drag&&!drag.moved&&ptr.size===1){drag.long=true;openMenu(drag.sx,drag.sy);}},520);\n"
      "  if(ptr.size===2){clearTimeout(lpT);const [a,b]=[...ptr.values()];pinch={d:Math.hypot(a.x-b.x,a.y-b.y),dist:cam.dist};drag=null;}});")
rep(T,"if(Math.hypot(e.clientX-drag.sx,e.clientY-drag.sy)>8)drag.moved=true;",
      "if(!drag.long&&Math.hypot(e.clientX-drag.sx,e.clientY-drag.sy)>(e.pointerType==='mouse'?8:12)){drag.moved=true;clearTimeout(lpT);}if(drag.long)return;")
rep(T,"const up=e=>{if(drag&&!drag.moved&&ptr.size===1){const long=e.pointerType!=='mouse'&&performance.now()-drag.t0>500;\n"
      "    if(drag.btn===2||long)openMenu(e.clientX,e.clientY);else if(drag.btn===0)onTap(e.clientX,e.clientY);}",
      "const up=e=>{clearTimeout(lpT);if(drag&&!drag.moved&&!drag.long&&ptr.size===1){\n"
      "    if(drag.btn===2)openMenu(e.clientX,e.clientY);else if(drag.btn===0)onTap(e.clientX,e.clientY);}")
rep(T,"cv.addEventListener('pointercancel',e=>{ptr.delete(e.pointerId);drag=null;pinch=null;});",
      "cv.addEventListener('pointercancel',e=>{if(!(drag&&drag.long))clearTimeout(lpT);ptr.delete(e.pointerId);drag=null;pinch=null;});")
print('ok')
