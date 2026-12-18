"""p64b (17 Dec 2026): with the machete in hand the combat tab names the styles as for an OSRS scimitar: Chop (Accurate,
Attack), Slash (Aggressive, Strength), Block (Defensive, Defence). Names only: the same styles, XP and rolls as Pound/Pummel/Block."""
P = 'index.html'; h = open(P, encoding='utf-8').read()
def rep(s, a, b):
    assert s.count(a) == 1, a[:90]; return s.replace(a, b)
h = rep(h, "melee:[['Pound','Accurate','attack'],['Pummel','Aggressive','strength'],['Block','Defensive','defence']],ranged:",
        "melee:[['Pound','Accurate','attack'],['Pummel','Aggressive','strength'],['Block','Defensive','defence']],blade:[['Chop','Accurate','attack'],['Slash','Aggressive','strength'],['Block','Defensive','defence']],ranged:")
h = rep(h, " CSTY[k].forEach(([nm,sty,sk],i)=>{", " CSTY[k==='melee'&&w&&w.id==='machete'?'blade':k].forEach(([nm,sty,sk],i)=>{")
open(P, 'w', encoding='utf-8').write(h); print('p64b ok')
