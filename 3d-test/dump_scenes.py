"""Dump the game's small scenes (chapel, church, cave, forge) for the 3D page: tiles, blocking and props.
py -X utf8 3d-test/dump_scenes.py <qa copy of index.html>   -> 3d-test/scenes.json
(the QA copy has window.__qa, see CLAUDE.md; Chrome path in $CHROME)"""
import json, os, sys
from playwright.sync_api import sync_playwright
here = os.path.dirname(os.path.abspath(__file__)); QA = os.path.abspath(sys.argv[1])
JS = r"""JSON.stringify(Object.fromEntries(['chapel','church','cave','forge'].map(k=>{const S=SC[k];
 const ser=o=>{const r={};for(const [a,v] of Object.entries(o)){if(typeof v==='function')continue;try{r[a]=v&&typeof v==='object'?JSON.parse(JSON.stringify(v)):v;}catch(e){}}return r;};
 const x0=12,x1=30,y0=8,y1=28,T=[],B=[];for(let y=y0;y<=y1;y++){const r=[];let s='';for(let x=x0;x<=x1;x++){const i=y*N+XO+x;r.push(S.tile[i]);s+=S.block[i]?'#':'.';}T.push(r);B.push(s);}
 return [k,{X0:x0,Y0:y0,tiles:T,block:B,objs:S.objs.map(ser)}];})))"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get('CHROME'), args=['--no-sandbox'])
    pg = b.new_page(); pg.goto('file:///' + QA.replace('\\', '/')); pg.wait_for_timeout(2500)
    d = pg.evaluate('e=>__qa(e)', JS); b.close()
d = json.loads(d)
# tile names for the page
json.dump(d, open(os.path.join(here, 'scenes.json'), 'w'), separators=(',', ':'))
for k, v in d.items(): print(k, len(v['objs']), 'objs', sorted({o.get('type') or o.get('kind') for o in v['objs']}))
