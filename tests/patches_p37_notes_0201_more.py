"""0.201 patch notes: add what went in after 0.201 was first released (17 Dec 2026, Cam: "Make patch notes for everything and
include in .201"). BUILD stays 0.201.
  python3 tests/patches_p37_notes_0201_more.py index.html"""
import sys
def rep(s, a, b):
    assert s.count(a) == 1, (s.count(a), a[:90]); return s.replace(a, b)
f = sys.argv[1]; s = open(f).read()
s = rep(s, "  'Parked cars and wrecks are now full size.',\n  '## Tools and jobs',",
"""  'Main Street and the street through the middle of town are wider, and the lane beside the Kwik Stop is twice as wide.',
  'Cars and wrecks are sized to fit the streets, and parked cars sit properly in their spaces.',
  'The parking lot behind the Kwik Stop is bigger, and the back lot behind the Lucky Pawn has painted spaces.',
  '## Getting around',
  'The minimap and compass turn with the camera and follow you smoothly as you walk.',
  '## Loading',
  'The game loads faster. After your first visit, the 3D world is kept on your device, so it opens much sooner.',
  'The town appears first, and its people and animals join a moment later.',
  '## Tools and jobs',""")
open(f, 'w').write(s); print('ok')
