"""Kick and slingshot in 3D fights (12 Dec 2026, Cam approved both animations as FINAL and said to add them).
The player glb gets the Kick and Slingshot clips (blender/anims/kick final.py and slingshot final.py, run on
models/Marlowe player animations.blend; blender/export3d.py copies them in). The game's 'pa' event now says which
move you made: 'kick' for the unarmed Kick style, 'sling' for a slingshot or wrist-rocket shot. The page plays Kick
for kicks (Block and the armed styles stay on Punch, per Cam) and Slingshot for slingshot shots (thrown items stay on
Throw); the washer leaves at the slingshot's release frame (27 of 46) and splats wait for the kick's contact.
Run: python3 -I tests/patches_p15_3d_kick_sling.py   then   python3 3d-test/build.py"""
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rep(path,a,b):
    s=open(path,encoding='utf-8').read();assert s.count(a)==1,(path,a[:70],s.count(a));open(path,'w',encoding='utf-8').write(s.replace(a,b))
G=os.path.join(R,'index.html');T=os.path.join(R,'3d-test','template.html')
rep(G,"   ev.push(['pa',npcs.indexOf(n),r?1:0,q?q.col:null]);}K3F.punch=player.punch;}",
      "   const w=equip.weapon&&ITEMS[equip.weapon.id],mv=r?(w&&w.eq&&w.eq.sling?'sling':''):(cKind()==='unarmed'&&cstM===1?'kick':'');\n"
      "   ev.push(['pa',npcs.indexOf(n),r?1:0,q?q.col:null,mv]);}K3F.punch=player.punch;}")
rep(T,"const ACTSEQ={punch:[['Punch',1]],throw:[['Throw',1]],","const ACTSEQ={punch:[['Punch',1]],throw:[['Throw',1]],kick:[['Kick',1]],sling:[['Slingshot',1]],")
rep(T,"""    if(e[0]==='pa'){const f=FT.foes.get(e[1]);ftFaceFoe(f);FT.lastPa.set(e[1],{r:!!e[2],t:now});
      const pj=e[2]&&f?{k:'proj',f,col:e[3]||'#888',t:now+460,d:300}:null;   /* the item leaves the hand at the throw's release frame */
      if(!player.moving&&!player.path.length){doAct(e[2]?'throw':'punch');if(pj)FT.fx.push(pj);}else FT.pend={k:e[2]?'throw':'punch',t:now,pj};}""",
"""    if(e[0]==='pa'){const f=FT.foes.get(e[1]);ftFaceFoe(f);const k=e[4]==='kick'||e[4]==='sling'?e[4]:e[2]?'throw':'punch';FT.lastPa.set(e[1],{r:!!e[2],k,t:now});
      /* the item leaves the hand at the release frame: throw 460 ms, slingshot frame 27 of 46 (1080 ms) */
      const pj=e[2]&&f?{k:'proj',f,col:e[3]||'#888',t:now+(k==='sling'?1080:460),d:k==='sling'?220:300}:null;
      if(!player.moving&&!player.path.length){doAct(k);if(pj)FT.fx.push(pj);}else FT.pend={k,t:now,pj};}""")
rep(T,"d=pa&&now-pa.t<1500?Math.max(d,pa.r?760:250):d;",
      "d=pa&&now-pa.t<1800?Math.max(d,pa.k==='sling'?1300:pa.r?760:pa.k==='kick'?560:250):d;   /* splat at contact: punch, kick (frame 14), throw, slingshot */")
print('ok')
rep(T,"doAct(P.k);if(P.pj){P.pj.t=now+460;FT.fx.push(P.pj);}","doAct(P.k);if(P.pj){P.pj.t=now+(P.k==='sling'?1080:460);FT.fx.push(P.pj);}")
print('ok')
# a swing that comes while you're still stepping in now waits up to 1.5 s for you to arrive (was 0.9 s: a first punch got lost)
rep(T,"if(now-P.t<900&&!FT.dead){doAct(P.k);","if(now-P.t<1500&&!FT.dead){doAct(P.k);")
