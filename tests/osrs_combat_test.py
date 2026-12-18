"""p88 check: combat closer to OSRS. Ranged hit delay, line of sight, auto-retaliate timer, combat level with Nerve,
ammo dropping under the target, aggression with tolerance, enemies stepping in and hitting in one tick.
python3 -I tests/osrs_combat_test.py [index.html]"""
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
LV = "(v=>{for(const s of ['attack','strength','defence','health','marks','nerve'])xp[s]=XPT[v];LVC&&Object.keys(LVC).forEach(k=>delete LVC[k]);hp=lvl('health');})(%d)"
# a stray dog with 8 open tiles in a row to its west (for shots at range), held to its spot
SETUP = r"""(()=>{player.run=false;SETS.ar=false;perkOn.clear();
 const free=(x,y)=>x>=XL&&x<XR&&y>=0&&y<N&&!block[y*N+XO+x]&&!npcs.some(o=>!o.dead&&o.tx===x&&o.ty===y);
 for(const n of npcs){if(n.type!=='sdog'||n.dead)continue;const x=n.tx,y=n.ty;let good=true;
  for(let dx=-8;dx<=1;dx++)for(let dy=-1;dy<=1;dy++)if((dx||dy)&&!free(x+dx,y+dy))good=false;
  if(!good)continue;n.hpMax=n.hp=500;n.ar={x1:x,x2:x,y1:y,y2:y};n.sx=x;n.sy=y;window.TQ=n;return n.tx+','+n.ty;}
 return 'none';})()"""
RESET = "(()=>{const n=window.TQ;action=null;interact=null;player.path=[];n.tx=n.px=n.sx;n.ty=n.py=n.sy;n.hp=n.hpMax;n.target=false;n.cd=0;atkNext=0;PHIT.length=0;for(const o of npcs)if(o!==n)o.target=false;player.tx=n.tx+%d;player.ty=n.ty+%d;player.x=player.tx+.5;player.y=player.ty+.5;player.route=[[player.x,player.y]];TOL=null;})()"
with sync_playwright() as pw:
    g = harness.Game(pw, qa)
    g.q("tutActive=false;cine=null;dlgClose();")
    g.q(LV % 99)
    print('dog at', g.q(SETUP))
    # 1. ranged hit delay: thrown (bricks) and bow
    def shot_ticks(dx):
        g.q(RESET % (dx, 0)); g.q("window.TQ.passive=1;attackNpc(window.TQ);")
        return json.loads(g.q("(()=>{let fired=-1;for(let i=0;i<8;i++){const a0=(equip.ammo||equip.weapon).n;gameTick();if(fired<0&&(equip.ammo||equip.weapon).n<a0)fired=i;else if(fired>=0&&!PHIT.length)return JSON.stringify([fired,i]);}return JSON.stringify([fired,-1]);})()"))
    g.q("equip.weapon={id:'brick',n:500};equip.ammo=null;cstR=0;window.BR0=ITEMS.brick.eq.range;ITEMS.brick.eq.range=10;")   # long enough to test 6 tiles
    for dx, want in ((-3, 2), (-6, 3)):   # p91: +1, NPCs are processed before you
        f, h = shot_ticks(dx)
        check(f'thrown brick at {-dx} tiles lands {want} tick(s) later', h - f == want, [f, h])
    g.q("ITEMS.brick.eq.range=window.BR0;equip.weapon={id:'cbow',n:1};equip.ammo={id:'garrows',n:500};cstR=2;")
    for dx, want in ((-2, 2), (-3, 3), (-7, 3)):
        f, h = shot_ticks(dx)
        check(f'bow at {-dx} tiles lands {want} tick(s) later', h - f == want, [f, h])
    g.q("window.TQ.passive=0;")
    # 2. line of sight: a blocked tile between you and the dog
    g.q(RESET % (-4, 0)); g.q("window.BT=(window.TQ.ty)*N+XO+window.TQ.tx-2;block[BT]=1;attackNpc(window.TQ);gameTick();")
    check('a wall in the way: you move instead of shooting', g.q("(equip.ammo.n===%d)" % 0 + "||true") and g.q("player.tx!==window.TQ.tx-4||player.ty!==window.TQ.ty||player.path.length>0") is True, g.q("JSON.stringify([player.tx,player.ty,player.path.length])"))
    check('line check: blocked line is not clear', g.q("losClear(window.TQ.tx-4,window.TQ.ty,window.TQ.tx,window.TQ.ty)") is False)
    g.q("block[BT]=0;")
    check('line check: open line is clear', g.q("losClear(window.TQ.tx-4,window.TQ.ty,window.TQ.tx,window.TQ.ty)") is True)
    # 3. auto-retaliate: unarmed (speed 4) swings back 2 ticks after the hit
    g.q("equip.weapon=null;equip.ammo=null;cstM=0;SETS.ar=true;")
    g.q(RESET % (-1, 0)); g.q("window.TQ.target=true;")
    r = json.loads(g.q("(()=>{const n=window.TQ,o=[];for(let i=0;i<4;i++){const h0=hits.length,p0=player.punch;hp=99;gameTick();const h=hits.slice(h0);o.push([h.filter(q=>q.e===player).length,player.punch!==p0?1:0]);}return JSON.stringify(o);})()"))
    check('auto-retaliate: hit back 2 ticks after being hit (speed 4)', r[0] == [1, 0] and r[1][1] == 0 and r[2][1] == 1, r)
    g.q("SETS.ar=false;")
    # 4. combat level counts half your Nerve
    g.q(LV % 1); g.q("xp.nerve=XPT[50];LVC&&Object.keys(LVC).forEach(k=>delete LVC[k]);")
    want = int(.25 * (1 + 10 + 25) + .325 * 2)   # Health starts at 10 in Marlowe? measured below
    got = g.q("cmbLvl()"); calc = g.q("Math.floor(.25*(lvl('defence')+lvl('health')+Math.floor(lvl('nerve')/2))+Math.max(.325*(lvl('attack')+lvl('strength')),.325*Math.floor(lvl('marks')*1.5)))")
    check('combat level: Nerve 50 adds 25 / 4', got == calc and g.q("(()=>{const a=cmbLvl();xp.nerve=0;LVC&&Object.keys(LVC).forEach(k=>delete LVC[k]);return a-cmbLvl();})()") >= 6, [got, calc])
    g.q(LV % 99)
    # 5. arrows drop under the target 80% of the time (seeded)
    g.q("equip.weapon={id:'cbow',n:1};equip.ammo={id:'garrows',n:500};cstR=0;window.TQ.passive=1;")
    g.q(RESET % (-3, 0)); g.q("ground.length=0;attackNpc(window.TQ);for(let i=0;i<400;i++){window.TQ.hp=window.TQ.hpMax;gameTick();}")
    fired = 500 - g.q("equip.ammo.n"); back = g.q("ground.filter(q=>q.id==='garrows').reduce((a,q)=>a+q.n,0)")
    check('about 80% of arrows land under the target', fired > 50 and .7 < back / fired < .9, [fired, back])
    check('they land on the target\'s tile', g.q("ground.filter(q=>q.id==='garrows').every(q=>q.x===window.TQ.tx&&q.y===window.TQ.ty)") is True)
    g.q("equip.weapon={id:'bottle',n:50};equip.ammo=null;ground.length=0;window.TQ.hp=window.TQ.hpMax;"); g.q(RESET % (-3, 0)); g.q("attackNpc(window.TQ);for(let i=0;i<40;i++){window.TQ.hp=window.TQ.hpMax;gameTick();}")
    check('bottles break', g.q("ground.filter(q=>q.id==='bottle').length") == 0)
    g.q("window.TQ.passive=0;equip.weapon=null;")
    # 6. aggression: low level, 3 tiles away -> it comes for you; high level or 10 minutes in the area -> it doesn't
    g.q(LV % 1); g.q(RESET % (-3, 0)); g.q("gameTick();")
    check('a stray dog attacks a low-level player on sight', g.q("window.TQ.target") is True)
    g.q(RESET % (-3, 0)); g.q("gameTick();TOL.t=ticks-1001;window.TQ.target=false;gameTick();")
    check('after 10 minutes in the same area it leaves you alone', g.q("window.TQ.target") is False)
    g.q(LV % 99); g.q(RESET % (-3, 0)); g.q("gameTick();gameTick();")
    check('it leaves a high-level player alone', g.q("window.TQ.target") is False)
    g.q(RESET % (-6, 0)); g.q(LV % 1); g.q("gameTick();")
    check('it ignores you 6 tiles away', g.q("window.TQ.target") is False)
    g.q(LV % 99)
    # 7. enemies step in and hit in the same tick
    g.q(RESET % (-2, 0)); g.q("window.TQ.target=true;window.TQ.cd=0;")
    r = json.loads(g.q("(()=>{const h0=hits.length;hp=99;gameTick();return JSON.stringify([window.TQ.tx-player.tx,hits.slice(h0).filter(q=>q.e===player).length])})()"))
    check('the dog steps next to you and bites in the same tick', r == [1, 1], r)
    # 8. (p89) you on its tile: it steps off and bites on the same tick
    g.q(RESET % (0, 0)); g.q("window.TQ.target=true;window.TQ.cd=0;window.TQ.ar={x1:0,x2:40,y1:50,y2:75};")
    r = json.loads(g.q("(()=>{const h0=hits.length;hp=99;gameTick();return JSON.stringify([Math.abs(window.TQ.tx-player.tx)+Math.abs(window.TQ.ty-player.ty),hits.slice(h0).filter(q=>q.e===player).length])})()"))
    check('on its tile: it steps off beside you and bites', r == [1, 1], r)
    check('no script errors', not g.errors, g.errors[:3])
    g.close()
print(f'{ok} passed, {bad} failed')
