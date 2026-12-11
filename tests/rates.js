// XP per hour for every job, walking between stations like a player would (no running).
// Returns {job: {skill: xpPerHour}, ...}. One simulated hour = 6000 ticks.
(() => {
  const realChat = chat, realDialog = dialog; chat = () => {}; dialog = (d, f) => { if (f) f(); };
  const find = (t, f) => objs.find(o => o.type === t && (!f || f(o)));
  const pack = (...items) => { for (let i = 0; i < inv.length; i++) inv[i] = null; let i = 0; for (const [id, n] of items) inv[i++] = { id, n }; };
  const goTile = (x, y) => { player.tx = x; player.ty = y; player.x = x + .5; player.y = y + .5; player.route = [[player.x, player.y]]; player.path = []; };
  const T = 6000, out = {};
  const step = (o, fn) => { approach(o, () => fn(o)); let n = 0; while (action && n < 400) { gameTick(); n++; } };
  const near = o => { for (let y = o.y1 - 2; y <= o.y2 + 2; y++) for (let x = o.x1 - 2; x <= o.x2 + 2; x++) if (!block[y * N + XO + x] && nearRectAt(o, x, y)) return [x, y]; };
  const job = (name, first, cycle, items) => {
    pack(...items); goTile(...(Array.isArray(first) ? first : near(first()))); const x0 = { ...xp }, t0 = ticks; let c = 0;
    while (ticks - t0 < T && c < 500) { cycle(); c++; }
    const dt = (ticks - t0) * 0.6 / 3600, r = {};
    for (const k in xp) if (xp[k] !== x0[k]) r[k] = Math.round((xp[k] - x0[k]) / dt);
    r.cycles = c; out[name] = r;
  };
  player.run = false; story.fence.st = 1;
  kjob = sjob = fjob = cjob = mjob = true; gjob = false;
  const S = (t, f) => () => find(t, f);
  for (const d of objs) if (d.type === 'widoor' && d.inR) d.open = 1; wiEdges();  // kitchen and back-room doors open, as a worker would leave them
  job('kitchen', [5, 17], () => { step(find('tub'), o => kStart(o, 'kgrab', '')); step(find('board'), o => kStart(o, 'kgut', '')); step(find('fbox'), o => kStart(o, 'kbox', '')); }, [['cash', 1]]);
  job('kwik', [26, 30], () => { step(find('rpile'), jobStart); step(find('mbot'), jobStart); step(find('mcan'), jobStart); }, [['cash', 1]]);
  job('scrap', [30, 33], () => { step(find('spile'), jobStart); step(find('stable'), jobStart); step(find('fcrate'), jobStart); }, [['cash', 1]]);
  job('repair', [5, 32], () => { step(find('rcrate'), jobStart2); step(find('workbench', o => !o.make), jobStart2); step(find('dshelf'), jobStart2); }, [['cash', 1], ['hammer', 1]]);
  job('mending', [16, 35], () => { step(find('dbag'), jobStart2); step(find('sewm'), jobStart2); step(find('mrack'), jobStart2); }, [['cash', 1], ['needle', 1]]);
  job('morgue', [-18, 16], () => { step(find('mdrawers'), jobStart2); step(find('retort'), jobStart2); step(find('urnshelf'), jobStart2); }, [['cash', 1]]);
  gjob = true; gplot = 0; gdig = 0;
  const walt = objs.find(o => o.type === 'keeper') || npcs.find(n => n.type === 'keeper');
  job('graves', () => walt, () => { step(find('dgrave', o => !o.eg && o.gp === gplot), graveStart); step(walt, () => keeperTalk()); }, [['cash', 1], ['shovel', 1]]);
  chat = realChat; dialog = realDialog;
  return out;
})()
