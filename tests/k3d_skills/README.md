# 3D fishing and Larceny tests (12 Dec 2026)

No browser was available when these were written, so they test the logic, not the picture.
Needs jsdom (`npm i jsdom` in this folder).

- `node game_actions.js ../../index.html`: boots the game in jsdom, opens the 3D test and runs fishing, car / trunk / mailbox / shed picking, a Juniper Court door (lock screen), a lock box search and leaving the house through the game's `k3dAct` (all PASS on 12 Dec).
- `node game_messages.js ../../index.html`: the same through real `marlowe3dDo` / `marlowe3dStop` messages.
- `node dump_state.js ../../index.html state.json` then `node page_logic.js ../../3d-test/template.html ../../3d-test/map.json state.json`: runs the 3D page's fishing and Larceny block (stubbed three.js) against the game's real state: clickable spots and lockables match the game, arrival messages, door blocking, animations chosen, rod / float / pins shown at the right times.
