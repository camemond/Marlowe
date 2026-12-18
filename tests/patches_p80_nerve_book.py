# p80 (18 Dec 2026): the Nerve book gets icons (Cam: "C, add symbols to nerve book. give all nerves an icon that matches
# what their boost does. all should fit without having to scroll. when hovering the icon, text appears that explains the
# boost"). Icons drawn in code by 3d-test/nerve_icons.js (nvDraw; designed by Claude, no reference), style C: the symbol
# alone with a dark outline. The book is a 4-column grid that fits without scrolling; hovering (or holding on a phone)
# an icon shows its name, level, what it does and how fast it uses nerve. The shield above your head uses the same
# drawing (style C, Cam's pick).
import sys
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
def rep(path, pairs):
    p = ROOT + '/' + path; s = open(p, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:80], s.count(a)); s = s.replace(a, b)
    open(p, 'w', encoding='utf-8').write(s)
NV = open(ROOT + '/3d-test/nerve_icons.js', encoding='utf-8').read().replace("if(typeof module!=='undefined')module.exports={nvDraw};\n", '')
# ---- the game: book
p = ROOT + '/index.html'; s = open(p, encoding='utf-8').read()
i = s.index('function renderPerks(){'); j = s.index('perkEl.appendChild(d);}}', i) + len('perkEl.appendChild(d);}}')
old = s[i:j]; assert s.count(old) == 1 and old.endswith('perkEl.appendChild(d);}}'), old[-60:]
new = NV + r'''/* p80: the Nerve book: icons in a grid (no scrolling); hover, or hold on a phone, for what each does */
function nvTip(p){const t=perkEl&&perkEl.querySelector('.pktip');if(!t)return;t.textContent='';
 if(!p){t.className='pktip none';t.textContent='Hover over an icon, or hold it on a phone, to see what it does.';return;}
 const [,nm,lv,ds,ev]=p,b=document.createElement('b'),i=document.createElement('span'),u=document.createElement('span');t.className='pktip';
 b.textContent=nm+' (level '+lv+')';i.textContent=ds;u.className='pku';u.textContent=lvl('nerve')<lv?'Needs Nerve level '+lv+'.':'Uses 1 nerve every '+Math.round(ev*.6)+' seconds while on.';t.append(b,i,u);}
function renderPerks(){if(!perkEl||!perkEl.classList.contains('open'))return;
 if(perkEl.dataset.v!=='2'){perkEl.dataset.v='2';perkEl.textContent='';const h=document.createElement('div');h.className='pkh';perkEl.appendChild(h);
  const g=document.createElement('div');g.className='pkg';perkEl.appendChild(g);
  for(const p of PERKS){const d=document.createElement('div');d.className='pk';d.dataset.id=p[0];d.setAttribute('aria-label',p[1]);
   const c=document.createElement('canvas');c.width=c.height=64;nvDraw(c.getContext('2d'),p[0],64);d.appendChild(c);
   let lp=0,tm=0;d.onpointerenter=e=>{if(e.pointerType==='mouse')nvTip(p);};d.onpointerleave=e=>{if(e.pointerType==='mouse')nvTip(null);};
   d.onpointerdown=e=>{lp=0;if(e.pointerType!=='mouse'){clearTimeout(tm);tm=setTimeout(()=>{lp=1;nvTip(p);},450);}};
   d.onpointerup=d.onpointercancel=()=>clearTimeout(tm);d.oncontextmenu=e=>e.preventDefault();
   d.onclick=()=>{if(lp){lp=0;return;}togglePerk(p[0]);};g.appendChild(d);}
  const t=document.createElement('div');perkEl.appendChild(t);t.className='pktip';nvTip(null);}
 perkEl.querySelector('.pkh').textContent='Nerve '+nv+'/'+lvl('nerve');
 for(const d of perkEl.querySelectorAll('.pk')){const p=PERKS.find(q=>q[0]===d.dataset.id);d.classList.toggle('on',perk(p[0]));d.classList.toggle('lock',lvl('nerve')<p[2]);}}'''
s = s.replace(old, new)
open(p, 'w', encoding='utf-8').write(s)
rep('index.html', [(
 ".pk{background:rgba(0,0,0,.2);border:2px solid transparent;border-radius:4px;padding:4px 6px;margin-bottom:4px;cursor:pointer}.pk.on{border-color:#6fb0ff;background:rgba(47,111,176,.35)}.pk.lock{opacity:.45}.pk b{color:#fff}.pk i{display:block;font-style:normal;font-size:11px;color:#c8bca0}",
 ".pkh{margin-bottom:6px;color:#9fd0ff;font-weight:700}.pkg{display:grid;grid-template-columns:repeat(4,1fr);gap:4px}"
 ".pk{aspect-ratio:1;display:flex;align-items:center;justify-content:center;border:2px solid transparent;border-radius:50%;cursor:pointer;touch-action:manipulation;-webkit-touch-callout:none;user-select:none}"
 ".pk canvas{width:30px;height:30px;pointer-events:none}.pk:hover{background:rgba(255,255,255,.08)}"
 ".pk.on{border-color:#e9d48a;background:radial-gradient(circle,rgba(255,236,170,.42),rgba(255,236,170,.08) 70%)}.pk.lock{opacity:.32}"
 ".pktip{margin-top:8px;padding:5px 6px;background:rgba(0,0,0,.28);border-radius:4px;font-size:11px;line-height:1.35;min-height:62px}.pktip b{display:block;color:#fff;font-size:12px}"
 ".pktip span{display:block;color:#e8dcc0}.pktip .pku{color:#b8ac90;margin-top:2px}.pktip.none{color:#b8ac90}")])
# ---- the 3D page: the shield above your head uses the same drawing, style C
p = ROOT + '/3d-test/template.html'; s = open(p, encoding='utf-8').read()
i = s.index('function ovhDraw(x,kind,style,S){'); j = s.index("const OVH={k:null,style:'A'")
s = s[:i] + NV + s[j:]
open(p, 'w', encoding='utf-8').write(s)
rep('3d-test/template.html', [
 ("const OVH={k:null,style:'A'", "const OVH={k:null,style:'C'"),
 ("ovhDraw(OVH.cv.getContext('2d'),OVH.k,OVH.style,128);", "nvDraw(OVH.cv.getContext('2d'),OVH.k,128);"),
])
print('p80 ok')
