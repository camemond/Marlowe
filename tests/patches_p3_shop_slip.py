"""Code review batch 3: Manny's copy bug, kitchen slip save, dead check. Run: python3 -I p3_shop_slip.py index.html"""
import sys
P = sys.argv[1]
s = open(P, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (n, old[:120]); s = s.replace(old, new)

# 1. Things players sell to a shop (stock entries with base 0) come back only in the amount sold.
rep("let got=0;for(let i=0;i<k;i++){const pr=",
    "let got=0;for(let i=0;i<k;i++){if(!st.base&&!(st.n>0)){chat(shop.owner+' has no more of those.');break;}const pr=")
rep("removeItem('cash',pr);addItem(st.id,1);got++;}",
    "removeItem('cash',pr);addItem(st.id,1);got++;if(!st.base){st.n--;if(st.n<=0){const j=shop.stock.indexOf(st);if(j>=0)shop.stock.splice(j,1);}}}")
# shop window: player-sold stock shows its real count, the shop's own stock stays ∞
rep("const d=slotEl(st.id,st.n,false);{const q=document.createElement('span');q.className='q';q.textContent='∞';",
    "const d=slotEl(st.id,st.n,false);{const q=document.createElement('span');q.className='q';q.textContent=st.base?'∞':fmt(st.n);if(st.base)")

# 2. The kitchen's half order slip is saved like the other jobs' leftovers
rep(" ['wg',()=>glovesGiven,v=>glovesGiven=v?1:0],",
    " ['wg',()=>glovesGiven,v=>glovesGiven=v?1:0],['ksc',()=>slipCarry,v=>slipCarry=v===1?1:0],")

# 3. dead check: sorting always frees a slot before adding the find
rep("if(freeSlots()>0||true){addItem(f,1);", "{addItem(f,1);")

open(P, 'w', encoding='utf-8').write(s); print('patched')
