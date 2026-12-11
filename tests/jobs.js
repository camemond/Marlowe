// Runs every Marlowe job start to finish inside the game page (through __qa) and returns a log of
// what happened at each step: items, XP, leftover counters, cash, Ray's list bits and chat lines.
// Used by harness.py; the result must not change when job code is cleaned up.
(() => {
  const LOG = [];
  let lines = [];
  const realChat = chat;
  chat = (m, c) => { lines.push(String(m)); realChat(m, c); };
  const realDialog = dialog;
  dialog = (d, f) => { lines.push('[dialog] ' + JSON.stringify(d).slice(0, 200)); if (f) f(); };

  const find = (t, f) => objs.find(o => o.type === t && (!f || f(o)));
  const stand = o => {
    for (let r = 0; r < 3; r++) for (let y = o.y1 - 2; y <= o.y2 + 2; y++) for (let x = o.x1 - 2; x <= o.x2 + 2; x++) {
      if (!block[y * N + XO + x] && nearRectAt(o, x, y)) { player.tx = x; player.ty = y; player.x = x + .5; player.y = y + .5; player.route = [[player.x, player.y]]; player.path = []; return; }
    }
    throw new Error('no tile next to ' + o.type);
  };
  const snap = name => {
    const inv2 = {}; for (const s of inv) if (s) inv2[s.id] = (inv2[s.id] || 0) + s.n;
    LOG.push({ step: name, inv: inv2,
      xp: { cooking: xp.cooking, scav: xp.scav, salvage: xp.salvage, fab: xp.fab, craft: xp.craft, nerve: xp.nerve },
      carry: { rcarry, slipCarry, fcarry, ccarry, mcarry, gpay, gdone, cremDone, gdig, gplot }, jobs: story.fence.h.j,
      action: action ? action.type : null, lines });
    lines = [];
  };
  const run = (name, start, max = 600) => {
    start();
    let n = 0; while (action && n < max) { gameTick(); n++; }
    snap(name + ' (' + n + ' ticks)');
  };
  const pack = (...items) => { for (let i = 0; i < inv.length; i++) inv[i] = null; let i = 0; for (const [id, n] of items) inv[i++] = { id, n }; };

  story.fence.st = 1; story.fence.h.j = 0;
  kjob = sjob = fjob = cjob = mjob = true; gjob = false;
  rcarry = slipCarry = fcarry = ccarry = mcarry = gpay = gdone = cremDone = 0;

  // Golden Lantern kitchen: take fish, gut, box (twice, so the half slip carries over)
  for (const k of [1, 2]) {
    if (k === 1) pack(['cash', 10], ['rag', 1], ['hammer', 1]); else pack(['cash', 10], ['rag', 1]);  // odd count first, so half a slip carries over
    const tub = find('tub'), board = find('board'), box = find('fbox');
    stand(tub); run('kitchen ' + k + ' take', () => kStart(tub, 'kgrab', 'You start pulling fish out of the tub.'));
    stand(board); run('kitchen ' + k + ' gut', () => kStart(board, 'kgut', 'You start gutting the fish.'));
    stand(box); run('kitchen ' + k + ' box', () => kStart(box, 'kbox', 'You tip the gutted fish into the freezer box.'));
  }
  // Kwik Stop returns
  for (const k of [1, 2]) {
    if (k === 1) pack(['cash', 10], ['rag', 1], ['hammer', 1]); else pack(['cash', 10], ['rag', 1]);
    const pile = find('rpile'), mb = find('mbot'), mc = find('mcan');
    stand(pile); run('kwik ' + k + ' take', () => jobStart(pile));
    stand(mb); run('kwik ' + k + ' bottles', () => jobStart(mb));
    stand(mc); run('kwik ' + k + ' cans', () => jobStart(mc));
  }
  // Manny's scrap runs
  for (const k of [1, 2]) {
    pack(['cash', 10]);
    const sp = find('spile'), st = find('stable'), fc = find('fcrate');
    stand(sp); run('scrap ' + k + ' take', () => jobStart(sp));
    stand(st); run('scrap ' + k + ' sort', () => jobStart(st));
    stand(fc); run('scrap ' + k + ' hand-in', () => jobStart(fc));
  }
  // Manny's repair bench
  for (const k of [1, 2]) {
    pack(['cash', 10], ['hammer', 1], ['rag', 1]);
    const rc = find('rcrate'), wb = find('workbench', o => !o.make), sh = find('dshelf');
    stand(rc); run('repair ' + k + ' take', () => jobStart2(rc));
    stand(wb); run('repair ' + k + ' fix', () => jobStart2(wb));
    stand(sh); run('repair ' + k + ' shelve', () => jobStart2(sh));
  }
  // Ida's mending
  for (const k of [1, 2]) {
    pack(['cash', 10], ['needle', 1], ['rag', 1]);
    const db = find('dbag'), sw = find('sewm'), mr = find('mrack');
    stand(db); run('mend ' + k + ' take', () => jobStart2(db));
    stand(sw); run('mend ' + k + ' sew', () => jobStart2(sw));
    stand(mr); run('mend ' + k + ' hang', () => jobStart2(mr));
  }
  // Morgue: four bodies (pays every third urn)
  pack(['cash', 10]);
  for (const k of [1, 2, 3, 4]) {
    const dr = find('mdrawers'), rt = find('retort'), us = find('urnshelf');
    stand(dr); run('morgue ' + k + ' take', () => jobStart2(dr));
    stand(rt); run('morgue ' + k + ' cremate', () => jobStart2(rt));
    stand(us); run('morgue ' + k + ' shelve', () => jobStart2(us));
  }
  // Grave digging: four graves (pays every third)
  pack(['cash', 10], ['shovel', 1]);
  gjob = true; gplot = 0; gdig = 0;
  for (const k of [1, 2, 3, 4]) {
    const gr = find('dgrave', o => !o.eg && o.gp === gplot);
    stand(gr); run('grave ' + k + ' dig', () => graveStart(gr), 2000);
    keeperTalk(); snap('grave ' + k + ' report');
  }

  chat = realChat; dialog = realDialog;
  return LOG;
})()
