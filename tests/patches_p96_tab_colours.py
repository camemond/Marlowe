"""p96: tab icons in their own colours (Cam picked A from models/preview/tabs/tab_colours_sheet.png): Combat red, Skills green,
Story blue, Bag brown, Gear steel, Nerve gold. The open tab keeps its colour (the button background shows it is open).
python3 tests/patches_p96_tab_colours.py"""
import os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
p = 'index.html'; s = open(p, encoding='utf-8').read()
a = "#tabs .btn svg{filter:drop-shadow(1px 1px 0 #000)}"
assert s.count(a) == 1
s = s.replace(a, a + "#tabs #cbb,#tabs #cbb.on{color:#e5483a}#tabs #skb,#tabs #skb.on{color:#5cc84a}#tabs #stb,#tabs #stb.on{color:#5aa2ec}#tabs #bag,#tabs #bag.on{color:#c98d4e}#tabs #gearb,#tabs #gearb.on{color:#b4c0c8}#tabs #nvb,#tabs #nvb.on{color:#f2d264}")
open(p, 'w', encoding='utf-8').write(s); print('p96 ok')
