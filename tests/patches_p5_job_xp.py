"""Code review batch 5: job XP after the timing fix (Cam: morgue a touch slower than the other jobs,
graves faster than burying remains but slower than the morgue). Run: python3 -I p5_job_xp.py index.html
Measured with tests/rates.js (walking, no running): other jobs 18.0k-21.3k XP/h; morgue at 35+10 = 19.3k, so 31+9 = about 17.1k;
graves stay 40 XP (about 6.9k/h); burying remains is about 3k/h at best."""
import sys
P = sys.argv[1]
s = open(P, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (n, old[:120]); s = s.replace(old, new)
rep("removeItem('body',1);addItem('urn',1);addXp('nerve',35);", "removeItem('body',1);addItem('urn',1);addXp('nerve',31);")
rep("removeItem('urn',1);addXp('nerve',10);cremDone++;", "removeItem('urn',1);addXp('nerve',9);cremDone++;")
rep("then shelve the urn. 45 Nerve XP each.", "then shelve the urn. 40 Nerve XP each.")
open(P, 'w', encoding='utf-8').write(s); print('patched')
