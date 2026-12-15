"""Syntax check: pull the largest <script> block out of a game file and run node --check on it (CLAUDE.md, release step 2).
Run: py -X utf8 tests/check_syntax.py index.html"""
import re, subprocess, sys, tempfile, os

t = open(sys.argv[1] if len(sys.argv) > 1 else "index.html", encoding="utf-8").read()
blocks = [m.group(1) for m in re.finditer(r"<script>(.*?)</script>\s*(?=<|$)", t, re.S)]
big = max(blocks, key=len)
fd, p = tempfile.mkstemp(suffix=".js"); os.close(fd)
open(p, "w", encoding="utf-8").write(big)
r = subprocess.run(["node", "--check", p], capture_output=True, text=True)
os.remove(p)
print("script", len(big), "chars:", "OK" if r.returncode == 0 else r.stderr[:2000])
sys.exit(r.returncode)
