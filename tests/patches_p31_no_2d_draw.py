"""Never draw the 2D town (15 Dec 2026, Cam: "Never draw the 2d town at all and leave is on .200 no patch notes"). Run
after p30, then 3d-test/build.py. Stays 0.200, no PATCHES entry.
Before, the 2D town drew for about a second at load (before the 3D view existed) and as the fallback. Now k3dDraw2D()
is false unless window.K3D_FORCE2D is set (only tests/harness.py sets it: its rule checks click through the 2D picture).
Until the 3D view is up, the canvas shows a dark screen with "Loading Marlowe..." in the middle.
"""
def patch(P, pairs):
    s = open(P, encoding="utf-8", newline="").read()
    for old, new in pairs:
        if "\n" in old and s.count(old) == 0:
            old, new = old.replace("\n", "\r\n"), new.replace("\n", "\r\n")
        n = s.count(old); assert n == 1, (P, n, old[:100]); s = s.replace(old, new)
    open(P, "w", encoding="utf-8", newline="").write(s); print("ok", P)

patch("index.html", [
    ("function k3dDraw2D(){const w=document.getElementById('k3dw');return !w||w.style.visibility==='hidden';}",
     "function k3dDraw2D(){return !!window.K3D_FORCE2D;}   /* p31: the 2D town is never drawn (tests can force it) */"),
    ("for(let i=drops.length-1;i>=0;i--)if((nw-drops[i].t)/1400>1)drops.splice(i,1);}   /* p29: 3D only */",
     "for(let i=drops.length-1;i>=0;i--)if((nw-drops[i].t)/1400>1)drops.splice(i,1);"
     "if(!document.getElementById('k3dw')){ctx.setTransform(DPR,0,0,DPR,0,0);ctx.fillStyle='#d8cfb8';ctx.font='16px Georgia,serif';ctx.textAlign='center';ctx.fillText('Loading Marlowe...',W/2,H/2);ctx.textAlign='left';}}   /* p29: 3D only; p31: loading text until the 3D view is up */"),
])

P = "tests/harness.py"
s = open(P, encoding="utf-8", newline="").read()
old = "if(w){w.remove();document.getElementById('c').style.visibility='';}})()\")"
assert s.count(old) == 1
s = s.replace(old, "window.K3D_FORCE2D=true;if(w){w.remove();document.getElementById('c').style.visibility='';}})()\")")
open(P, "w", encoding="utf-8", newline="").write(s); print("ok", P)
