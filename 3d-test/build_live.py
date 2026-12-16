"""Builds the live (artifact) copy of the game in pieces (15 Dec 2026). The host serves at most 32 MiB a file, and since
the 3D game is embedded, index.html is about 57 MB. This writes <out>/index.html with the 3D page taken out
(K3D_B64 empty) and the 3D page itself as plain text in parts <out>/k3d_1.txt, k3d_2.txt... (each under 24 MB),
which the game fetches beside itself when it loads, then opens the 3D view. The GitHub index.html stays one file.
Run: py -X utf8 3d-test/build_live.py index.html <out dir>
"""
import base64, os, re, sys
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
s = open(src, encoding="utf-8", newline="").read()
m = re.findall(r'const K3D_B64="([A-Za-z0-9+/=]*)";', s)
assert len(m) == 1
html = base64.b64decode(m[0]).decode("utf-8")
PART = 22_000_000
parts = [html[i:i + PART] for i in range(0, len(html), PART)]
for f in os.listdir(out):
    if re.fullmatch(r"k3d_\d+\.txt", f): os.remove(os.path.join(out, f))
for i, p in enumerate(parts, 1):
    open(os.path.join(out, f"k3d_{i}.txt"), "w", encoding="utf-8", newline="").write(p)
names = [f"k3d_{i}.txt" for i in range(1, len(parts) + 1)]
s = re.sub(r'const K3D_B64="[A-Za-z0-9+/=]*";', 'const K3D_B64="";', s)

def rep(old, new):
    global s
    assert s.count(old) == 1, old[:80]; s = s.replace(old, new)

# the 3D page comes from the parts, fetched once at load
rep("const html=new TextDecoder().decode(Uint8Array.from(atob(K3D_B64),c=>c.charCodeAt(0)));",
    "if(!window.K3D_HTML){window.K3D_WANT=1;return;}const html=window.K3D_HTML;")
rep("setTimeout(()=>{if(!document.getElementById('k3dw'))try{open3d();}",
    "window.K3D_HTML=null;window.K3D_WANT=1;chat('Loading the 3D world...');"
    "Promise.all(" + repr(names) + ".map(u=>fetch(u).then(r=>{if(!r.ok)throw new Error(u+' '+r.status);return r.text();})))"
    ".then(a=>{window.K3D_HTML=a.join('');if(window.K3D_WANT&&!document.getElementById('k3dw'))try{open3d();}catch(e){logErr&&logErr(e);}})"
    ".catch(e=>{chat(\"Couldn't load the 3D world. Reload the page to try again.\");try{logErr(e);}catch(_){}});\n"
    "setTimeout(()=>{if(window.K3D_HTML&&!document.getElementById('k3dw'))try{open3d();}")
open(os.path.join(out, "index.html"), "w", encoding="utf-8", newline="").write(s)
for f in ["index.html"] + names:
    print(f, round(os.path.getsize(os.path.join(out, f)) / 1e6, 1), "MB")
