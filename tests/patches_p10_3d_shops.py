"""3D test, 11 Dec 2026 (Cam): shopkeepers and Lou's in 3D.
Talking to someone in the 3D view runs the game's own dialogue and shop windows over it (Ida's clothes, Lou's
haircuts and pins, Manny, Dale, Gus, Sal...). Lou's barber chair works in place, like Ida's racks. The 3D page gets
which floor you're on (Lou's is upstairs in the Calloway) and every change to your look while you choose.

  python3 -I tests/patches_p10_3d_shops.py [index.html]
"""
import sys
p = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(p).read()


def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90])
    s = s.replace(a, b)


# Ida's racks and Lou's chair both open the look window where you stand (no walk-in cutscene)
R("function lookInPlace(){if(shopv)return;shopv={kind:'thrift',st:'look',inplace:1,door:instOut||[12,36],orig:Object.assign({},look)};document.body.classList.add('cut');openLook('thrift');}",
  "function lookInPlace(kind){kind=kind==='barber'?'barber':'thrift';if(shopv)return;shopv={kind,st:'look',inplace:1,door:instOut||[12,36],orig:Object.assign({},look)};document.body.classList.add('cut');openLook(kind);}")
R("if(keep&&chg)chat('You change into your new outfit.'+(v.paid?' You paid $'+v.paid+'.':' No charge, this time.'));save();return;}",
  "if(keep&&chg)chat((v.kind==='barber'?'Lou finishes up. You look sharp.':'You change into your new outfit.')+(v.paid?' You paid $'+v.paid+'.':' No charge, this time.'));save();k3dPost();return;}")
# the 3D page learns which floor you're on
R("equip:eq3d(),noRoofs:!!SETS.nr,look};",
  "equip:eq3d(),noRoofs:!!SETS.nr,look,fl:scene==='world'?(player.fl||0):0};")
# while the 3D view is open, every change to your look shows on the 3D character straight away
R(" chat('You step into the 3D test as a test character:",
  " if(!k3dLookT)k3dLookT=setInterval(()=>{if(!document.getElementById('k3dw'))return;const j=JSON.stringify(look);if(j!==k3dLookJ){k3dLookJ=j;k3dPost();}},250);\n chat('You step into the 3D test as a test character:")
R("function eq3d(){",
  """/* someone was talked to in the 3D view: run what a left click on them does in the game (dialogue, trade), with no walking */
let k3dLookT=0,k3dLookJ='';
function k3dNpc(d){if(!d||typeof d.t!=='string'||!document.getElementById('k3dw'))return;if(shopv||chap)return;
 try{if(shopOpen)closeShop();dlgClose();}catch(e){}
 if(d.t==='lou'){dialog([{who:'narr',text:'Lou looks up from the chair.'},{who:'you',opts:[['A haircut.',()=>lookInPlace('barber')],['Bobby pins.',()=>openShop('lou')],['Never mind.',()=>{}]]}]);return;}
 const L=scene==='world'?objs:SC.world.objs;
 const o=L.find(p=>p.kind==='p'&&p.type===d.t&&Math.floor(p.x1)===d.x&&Math.floor(p.y1)===d.y)||L.find(p=>p.kind==='p'&&p.type===d.t&&(p.head||p.vendor));
 if(!o){if(typeof d.say==='string')chat(d.say.slice(0,200));return;}
 if(o.vendor&&!o.talkFirst){if(o.vendor==='wen')openSell();else openShop(o.vendor);return;}
 if(o.head&&TREES[o.head]){TREES[o.head](o);return;}
 const ln=o.talk&&o.talk.length?o.talk[Math.floor(Math.random()*o.talk.length)]:null;
 if(!ln){chat(o.ex||o.name);return;}if(o.head)dialog([{who:o.head,text:ln}]);else chat(o.name+': '+ln);}
function eq3d(){""")
R("addEventListener('message',e=>{if(e.data&&typeof e.data.marlowe3dChat==='string'",
  "addEventListener('message',e=>{if(e.data&&e.data.marlowe3dNpc)k3dNpc(e.data.marlowe3dNpc);if(e.data&&typeof e.data.marlowe3dChat==='string'")
open(p, 'w').write(s)
print('patched', p)
