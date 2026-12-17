"""Delete the 2D town drawing (17 Dec 2026, Cam: step 3 of the 2D removal plan, "start step 3").
Since p31 the 2D town was never drawn (k3dDraw2D() was only true when a test set K3D_FORCE2D, and tests stopped in p40's
step 1). This removes:
  - the drawing part of frameBody (ground, buildings, props, people, enemies, cars, pigeons, pet, Ray following you,
    night and room lighting, hit splats, health bars, the cooking pan, thrown items, the tile highlight and click marker);
  - k3dDraw2D / K3D_FORCE2D;
  - every function and drawing table that only that code used, found with a parser (acorn) as unreachable once the
    drawing block is gone. The list is fixed below and each name is checked to be unused before it is deleted.
Kept on purpose: dialogue faces (drawHead, drawAvatar), the look preview, the minimap, the blackout wake-up (povDraw),
item icons, patch-note pictures; k3dKit and give3d (tests use them). Gameplay must not change: harness fingerprint and
jobs hash stay the same.
Needs node with acorn and acorn-walk in /tmp/bld (npm i acorn acorn-walk) and the finder /tmp/bld/deadall.js, kept in
tests/deadall.js (copy it there). Run from the repo root."""
import json, os, subprocess, sys

FUNCS = ['P3', '_drawBrute', '_drawCoon', '_drawDog', '_drawGoose', '_drawHuman', '_drawInnocent', '_drawPigeon',
 '_drawPlayer', '_drawProp', '_drawRat', 'archText', 'candleWin', 'carFrame', 'cdz', 'chapelWall', 'cineBlock', 'circ',
 'cremDeco', 'crvBand', 'crvDisk', 'cyl', 'deathPose', 'decal', 'drawBarOver', 'drawBox', 'drawBuilding', 'drawCar',
 'drawCaveDark', 'drawChapelLight', 'drawFace', 'drawFountain', 'drawGableRoof', 'drawGround', 'drawNight', 'drawPet',
 'drawPigeon', 'drawPlayer', 'drawProp', 'drawRail', 'drawRat', 'drawRat2', 'drawRayF', 'drawRoomNight',
 'drawRoomVignette', 'drawSplat', 'drawSpot', 'drawVault', 'drawVines', 'ell', 'faceDecor', 'faceK', 'faceSigns',
 'fallenSpire', 'fenceSeg', 'fstoneAt', 'gateDecay', 'glassFace', 'glassLancet', 'glassRose', 'hexA', 'hinWall',
 'houseRoof', 'hull', 'invVec', 'ivyFace', 'jag', 'lampOn', 'lancetPath', 'nightK', 'outlineObj', 'pickFx', 'prep',
 'propBody', 'propBody0', 'quad', 'rayFig', 'rbox', 'rlBuild', 'rlDraw', 'roadShadows', 'roofHole', 'roofMoss',
 'roofSigns', 'roomBeams', 'rotVec', 'segD', 'sprWrap', 'storefront', 'topoIso', 'topoTile', 'topoTileWalls',
 'wallHole', 'warmPos', 'waterClip', 'wboard', 'weldFx', 'wiIn', 'win', 'wline', 'wpole', 'wtext', 'k3dDraw2D']
FUNCS2 = ['fHit']   # chapel light helper: only the deleted tables used it, so it is found on a second pass
# drawing-only tables, canvases and 2D NPC looks (the 3D page has its own LOOKS)
VARS = ['CRV', 'ROTM', 'skipSh', 'EDGES', 'NIGHT', 'OG', 'nightCv', 'MSH', 'FF', 'ffLast', 'CANAL_D', 'DEF', 'TQ',
 'TAGS', 'TAGC', 'IVC', 'BOXT', 'olOff', 'olTint', 'GLC', 'SUNW', 'SUNN', 'CH_BEAMS', 'CH_DUST', 'canAct', 'lpicking',
 'ELLIS_LOOK', 'SAL_LOOK', 'GUS_LOOK', 'LENNY_LOOK', 'DALE_LOOK', 'RUTH_LOOK', 'JUNE_LOOK', 'AUGIE_LOOK',
 'KEEPER_LOOK', 'DEE_LOOK', 'LOU_LOOK', 'MANQ_LOOK']

P = 'index.html'
h = open(P, encoding='utf-8').read()

def rep(a, b):
    global h
    assert h.count(a) == 1, (a[:80], h.count(a)); h = h.replace(a, b)

# 1. frameBody: no 2D drawing branch; the clean-up of the old splat/projectile/drop lists and the loading text stay
o = h.index('<script>') + 8
a = h.index(" if(!sk2){const bx0=camX-W/2/zoom", o); b = h.index(" chapUpdate(now,dt);copUpdate(dt,now);", a)
blk = h[a:b]
assert blk.count('{') == blk.count('}'), 'drawing block braces'
h = h[:a] + h[b:]
rep(" const sk2=!k3dDraw2D();if(sk2){pick=[];", " {pick=[];")
rep("/* p29: draw the 2D world only when the 3D view isn't showing (it is only the fallback now) */\n", "")
rep("   /* p31: the 2D town is never drawn (tests can force it) */", "")

# 2. find the declarations with the parser and check nothing uses them
open('/tmp/bld/_p41.html', 'w', encoding='utf-8').write(h)
r = json.loads(subprocess.check_output(['node', '/tmp/bld/deadall.js', '/tmp/bld/_p41.html', '[]', json.dumps(['k3dKit', 'give3d'])]))
o = r['open']
dead = {}
for x in r['dead']:
    dead.setdefault(x['name'], []).append(x)
for n in FUNCS + VARS:
    assert n in dead, n + ' is still used (or missing): not deleting'
    assert len(dead[n]) == 1, n + ' declared more than once'
fn = [dead[n][0] for n in FUNCS]; vs = [dead[n][0] for n in VARS]
for x in fn: assert x['kind'] == 'fn', x['name']
for x in vs: assert x['kind'] == 'var', x['name']

# 3. cut: whole functions; variables as declarators (or the whole statement when every declarator in it goes)
cuts = [(o + x['s'], o + x['e']) for x in fn]
by_stmt = {}
for x in vs:
    by_stmt.setdefault(x['declS'], []).append(x)
for s0, xs in by_stmt.items():
    if len(xs) == xs[0]['nDecl']:
        cuts.append((o + xs[0]['declS'], o + xs[0]['declE']))
    else:
        for x in xs:
            s, e = o + x['s'], o + x['e']
            if h[e] == ',': e += 1           # NAME=...,  (not the last one)
            elif h[s - 1] == ',': s -= 1     # ,NAME=...  (the last one)
            else: raise SystemExit('no comma next to ' + x['name'])
            cuts.append((s, e))
cuts.sort()
for (s1, e1), (s2, e2) in zip(cuts, cuts[1:]):
    assert e1 <= s2, 'overlapping cuts'
before = len(h)
def cut_all(cuts):
    global h
    for s, e in reversed(cuts):
        if h[s - 1:s] == '\n' and h[e:e + 1] == '\n': e += 1   # don't leave an empty line where a declaration was
        h = h[:s] + h[e:]
cut_all(cuts)
# second pass: what the deleted tables used
open('/tmp/bld/_p41.html', 'w', encoding='utf-8').write(h)
r = json.loads(subprocess.check_output(['node', '/tmp/bld/deadall.js', '/tmp/bld/_p41.html', '[]', json.dumps(['k3dKit', 'give3d'])]))
o = r['open']; d2 = {x['name']: x for x in r['dead']}
for n in FUNCS2: assert n in d2 and d2[n]['kind'] == 'fn', n
cut_all(sorted((o + d2[n]['s'], o + d2[n]['e']) for n in FUNCS2))
fn += [d2[n] for n in FUNCS2]
open(P, 'w', encoding='utf-8').write(h)
print('p41 ok: removed %d functions, %d tables, %d KB in all' % (len(fn), len(vs), (before - len(h) + len(blk)) // 1024))
