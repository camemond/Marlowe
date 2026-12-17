"""0.201 'A livelier Marlowe' (17 Dec 2026, Cam: "Notes and title are good. Send to live game").
PATCHES gets the 0.201 entry (from patch_notes_0.201_draft.md); BUILD 0.201. index.html only (no 3D page change)."""
def patch(P, pairs):
    s = open(P, encoding="utf-8", newline="").read()
    for old, new in pairs:
        if "\n" in old and s.count(old) == 0:
            old, new = old.replace("\n", "\r\n"), new.replace("\n", "\r\n")
        n = s.count(old); assert n == 1, (P, n, old[:100]); s = s.replace(old, new)
    open(P, "w", encoding="utf-8", newline="").write(s); print("ok", P)

NOTES = []
sec = False
for l in open("patch_notes_0.201_draft.md", encoding="utf-8").read().split("\n---")[0].splitlines():
    if l.startswith("## "): NOTES.append(l)
    elif l.startswith("- "): NOTES.append(l[2:])
assert len(NOTES) == 23, len(NOTES)
js = lambda t: "'" + t.replace("\\", "\\\\").replace("'", "\\'") + "'"
entry = " {v:'0.201',date:'17 December 2026',title:'A livelier Marlowe',notes:[\n" + ",\n".join("  " + js(t) for t in NOTES) + "]},\n"
patch("index.html", [
    ("const PATCHES=[\n {v:'0.200',", "const PATCHES=[\n" + entry + " {v:'0.200',"),
    ("const BUILD='0.200',", "const BUILD='0.201',"),
])
