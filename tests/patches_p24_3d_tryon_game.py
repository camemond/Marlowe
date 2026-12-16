"""The thrift try-on and Lou's chair play in 3D, with Cam's window A (15 Dec 2026, Cam picked "a": every part on one panel,
style and colour drop-downs, no scrolling). Game side; run after p23: py -X utf8 tests/patches_p24_3d_tryon_game.py, then
3d-test/build.py.
While the 3D view is open, visitShop (the store door, Lou's chair) and lookInPlace (asking Ida or Lou) both go to
k3dTryOn: no 2D scene; shopv {k3:1, inplace:1}; the page gets marlowe3dTryOn {kind, turn} and walks you to the spot;
the window is openLook3 (lookEl with class k3: right side, one row per part: label, style <select>, colour drop-downs
with a grid of squares, the chain and sunglasses as checkboxes; Turn turns you a quarter); closeLook ends it (null).
The 2D game keeps its old window (the little character picture is its only view of you).
"""
def patch(P, pairs):
    s = open(P, encoding="utf-8").read()
    for old, new in pairs:
        n = s.count(old); assert n == 1, (P, n, old[:100]); s = s.replace(old, new)
    open(P, "w", encoding="utf-8", newline="").write(s); print("ok", P)

CSS = r"""#lookw.k3{left:auto;right:12px;bottom:auto;top:50%;transform:translateY(-50%);width:340px;max-height:none}
#lookw.k3 .k3row{display:grid;grid-template-columns:62px 1fr auto auto;gap:6px;align-items:center;padding:5px 0;border-top:1px solid rgba(107,90,58,.45)}
#lookw.k3 select{background:#3a3226;color:#ffb547;border:1px solid #6b5a3a;border-radius:5px;height:30px;font:700 12px Verdana,sans-serif;padding:0 4px;min-width:0;width:100%}
#lookw.k3 .cd{position:relative}#lookw.k3 .cb{display:flex;align-items:center;gap:4px;background:#3a3226;border:1px solid #6b5a3a;border-radius:5px;height:30px;padding:0 6px;cursor:pointer;color:#ffb547;font:700 11px Verdana}
#lookw.k3 .cb i{display:block;width:18px;height:18px;border-radius:4px;border:2px solid #14110d}#lookw.k3 .sm{font-size:10px;color:#bdb19a;text-align:center}
#lookw.k3 .pop{position:absolute;right:0;bottom:34px;background:#2a241c;border:2px solid #c9a24a;border-radius:6px;padding:6px;display:grid;grid-template-columns:repeat(6,22px);gap:5px;z-index:2}
#lookw.k3 .pop b{width:22px;height:22px;border-radius:5px;border:2px solid #14110d;display:block;cursor:pointer}#lookw.k3 .pop b.on{border-color:#ffe27a}
#lookw.k3 .chk{display:flex;gap:14px;padding:6px 0;border-top:1px solid rgba(107,90,58,.45)}#lookw.k3 .chk label{display:flex;gap:5px;align-items:center;color:#e0d4b8;font-weight:700}
#lookw.k3 .k3ft{display:flex;align-items:center;gap:6px;margin-top:8px}#lookw.k3 .k3ft .lnote{flex:1}
@media (max-width:700px){#lookw.k3{top:auto;bottom:8px;transform:none;right:2vw;width:96vw}}
"""

JS = r"""/* 3D try-on and Lou's chair with window A (p24) */
function k3dTryOn(kind){kind=kind==='barber'?'barber':'thrift';if(shopv||chap)return;action=null;interact=null;player.path=[];marker=null;closePanes();if(shopOpen)closeShop();if(useSel!==null)clearUse();dlgClose();
 shopv={kind,st:'look',inplace:1,k3:1,turn:0,door:[player.tx,player.ty],orig:Object.assign({},look)};k3dTryPost();document.body.classList.add('cut');openLook3(kind);}
function k3dTryPost(){const f=document.querySelector('#k3dw iframe');if(!f||!f.contentWindow)return;try{f.contentWindow.postMessage({marlowe3dTryOn:shopv&&shopv.k3?{kind:shopv.kind,turn:shopv.turn}:null},'*');}catch(e){}}
function openLook3(kind){lookPrev=false;lookEl.textContent='';lookEl.classList.add('k3');
 const hd=document.createElement('div');hd.className='lh';const ti=document.createElement('div');ti.className='lt';ti.textContent=kind==='barber'?"Lou's Barbershop":'Calloway Thrift';const su=document.createElement('div');su.className='ls';su.textContent=kind==='barber'?nmd('Lou: Sit still, $N. Tell me what you want.','Lou: Sit still. Tell me what you want.'):nmd('Ida: Racks are in no order, $N. Take your time.','Ida: Racks are in no order. Take your time.');hd.append(ti,su);lookEl.appendChild(hd);
 let popEl=null;const shut=()=>{if(popEl){popEl.remove();popEl=null;}};
 const sel=r=>{const s=document.createElement('select');s.setAttribute('aria-label',r[1]);for(const o of r[3]){const op=document.createElement('option');op.value=o[0];op.textContent=o[1];s.appendChild(op);}s.value=look[r[2]];if(s.value!==look[r[2]])s.value=r[3][0][0];s.onchange=()=>{look[r[2]]=s.value;shut();};return s;};
 const col=r=>{const w=document.createElement('div'),d=document.createElement('div');d.className='cd';const b=document.createElement('div');b.className='cb';b.setAttribute('role','button');b.setAttribute('aria-label',r[1]);const i=document.createElement('i');i.style.background=look[r[2]];b.append(i,document.createTextNode('▾'));d.appendChild(b);
   b.onclick=()=>{const was=popEl&&popEl.parentNode===d;shut();if(was)return;const p=document.createElement('div');p.className='pop';for(const c of r[3]){const s=document.createElement('b');s.style.background=c;s.setAttribute('aria-label',r[1]+' '+c);if(c===look[r[2]])s.classList.add('on');s.onclick=()=>{look[r[2]]=c;i.style.background=c;shut();};p.appendChild(s);}d.appendChild(p);popEl=p;};
   const sm=document.createElement('div');sm.className='sm';sm.textContent=r[1]==='Trim'?'trim':'colour';w.append(d,sm);return w;};
 for(const g of lookRows(kind)){const rs=g[1];
   if(rs[0][0]==='tog'){const c=document.createElement('div');c.className='chk';for(const r of rs){const l=document.createElement('label'),x=document.createElement('input');x.type='checkbox';x.checked=!!look[r[2]];x.onchange=()=>{look[r[2]]=x.checked?1:0;};l.append(x,r[1]);c.appendChild(l);}lookEl.appendChild(c);continue;}
   const row=document.createElement('div');row.className='k3row';const lab=document.createElement('div');lab.className='ll';lab.textContent=g[0];row.appendChild(lab);
   const cy=rs.find(r=>r[0]==='cyc'),cs=rs.filter(r=>r[0]==='col');row.appendChild(cy?sel(cy):document.createElement('span'));row.appendChild(cs[0]?col(cs[0]):document.createElement('span'));row.appendChild(cs[1]?col(cs[1]):document.createElement('span'));lookEl.appendChild(row);}
 const ft=document.createElement('div');ft.className='k3ft';const nt=document.createElement('div');nt.className='lnote';nt.id='lnote';nt.textContent=lookFree[kind]?'Your first '+(kind==='barber'?'cut':'outfit')+' here is free.':(kind==='barber'?'A cut costs $':'A new outfit costs $')+LOOKP[kind]+'. You only pay if you change something.';
 const tn=document.createElement('button'),cn=document.createElement('button'),dn=document.createElement('button');tn.className=cn.className='lb';dn.className='lb on';tn.textContent='Turn ⟳';cn.textContent='Cancel';dn.textContent='Done';
 tn.onclick=()=>{if(shopv){shopv.turn=(shopv.turn+1)%4;k3dTryPost();}};cn.onclick=()=>{shut();closeLook(false);};dn.onclick=()=>{shut();closeLook(true);};ft.append(nt,tn,cn,dn);lookEl.appendChild(ft);lookEl.classList.add('open');}
"""

patch("index.html", [
    ("#lookw.open{display:block}", "#lookw.open{display:block}\n" + CSS),
    ("function lookInPlace(kind){kind=kind==='barber'?'barber':'thrift';if(shopv)return;",
     JS + "function lookInPlace(kind){if(document.getElementById('k3dw')){k3dTryOn(kind);return;}kind=kind==='barber'?'barber':'thrift';if(shopv)return;"),
    ("function visitShop(kind,o){if(chap||shopv)return;",
     "function visitShop(kind,o){if(document.getElementById('k3dw')){k3dTryOn(kind);return;}if(chap||shopv)return;"),
    ("function openLook(kind,preview){lookPrev=!!preview;lookEl.textContent='';",
     "function openLook(kind,preview){lookPrev=!!preview;lookEl.textContent='';lookEl.classList.remove('k3');"),
    ("if(shopv.inplace){const v=shopv;lookEl.classList.remove('open');",
     "if(shopv.inplace){const v=shopv;lookEl.classList.remove('open');if(v.k3){shopv=null;k3dTryPost();}"),
    ("function deeGreet(entry){if(rtsDeliver('dee')||threadStory())return;", "function deeGreet(entry){if(entry&&shopv)return;   /* not in the middle of a try-on (p24) */if(rtsDeliver('dee')||threadStory())return;"),
    ("(scene!=='world'||!!cine||!!chap||!!csit||!!shopv);",
     "(scene!=='world'||!!cine||!!chap||!!csit||(!!shopv&&!shopv.k3));"),
])

# page: after the try-on you stay where you were put (upstairs beside Lou's chair, or in the store aisle)
patch("3d-test/template.html", [
    ("if(LK.sit){doing=null;play('Relaxed');}LK.sit=0;player.fl=LK.fl0;f2Vis&&f2Vis();}return;}",
     "if(LK.sit){doing=null;play('Relaxed');}const b=LK.d&&LK.d.kind==='barber';player.fl=b?1:0;player.x=b?14:15;player.y=36;LK.sit=0;placePlayer();}return;}"),
])
