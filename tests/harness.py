"""Marlowe regression harness.

Run:  python3 -I tests/harness.py [path/to/index.html]
      tests/baseline.txt holds the soak fingerprint of the last approved build.

What it checks
  1. New game: the page loads with no script errors.
  2. Save round trip: a late-game character (built in the page) is saved, the page is
     reloaded, and every saved field must come back the same.
  3. Old-save migrations: an old-format save (Melee XP, wraps on hands, riot helmet)
     must load into the current format.
  4. Tick soak: thousands of game ticks with walking, fighting and idling, with a seeded
     random so the run is repeatable. Prints a fingerprint of the end state; the same
     code must give the same fingerprint every run, so a cleanup that changes behaviour
     shows up as a changed fingerprint.
  5. Game loop: frames run in the town and past the fence with no errors.

The checks drive the game's rules directly (ticks, clicks as the 3D view sends them).
They never use the old 2D picture, so it can be deleted without breaking them.

Nothing here touches Cam's real save: every test runs in a fresh browser profile.
"""
import hashlib, json, os, sys, tempfile, time
from playwright.sync_api import sync_playwright

SRC = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'index.html'))
SAVE = 'marlowe-save-0.22'

# Seeded random, manual animation frames, and the __qa hook.
INIT = r"""
(()=>{let s=__SEED__>>>0;Math.random=function(){s=(s+0x6D2B79F5)>>>0;let t=s;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296;};
window.__raf=[];window.requestAnimationFrame=cb=>{window.__raf.push(cb);return window.__raf.length;};
window.__errs=[];window.addEventListener('error',e=>window.__errs.push(String(e.message)));
})();
"""


def make_qa_copy():
    s = open(SRC, encoding='utf-8').read()
    tail = '}\n</script>'
    assert s.count(tail) == 1, 'expected exactly one end of the main script block'
    s = s.replace(tail, 'window.__qa=e=>eval(e);\n' + tail)
    d = tempfile.mkdtemp(prefix='marlowe-qa-')
    p = os.path.join(d, 'qa.html')
    open(p, 'w', encoding='utf-8').write(s)
    return p


class Game:
    def __init__(self, pw, qa, seed=12345, preload=None):
        self.browser = pw.chromium.launch(executable_path=os.environ.get('CHROME') or None, args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
        self.ctx = self.browser.new_context(viewport={'width': 1000, 'height': 700})
        self.page = self.ctx.new_page()
        self.errors = []
        self.page.on('pageerror', lambda e: self.errors.append(str(e)))
        self.page.on('console', lambda m: m.type == 'error' and self.errors.append('console: ' + m.text))
        self.page.add_init_script(INIT.replace('__SEED__', str(seed)).replace('__SAVEKEY__', SAVE))
        self.qa = qa
        if preload is not None:
            # Write the save from a blank page in the same folder, before the game ever runs.
            blank = os.path.join(os.path.dirname(qa), 'blank.html')
            if not os.path.exists(blank):
                open(blank, 'w').write('<!doctype html><title>blank</title>')
            self.page.goto('file://' + blank)
            self.page.evaluate('([k,v])=>{localStorage.clear();localStorage.setItem(k,v);}', [SAVE, preload])
        self.open()

    def open(self):
        self.page.goto('file://' + self.qa)
        self.page.wait_for_function('typeof window.__qa==="function"', timeout=60000)
        time.sleep(3.2)  # let the load-time chat/gift timers fire
        self.q('tutActive=false;cine=null;dlgClose();')
        self.close3d()

    def close3d(self):
        # the game opens the 3D view by itself (p29). These checks test the rules, not the picture, so the 3D page
        # (which needs three.js from the web) is closed. The old 2D picture is NOT turned on: nothing here depends on it.
        self.q("(()=>{const w=document.getElementById('k3dw');if(w)w.remove();k3dLoaded();})()")   # k3dLoaded: no 'Couldn't load' message later

    def reload(self):
        self.page.reload()
        self.page.wait_for_function('typeof window.__qa==="function"', timeout=60000)
        time.sleep(3.2)
        self.q('tutActive=false;cine=null;dlgClose();')
        self.close3d()

    def q(self, js):
        return self.page.evaluate('js=>window.__qa(js)', js)

    def frames(self, n=1):
        """Run n queued animation frames by hand."""
        return self.page.evaluate('''n=>{let t=performance.now();for(let i=0;i<n;i++){const q=window.__raf;window.__raf=[];t+=16.7;for(const cb of q)cb(t);}return window.__raf.length;}''', n)

    def close(self):
        self.browser.close()


# ---------------------------------------------------------------- state helpers
STATE_JS = r"""(()=>{const r={};
r.xp=Object.fromEntries(Object.entries(xp).map(([k,v])=>[k,Math.round(v*1000)/1000]));
r.inv=inv.map(s=>s?s.id+'x'+s.n:null);r.bank=bank.map(s=>s?s.id+'x'+s.n:null);
r.equip=Object.fromEntries(Object.entries(equip).map(([k,v])=>[k,v?v.id+'x'+v.n:null]));
r.story=JSON.parse(JSON.stringify(story));r.pos=[player.tx,player.ty,scene];r.hp=hp;r.nv=nv;
r.npcs=npcs.map(n=>[n.name||n.type,n.tx,n.ty,n.hp,n.dead?1:0]);r.money=[...inv,...bank].reduce((a,s)=>a+(s&&s.id==='cash'?s.n:0),0);
r.ticks=ticks;return r;})()"""


def fingerprint(state):
    return hashlib.sha1(json.dumps(state, sort_keys=True).encode()).hexdigest()[:12]


# A late-game character, built inside the page with the game's own names.
LATE_GAME_JS = r"""(()=>{
for(const k in xp)xp[k]=XPT[Math.min(98,k==='larc'?31:42)];
for(const k in STFIN){story[k].st=STFIN[k];}
const eqp={head:'mh_brass',body:'pc_brass',legs:'lg_brass',weapon:'knuckles',hands:'lgloves'};
for(const s in eqp)if(ITEMS[eqp[s]]&&ITEMS[eqp[s]].eq&&ITEMS[eqp[s]].eq.slot===s)equip[s]={id:eqp[s],n:1};
for(let i=0;i<inv.length;i++)inv[i]=null;
const give=['cash','bpins','rocket','bearings','hammer','needle','thread','tin','steel','brass','popnote','wenpicks'];
let i=0;for(const id of give)if(ITEMS[id]){inv[i++]={id,n:ITEMS[id].stack?([99,250,1000][i%3]):1};}
bank.length=0;for(const id of Object.keys(ITEMS).slice(0,60))if(!ITEMS[id].story)bankAdd(id,7);
story.fence.h.lx=1;tutDone=true;glovesGiven=1;hp=lvl('health');nv=lvl('nerve');kjob=true;mjob=true;cremDone=12;gjob=true;gdone=9;gplot=2;
player.tx=21;player.ty=19;player.x=21.5;player.y=19.5;player.path=[];
save();return localStorage.getItem(SAVE);})()"""

# An old-format save: Melee XP, wraps on hands, a riot helmet, fence at stage 3.
def old_save(late_json):
    d = json.loads(late_json)
    xp = d['xp']
    melee = xp.pop('attack'); xp.pop('strength'); xp.pop('defence')
    xp['melee'] = melee
    d['equip']['hands'] = {'id': 'wraps', 'n': 1}
    d['equip']['weapon'] = None
    d['inv'][20] = {'id': 'rhelm', 'n': 1}
    d['story']['fence']['st'] = 3
    return json.dumps(d)


def diff_str(a, b, path=''):
    if isinstance(a, dict) and isinstance(b, dict):
        out = [diff_str(a.get(k), b.get(k), path + '.' + str(k)) for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]
        return '; '.join(o for o in out if o)
    return '%s: %s -> %s' % (path or '(value)', json.dumps(a)[:80], json.dumps(b)[:80]) if a != b else ''


# ---------------------------------------------------------------- tests
def run():
    qa = make_qa_copy()
    results, fails = [], []

    def check(name, ok, detail=''):
        results.append((name, ok, detail))
        if not ok:
            fails.append(name)
        print(('PASS ' if ok else 'FAIL ') + name + (('  -- ' + detail) if detail and not ok else ''))

    with sync_playwright() as pw:
        # 1. New game
        g = Game(pw, qa)
        check('new game loads without errors', not g.errors, '; '.join(g.errors[:3]))
        new_ok = g.q('tutDone===false&&inv.some(s=>s&&s.id==="cash")')
        check('new game starts with cash and the tour', bool(new_ok))
        g.close()

        # 2. Late-game save round trip
        g = Game(pw, qa)
        late = g.q(LATE_GAME_JS)
        before = g.q(STATE_JS)
        g.reload()
        after = g.q(STATE_JS)
        for k in ['xp', 'inv', 'bank', 'equip', 'story', 'hp', 'nv']:
            check('save round trip: ' + k, before[k] == after[k], diff_str(before[k], after[k]))
        check('save round trip: position', before['pos'] == after['pos'], '%s -> %s' % (before['pos'], after['pos']))
        resaved = json.loads(g.q('save(),localStorage.getItem(SAVE)'))
        orig = json.loads(late)
        check('save -> load -> save gives the same file', orig == resaved, diff_str(orig, resaved))
        check('late-game load has no errors', not g.errors, '; '.join(g.errors[:3]))
        g.close()

        # 3. Old save migrations
        g = Game(pw, qa, preload=old_save(late))
        m = g.q('({a:xp.attack,s:xp.strength,d:xp.defence,w:equip.weapon&&equip.weapon.id,h:equip.hands,rh:[...inv,...bank,...Object.values(equip)].some(s=>s&&s.id==="rhelm"),picks:owned("wenpicks")})')
        check('migration: Melee -> Attack and Strength', m['a'] == m['s'] and m['a'] > 0 and m['d'] == 0, str(m))
        check('migration: wraps move to the weapon slot', m['w'] == 'wraps' and not m['h'], str(m))
        check('migration: riot helmet removed', not m['rh'], str(m))
        check('migration: lockpick set given at fence stage 3', bool(m['picks']), str(m))
        check('old save loads without errors', not g.errors, '; '.join(g.errors[:3]))
        g.close()

        # 4. Tick soak, twice with the same seed: must match
        prints = []
        for run_no in range(2):
            g = Game(pw, qa, seed=777, preload=late)
            g.q('SETS.ar=true;')
            soak = r"""(()=>{const errs=[];const T=(n)=>{for(let i=0;i<n;i++){try{gameTick();}catch(e){errs.push(String(e&&e.stack||e).slice(0,300));if(errs.length>20)return;}}};
            T(300);
            const go=(x,y)=>{const p=findPath(player.tx,player.ty,x,y);if(p)player.path=p;};
            go(30,20);T(200);go(-20,18);T(300);go(21,19);T(300);
            T(4000);
            const bad=[];for(const k in xp)if(!Number.isFinite(xp[k]))bad.push('xp '+k);if(!Number.isFinite(hp)||hp<0)bad.push('hp '+hp);
            inv.forEach((s,i)=>{if(s&&(!ITEMS[s.id]||!(s.n>0)))bad.push('inv '+i);});
            return {errs,bad,ticks};})()"""
            r = g.q(soak)
            st = g.q(STATE_JS)
            prints.append(fingerprint(st))
            if run_no == 0:
                check('tick soak: no errors in 5,400 ticks', not r['errs'], '; '.join(r['errs'][:3]))
                check('tick soak: state stays valid', not r['bad'], ', '.join(r['bad']))
            g.close()
        check('tick soak is repeatable (same seed, same result)', prints[0] == prints[1], ' vs '.join(prints))
        print('FINGERPRINT', prints[0])
        bl = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'baseline.txt')
        if os.path.exists(bl):
            want = open(bl).read().split()[0]
            print('BASELINE ' + want + (' (same)' if want == prints[0] else ' (CHANGED: behaviour differs from the baseline; expected only if a fix meant to change it)'))

        # 6. Fixes from the code review (Dec 2026)
        g = Game(pw, qa, preload=late)
        g.q("player.fl=1;player.tx=15;player.ty=37;player.x=15.5;player.y=37.5;save()")
        g.reload()
        up = g.q("[player.fl,player.tx,player.ty]")
        check('reload upstairs in the Calloway stays upstairs', up == [1, 15, 37], str(up))
        g.q("player.fl=0;player.tx=21;player.ty=19;player.x=21.5;player.y=19.5;LDONE.add('sr_h1');save()")
        g.reload()
        check('finished Old Sable Road houses stay finished after reload', g.q("LDONE.has('sr_h1')") is True)
        g.frames(2)
        g.q("window.__o=storyTick;storyTick=()=>{throw new Error('test error')}")
        t0 = g.q('ticks'); g.frames(80); t1 = g.q('ticks')
        g.q("storyTick=window.__o")
        check('an error in one system does not freeze the game', g.frames(1) > 0 and t1 > t0, 'ticks %s -> %s' % (t0, t1))
        check('the error is kept for bug reports', bool(g.q("ERRLOG.some(m=>m.includes('test error'))")))
        g.q("window.__o=drawMini;drawMini=()=>{throw new Error('draw error')}")
        g.frames(3); alive = g.frames(1) > 0
        g.q("drawMini=window.__o")
        check('an error while drawing does not freeze the game', alive)
        cap = g.q("xp.fishing=14391160;const a=lvl('fishing');xp.fishing=2e8;const b=lvl('fishing');xp.fishing=XPT[98];const c=lvl('fishing');[a,b,c]")
        check('max level is 99', cap == [99, 99, 98], str(cap))
        g.q("xp.cooking=0;addXp('cooking',XPT[50]);")
        g.frames(1)
        panel = g.q("document.getElementById('skills')?document.getElementById('skills').textContent:skEl.textContent")
        check('skills panel updates after an XP drop', 'Cooking50' in panel.replace(' ', ''), panel[:200])
        check('XP drop is saved', json.loads(g.q('localStorage.getItem(SAVE)'))['xp']['cooking'] >= 101333)
        shopr = g.q("""(()=>{const keep=inv.slice();for(let i=0;i<inv.length;i++)inv[i]=null;inv[0]={id:'cash',n:100000};inv[1]={id:'knuckles',n:1};
          shop=SHOPS.pawn;shopOpen=true;sell('knuckles',1);const st=shop.stock.find(x=>x.id==='knuckles');buy(st,10);const a=countItem('knuckles'),gone=!shop.stock.includes(st);
          buy(shop.stock.find(x=>x.id==='hammer'),10);const h=countItem('hammer');shopOpen=false;for(let i=0;i<inv.length;i++)inv[i]=keep[i];return [a,gone,h];})()""")
        check('Manny only sells back what you sold him', shopr[0] == 1 and shopr[1], str(shopr))
        check("Manny's own stock is still unlimited", shopr[2] == 10, str(shopr))
        g.q("slipCarry=1;save();"); g.reload()
        check('half a kitchen order slip is saved', g.q('slipCarry') == 1)
        gut = g.q("""(()=>{const keep=inv.slice();for(let i=0;i<inv.length;i++)inv[i]=null;const b=objs.find(o=>o.type==='board');
          for(let y=b.y1-2;y<=b.y2+2;y++)for(let x=b.x1-2;x<=b.x2+2;x++)if(!block[y*N+XO+x]&&nearRectAt(b,x,y)){player.tx=x;player.ty=y;}
          const x0=xp.cooking;kStart(b,'kgut','');let n=0;while(action&&n<50){gameTick();n++;}const r=[countItem('gfish'),xp.cooking-x0];for(let i=0;i<inv.length;i++)inv[i]=keep[i];return r;})()""")
        check('gutting with no fish gives nothing', gut == [0, 0], str(gut))
        # a streetlight is scenery: the 3D view walks to the ground under it on a left click (k3dMenu sends scenery:true)
        # and nothing but Examine on right click (the 3D view adds Examine itself, using the prop's examine text)
        lamp = g.q("""(()=>{const o=SC.world.objs.find(o=>o.kind==='p'&&o.type==='lamp');if(!o)return null;
          const f=k3dFind('p,lamp,'+o.x1+','+o.y1);return [f===o,isScenery(o),!!o.ex&&k3dOptList(o).length===0];})()""")
        check('a streetlight is scenery, so a left click on it walks to the ground', bool(lamp and lamp[0] and lamp[1]), str(lamp))
        check('the streetlight still has its Examine text', bool(lamp and lamp[2]), str(lamp))
        g.q("inv[27]={id:'cash',n:4242};")
        g.page.evaluate("window.dispatchEvent(new Event('pagehide'))")
        check('closing the page saves', '4242' in (g.q('localStorage.getItem(SAVE)') or ''))
        g.close()

        # 5. Game loop frames in the town and past the fence
        g = Game(pw, qa, preload=late)
        g.frames(15)
        g.q('larcTp(60,10)')
        g.frames(5)
        errs = g.page.evaluate('window.__errs')
        check('game loop: frames run without errors', not g.errors and not errs, '; '.join((g.errors + errs)[:3]))
        check('game loop: keeps running', g.frames(1) > 0)
        check('game loop: the old 2D town is not drawn', g.q('typeof k3dDraw2D!=="function"||!k3dDraw2D()') is True)
        g.page.screenshot(path=os.path.join(os.path.dirname(qa), 'last_frame.png'))
        g.close()

        # 7. Every job start to finish (tests/jobs.js); must match tests/jobs_baseline.txt
        g = Game(pw, qa)
        late2 = g.q(LATE_GAME_JS)
        g.close()
        g = Game(pw, qa, seed=4242, preload=late2)
        jlog = g.q(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'jobs.js')).read())
        jh = hashlib.sha1(json.dumps(jlog, sort_keys=True).encode()).hexdigest()[:12]
        check('jobs run without errors', not g.errors, '; '.join(g.errors[:3]))
        g.close()
        jb = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'jobs_baseline.txt')
        if os.path.exists(jb):
            want = open(jb).read().split()[0]
            check('jobs match the baseline (items, XP, slips, tickets, cash, chat)', want == jh, 'got %s, baseline %s' % (jh, want))
        print('JOBS', jh)

    print('\n%d passed, %d failed' % (len(results) - len(fails), len(fails)))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(run())
