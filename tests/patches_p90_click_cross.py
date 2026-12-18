"""p90: OSRS-style click crosses in 3D (Cam picked B, smooth shrink): a yellow cross where you click to walk, a red one where you
click to do something (attack, talk, take, use, enter, a menu option). Drawn on the screen at the click (or the menu option you
picked), pops in a little big and shrinks and fades in 0.5 s. Designed by Claude in the OSRS style.
python3 tests/patches_p90_click_cross.py   then 3d-test/build.py"""
import os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
def rep(p, pairs):
    s = open(p, encoding='utf-8').read()
    for a, b in pairs:
        n = s.count(a); assert n == 1, (p, n, a[:90]); s = s.replace(a, b)
    open(p, 'w', encoding='utf-8').write(s)
CSS = ("  .xcr{position:fixed;width:22px;height:22px;margin:-11px 0 0 -11px;pointer-events:none;z-index:40;animation:xcr .5s ease-out forwards}   /* p90: click cross B */\n"
       "  .xcr i{position:absolute;left:-2px;top:8px;width:26px;height:6px;border-radius:1px;box-shadow:0 0 0 1.5px #000}\n"
       "  .xcr i:first-child{transform:rotate(45deg)}.xcr i:last-child{transform:rotate(-45deg)}\n"
       "  @keyframes xcr{0%{transform:scale(1.35);opacity:1}55%{opacity:1}100%{transform:scale(.55);opacity:0}}\n")
JS = ("/* p90: OSRS click crosses (B): yellow = walk, red = do something; shown once per click, at the click */\n"
      "const XC={pt:null,t:0,done:1};function xcSet(cx,cy){XC.pt=[cx,cy];XC.t=performance.now();XC.done=0;}\n"
      "function xcShow(red){if(XC.done||!XC.pt||performance.now()-XC.t>500)return;XC.done=1;const d=document.createElement('div');d.className='xcr';d.style.left=XC.pt[0]+'px';d.style.top=XC.pt[1]+'px';\n"
      "  const c=red?'#e8302a':'#f2d21b';d.innerHTML='<i style=\"background:'+c+'\"></i><i style=\"background:'+c+'\"></i>';document.body.appendChild(d);setTimeout(()=>d.remove(),520);}\n"
      "window.__k3dxc={XC,xcSet,xcShow,list:()=>[...document.querySelectorAll('.xcr')].map(d=>[d.style.left,d.style.top,d.firstChild.style.background])};\n")
rep('3d-test/template.html', [
 ("  #hover{position:absolute;", CSS + "  #hover{position:absolute;"),
 ("function onTap(...a){if(CN.on||LK.on)return;", JS + "function onTap(...a){xcSet(a[0],a[1]);if(CN.on||LK.on)return;"),
 ("d.addEventListener('pointerup',e=>{e.stopPropagation();closeMenu();fn();});", "d.addEventListener('pointerup',e=>{e.stopPropagation();closeMenu();xcSet(e.clientX,e.clientY);fn();});"),
 ("function hlGlow(p){", "function hlGlow(p){xcShow(1);"),
 ("function ftTake(q){if(FT.dead)return;", "function ftTake(q){if(FT.dead)return;xcShow(1);"),
 ("if(ugExit(t[0],t[1])){marker.visible=false;", "if(ugExit(t[0],t[1])){xcShow(1);marker.visible=false;"),
 ("function walkTo(tx,ty,tf=0){", "function walkTo(tx,ty,tf=0){xcShow(0);"),
])
print('p90 ok')
