"""0.200 'Marlowe in 3D' (15 Dec 2026, Cam: "Do .200", "Rename to Remove Roofs", "notes are good to put in game",
"Dont mention 3d test in patch notes"). Run after p29, then 3d-test/build.py.
PATCHES gets the 0.200 entry (from patch_notes_0.200_draft.md, without the 3D test line); BUILD 0.200; the Settings
toggle is 'Remove roofs'. The 3D page's own title still says 3D test but is never shown in the game (INIT.ui hides it).
"""
def patch(P, pairs):
    s = open(P, encoding="utf-8", newline="").read()
    for old, new in pairs:
        if "\n" in old and s.count(old) == 0:
            old, new = old.replace("\n", "\r\n"), new.replace("\n", "\r\n")
        n = s.count(old); assert n == 1, (P, n, old[:100]); s = s.replace(old, new)
    open(P, "w", encoding="utf-8", newline="").write(s); print("ok", P)

NOTES = [
    '## Marlowe is now 3D',
    'The whole game is now in 3D: the town, Marlowe Park and Old Sable Road.',
    'Your character, levels, items, cash and storylines carry over. Nothing is reset.',
    'The 2D view is gone.',
    'The first time you load the game it takes a little longer while the 3D world downloads.',
    '## Your character',
    'You have a new 3D body and face. Your haircut, facial hair and colours come from your look.',
    'Every piece of clothing and every hat in the thrift store was remade for 3D.',
    "Trying on clothes at Ida's and getting a haircut at Lou's now happen in 3D. You can turn around to see the back.",
    "New at Lou's: Long swept back and Ponytail. Long hair, the man bun and dreads were remade.",
    "New at Ida's: the Collared shirt.",
    'Everything you wear shows on your character: armor, helmets, Marksmanship gear, gloves and hand wraps.',
    'Weapons, tools and thrown items show in your hands.',
    '## Moving around',
    'Left click to walk or to use what you click. Right click (or long press on a phone) opens the options menu.',
    'Turn the camera by dragging with the middle mouse button or with the arrow keys. Scroll or pinch to zoom.',
    'The Run button, minimap and world map all work as before.',
    'You can walk into the shops, and up the stairs in the Calloway to Lou\'s.',
    '## Skills, jobs and fights',
    'Fishing, lockpicking, welding, cooking, sewing and salvage each have their own animation. So do digging graves, searching, picking things up and the other job steps.',
    'Fights are in 3D. You can punch, kick, block, swing a bat, pipe or rebar, throw items and use a slingshot. Hit splats and health bars show over everyone.',
    "The town's enemies and Marlowe Park's animals each have their own 3D look and animations.",
    '## People and places',
    'The people of Marlowe have new 3D looks with their own outfits.',
    "The churches, Mr. Wen's basement and the story scenes play in 3D, with the same camera moves as before.",
    '## Settings',
    '"Remove roofs" hides the roofs of buildings you can walk into.',
]
js = lambda t: "'" + t.replace("\\", "\\\\").replace("'", "\\'") + "'"
entry = " {v:'0.200',date:'15 December 2026',title:'Marlowe in 3D',notes:[\n" + ",\n".join("  " + js(t) for t in NOTES) + "]},\n"

patch("index.html", [
    ("const PATCHES=[\n {v:'0.133',", "const PATCHES=[\n" + entry + " {v:'0.133',"),
    ("const BUILD='0.133',", "const BUILD='0.200',"),
    ("['Remove roofs (3D test)','nr',false,'Takes the roofs off every building you can walk into, in the 3D test.']",
     "['Remove roofs','nr',false,'Takes the roofs off every building you can walk into.']"),
])
