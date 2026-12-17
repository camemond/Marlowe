"""Builds the live (artifact) copy of the game in pieces (15 Dec 2026; kept on the device between visits 17 Dec 2026).
The host serves text files of at most 23 MB each, and with the 3D game embedded index.html is about 76 MB. This writes
<out>/index.html with the 3D page taken out (K3D_B64 empty) and the 3D page itself as plain text parts
<out>/k3d_1.txt, k3d_2.txt... which the game fetches beside itself when it loads, then opens the 3D view.

Parts (so a patch only re-downloads what changed): k3d_1.txt is the page's code and map (everything that is not a
model), then one part per embedded model (the player model in pieces of at most 22 MB, each enemy on its own).
index.html carries the list (file, SHA-256 start, bytes) and the order to join them in.

On the player's device: each part is kept in IndexedDB (database 'marlowe-k3d', store 'parts', key = the part's hash,
value = its bytes). A visit reads the parts it already has and downloads only the others; parts no longer in the list
are deleted. When storage is missing or refuses (private windows, blocked storage, full disk), it is a plain download
as before. It never reads or writes localStorage (the save and the settings live there). window.K3D_LOADSTAT has the
numbers of the last load (hit = parts from the device, net = parts downloaded, bytes downloaded, ms).

Town first (step 2, 17 Dec 2026): the enemy models are "late" parts. On a first visit the 3D view opens as soon as the
other parts are in (the enemies' strings are empty in that page), then the enemy parts download and the game posts them
to the 3D page (marlowe3dLate; the page asks with marlowe3dWantLate). Parts already on the device are never late.

When publishing: publish every file this prints, and remove (null) any k3d_N.txt on the host with a higher number.
The GitHub index.html stays one file. Run: python3 3d-test/build_live.py index.html <out dir>
"""
import base64, hashlib, json, os, re, sys
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
s = open(src, encoding="utf-8", newline="").read()
m = re.findall(r'const K3D_B64="([A-Za-z0-9+/=]*)";', s)
assert len(m) == 1
html = base64.b64decode(m[0]).decode("utf-8")

# cut the page into the models (long base64 runs) and the rest ("glue": code and map, all in the first part)
PART = 22_000_000
glue, parts, seq, late = bytearray(), [None], [], []    # parts[0] becomes the glue; seq = [part, first byte, end byte]
# late parts: the models inside `const ENEMY_GLB={...}`, when the page knows how to take them later; late = [part, 'ENEMY_GLB', key]
e0 = html.find("const ENEMY_GLB={"); e1 = html.find("}", e0 + 17) if e0 >= 0 else -1
can_late = e0 >= 0 and "marlowe3dWantLate" in html
def add_glue(t):
    b = t.encode("utf-8")
    if b: seq.append([0, len(glue), len(glue) + len(b)]); glue.extend(b)
pos = 0
for r in re.finditer(r"[A-Za-z0-9+/=]{100000,}", html):
    add_glue(html[pos:r.start()])
    run = r.group().encode("ascii")
    for i in range(0, len(run), PART):
        parts.append(run[i:i + PART]); seq.append([len(parts) - 1, 0, len(parts[-1])])
    if can_late and e0 < r.start() < e1:
        k = re.search(r'"(\w+)": ?"$', html[r.start() - 40:r.start()]); assert k and len(run) <= PART, "enemy model"
        late.append([len(parts) - 1, "ENEMY_GLB", k.group(1)])
    pos = r.end()
add_glue(html[pos:])
parts[0] = bytes(glue)
assert all(len(p) <= PART for p in parts), "the code part is over the size limit"
assert b"".join(parts[i][a:b] for i, a, b in seq).decode("utf-8") == html

for f in os.listdir(out):
    if re.fullmatch(r"k3d_\d+\.txt", f): os.remove(os.path.join(out, f))
names = [f"k3d_{i}.txt" for i in range(1, len(parts) + 1)]
for n, p in zip(names, parts):
    open(os.path.join(out, n), "wb").write(p)
manifest = [[n, hashlib.sha256(p).hexdigest()[:20], len(p)] for n, p in zip(names, parts)]
s = re.sub(r'const K3D_B64="[A-Za-z0-9+/=]*";', 'const K3D_B64="";', s)

def rep(old, new):
    global s
    assert s.count(old) == 1, old[:80]; s = s.replace(old, new)

LOADER = r"""window.K3D_HTML=null;window.K3D_WANT=1;
/* live copy: the 3D page comes in parts, kept on this device between visits (IndexedDB 'marlowe-k3d', key = the part's
   hash). Only parts that changed are downloaded again. No storage (private window, blocked, full): a plain download.
   This never touches localStorage (the save and the settings).
   Town first: LATE parts (the enemy models) that are not on the device yet are downloaded after the 3D view has opened
   and posted to it (marlowe3dLate). */
(function(){
 const P=__PARTS__,SEQ=__SEQ__,LATE=__LATE__,T0=performance.now(),st={hit:0,net:0,bytes:0,stored:0,db:false,ms:0,late:0,msLate:0};window.K3D_LOADSTAT=st;
 let db=null,told=false,opened=false,lateData=null,wants=[];const puts=[],bufs=P.map(()=>null),isLate=new Set(LATE.map(l=>l[0]));
 const openDb=()=>new Promise(res=>{let done=false;const fin=v=>{if(done){if(v)try{v.close();}catch(e){}return;}done=true;res(v);};
  try{const rq=indexedDB.open('marlowe-k3d',1);
   rq.onupgradeneeded=()=>{try{rq.result.createObjectStore('parts');}catch(e){}};
   rq.onsuccess=()=>fin(rq.result);rq.onerror=e=>{try{e.preventDefault();}catch(_){}fin(null);};rq.onblocked=()=>fin(null);
   setTimeout(()=>fin(null),4000);}catch(e){fin(null);}});
 /* one small transaction per call; any failure answers null and the load carries on without the store */
 const tx=(mode,fn)=>new Promise(res=>{try{const t=db.transaction('parts',mode),rq=fn(t.objectStore('parts'));
   t.oncomplete=()=>res({v:rq&&rq.result});t.onerror=t.onabort=e=>{try{e.preventDefault();}catch(_){}res(null);};}catch(e){res(null);}});
 const sha=async buf=>{try{const d=new Uint8Array(await crypto.subtle.digest('SHA-256',buf));let h='';for(let i=0;i<10;i++)h+=(d[i]<16?'0':'')+d[i].toString(16);return h;}catch(e){return null;}};
 const good=async(p,buf)=>{if(buf.byteLength!==p[2])return false;const h=await sha(buf);return h===null||h===p[1];};
 const get=async(p,opt)=>{const r=await fetch(p[0],opt);if(!r.ok)throw new Error(p[0]+' '+r.status);return r.arrayBuffer();};
 const stored=async i=>{const p=P[i];if(!db)return;const c=await tx('readonly',s=>s.get(p[1]));if(c&&c.v&&c.v.byteLength===p[2]){st.hit++;bufs[i]=c.v;}};
 const download=async i=>{const p=P[i];
  if(!told&&!opened){told=true;chat('Loading the 3D world...');}
  let buf=await get(p),ok=await good(p,buf);
  if(!ok){buf=await get(p,{cache:'reload'});ok=await good(p,buf);}   /* an old copy from the browser's own cache: ask again */
  st.net++;st.bytes+=buf.byteLength;bufs[i]=buf;
  if(ok&&db)puts.push(tx('readwrite',s=>s.put(buf,p[1])).then(r=>{if(r)st.stored++;}));};
 /* the page from the parts that are here; a late part that is not here yet leaves its string empty */
 const page=()=>{const dec=new TextDecoder();let h='';for(const q of SEQ)if(bufs[q[0]])h+=dec.decode(new Uint8Array(bufs[q[0]],q[1],q[2]-q[1]),{stream:true});return h+dec.decode();};
 const send=w=>{try{w.postMessage({marlowe3dLate:lateData},'*');}catch(e){}};
 addEventListener('message',e=>{if(e.data&&e.data.marlowe3dWantLate&&e.source&&e.source!==window){if(lateData)send(e.source);else wants.push(e.source);}});
 openDb().then(d=>{db=d;st.db=!!d;return Promise.all(P.map((p,i)=>stored(i)));})
 .then(()=>Promise.all(P.map((p,i)=>bufs[i]||isLate.has(i)?null:download(i))))
 .then(()=>{window.K3D_HTML=page();st.ms=Math.round(performance.now()-T0);opened=true;
  if(window.K3D_WANT&&!document.getElementById('k3dw'))try{open3d();}catch(e){logErr&&logErr(e);}
  const miss=LATE.filter(l=>!bufs[l[0]]);if(!miss.length)return;
  return Promise.all(miss.map(l=>download(l[0]))).then(()=>{window.K3D_HTML=page();   /* a 3D view opened from now on has everything */
   const dec=new TextDecoder();lateData={};for(const l of LATE)(lateData[l[1]]=lateData[l[1]]||{})[l[2]]=dec.decode(bufs[l[0]]);
   for(const w of wants)send(w);wants=[];st.late=miss.length;st.msLate=Math.round(performance.now()-T0);});})
 .then(()=>{/* afterwards: drop parts that are no longer part of the game */
  if(db)Promise.all(puts).then(()=>tx('readonly',s=>s.getAllKeys())).then(r=>{const keep=new Set(P.map(p=>p[1]));
   for(const k of(r&&r.v)||[])if(!keep.has(k))tx('readwrite',s=>s.delete(k));st.done=true;});else st.done=true;})
 .catch(e=>{chat(opened?"Couldn't load the enemies. Reload the page to try again.":"Couldn't load the 3D world. Reload the page to try again.");try{logErr(e);}catch(_){}});
})();
"""
# the 3D page comes from the parts, read from the device or fetched at load
rep("const html=new TextDecoder().decode(Uint8Array.from(atob(K3D_B64),c=>c.charCodeAt(0)));",
    "if(!window.K3D_HTML){window.K3D_WANT=1;return;}const html=window.K3D_HTML;")
rep("setTimeout(()=>{if(!document.getElementById('k3dw'))try{open3d();}",
    LOADER.replace("__PARTS__", json.dumps(manifest, separators=(",", ":"))).replace("__SEQ__", json.dumps(seq, separators=(",", ":"))).replace("__LATE__", json.dumps(late, separators=(",", ":")))
    + "setTimeout(()=>{if(window.K3D_HTML&&!document.getElementById('k3dw'))try{open3d();}")
open(os.path.join(out, "index.html"), "w", encoding="utf-8", newline="").write(s)
lp = {l[0] for l in late}
for k, f in enumerate(["index.html"] + names):
    print(f, round(os.path.getsize(os.path.join(out, f)) / 1e6, 2), "MB" + (" (late)" if k - 1 in lp else ""))
