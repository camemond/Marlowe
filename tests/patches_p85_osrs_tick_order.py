"""p85: OSRS tick order in fights (Cam: the "dance" with Innolugu's copies, then picked option B).
Before: each tick the player picked a step from where the enemy WAS, then the enemies stepped toward where the player
WAS, then the player stepped. From a diagonal, both stepped sideways and ended diagonal again, swapped, for ever.
Now, as in OSRS, every NPC goes first (npcTick, innoTick and the rest), then the player: fightTick routes to where the
enemy is now; the player steps; if that step ends the path in reach, the player attacks in the same tick
(fightTick(1): no cooldown tick, no re-route). Auto-retaliate keeps its old one-tick delay (cd 2, since fightTick now
runs after the NPC that hit you in the same tick).
python3 tests/patches_p85_osrs_tick_order.py"""
import os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
def rep(p, pairs):
    s = open(p, encoding='utf-8').read()
    for a, b in pairs:
        n = s.count(a); assert n == 1, (p, n, a[:90]); s = s.replace(a, b)
    open(p, 'w', encoding='utf-8').write(s)
rep('index.html', [
 # fightTick(post): the after-the-step check only attacks; it doesn't count down or re-route
 ("function fightTick(){const a=action,n=a.npc;",
  "/* p85: OSRS order. fightTick() runs after every NPC has moved; fightTick(1) runs after your step and attacks if it brought you in reach. */\nfunction fightTick(post){const a=action,n=a.npc;"),
 ("return;}if(a.cd>0)a.cd--;\n const rng=isRanged()",
  "return;}if(a.cd>0&&!post)a.cd--;\n const rng=isRanged()"),
 (" if(!ok){const p=bfsTo(",
  " if(!ok&&post)return;\n if(!ok){const p=bfsTo("),
 # auto-retaliate: same delay as before (fightTick now runs later in the same tick)
 ("&&!k3dMove)action={type:'fight',npc:n,cd:1};",
  "&&!k3dMove)action={type:'fight',npc:n,cd:2};"),
 # the tick: NPCs first, then the player's fight, then the step, then an attack on arrival
 ("guard(()=>{const f=action&&ACT_TICK[action.type];if(f)f();});\n for(const f of[osrTick,npcTick,perkTick,storyTick,ybTick,fenceTick,campTick,innoTick])guard(f);",
  "guard(()=>{const f=action&&action.type!=='fight'&&ACT_TICK[action.type];if(f)f();});\n for(const f of[osrTick,npcTick,perkTick,storyTick,ybTick,fenceTick,campTick,innoTick])guard(f);\n guard(()=>{if(action&&action.type==='fight')fightTick();});   /* p85: after the NPCs, as in OSRS */"),
 ("const n=player.run?2:1;player.route=[[player.tx+.5,player.ty+.5]];for(let k=0;k<n&&player.path.length;k++){const st=player.path.shift();player.tx=st[0];player.ty=st[1];player.route.push([st[0]+.5,st[1]+.5]);}}",
  "const n=player.run?2:1;player.route=[[player.tx+.5,player.ty+.5]];for(let k=0;k<n&&player.path.length;k++){const st=player.path.shift();player.tx=st[0];player.ty=st[1];player.route.push([st[0]+.5,st[1]+.5]);}\n if(player.route.length>1&&!player.path.length&&action&&action.type==='fight')guard(()=>fightTick(1));}   /* p85: step and hit in one tick */"),
])
print('p85 ok')
