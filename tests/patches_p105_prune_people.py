"""p105 (18 Dec 2026, Cam: "next fps fix"): FPS fix 4. Every person in 3D is a full copy of the player model: 727 parts
(593 pieces, every outfit, hair and hat), of which only a dozen are worn. three.js updates the position of every part each frame
whether shown or not: half the frame on this PC, 10.9 of 20.7 ms with Chrome's processor slowed 4x (tests/town_perf_probe.py
PERF_HIDDEN, PERF_CPU). npcPrune takes the hidden parts that hold no bones out of a person once dressed (shared geometry and
materials are not disposed). Only for people never re-dressed: town NPCs, story-room people (CH.npc, Ruth) and story actors
(STY.act). Not the player, the talking face, the wake-up person or Innolugu (they change pieces after dressing)."""
import sys
P = sys.argv[1] if len(sys.argv) > 1 else '3d-test/template.html'
s = open(P, encoding='utf8').read()
def rep(a, b):
    global s; assert s.count(a) == 1, a; s = s.replace(a, b)
rep("function npcDress(n,L){", """const PRUNE={n:0,cmp:k=>{const v=n=>{const r=[];n.traverseVisible(o=>{if(o.isMesh)r.push(o.name+'|'+(o.parent&&o.parent.name));});return r.sort().join(',');};const a=v(npcDress(npcBase(),LOOKS[k])),m=PRUNE.n,b=npcPrune(npcDress(npcBase(),LOOKS[k]));PRUNE.n=m;let c=0;b.traverse(()=>c++);return {same:a===v(b),shown:a.split(',').length,left:c};}};window.__k3dprune=PRUNE;   /* p105: hidden spare parts out of people who are never re-dressed */
function npcPrune(n){const walk=o=>{for(const c of [...o.children]){if(!c.visible){let b=false;c.traverse(q=>{if(q.isBone)b=true;});if(!b){o.remove(c);PRUNE.n++;continue;}}walk(c);}};walk(n);return n;}
function npcDress(n,L){""")
rep("for(const p of NPCS){const L=LOOKS[p.t];const n=npcDress(npcBase(),L);", "for(const p of NPCS){const L=LOOKS[p.t];const n=npcPrune(npcDress(npcBase(),L));")
rep("n=CH.npc[k]=npcDress(c0,LOOKS[k]);", "n=CH.npc[k]=npcPrune(npcDress(c0,LOOKS[k]));")
rep("if(!CH.ruth){const n=npcDress(npcBase(),LOOKS.ruth);", "if(!CH.ruth){const n=npcPrune(npcDress(npcBase(),LOOKS.ruth));")
rep("if(!A){const c0=npcBase();delete c0.userData.armB;const n=npcDress(c0,LOOKS[k]);", "if(!A){const c0=npcBase();delete c0.userData.armB;const n=npcPrune(npcDress(c0,LOOKS[k]));")
open(P, 'w', encoding='utf8').write(s); print('p105 applied')
