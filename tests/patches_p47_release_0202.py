"""0.202 'Point and use' (17 Dec 2026, Cam: "LETS JUST DO .202 now. do not include any information that could
potentially be abused in the patch notes"). PATCHES gets the 0.202 entry (from patch_notes_0.202_draft.md); BUILD 0.202."""
def patch(P, pairs):
    s = open(P, encoding="utf-8", newline="").read()
    for old, new in pairs:
        n = s.count(old); assert n == 1, (P, n, old[:100]); s = s.replace(old, new)
    open(P, "w", encoding="utf-8", newline="").write(s); print("ok", P)
NOTES = []
for l in open("patch_notes_0.202_draft.md", encoding="utf-8").read().split("\n---")[0].splitlines():
    if l.startswith("## "): NOTES.append(l)
    elif l.startswith("- "): NOTES.append(l[2:])
assert len(NOTES) in (12, 14), len(NOTES)   # 14 after p49 added the Nerve note
js = lambda t: "'" + t.replace("\\", "\\\\").replace("'", "\\'") + "'"
entry = " {v:'0.202',date:'17 December 2026',title:'Point and use',notes:[\n" + ",\n".join("  " + js(t) for t in NOTES) + "]},\n"
patch("index.html", [
    ("const PATCHES=[\n {v:'0.201',", "const PATCHES=[\n" + entry + " {v:'0.201',"),
    ("const BUILD='0.201',", "const BUILD='0.202',"),
])
