"""0.203 'Level 40' (17 Dec 2026, Cam: "Approve and release"). PATCHES gets the 0.203 entry from patch_notes_0.203_draft.md;
BUILD 0.203. index.html only (no 3D page change)."""
def patch(P, pairs):
    s = open(P, encoding="utf-8", newline="").read()
    for old, new in pairs:
        if "\n" in old and s.count(old) == 0:
            old, new = old.replace("\n", "\r\n"), new.replace("\n", "\r\n")
        n = s.count(old); assert n == 1, (P, n, old[:100]); s = s.replace(old, new)
    open(P, "w", encoding="utf-8", newline="").write(s); print("ok", P)
NOTES = []
for l in open("patch_notes_0.203_draft.md", encoding="utf-8").read().split("\n---")[0].splitlines():
    l = l.rstrip("\r")
    if l.startswith("## "): NOTES.append(l)
    elif l.startswith("- "): NOTES.append(l[2:])
assert len(NOTES) == 18, len(NOTES)
js = lambda t: "'" + t.replace("\\", "\\\\").replace("'", "\\'") + "'"
entry = " {v:'0.203',date:'17 December 2026',title:'Level 40',notes:[\n" + ",\n".join("  " + js(t) for t in NOTES) + "]},\n"
patch("index.html", [
    ("const PATCHES=[\n {v:'0.202',", "const PATCHES=[\n" + entry + " {v:'0.202',"),
    ("const BUILD='0.202',", "const BUILD='0.203',"),
])
