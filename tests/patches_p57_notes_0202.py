"""p57 (17 Dec 2026, Cam): "Just include it all in .202". The 3D wake-up scene (p54) and the pet turtle in 3D with all ten
forms (p55, p56) join the 0.202 notes: PATCHES entry and patch_notes_0.202_draft.md. BUILD stays 0.202.
Kept spoiler-free: the scene is not named or described."""
P = 'index.html'
h = open(P, encoding='utf-8').read()
def rep(s, a, b):
    assert s.count(a) == 1, a[:80]; return s.replace(a, b)
h = rep(h, "  'Some people around town now sit down instead of standing.',\n  '## Loading',",
        "  'Some people around town now sit down instead of standing.',\n"
        "  '## Pets',\n"
        "  'Your pet turtle now follows you around in 3D, looking like whichever form it has taken. Click it to pick it up.',\n"
        "  '## Story',\n"
        "  'One of the story\\'s scenes now plays out in 3D.',\n"
        "  '## Loading',")
open(P, 'w', encoding='utf-8').write(h)
D = 'patch_notes_0.202_draft.md'
d = open(D, encoding='utf-8').read()
d = rep(d, "- Some people around town now sit down instead of standing.\n\n## Loading",
        "- Some people around town now sit down instead of standing.\n\n## Pets\n"
        "- Your pet turtle now follows you around in 3D, looking like whichever form it has taken. Click it to pick it up.\n\n## Story\n"
        "- One of the story's scenes now plays out in 3D.\n\n## Loading")
d = rep(d, "- No storyline people or places.", "- No storyline people or places, and the 3D story scene is not named or described.")
open(D, 'w', encoding='utf-8').write(d); print('p57 ok')
