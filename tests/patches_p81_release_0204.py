"""0.204 'Underground' (18 Dec 2026, Cam: "i want this all in 1 patch, just all to github now, nothing to live game"). PATCHES gets the 0.204 entry from patch_notes_0.204_draft.md;
BUILD 0.204. index.html only (no 3D page change)."""
def patch(P, pairs):
    s = open(P, encoding="utf-8", newline="").read()
    for old, new in pairs:
        if "\n" in old and s.count(old) == 0:
            old, new = old.replace("\n", "\r\n"), new.replace("\n", "\r\n")
        n = s.count(old); assert n == 1, (P, n, old[:100]); s = s.replace(old, new)
    open(P, "w", encoding="utf-8", newline="").write(s); print("ok", P)
NOTES = []
for l in open("patch_notes_0.204_draft.md", encoding="utf-8").read().split("\n---")[0].splitlines():
    l = l.rstrip("\r")
    if l.startswith("## "): NOTES.append(l)
    elif l.startswith("- "): NOTES.append(l[2:])
assert len(NOTES) == 15, len(NOTES)
js = lambda t: "'" + t.replace("\\", "\\\\").replace("'", "\\'") + "'"
entry = " {v:'0.204',date:'18 December 2026',title:'Underground',notes:[\n" + ",\n".join("  " + js(t) for t in NOTES) + "]},\n"
patch("index.html", [
    ("const PATCHES=[\n {v:'0.203',", "const PATCHES=[\n" + entry + " {v:'0.203',"),
    ("const BUILD='0.203',", "const BUILD='0.204',"),
])
