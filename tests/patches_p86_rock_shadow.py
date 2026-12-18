"""p86: Innolugu's boulder warning shadow shows on every tile (Cam: "boulder shadow doesnt appear under the player").
The cave floor flags sit at .01 + 0-.02 m (sets.js, a random height per tile); the shadow was drawn at .015 m, so on the higher
flags the floor covered it, often on the player's own tile. Now .04 m, above every flag (the hover tile is at .035).
python3 tests/patches_p86_rock_shadow.py, then python3 3d-test/build.py"""
import os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
def rep(p, pairs):
    s = open(p, encoding='utf-8').read()
    for a, b in pairs:
        n = s.count(a); assert n == 1, (p, n, a[:90]); s = s.replace(a, b)
    open(p, 'w', encoding='utf-8').write(s)
rep('3d-test/template.html', [
 ("sh.rotation.x=-Math.PI/2;sh.position.copy(pos);sh.position.y+=.015;sh.renderOrder=2;",
  "sh.rotation.x=-Math.PI/2;sh.position.copy(pos);sh.position.y+=.04;sh.renderOrder=2;   /* p86: above the cave's raised flags (up to .03) */"),
])
print('p86 ok')
