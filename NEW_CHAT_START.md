# Marlowe: start here (handoff, 11 Dec 2026, 1:15 pm ET)

Read `CLAUDE.md` (standing rules, code map, release workflow, everything built so far) and `3D_HANDOFF.md` (3D plan, Cam's 3D art rules, design docs). Both are in the repo `camemond/Marlowe` (the repo moved there; the old URL redirects).

## 15 Dec 2026
Latest work: five long hair cuts as previews in the 3D viewer, waiting on Cam's picks (CLAUDE.md, "Long hair, five cuts"). The notes below are from 11 Dec; CLAUDE.md is current.

## Setup in a new session
1. Attach and clone `camemond/Marlowe` to `/home/claude/marlowe` (scripts use that path).
2. Blender: `pip install bpy --break-system-packages` (headless, scripts only). Scripts in `blender/`, models in `models/`.
3. 3D test page: three.js 0.170 from a local `npm pack three@0.170.0` unpacked to `/tmp/three/package` (the CDN is blocked; tests route jsDelivr there).
4. Rebuild the 3D page after model changes: `cd models && python3 -I ../blender/export3d.py ../3d-test/player.glb`, then `cd ../3d-test && python3 build.py`. Test: `python3 -I tests/k3d_test.py`.

## Where things stand
- BUILD is 0.133 (released). All 3D work since is "no patch": it rides in `index.html` as the embedded 3D test page.
- **Ida's tops in 3D:** batch 1 (tee, tank, flannel) and batch 2 (hoodie with hood, bomber, leather) are pushed. Batch 3 (track, varsity, puffer) was committed as f51e778; check `git log` to see whether it reached GitHub. If not, it needs rebuilding from the notes in CLAUDE.md.
- Previews for every batch are on the sketch board (https://claude.ai/artifact/WpUQnvb3BJb3DieKjKp87q). Cam hasn't commented on batch 3 yet.
- Open question for Cam: the new jackets run 350-900 tris over the base sweatshirt (puffer 1,350 vs 570), so a dressed character is 1,900-2,350 tris against his ~1,500 rule.

## Next
1. Denim jacket, blazer, field jacket (the rest of Ida's tops; build each from the base sweatshirt, use the 2D drawing in index.html `drawAvatar` as inspiration only).
2. Then pants, shoes, hats, chain, shades.
3. Each batch: front / three-quarter / back previews (script pattern: Playwright on `3d-test/kwik3d.html`, `window.__k3d.setLook(...)`, `__dbg.cam`), upload to the sketch board, send the sheet, commit locally, push only when Cam says.

## Cam's rules that bite most often
- Start every reply with "Cam".
- No push / artifact publish / release file until Cam says so.
- Show previews before adding any new visual.
- Walk and Jog animations are final. Never use ctx.filter for anything Cam sees (Safari).
- Never reset his save (`marlowe-save-0.22`).
