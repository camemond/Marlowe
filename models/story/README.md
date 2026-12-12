# Story characters: approved 3D pieces (12 Dec 2026)

Work from the "Story characters for 3D Marlowe" designs. Nothing here is in the game yet.
Scripts are in `blender/story/`; each folder's HOW.txt says how it was built and when Cam approved it.

- `Marlowe player rigged (story base).blend`: the base body these pieces are built on (skin shoulders, raised leg split).
  It is NOT the game's `models/Marlowe player rigged.blend`, which stays as it was.
- Shirts and bases: fitted_crew_600_v3 (tee), fitted_long_sleeve_600, collared_shirt_600, heavy_body (heavier body variant).
- Approved by Cam: flannel_600 (Manny, Sal, Gus Marsh), quarter_zip_wen (Mr. Wen full-zip), graphic_tee, hoodie (fitted and loose),
  bomber, leather, varsity, puffer, denim.
- hair/<style>/: finished models of every approved cut: buzz, crop (short crop, front thinned), fade (high fade, faded sideburns),
  slick (slicked back v2), spiked (with side spikes), afro, sidepart (side part v3). Each is built on all five head shapes with the
  approved 18:42 face, with and without the full beard, on the default and heavy (_heavy) body, puffer on.
  Names: <style>_<shape>_<beard|nobeard>[_heavy].blend/.glb/.json. Rebuild everything with hair/build_all_approved.sh.

- facial_hair/: all beard and mustache styles (full, goatee with mustache, mustache, mustache and stubble, stubble), default and heavy body. Approved by Cam.
- heads/: build scripts and pictures for the five head shapes (base, oval, rectangle, round, square), all kept as options and approved by Cam as a set.
  The head models themselves are now hair/crop/ (approved face plus approved crop). The older buzz-cut heads with the pre-18:42 face were removed (git history, 3843b3c).

See APPROVALS.md for every piece, its status and when Cam approved it.

Not pushed: the blazer (Cam said no), Ida's unfinished 3D outfit, the first-round character designs (chars.py/story.py; not approved).
