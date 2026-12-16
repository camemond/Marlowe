"""Gus Marsh in the 3D world (15 Dec 2026). Run after p26, then 3d-test/build.py.
3d-test/extract.py no longer skips his props (augie: in 18 Juniper Court at (86,19), shown at The Hole in the Fence st 14;
augiew: at the wall (117,79), shown from st 15), so map.json has them; the game's applyStoryVis already sends their
hide flags to 3D (K3SV, p22), so he shows exactly when the 2D game shows him. Both wear his look (LOOKS.augie, p26).
"""
def patch(P, pairs):
    s = open(P, encoding="utf-8").read()
    for old, new in pairs:
        n = s.count(old); assert n == 1, (P, n, old[:100]); s = s.replace(old, new)
    open(P, "w", encoding="utf-8", newline="").write(s); print("ok", P)

patch("3d-test/template.html", [
    ("};\nconst NPCS=[];\n", "};\nLOOKS.augiew=LOOKS.augie;   /* Gus Marsh at the wall (p27) */\nconst NPCS=[];\n"),
])

# the test character's finished storylines place the story people (Gus at the wall, Ray, Ruth...) in 2D and 3D
patch("index.html", [("for(const k in STFIN)if(story[k])story[k].st=STFIN[k];\r\n k3dKit();",
  "for(const k in STFIN)if(story[k])story[k].st=STFIN[k];try{applyStoryVis();}catch(e){}   /* story people as the finished stories place them (p27) */\r\n k3dKit();")])
