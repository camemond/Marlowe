"""3D test, 11 Dec 2026 (Cam): the game's own interface over the 3D view, a Remove roofs setting,
equipment shown in 3D, and every 3D item given to the player once (overflow to the bank). No new patch."""
import sys
P = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/marlowe/index.html'
s = open(P).read()
def R(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)

# settings toggle
R("TG=[['Show FPS','fps',false,'Shows the frame rate in the top left corner.']];",
  "TG=[['Show FPS','fps',false,'Shows the frame rate in the top left corner.'],['Remove roofs (3D test)','nr',false,'Takes the roofs off every building you can walk into, in the 3D test.']];")
R("b.onclick=e=>{e.stopPropagation();SETS[k]=!on;setSave();paint();fpsShow();};",
  "b.onclick=e=>{e.stopPropagation();SETS[k]=!on;setSave();paint();fpsShow();k3dPost();};")

# one-time gift of every 3D item, saved as g3d
R("['wg',()=>glovesGiven,v=>glovesGiven=v?1:0],",
  "['wg',()=>glovesGiven,v=>glovesGiven=v?1:0],['g3d',()=>gift3d,v=>gift3d=v?1:0],")

old_open = s[s.index("function open3d(){"):s.index("addEventListener('message',e=>{if(e.data&&e.data.marlowe3d==='leave')")]
new_open = r'''/* 3D test (11 Dec 2026): the 3D view sits under the game's own interface (inventory, skills, bars, chat, settings),
   shows what you wear, and gets the Remove roofs setting. Every 3D item is given once (g3d), extras go to the bank. */
const K3D_ITEMS=['moto','mh_tin','mh_alu','mh_steel','mh_brass','gaiter','padding','pc_tin','pc_alu','pc_steel','pc_brass','cjacket',
 'lg_card','lg_tin','lg_alu','lg_steel','lg_brass','mlg_cargo','mlg_rip','mlg_dk','mlg_pad','lgloves','knuckles','wvest','vest','jacket','mask'];
var gift3d;   /* no initializer: load() may already have set it from the save */
function eq3d(){const o={};for(const k of['head','body','legs','hands','weapon'])o[k]=equip[k]?equip[k].id:null;return o;}
function k3dPost(){const f=document.querySelector('#k3dw iframe');if(f&&f.contentWindow)try{f.contentWindow.postMessage({marlowe3dLook:look,marlowe3dEquip:eq3d(),marlowe3dNoRoofs:!!SETS.nr},'*');}catch(e){}}
function give3d(){if(gift3d)return;let toInv=0,toBank=0;
 for(const id of K3D_ITEMS){if(!ITEMS[id])continue;if(addItem(id,1))toInv++;else{bankAdd(id,1);toBank++;}}
 gift3d=1;renderInv();save();chat('You get every 3D item to try on: '+toInv+' in your pack'+(toBank?', '+toBank+' in the bank':'')+'.');}
function open3d(){
 if(document.getElementById('k3dw'))return;
 give3d();try{save();}catch(e){}
 const init={embedded:true,ui:true,pos:scene==='world'?[Math.floor(player.x),Math.floor(player.y)]:null,fence:(story&&story.fence&&story.fence.st)||0,equip:eq3d(),noRoofs:!!SETS.nr,look};
 const html=new TextDecoder().decode(Uint8Array.from(atob(K3D_B64),c=>c.charCodeAt(0)));
 const w=document.createElement('div');w.id='k3dw';w.style.cssText='position:fixed;inset:0;z-index:0;background:#b4bfc4';
 const f=document.createElement('iframe');f.style.cssText='border:0;width:100%;height:100%;display:block';
 f.srcdoc=html.replace('<head>','<head><script>window.MARLOWE_INIT='+JSON.stringify(init)+'<\/script>');
 f.onload=()=>{try{f.focus();}catch(e){}};
 w.appendChild(f);document.body.insertBefore(w,document.body.firstChild);   /* first in the page: everything of the game's interface draws over it */
 const c2=document.getElementById('c');if(c2)c2.style.visibility='hidden';   /* the 2D world would draw over the 3D view */
 chat('You step into the 3D test of Marlowe. Your inventory, skills and settings work as usual; press Leave to go back.');
}
'''
s = s.replace(old_open, new_open)
R("addEventListener('message',e=>{if(e.data&&e.data.marlowe3d==='leave'){",
  "addEventListener('message',e=>{if(e.data&&typeof e.data.marlowe3dChat==='string'&&document.getElementById('k3dw'))chat(e.data.marlowe3dChat.slice(0,300));if(e.data&&e.data.marlowe3d==='leave'){const c2=document.getElementById('c');if(c2)c2.style.visibility='';")
# equipment changes reach the 3D view
R("function renderGear(){renderCombat();", "function renderGear(){renderCombat();k3dPost();")
open(P, 'w').write(s)
print('ok')
