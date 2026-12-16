"""3D only (15 Dec 2026, Cam: "Push and then 3d only", "work on removing 2d where we can"). Run after p28, then
3d-test/build.py.
- The game always opens the 3D view after loading (SETS.v2d is ignored); Settings' 'Switch view (2D / 3D)' button and
  the 3D view's '2D view' button are gone.
- The hidden 2D picture is no longer drawn while the 3D view shows (frameBody skips the ground, buildings, props,
  people, night, splats and bars: k3dDraw2D()). The game's rules, camera values, timers and the minimap still run, and
  the hit/projectile/drop lists are still aged out. The 2D view still draws as the safety net while the game's fallback
  shows it (k3dw hidden): nothing reachable in normal play does that any more (churches, forge, cave, cutscenes and
  the thrift/barber try-on are all in 3D).
"""
def patch(P, pairs):
    s = open(P, encoding="utf-8", newline="").read()
    for old, new in pairs:
        if "\n" in old and s.count(old) == 0:   # the game file has CRLF line endings in places
            old, new = old.replace("\n", "\r\n"), new.replace("\n", "\r\n")
        n = s.count(old); assert n == 1, (P, n, old[:100]); s = s.replace(old, new)
    open(P, "w", encoding="utf-8", newline="").write(s); print("ok", P)

patch("index.html", [
    # always 3D
    ("setTimeout(()=>{if(!SETS.v2d&&!document.getElementById('k3dw'))try{open3d();}",
     "setTimeout(()=>{if(!document.getElementById('k3dw'))try{open3d();}"),
    ("if(SETS.v2d!==undefined)chat('You are in the 3D view. Settings has the switch back to 2D.');SETS.v2d=0;setSave();", ""),
    ('<button class="btn" id="set3d" style="width:100%;margin-bottom:6px">Switch view (2D / 3D)</button>', ""),
    ("sw.querySelector('#set3d').onclick=e=>{e.stopPropagation();sw.style.display='none';k3dToggle();};", ""),
    # don't draw the 2D world behind the 3D view
    ("ctx.setTransform(DPR*zoom,0,0,DPR*zoom,DPR*(W/2-camX*zoom),DPR*(H/2-camY*zoom));\n const bx0=",
     "ctx.setTransform(DPR*zoom,0,0,DPR*zoom,DPR*(W/2-camX*zoom),DPR*(H/2-camY*zoom));\n"
     " const sk2=!k3dDraw2D();if(sk2){pick=[];if(marker&&!player.path.length&&!interact&&(now-marker.t)>300)marker=null;const nw=performance.now();for(let i=hits.length-1;i>=0;i--)if(nw-hits[i].t>1000)hits.splice(i,1);for(let i=projs.length-1;i>=0;i--)if((nw-projs[i].t)/300>1)projs.splice(i,1);for(let i=drops.length-1;i>=0;i--)if((nw-drops[i].t)/1400>1)drops.splice(i,1);}   /* p29: 3D only */\n"
     " if(!sk2){const bx0="),
    (" ctx.setTransform(DPR,0,0,DPR,0,0);ctx.fillStyle='rgba(255,170,90,.05)';ctx.fillRect(0,0,W,H);\n",
     " ctx.setTransform(DPR,0,0,DPR,0,0);ctx.fillStyle='rgba(255,170,90,.05)';ctx.fillRect(0,0,W,H);}\n"),
    ("function k3dToggle(){",
     "/* p29: draw the 2D world only when the 3D view isn't showing (it is only the fallback now) */\n"
     "function k3dDraw2D(){const w=document.getElementById('k3dw');return !w||w.style.visibility==='hidden';}\n"
     "function k3dToggle(){"),
])

patch("3d-test/template.html", [
    ("if(INIT.embedded){leaveB.style.display='';leaveB.onclick=leave;}", "if(INIT.embedded){}   /* p29: 3D only, no 2D view button */"),
])
