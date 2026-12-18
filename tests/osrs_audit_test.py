"""OSRS audit (p91+): the rules checked tick by tick against the OSRS Wiki / osrs-docs / RuneLite / rsmod / LostCity findings.
py -X utf8 tests/osrs_audit_test.py [index.html]"""
import os, sys, json
os.environ.setdefault('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness
from playwright.sync_api import sync_playwright
if len(sys.argv) > 1: harness.SRC = os.path.abspath(sys.argv[1])
ok = 0; bad = 0
def check(name, cond, extra=''):
    global ok, bad
    print(('PASS ' if cond else 'FAIL ') + name + (' ' + str(extra) if extra else '')); ok += bool(cond); bad += (not cond)
qa = harness.make_qa_copy()
LV = "(v=>{for(const s of ['attack','strength','defence','health','marks','nerve'])xp[s]=XPT[v];LVC&&Object.keys(LVC).forEach(k=>delete LVC[k]);hp=lvl('health');})(%d)"
SETUP = r"""(()=>{player.run=false;SETS.ar=false;perkOn.clear();window.RND0=Math.random;
 const free=(x,y)=>x>=XL&&x<XR&&y>=0&&y<N&&!block[y*N+XO+x]&&!npcs.some(o=>!o.dead&&o.tx===x&&o.ty===y);
 const n=npcs.find(q=>q.type==='sdog'&&!q.dead);
 for(let y=3;y<N-4;y++)for(let x=XL+11;x<34;x++){let good=true;
  for(let dx=-10;dx<=3&&good;dx++)for(let dy=-3;dy<=3;dy++)if(!free(x+dx,y+dy)||edgeBlk(x+dx,y+dy,x+dx+1,y+dy)||edgeBlk(x+dx,y+dy,x+dx,y+dy+1)){good=false;break;}
  if(!good)continue;n.tx=n.px=x;n.ty=n.py=y;n.hpMax=n.hp=500;n.ar={x1:x,x2:x,y1:y,y2:y};n.sx=x;n.sy=y;n._ls=undefined;window.TQ=n;
  for(const o of npcs)if(o!==n&&(o.sc||'world')==='world'&&Math.max(Math.abs(o.tx-x),Math.abs(o.ty-y))<16){o.passive=1;o.target=false;}
  return n.tx+','+n.ty+' speed '+n.speed;}
 return 'none';})()"""
RESET = "(()=>{Math.random=window.RND0;const n=window.TQ;action=null;interact=null;player.path=[];n.tx=n.px=n.sx;n.ty=n.py=n.sy;n.hp=n.hpMax;n.target=false;n.cd=0;n.passive=0;atkNext=0;eatCd=0;PHIT.length=0;hits.length=0;hp=lvl('health');player.tx=n.tx+(%d);player.ty=n.ty+(%d);player.x=player.tx+.5;player.y=player.ty+.5;player.route=[[player.x,player.y]];TOL=null;})()"
with sync_playwright() as pw:
    g = harness.Game(pw, qa)
    g.q("tutActive=false;cine=null;dlgClose();"); g.q(LV % 99)
    print('dog at', g.q(SETUP))
    J = lambda js: json.loads(g.q(js))
    # log one row per tick: [your swing?, damage landed on the dog?, dog swung?, your tile, dog tile]
    LOG = "(k=>{const n=window.TQ,o=[];for(let i=0;i<k;i++){const p0=player.punch,h0=n.hp,a0=n.atk;gameTick();o.push([player.punch!==p0?1:0,n.hp<h0?1:0,n.atk!==a0?1:0,[player.tx-n.sx,player.ty-n.sy],[n.tx-n.sx,n.ty-n.sy]]);}return JSON.stringify(o)})(%d)"
    first = lambda rows, col: next((i for i, r in enumerate(rows) if r[col]), -1)
    g.q("equip.weapon=null;equip.ammo=null;cstM=0;")

    # --- hits land in the enemy's turn next tick; every successful hit does at least 1
    g.q(RESET % (-1, 0)); g.q("Math.random=()=>.0001;attackNpc(window.TQ);")
    r = J(LOG % 8); sw, ld = first(r, 0), first(r, 1)
    check('melee: the hit lands 1 tick after the swing', sw == 0 and ld == 1, r[:3])
    check('a successful hit of 0 becomes 1', ld >= 0 and J("JSON.stringify(window.TQ.hpMax-window.TQ.hp)") >= 1 and g.q("hits.filter(h=>h.e===window.TQ)[0].dmg") == 1)
    # --- the enemy swings back ceil(speed/2) ticks after the hit lands (speed 4: 3 ticks after your swing)
    na = first(r, 2); sp = g.q("window.TQ.speed")
    check(f'enemy (speed {sp}) first swings back {1 + -(-sp // 2)} ticks after your swing', na - sw == 1 + -(-sp // 2), [sw, na])
    nas = [i for i, x in enumerate(r) if x[2]]
    check('then every speed ticks', len(nas) >= 2 and nas[1] - nas[0] == sp, nas)
    # --- your attack speed (unarmed 4)
    g.q(RESET % (-1, 0)); g.q("window.TQ.passive=1;attackNpc(window.TQ);"); r = J(LOG % 13)
    sws = [i for i, x in enumerate(r) if x[0]]
    check('you swing every 4 ticks unarmed', sws == [0, 4, 8, 12], sws)
    # --- eating adds 3 ticks to the attack delay
    g.q(RESET % (-1, 0)); g.q("window.TQ.passive=1;inv[0]={id:'c_catfish',n:1};inv[1]={id:'c_catfish',n:1};hp=5;attackNpc(window.TQ);gameTick();invQ.push(()=>eat(0));")
    r = J(LOG % 9); sws = [i + 1 for i, x in enumerate(r) if x[0]]
    check('eat a tick after swinging: next swing 4+3 ticks after the first', sws[:1] == [7], sws)
    g.q(RESET % (-1, 0)); g.q("window.TQ.passive=1;inv[0]={id:'c_catfish',n:1};hp=5;attackNpc(window.TQ);invQ.push(()=>eat(0));")
    r = J(LOG % 6); check('eat when a swing is ready: it comes 3 ticks later', first(r, 0) == 3, r)
    g.q("inv[0]={id:'c_catfish',n:1};inv[1]={id:'c_catfish',n:1};inv[2]={id:'c_catfish',n:1};hp=1;eatCd=0;")
    eats = J("(()=>{const o=[];for(let i=0;i<7;i++){const c=inv.filter(s=>s&&s.id==='c_catfish').length;invQ.push(()=>eat(inv.findIndex(s=>s&&s.id==='c_catfish')));hp=1;gameTick();if(inv.filter(s=>s&&s.id==='c_catfish').length<c)o.push(i);}return JSON.stringify(o)})()")
    check('food: one bite every 3 ticks', eats == [0, 3, 6], eats)
    # --- NPCs first: it steps and bites in one tick; you step and hit in one tick
    g.q(RESET % (-2, 0)); g.q("window.TQ.target=true;"); r = J(LOG % 2)
    check('enemy steps in and bites in the same tick', r[0][2] == 1 and r[0][4] == [-1, 0], r[0])
    g.q(RESET % (-2, 0)); g.q("window.TQ.passive=1;attackNpc(window.TQ);"); r = J(LOG % 2)
    check('you step in and swing in the same tick', r[0][0] == 1 and r[0][3] == [-1, 0], r[0])
    # --- melee is never diagonal: you path to a cardinal tile, west before east, south before north
    g.q(RESET % (-1, -1)); g.q("window.TQ.passive=1;attackNpc(window.TQ);"); r = J(LOG % 2)
    check('diagonal to it: you step to a cardinal tile and swing that tick', r[0][0] == 1 and r[0][3] in ([-1, 0], [0, -1]), r[0])
    g.q(RESET % (0, 0)); g.q("window.TQ.passive=1;attackNpc(window.TQ);"); r = J(LOG % 2)
    check('on its tile: you step west (the first tile the search finds)', r[0][3] == [-1, 0], r[0])
    # --- chase steps (RuneLite calculateNextTravellingPoint)
    def chase(px, py, blocks=()):
        g.q(RESET % (px, py)); g.q("window.TQ.target=true;window.TQ.cd=99;window.BL=[];")
        for bx, by in blocks: g.q(f"(()=>{{const n=window.TQ,i=(n.sy+({by}))*N+XO+n.sx+({bx});window.BL.push([i,block[i]]);block[i]=1;}})()")
        r = J("(()=>{const n=window.TQ;gameTick();const o=[n.tx-n.sx,n.ty-n.sy];for(const [i,v] of window.BL)block[i]=v;return JSON.stringify(o)})()")
        return r
    check('chase: diagonal first', chase(-3, -3) == [-1, -1])
    check('chase: diagonal blocked by a side tile, it goes along x', chase(-3, -3, [(0, -1)]) == [-1, 0])
    check('chase: x blocked too, it goes along y', chase(-3, -3, [(0, -1), (-1, 0), (-1, -1)]) in ([0, -1],) or chase(-3, -3, [(-1, 0), (-1, -1)]) == [0, -1])
    check('chase: diagonal to you, it steps along x', chase(-1, -1) == [-1, 0])
    check('chase: diagonal to you and x blocked, it is stuck (no y step)', chase(-1, -1, [(-1, 0)]) == [0, 0])
    check('chase: straight line blocked, it does not go round (safespot)', chase(-3, 0, [(-1, 0)]) == [0, 0])
    check('chase: you on its tile, it steps off to a side', sum(abs(v) for v in chase(0, 0)) == 1)
    # --- max range 7 from spawn; gives up when you are more than 8 from its spawn; walks home
    g.q(RESET % (-10, 0)); g.q("window.TQ.ar={x1:window.TQ.sx-1,x2:window.TQ.sx+1,y1:window.TQ.sy-1,y2:window.TQ.sy+1};window.TQ.target=true;window.TQ.cd=99;")
    check('you 10 tiles from its spawn: it gives up at once', J("(()=>{gameTick();return JSON.stringify(window.TQ.target)})()") is False)
    g.q(RESET % (-8, 0)); g.q("window.TQ.target=true;window.TQ.cd=99;")
    far = J("(()=>{const n=window.TQ;let m=0;for(let i=0;i<12;i++){gameTick();m=Math.max(m,Math.abs(n.tx-n.sx));}return JSON.stringify([m,n.target])})()")
    check('you 8 tiles out: it follows to 7 from its spawn and keeps its target', far == [7, True], far)
    g.q("player.tx-=1;player.x-=1;")
    home = J("(()=>{const n=window.TQ;gameTick();const t=n.target;for(let i=0;i<20;i++)gameTick();return JSON.stringify([t,Math.abs(n.tx-n.sx)<=1])})()")
    check('you 9 tiles out: it gives up and walks home', home == [False, True], home)
    g.q("window.TQ.ar={x1:window.TQ.sx,x2:window.TQ.sx,y1:window.TQ.sy,y2:window.TQ.sy};")
    # --- enemies heal 1 per 100 ticks
    g.q(RESET % (-5, 0)); g.q("window.TQ.passive=1;window.TQ.hp=window.TQ.hpMax-5;")
    check('an enemy heals 1 health in 100 ticks', J("(()=>{const h=window.TQ.hp;for(let i=0;i<100;i++)gameTick();return JSON.stringify(window.TQ.hp-h)})()") == 1)
    # --- ranged: range, hit delay (+1 for NPCs)
    g.q("equip.weapon={id:'cbow',n:1};equip.ammo={id:'garrows',n:500};cstR=0;")
    check('compound bow range 7, longrange 9', J("(()=>{const a=wRange();cstR=2;const b=wRange();cstR=0;return JSON.stringify([a,b])})()") == [7, 9])
    def shot(dx):
        g.q(RESET % (dx, 0)); g.q("window.TQ.passive=1;attackNpc(window.TQ);")
        return J("(()=>{let f=-1;for(let i=0;i<9;i++){const a0=equip.ammo?equip.ammo.n:equip.weapon.n;gameTick();const a1=equip.ammo?equip.ammo.n:equip.weapon.n;if(f<0&&a1<a0)f=i;else if(f>=0&&!PHIT.length)return JSON.stringify(i-f);}return '-1'})()")
    for d, want in ((1, 2), (2, 2), (3, 3), (7, 3)):
        check(f'bow at {d} tiles lands {want} ticks after the shot', shot(-d) == want, shot(-d))
    g.q("equip.weapon={id:'tknife',n:500};equip.ammo=null;")
    for d, want in ((1, 2), (5, 2)):
        check(f'thrown at {d} tiles lands {want} ticks after the throw', shot(-d) == want, shot(-d))
    g.q("equip.weapon=null;")
    # --- Nerve perks drain like Prayer
    g.q("perkOn.clear();nv=50;NVD=0;PKNEW.clear();togglePerk('smel');")
    d = J("(()=>{const o=[];let b=nv;for(let i=1;i<=17;i++){gameTick();if(nv<b){o.push(i);b=nv;}}return JSON.stringify(o)})()")
    check('Shield Melee: nothing on the tick it goes on, then 1 nerve per 5 ticks', d == [7, 12, 17], d)
    g.q("perkOn.clear();nv=50;NVD=0;PKNEW.clear();")
    fl = J("(()=>{const b=nv;for(let i=0;i<30;i++){togglePerk('smel');gameTick();togglePerk('smel');}return JSON.stringify(b-nv)})()")
    check('switching it on and off every tick costs nothing (flicking)', fl == 0, fl)
    g.q("perkOn.clear();")
    # --- tolerance: two 21x21 regions
    g.q(RESET % (-5, 0))
    t = J("""(()=>{const o=[];gameTick();const x0=player.tx;o.push(TOL.t===ticks);const mv=d=>{player.tx+=d;player.x+=d;gameTick();};
      for(let i=0;i<20;i++)gameTick();mv(-10);o.push(ticks-TOL.t);mv(-1);o.push(ticks-TOL.t);const t1=TOL.t;mv(11);o.push(TOL.t===t1);return JSON.stringify(o)})()""")
    check('tolerance: timer keeps running inside the region, restarts on leaving both, back in the first region it keeps running', t[0] is True and t[1] == 21 and t[2] == 0 and t[3] is True, t)
    # --- a ground click you cannot reach
    k = J("""(()=>{const n=window.TQ,i=n.sy*N+XO+n.sx-4,b=block[i];block[i]=1;const p=findPath(n.sx-8,n.sy,n.sx-4,n.sy);block[i]=b;const e=p[p.length-1];
      const q=findPath(n.sx-8,n.sy,XR-1,0);return JSON.stringify([e?Math.max(Math.abs(e[0]-(n.sx-4)),Math.abs(e[1]-n.sy)):-1,p.length,q.length?Math.max(Math.abs(q[q.length-1][0]-(XR-1)),Math.abs(q[q.length-1][1])):0])})()""")
    check('clicking a blocked tile walks to the nearest tile beside it', k[0] == 1 and k[1] == 3, k)
    check('a click with nothing reachable within 10 tiles goes nowhere (or ends within 10)', k[2] <= 10, k)
    # --- p93: ranged walks toward the enemy and fires from the first tile in range, on the tick it gets there
    g.q("equip.weapon={id:'cbow',n:1};equip.ammo={id:'garrows',n:500};cstR=0;player.run=false;")
    g.q(RESET % (-10, 0)); g.q("window.TQ.passive=1;attackNpc(window.TQ);")
    r = J(LOG % 5); sw = first(r, 0)
    check('bow from 10 tiles: walks 3 tiles straight at it and fires on the tick it reaches 7', sw == 2 and r[2][3] == [-7, 0] and r[4][3] == [-7, 0], [x[3] for x in r])
    g.q(RESET % (-10, 0)); g.q("window.TQ.passive=1;player.run=true;attackNpc(window.TQ);")
    r = J(LOG % 4); sw = first(r, 0)
    check('running: two tiles a tick, fires from 6 (range is checked once a tick, after the move)', sw == 1 and r[1][3] == [-6, 0], [x[3] for x in r])
    g.q("player.run=false;equip.weapon=null;equip.ammo=null;cstM=0;")
    # --- p93: no melee through a wall, for you or the enemy; the enemy does not walk through it either
    g.q(RESET % (-1, 0)); g.q("window.WK=eK(window.TQ.sx-1,window.TQ.sy,window.TQ.sx,window.TQ.sy);WE.add(window.WK);")
    check('a wall between two side tiles: not in melee reach', g.q("meleeAdj(player.tx,player.ty,window.TQ.tx,window.TQ.ty)") is False and g.q("meleeAdj(window.TQ.tx,window.TQ.ty-1,window.TQ.tx,window.TQ.ty)") is True)
    g.q("window.TQ.passive=1;attackNpc(window.TQ);")
    r = J(LOG % 5); sw = first(r, 0)
    check('you walk round the wall to an open side and swing there', sw >= 1 and abs(r[sw][3][0]) + abs(r[sw][3][1]) == 1 and r[sw][3] != [-1, 0], [x[3] for x in r])
    g.q(RESET % (-1, 0)); g.q("window.TQ.target=true;window.TQ.cd=0;")
    r = J(LOG % 6)
    check('the enemy cannot bite or step through the wall', not any(x[2] for x in r) and all(x[4] != [-1, 0] for x in r), [[x[2], x[4]] for x in r])
    g.q("WE.delete(window.WK);")
    # --- p94: auto-retaliate one tick after the hit, also from a walk; a click in between cancels it
    ARLOG = "(k=>{const n=window.TQ,o=[];for(let i=0;i<k;i++){const p0=player.punch,a0=n.atk;gameTick();o.push([n.atk!==a0?1:0,action&&action.type==='fight'?1:0,player.punch!==p0?1:0,player.tx-n.sx]);}return JSON.stringify(o)})(%d)"
    WALK = "SETS.ar=true;window.TQ.target=true;window.TQ.cd=0;player.path=[-2,-3,-4,-5,-6,-7].map(d=>[window.TQ.sx+d,window.TQ.sy]);"
    g.q(RESET % (-1, 0)); g.q(WALK)
    r = J(ARLOG % 5); print('   retaliate from a walk [bitten, fighting, you swing, your x]', r)
    check('bitten while walking: you still take that step, turn on it the next tick, swing the tick after', r[0] == [1, 0, 0, -2] and r[1][1] == 1 and r[1][3] == -2 and r[2][2] == 1, r)
    g.q(RESET % (-1, 0)); g.q(WALK); g.q("gameTick();k3dWalked();")
    r = J(ARLOG % 3)
    check('a walk click after the bite cancels the retaliation', r[0][1] == 0 and r[0][3] == -3, r)
    g.q(RESET % (-1, 0)); g.q(WALK); g.q("SETS.ar=false;")
    r = J(ARLOG % 3)
    check('auto-retaliate off: you keep walking', all(x[1] == 0 for x in r) and r[2][3] == -4, r)
    g.q(RESET % (-1, 0)); g.q("SETS.ar=true;window.TQ.target=true;window.TQ.cd=0;")
    r = J(ARLOG % 4)
    check('bitten standing still: fighting from the next tick, swing 2 ticks after the bite (speed 4)', r[0][:3] == [1, 0, 0] and r[1][1] == 1 and r[1][2] == 0 and r[2][2] == 1, r)
    g.q("SETS.ar=false;player.retal=null;")
    check('no script errors', not g.errors, g.errors[:3])
    g.close()
print(f'{ok} passed, {bad} failed'); sys.exit(1 if bad else 0)
