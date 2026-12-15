"""3D test character kit: work gloves and a hacksaw (the best salvage tool), so Scavenging and Salvage can be tried in
3D now that every object works there (15 Dec 2026, after p16).
Run: py -X utf8 tests/patches_p16b_3d_kit.py index.html"""
import sys

P = sys.argv[1] if len(sys.argv) > 1 else "index.html"
s = open(P, encoding="utf-8").read()
old = "['bearings',300]];"
assert s.count(old) == 1
s = s.replace(old, "['bearings',300],['gloves',1],['hacksaw',1]];")
open(P, "w", encoding="utf-8", newline="").write(s)
print("ok", P)
