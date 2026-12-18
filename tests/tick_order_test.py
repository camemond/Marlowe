"""p85 check: OSRS tick order in fights (no more diagonal "dance"; step and hit in one tick).
python3 -I tests/tick_order_test.py [index.html]"""
import os, sys, json
os.environ.setdefault('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness
from playwright.sync_api import sync_playwright
ok = 0; bad = 0
def check(name, cond, extra=''):
    global ok, bad
    print(('PASS ' if cond else 'FAIL ') + name + (' ' + str(extra) if extra else '')); ok += bool(cond); bad += (not cond)
qa = harness.make_qa_copy()
SETUP = r"""(()=>{for(const s of ['attack','strength','defence','health'])xp[s]=XPT[99];LVC&&Object.keys(LVC).forEach(k=>delete LVC[k]);hp=99;
 player.run=false;SETS.ar=false;perkOn.clear();
 const free=(x,y)=>x>=XL&&x<XR&&y>=0&&y<N&&!block[y*N+XO+x]&&!npcs.some(o=>!o.dead&&o.tx===x&&o.ty===y);
 for(const n of npcs){if(!['rat','srat','coon','punk','goose','sdog','coyote'].includes(n.type)||n.passive||n.dead||n.camp||(n.sc||'world')!=='world')continue;const x=n.tx,y=n.ty;let good=true;
  for(let dx=-2;dx<=2;dx++)for(let dy=-2;dy<=2;dy++)if((dx||dy)&&!free(x+dx,y+dy))good=false;
  if(!good)continue;n.hpMax=n.hp=500;n.ar={x1:x,x2:x,y1:y,y2:y};n.sx=x;n.sy=y;window.TQ=n;return n.type+' '+n.tx+','+n.ty;}
 return 'none';})()"""
PLACE = "(()=>{action=null;interact=null;player.path=[];window.TQ.tx=window.TQ.sx;window.TQ.ty=window.TQ.sy;player.tx=window.TQ.tx+%d;player.ty=window.TQ.ty+%d;player.x=player.tx+.5;player.y=player.ty+.5;player.route=[[player.x,player.y]];window.TQ.px=window.TQ.tx;window.TQ.py=window.TQ.ty;window.TQ.target=%s;window.TQ.cd=%d;atkNext=0;})()"
RUN = r"""(k=>{const out=[];for(let i=0;i<k;i++){const h0=hits.length,p0=player.punch;hp=99;gameTick();const h=hits.slice(h0);
 out.push({p:[player.tx-window.TQ.sx,player.ty-window.TQ.sy],r:[window.TQ.tx-window.TQ.sx,window.TQ.ty-window.TQ.sy],you:player.punch!==p0?1:0,   /* p91: your swing (the hit lands a tick later) */it:h.filter(q=>q.e===player).length});}return JSON.stringify(out);})(%d)"""
with sync_playwright() as pw:
    g = harness.Game(pw, qa)
    g.q("tutActive=false;cine=null;dlgClose();")
    print('rat at', g.q(SETUP))
    # 1. diagonal, both chasing: the old "dance"
    g.q(PLACE % (-1, -1, 'true', 0)); g.q("attackNpc(window.TQ)")
    r = json.loads(g.q(RUN % 8))
    for t in r: print('  ', t)
    check('diagonal start: you land a hit within 3 ticks', sum(t['you'] for t in r[:3]) >= 1)
    check('diagonal start: no back-and-forth', not any(r[i]['p'] != r[i-1]['p'] and r[i-1]['p'] != r[i-2]['p'] for i in range(2, 8)))
    # 2. two tiles away, enemy standing still: step and hit in the same tick
    g.q(PLACE % (-2, 0, 'false', 0)); g.q("attackNpc(window.TQ)")
    r = json.loads(g.q(RUN % 2))
    for t in r: print('  ', t)
    check('step next to it and hit in the same tick', r[0]['p'] == [-1, 0] and r[0]['you'] == 1, r[0])
    # 3. auto-retaliate (p88, OSRS): your timer is set to half the weapon speed, so unarmed swings back on T+2
    g.q(PLACE % (-1, 0, 'true', 0)); g.q("SETS.ar=true;")
    r = json.loads(g.q(RUN % 3))
    for t in r: print('  ', t)
    check('auto-retaliate swings 2 ticks after being hit (p88: half the weapon speed)', r[0]['it'] == 1 and r[0]['you'] == 0 and r[1]['you'] == 0 and r[2]['you'] == 1, r)
    check('no script errors', not g.errors, g.errors[:3])
    g.close()
print(f'{ok} passed, {bad} failed')
