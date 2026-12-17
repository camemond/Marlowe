3D inventory icons (17 Dec 2026, Cam: "Let's do the inventory icons"). Step 1: style preview.
- render.html: loads player.glb (copy it next to it, plus a `three` link to the three@0.170.0 package), serve the folder over http
  (python3 -m http.server 8765); window.shot({names, rot:[x,y,z] deg, arms: deg down, side:'L'|'R'}) renders those meshes alone
  at 256 px, transparent, orthographic, on the rig's bind pose (arms lowered for tops and gloves).
- shot.js <list.json> <outdir>: renders a list (s1.json = the 12-item sample). style.py: 256 -> 64 px icons (shown at 32 css px)
  in style A (black edge + drop shadow, OSRS-like), B (no edge, soft shadow) or C (thin dark edge).
Preview: models/preview/icons3d_styles.png.
