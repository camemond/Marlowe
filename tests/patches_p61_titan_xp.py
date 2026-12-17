"""p61 (17 Dec 2026, Cam: "Yes, 125 XP"): titanium scrap gives 125 Salvage XP a piece, like OSRS runite ore."""
P = 'index.html'; h = open(P, encoding='utf-8').read()
a = "titan:{skill:'salvage',lvl:40,xp:80,"
assert h.count(a) == 1
h = h.replace(a, "titan:{skill:'salvage',lvl:40,xp:125,")
open(P, 'w', encoding='utf-8').write(h); print('p61 ok')
