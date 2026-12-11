"""Cam (11 Dec): landscape objects that only have Examine (streetlights, the cemetery archway, trees, fences...)
should not catch left clicks or taps; left click walks to the ground under the cursor (or picks a real object
behind them). Right click / long press still lists Examine. Run: python3 -I p7_scenery_click.py index.html"""
import sys
P = sys.argv[1]
s = open(P, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (n, old[:120]); s = s.replace(old, new)

rep("function pickAt(mx,my){const wx=(mx-W/2)/zoom+camX,wy=(my-H/2)/zoom+camY;for(let i=pick.length-1;i>=0;i--){const e=pick[i];if(e.poly?inPoly([wx,wy],e.poly):(wx>=e.r[0]&&wx<=e.r[0]+e.r[2]&&wy>=e.r[1]&&wy<=e.r[1]+e.r[3]))return e.o;}return null;}",
    "/* Scenery: props with nothing to do but Examine. Left click and hover pass through them (Cam, Dec 2026);\n"
    "   the right-click menu still lists Examine. The fence hole and Dale's junker keep their story hints on left click. */\n"
    "const isScenery=o=>!!o&&(o.kind==='p'||o.kind==='f')&&o.type!=='fhole'&&o.type!=='qcar'&&(a=>a==='Walk here '||a==='Examine ')(actOf(o));\n"
    "function pickAt(mx,my,skipScenery){const wx=(mx-W/2)/zoom+camX,wy=(my-H/2)/zoom+camY;for(let i=pick.length-1;i>=0;i--){const e=pick[i];if(e.poly?inPoly([wx,wy],e.poly):(wx>=e.r[0]&&wx<=e.r[0]+e.r[2]&&wy>=e.r[1]&&wy<=e.r[1]+e.r[3])){if(skipScenery&&isScenery(e.o))continue;return e.o;}}return null;}")
rep("function leftClick(mx,my){if(csit)return;const o=pickAt(mx,my);", "function leftClick(mx,my){if(csit)return;const o=pickAt(mx,my,useSel===null);")
rep("const ho=mouse.in&&!mouse.touch?pickAt(mouse.x,mouse.y):null,", "const ho=mouse.in&&!mouse.touch?pickAt(mouse.x,mouse.y,useSel===null):null,")
open(P, 'w', encoding='utf-8').write(s); print('patched')
