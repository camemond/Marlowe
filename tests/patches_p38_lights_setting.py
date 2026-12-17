"""Lights button moved into Settings (17 Dec 2026, Cam: "move the lights button to settings, push to live game").
Game (index.html): Settings toggle 'Lighting' (SETS.lt, default on; the first time it takes the 3D page's old
'marlowe3d-lights' choice); INIT.lights and k3dPost's marlowe3dLights carry it to the 3D page.
Page (3d-test/template.html): the Lights button is removed when embedded; the page follows INIT.lights and marlowe3dLights.
Run from the repo root, then python3 3d-test/build.py."""
import sys
def rep(path, pairs):
    s = open(path, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:80], s.count(a)); s = s.replace(a, b)
    open(path, 'w', encoding='utf-8').write(s)
rep('index.html', [
 ("if(SETS.rd)RDIST=SETS.rd;}catch(_){}",
  "if(SETS.rd)RDIST=SETS.rd;if(SETS.lt===undefined&&localStorage.getItem('marlowe3d-lights')==='off')SETS.lt=false;}catch(_){}"),
 ("['Remove roofs','nr',false,'Takes the roofs off every building you can walk into.']];",
  "['Remove roofs','nr',false,'Takes the roofs off every building you can walk into.'],['Lighting','lt',true,'Sun, shadows, fire glow and reflections. Turn it off if the game runs slowly.']];"),
 ("marlowe3dNoRoofs:!!SETS.nr},'*');", "marlowe3dNoRoofs:!!SETS.nr,marlowe3dLights:SETS.lt!==false},'*');"),
 ("noRoofs:!!SETS.nr,look,", "noRoofs:!!SETS.nr,lights:SETS.lt!==false,look,"),
])
rep('3d-test/template.html', [
 ("let lightsOn=true;try{lightsOn=localStorage.getItem('marlowe3d-lights')!=='off';}catch(e){}",
  "let lightsOn=true;try{lightsOn=localStorage.getItem('marlowe3d-lights')!=='off';}catch(e){}\n"
  "if(typeof INIT.lights==='boolean')lightsOn=INIT.lights;   /* p38: in the game the Lighting setting lives in Settings */"),
 ("function setLights(on){lightsOn=on;lightsB.classList.toggle('on',on);",
  "function setLights(on){lightsOn=on;if(lightsB)lightsB.classList.toggle('on',on);"),
 ("lightsB.onclick=()=>{setLights(!lightsOn);chat(lightsOn?'Lighting on.':'Lighting and reflections off.');};",
  "if(INIT.ui)lightsB.remove();else lightsB.onclick=()=>{setLights(!lightsOn);chat(lightsOn?'Lighting on.':'Lighting and reflections off.');};"),
 ("  if('marlowe3dNoRoofs' in d){NOROOFS=!!d.marlowe3dNoRoofs;insideB=undefined;updateInside();}});",
  "  if('marlowe3dNoRoofs' in d){NOROOFS=!!d.marlowe3dNoRoofs;insideB=undefined;updateInside();}\n"
  "  if('marlowe3dLights' in d&&!!d.marlowe3dLights!==lightsOn)setLights(!!d.marlowe3dLights);});"),
])
print('p38 ok')
