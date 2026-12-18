"""p81b (18 Dec 2026, Cam: "I dont want to add the patch notes yet. just put everything to the live game for now, no patch"):
takes the 0.204 entry back out of PATCHES and puts BUILD back to 0.203 (undoes p81's index.html change; the draft notes stay
in patch_notes_0.204_draft.md for later)."""
s = open("index.html", encoding="utf-8", newline="").read()
i = s.index(" {v:'0.204',"); j = s.index(" {v:'0.203',", i)
assert s.count(" {v:'0.204',") == 1 and s[i:j].endswith("]},\n"), s[j-20:j]
s = s[:i] + s[j:]
assert s.count("const BUILD='0.204',") == 1; s = s.replace("const BUILD='0.204',", "const BUILD='0.203',")
open("index.html", "w", encoding="utf-8", newline="").write(s); print("ok")
