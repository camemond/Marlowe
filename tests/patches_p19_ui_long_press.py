"""Long press on inventory, bank, shop and gear slots (12 Dec 2026, Cam: "Long press to right click my inventory items isn't working").
The slots only listened for the browser's contextmenu event, which iPhones never send for a long touch, and inventory
slots turn touch gestures off for dragging, so Android didn't send it either. Now a touch held still for 520 ms on any
slot sends the same contextmenu the right mouse button does (the menu opens under your finger), and the tap that the
release would make is dropped so it doesn't also run the default action. The phone's own long-press event is ignored so
the menu never opens twice. Gear slots get a right-click / long-press menu too (Remove, Examine).
Works in 2D and 3D, since the 3D view uses the same inventory panels.
Run: python3 -I tests/patches_p19_ui_long_press.py   then   python3 3d-test/build.py"""
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rep(path,a,b):
    s=open(path,encoding='utf-8').read();assert s.count(a)==1,(path,a[:70],s.count(a));open(path,'w',encoding='utf-8').write(s.replace(a,b))
I=os.path.join(R,'index.html')
rep(I,"#inv .slot{touch-action:none;","#inv .slot{-webkit-touch-callout:none;touch-action:none;")
rep(I,".slot{position:relative;border-radius:4px;",".slot,.gs{-webkit-touch-callout:none}.slot{position:relative;border-radius:4px;")
rep(I,"let invDrag=null,invDragEnd=0;\n",
 "let invDrag=null,invDragEnd=0;\n"
 "/* long press on a slot = right-click, on every phone (iPhones never send contextmenu for a long touch) */\n"
 "{let t=0,lp=null,eat=0;const SEL='.slot,.gs';\n"
 " document.addEventListener('pointerdown',e=>{clearTimeout(t);lp=null;eat=0;if(e.pointerType==='mouse')return;const el=e.target.closest&&e.target.closest(SEL);if(!el)return;lp={el,x:e.clientX,y:e.clientY};\n"
 "  t=setTimeout(()=>{if(!lp||lp.el!==el)return;eat=performance.now();if(invDrag&&!invDrag.on)invDrag=null;el.dispatchEvent(new MouseEvent('contextmenu',{bubbles:true,cancelable:true,clientX:lp.x,clientY:lp.y}));lp=null;},520);},true);\n"
 " document.addEventListener('pointermove',e=>{if(lp&&Math.hypot(e.clientX-lp.x,e.clientY-lp.y)>10){clearTimeout(t);lp=null;}},true);\n"
 " for(const k of['pointerup','pointercancel'])document.addEventListener(k,()=>{clearTimeout(t);lp=null;},true);\n"
 " document.addEventListener('click',e=>{if(eat){e.preventDefault();e.stopPropagation();eat=0;}},true);   /* the click that the release of a long press makes, wherever it lands (the menu may now be under the finger) */\n"
 " document.addEventListener('contextmenu',e=>{if(e.isTrusted&&e.target.closest&&e.target.closest(SEL)&&(lp||performance.now()-eat<900)){e.preventDefault();e.stopPropagation();}},true);}\n")
rep(I,"if(e)d.onclick=()=>unequip(sl);gearEl.appendChild(d);}",
 "if(e){d.onclick=()=>unequip(sl);d.oncontextmenu=ev=>{ev.preventDefault();const it=ITEMS[e.id],nm={t:it.name,c:'or'};showMenu(ev.clientX,ev.clientY,[['Remove ',nm,()=>unequip(sl)],['Examine ',nm,()=>chat(it.ex)]]);};}else d.oncontextmenu=ev=>ev.preventDefault();gearEl.appendChild(d);}")
print('ok')
