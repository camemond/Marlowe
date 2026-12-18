"""p97: a seventh tab at the far right with the chip icon (Cam picked option 2 from models/preview/tabs/chip_options_sheet.png:
small chip, traces out to pink pads; cyan #38e8ff and pink #ff5fc8). Cam: "just let it be a blank tab for now": it opens an empty
panel. Hotkey F7 by default (Settings > Hotkeys).
python3 tests/patches_p97_chip_tab.py"""
import os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
SVG = ('<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
       '<rect x="8" y="8" width="8" height="8" rx="1.2" fill="currentColor" fill-opacity=".3"/><path d="M12 8V4.5M8 12H4.5M16 12h3.5M12 16v3.5M10 8L7 5M14 16l3 3" stroke-width="1.5"/>'
       + ''.join(f'<circle cx="{x}" cy="{y}" r="1.5" fill="#ff5fc8" stroke="#ff5fc8" stroke-width="1"/>' for x, y in ((12, 3.5), (3.5, 12), (20.5, 12), (12, 20.5), (6.3, 4.3), (17.7, 19.7)))
       + '<path d="M10.5 12h3" stroke="#ff5fc8" stroke-width="1.6"/></svg>')
def rep(p, pairs):
    s = open(p, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (p, s.count(a), a[:80]); s = s.replace(a, b)
    open(p, 'w', encoding='utf-8').write(s)
s = open('index.html', encoding='utf-8').read()
i = s.index('<button class="btn" id="nvb"'); j = s.index('</button>', i) + len('</button>')
s = s[:j] + '<button class="btn" id="chipb" aria-pressed="false" aria-label="Chip" title="Chip">' + SVG + '</button>' + s[j:]
open('index.html', 'w', encoding='utf-8').write(s)
rep('index.html', [
 ("#tabs #nvb,#tabs #nvb.on{color:#f2d264}", "#tabs #nvb,#tabs #nvb.on{color:#f2d264}#tabs #chipb,#tabs #chipb.on{color:#38e8ff}"),
 ('<div id="perks" class="tabp" aria-label="Nerve perks">', '<div id="chipt" class="tabp" aria-label="Chip"></div><div id="perks" class="tabp" aria-label="Nerve perks">'),
 ("function setTab(v){tab=v;", "function setTab(v){tab=v;{const ct=document.getElementById('chipt');if(ct){ct.classList.toggle('open',v==='chip');document.getElementById('chipb').classList.toggle('on',v==='chip');}}   /* p97: the chip tab, blank for now */"),
 ("nvBtn.onclick=()=>setTab(tab==='perks'?null:'perks');", "nvBtn.onclick=()=>setTab(tab==='perks'?null:'perks');document.getElementById('chipb').onclick=()=>setTab(tab==='chip'?null:'chip');"),
 ("['perks','Nerve','nvb']],FKD={", "['perks','Nerve','nvb'],['chip','Chip','chipb']],FKD={chip:'F7',"),
])
print('p97 ok')
