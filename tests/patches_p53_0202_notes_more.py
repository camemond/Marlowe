"""p53 (17 Dec 2026, Cam): "push and go live, just cram it into .202 again and revise the change logs".
The talking face (p52), plus the world map's wide streets (p50) and people sitting (p51), which went live after the notes
were written, join 0.202: notes added to the 0.202 PATCHES entry and patch_notes_0.202_draft.md. BUILD stays 0.202.
Kept spoiler-free: no storyline names."""
P = 'index.html'
h = open(P, encoding='utf-8').read()
def rep(s, a, b):
    assert s.count(a) == 1, a[:80]; return s.replace(a, b)
h = rep(h, "  'Clicking somewhere to walk now closes the conversation you are in.',\n  '## Nerve',",
        "  'Clicking somewhere to walk now closes the conversation you are in.',\n"
        "  '## Conversations',\n"
        "  'The person you are talking to now appears in 3D in the conversation box. They talk as their words appear, blink, and nod along. This includes your own character.',\n"
        "  '## Nerve',")
h = rep(h, "  'Lighting is now a switch in Settings instead of a button on the screen.',\n  '## Loading',",
        "  'Lighting is now a switch in Settings instead of a button on the screen.',\n"
        "  '## Map',\n"
        "  'The world map now shows the wider streets of the 3D town, so it matches what you see.',\n"
        "  '## Around town',\n"
        "  'Some people around town now sit down instead of standing.',\n"
        "  '## Loading',")
open(P, 'w', encoding='utf-8').write(h)
D = 'patch_notes_0.202_draft.md'
d = open(D, encoding='utf-8').read()
d = rep(d, "- Clicking somewhere to walk now closes the conversation you are in.\n\n## Nerve",
        "- Clicking somewhere to walk now closes the conversation you are in.\n\n## Conversations\n"
        "- The person you are talking to now appears in 3D in the conversation box. They talk as their words appear, blink, and nod along. This includes your own character.\n\n## Nerve")
d = rep(d, "- Lighting is now a switch in Settings instead of a button on the screen.\n\n## Loading",
        "- Lighting is now a switch in Settings instead of a button on the screen.\n\n## Map\n"
        "- The world map now shows the wider streets of the 3D town, so it matches what you see.\n\n## Around town\n"
        "- Some people around town now sit down instead of standing.\n\n## Loading")
open(D, 'w', encoding='utf-8').write(d); print('p53 ok')
