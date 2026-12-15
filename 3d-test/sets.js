/* 3D sets for the game's small scenes (15 Dec 2026, Cam: "ok lets redo it all in 3d"). Designed by Claude from the 2D
   scenes (index.html: SC.chapel St Agnes, SC.church St Columba's, drawVault, glassLancet, glassRose, chapelWall).
   buildSet(THREE, name, data, lod) -> {group, lights, tick(t,cam)}: data = scenes.json[name] (3d-test/dump_scenes.py).
   Frame: like the 3D page, x = tile x * S, z = tile y * S, y up; S = 1.15 m a tile, U = .043 m a 2D height unit.
   lod 'hi' or 'lo' (fewer pieces: plain pews, fewer stones, no trusses' braces). Used by 3d-test/template.html and by the
   preview viewer (blender/sets/viewer). */
export function buildSet(THREE, name, data, lod = 'hi', opt = {}) {   // opt.cut: south and east walls low (the 2D cutaway, for the game's camera)
  const CUT = !!opt.cut;
  const S = 1.15, U = .043, HI = lod !== 'lo';
  const G = new THREE.Group(); G.name = 'set_' + name;
  const lights = [], ticks = [];
  const rnd = (a, b, c = 0) => { const v = Math.sin(a * 127.1 + b * 311.7 + c * 74.7) * 43758.5453; return v - Math.floor(v); };
  const MATS = {};
  const mat = (hex, o = {}) => { const k = hex + JSON.stringify(o); return MATS[k] || (MATS[k] = new THREE.MeshStandardMaterial(Object.assign({ color: hex, roughness: .9, metalness: 0, flatShading: true }, o))); };
  const add = (geo, m, x, y, z, ry = 0, rx = 0, rz = 0) => { const o = new THREE.Mesh(geo, typeof m === 'string' ? mat(m) : m); o.position.set(x, y, z); o.rotation.set(rx, ry, rz); o.castShadow = o.receiveShadow = true; G.add(o); return o; };
  const box = (x, y, z, w, h, d, m, ry = 0) => add(new THREE.BoxGeometry(w, h, d), m, x, y + h / 2, z, ry);
  const T = data.tiles, X0 = data.X0, Y0 = data.Y0;
  if (name === 'forge') return forge();
  if (name === 'cave') return cave();
  const church = name === 'church';
  const WALL = church ? '#6a665e' : '#6f6558', PANEL = '#4a3626', WOOD = '#6a4630', WOOD2 = '#4e3322';
  const H = 150 * U, APEX = 236 * U;               // wall height 6.45 m, gable apex 10.1 m
  // ---------------------------------------------------------------- floor: stone flags, red runner down the aisle
  for (let j = 0; j < T.length; j++) for (let i = 0; i < T[j].length; i++) {
    const t = T[j][i], x = (X0 + i) * S, z = (Y0 + j) * S;
    if (t === 11) continue;
    if (t === 13) { box(x + S / 2, 0, z + S / 2, S, .03, S, church ? '#5a2a24' : '#7a2a26'); continue; }
    const v = rnd(i, j, 3);
    const c = church ? ['#5e5a52', '#56524a', '#625d54'][Math.floor(v * 3)] : ['#8a8276', '#827a6e', '#90887c'][Math.floor(v * 3)];
    box(x + S / 2, 0, z + S / 2, S - .02, .02, S - .02, c);
  }
  // ---------------------------------------------------------------- walls (the room is x 15..24, y 11..24 in tiles)
  const xa = 15 * S, xb = 25 * S, za = 11 * S, zb = 25 * S, TH = S * .9;
  const wallM = mat(WALL), walls = [];
  // a wall made of boxes around lancet openings: wall(axis, fixed, from, to, openings [[centre, width, sill, top]])
  function wall(axis, fixed, a, b, holes, norm, WH = H, wm = wallM) {
    const H = WH, wallM = wm;
    const W = new THREE.Group(); W.userData.low = WH < 2; W.userData.n = norm; W.userData.axis = axis; W.userData.fixed = fixed; G.add(W); walls.push(W);
    const piece = (u0, u1, y0, y1) => { if (u1 - u0 < .01 || y1 - y0 < .01) return; const g = new THREE.BoxGeometry(axis === 'x' ? u1 - u0 : TH, y1 - y0, axis === 'x' ? TH : u1 - u0);
      const m = new THREE.Mesh(g, wallM); m.castShadow = m.receiveShadow = true; const u = (u0 + u1) / 2; if (axis === 'x') m.position.set(u, (y0 + y1) / 2, fixed); else m.position.set(fixed, (y0 + y1) / 2, u); W.add(m); };
    const hs = holes.slice().sort((p, q) => p[0] - q[0]); let u = a;
    for (const [c, w, s, t] of hs) { piece(u, c - w / 2, 0, H); piece(c - w / 2, c + w / 2, 0, s); piece(c - w / 2, c + w / 2, t, H); u = c + w / 2; }
    piece(u, b, 0, H);
    // dark wood wainscot inside, cracked plaster blotches
    const inner = fixed + norm * TH / 2 + norm * .01;
    const pan = (u0, u1) => { const g = new THREE.BoxGeometry(axis === 'x' ? u1 - u0 : .03, 22 * U, axis === 'x' ? .03 : u1 - u0); const m = new THREE.Mesh(g, mat(PANEL)); const uc = (u0 + u1) / 2;
      if (axis === 'x') m.position.set(uc, 11 * U, inner); else m.position.set(inner, 11 * U, uc); W.add(m); };
    if (WH > 2) pan(a, b);
    return W;
  }
  // stained glass: a canvas texture per window (3 columns of panes from the 2D palette, gold and red/blue middle column),
  // round-topped, glowing; broken panes are holes (church), a board over the lower part where the 2D one has one
  const GLC = ['#d8443c', '#2f62d0', '#e8ae36', '#3f9c5a', '#8e52c4', '#e2703a', '#4aa6d4', '#c83a6a'];
  function glassTex(seed, w, h, broken, board) {
    const cv = document.createElement('canvas'); cv.width = 96; cv.height = Math.round(96 * h / w); const g = cv.getContext('2d');
    const W = cv.width, Hh = cv.height, cols = 3, rows = Math.max(3, Math.round(Hh / (W / cols * 1.25))), pw = W / cols, ph = Hh / rows;
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
      let col = GLC[Math.floor(rnd(seed + c * 7, r, 5) * GLC.length)];
      if (c === 1 && r < 2) col = '#f0c860'; if (c === 1 && r >= 2 && r < rows - 1) col = rnd(seed, r, 9) < .5 ? '#c83a32' : '#2f58c0';
      const gone = broken && rnd(seed, r * 3 + c, 11) < broken;
      g.fillStyle = gone ? 'rgba(0,0,0,0)' : col; if (gone) g.clearRect(c * pw, r * ph, pw + 1, ph + 1); else g.fillRect(c * pw, r * ph, pw + 1, ph + 1);
    }
    g.strokeStyle = '#1c1814'; g.lineWidth = 3; g.beginPath();
    for (let c = 1; c < cols; c++) { g.moveTo(c * pw, 0); g.lineTo(c * pw, Hh); } for (let r = 1; r < rows; r++) { g.moveTo(0, r * ph); g.lineTo(W, r * ph); } g.stroke();
    g.beginPath(); g.arc(W / 2, W * .55, W * .22, 0, 7); g.stroke();
    if (board) { const by = Hh * (1 - board); g.fillStyle = '#8a6d48'; g.fillRect(0, by, W, Hh - by); g.strokeStyle = 'rgba(60,40,20,.5)'; g.lineWidth = 2; g.beginPath(); for (let v = by + 8; v < Hh; v += 10) { g.moveTo(0, v); g.lineTo(W, v); } g.stroke(); }
    // round top: clear the corners
    g.globalCompositeOperation = 'destination-in'; g.beginPath(); g.moveTo(0, Hh); g.lineTo(0, W / 2); g.arc(W / 2, W / 2, W / 2, Math.PI, 0); g.lineTo(W, Hh); g.closePath(); g.fill();
    const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t;
  }
  const windows = [];
  function lancet(axis, fixed, c, w, s, t, seed, broken, board, norm) {
    const h = t - s, tex = glassTex(seed, w, h, broken, board);
    const m = new THREE.MeshStandardMaterial({ map: tex, emissiveMap: tex, emissive: '#ffffff', emissiveIntensity: .85, transparent: true, alphaTest: .4, side: THREE.DoubleSide, roughness: .4 });
    const p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m);
    if (axis === 'x') p.position.set(c, s + h / 2, fixed); else { p.position.set(fixed, s + h / 2, c); p.rotation.y = Math.PI / 2; }
    const W = walls[walls.length - 1]; W.add(p);   // the glass fades with its wall
    // stone sill in the wall thickness
    const fr = mat('#3a332c');
    const sill = axis === 'x' ? box(c, s - .08, fixed, w + .2, .08, TH + .04, fr) : box(fixed, s - .08, c, TH + .04, .08, w + .2, fr); G.remove(sill); W.add(sill);
    windows.push({ axis, fixed, c, w, s, t, seed, broken, board, norm });
    return p;
  }
  // north wall (y 11): two lancets (2D: at 1.5 and 8.5 tiles), west wall (x 15): three (2D: y 14.5, 17.5, 20.5, the third
  // boarded .4 at St Agnes), east wall (x 24): three to match (the 2D cutaway never shows it), south wall (y 24): the door
  const LW = 26 / 32 * S, LS = 1.25, LT = 4.7, LW2 = 34 / 32 * S;
  const brk = church ? .38 : 0;
  wall('x', za + TH / 2, xa, xb, [[16.5 * S + LW / 2 * 0, LW, LS, LT], [23.5 * S, LW, LS, LT]], 1);
  lancet('x', za + TH / 2, 16.5 * S, LW, LS, LT, 91, brk, 0, 1); lancet('x', za + TH / 2, 23.5 * S, LW, LS, LT, 97, brk * .6, 0, 1);
  const wy = [14.5, 17.5, 20.5];
  wall('z', xa + TH / 2, za + TH, zb, wy.map(y => [y * S, LW2, LS, LT]), 1);
  wy.forEach((y, i) => lancet('z', xa + TH / 2, y * S, LW2, LS, LT, 40 + i * 13, brk, i === 2 ? (church ? .7 : .4) : 0, 1));
  if (CUT) wall('z', xb - TH / 2, za + TH, zb, [], -1, 10 * U, mat(PANEL)); else wall('z', xb - TH / 2, za + TH, zb, wy.map(y => [y * S, LW2, LS, LT]), -1);
  if (!CUT) wy.forEach((y, i) => lancet('z', xb - TH / 2, y * S, LW2, LS, LT, 140 + i * 13, church ? .5 : 0, church && i === 0 ? .55 : 0, -1));
  // south wall with the doorway (tiles 19-20 open), a dark timber door frame
  if (CUT) wall('x', zb - TH / 2, xa, xb, [[20 * S, 2 * S, 0, 1]], -1, 10 * U, mat(PANEL)); else { wall('x', zb - TH / 2, xa, xb, [[20 * S, 2 * S, 0, 2.6]], -1);
  box(20 * S - S - .08, 0, zb - TH / 2, .16, 2.7, TH + .06, '#3a2618'); box(20 * S + S + .08, 0, zb - TH / 2, .16, 2.7, TH + .06, '#3a2618'); box(20 * S, 2.6, zb - TH / 2, 2 * S + .32, .16, TH + .06, '#3a2618'); }
  if (church) { // the doors hang open into the room
    const dm = mat('#4a3a2c'); add(new THREE.BoxGeometry(.08, 2.5, S * .95), dm, 19 * S + .1, 1.25, zb - TH - S * .45, .3);
    add(new THREE.BoxGeometry(.08, 2.5, S * .95), dm, 21 * S - .1, 1.25, zb - TH - S * .5, -.45);
  }
  // north gable over the wall with a rose window (2D drawVault), dark timber trusses across the nave
  { const gs = new THREE.Shape(); gs.moveTo(xa, H); gs.lineTo(20 * S, APEX); gs.lineTo(xb, H); gs.closePath();
    const ho = new THREE.Path(); ho.absarc(20 * S, 188 * U, 30 * U, 0, Math.PI * 2, false); gs.holes.push(ho);
    const g = new THREE.ExtrudeGeometry(gs, { depth: TH, bevelEnabled: false, curveSegments: HI ? 16 : 8 }); g.translate(0, 0, za);
    const m = new THREE.Mesh(g, wallM); m.castShadow = m.receiveShadow = true; G.add(m); walls[0].add(m.clone()); G.remove(m);
    // rose: 12 coloured wedges, a ring of red and blue petals, a gold centre
    const cv = document.createElement('canvas'); cv.width = cv.height = 128; const c = cv.getContext('2d'), r = 60;
    for (let i = 0; i < 12; i++) { c.beginPath(); c.moveTo(64, 64); c.arc(64, 64, r, i / 12 * 6.283, (i + 1) / 12 * 6.283); c.closePath(); c.fillStyle = GLC[(i * 3) % GLC.length]; c.fill(); }
    for (let i = 0; i < 6; i++) { const a = i / 6 * 6.283; c.beginPath(); c.ellipse(64 + Math.cos(a) * r * .42, 64 + Math.sin(a) * r * .42, r * .3, r * .15, a, 0, 7); c.fillStyle = i % 2 ? '#2f62d0' : '#d8443c'; c.fill(); }
    c.beginPath(); c.arc(64, 64, r * .22, 0, 7); c.fillStyle = '#f0c860'; c.fill(); c.strokeStyle = '#1c1814'; c.lineWidth = 3;
    for (let i = 0; i < 12; i++) { const a = i / 12 * 6.283; c.beginPath(); c.moveTo(64 + Math.cos(a) * r * .22, 64 + Math.sin(a) * r * .22); c.lineTo(64 + Math.cos(a) * r, 64 + Math.sin(a) * r); c.stroke(); }
    c.beginPath(); c.arc(64, 64, r * .62, 0, 7); c.stroke(); c.globalCompositeOperation = 'destination-in'; c.beginPath(); c.arc(64, 64, r, 0, 7); c.fill();
    if (church) { c.globalCompositeOperation = 'destination-out'; for (let k = 0; k < 5; k++) { c.beginPath(); c.arc(30 + rnd(k, 1) * 70, 30 + rnd(k, 2) * 70, 8 + rnd(k, 3) * 12, 0, 7); c.fill(); } }
    const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace;
    const rose = new THREE.Mesh(new THREE.CircleGeometry(30 * U, HI ? 24 : 12), new THREE.MeshStandardMaterial({ map: tx, emissiveMap: tx, emissive: '#ffffff', emissiveIntensity: .85, transparent: true, alphaTest: .4, side: THREE.DoubleSide }));
    rose.position.set(20 * S, 188 * U, za + TH / 2); G.add(rose); }
  // trusses: 5 across the nave (2D ys 12.1..23.3): rafters to the ridge, a curved arch brace, a collar; ridge and purlins.
  // St Columba's: the steeple came through the roof over the front right, so two trusses there are gone and one hangs
  const BW = '#3a2618', ROOF = new THREE.Group(); G.add(ROOF);   // trusses: fade when the camera is above them
  const beam = (a, b, w = .16, col = BW, roof = false) => { const d = new THREE.Vector3().subVectors(b, a), L = d.length(); const g = new THREE.BoxGeometry(w, w, L);
    const m = add(g, col, (a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2); m.lookAt(b.x, b.y, b.z); if (roof) { G.remove(m); ROOF.add(m); } return m; };
  const V = (x, y, z) => new THREE.Vector3(x, y, z);
  const trussZ = [12.1, 14.9, 17.7, 20.5, 23.3];
  trussZ.forEach((ty, k) => {
    const z = ty * S; if (church && (k === 1 || k === 2)) return;
    const L = V(xa + TH, H, z), R = V(xb - TH, H, z), A = V(20 * S, APEX - .2, z);
    beam(L, A, .2, BW, 1); beam(A, R, .2, BW, 1); beam(V(18.6 * S, 206 * U, z), V(21.4 * S, 206 * U, z), .14, BW, 1);
    if (HI) { let p = null; for (let i = 0; i <= 8; i++) { const a = i / 8 * Math.PI, q = V(20 * S - Math.cos(a) * 4 * S, 118 * U + Math.pow(Math.sin(a), .6) * 84 * U, z); if (p) beam(p, q, .12, BW, 1); p = q; }
      beam(V(16.05 * S, 112 * U, z), V(16.05 * S, H, z), .18, BW, 1); beam(V(23.95 * S, 112 * U, z), V(23.95 * S, H, z), .18, BW, 1); }
  });
  const ridgeA = church ? 17.9 : 11.5;
  beam(V(20 * S, APEX - .2, ridgeA * S), V(20 * S, APEX - .2, 24.3 * S), .18, BW, 1);
  if (!church) for (const xx of [18, 22]) beam(V(xx * S, 192 * U, 11.5 * S), V(xx * S, 192 * U, 24.3 * S), .14, BW, 1);
  if (church) beam(V(23.5 * S, 2.0, 14.5 * S), V(21.6 * S, .55, 15.9 * S), .2);   // a rafter from the broken roof, down into the rubble
  // ---------------------------------------------------------------- props
  for (const o of data.objs) {
    if (o.kind !== 'p') continue; const x1 = o.x1 * S, z1 = o.y1 * S, x2 = (o.x2 + 1) * S, z2 = (o.y2 + 1) * S;
    if (o.type === 'pew') {   // seat, back on the south side (people face the altar), carved ends; a knocked one sits askew
      const sk = (o.sk || 0) * S, len = x2 - x1 - .1, cx = (x1 + x2) / 2 + sk, cz = z1 + S * .55, g = new THREE.Group();
      const w = church ? '#5e4a36' : WOOD, w2 = church ? '#46382a' : WOOD2;
      const p = (gx, gy, gz, gw, gh, gd, c) => { const m = new THREE.Mesh(new THREE.BoxGeometry(gw, gh, gd), mat(c)); m.position.set(gx, gy, gz); m.castShadow = m.receiveShadow = true; g.add(m); };
      p(0, .41, 0, len, .06, .42, w); p(0, .72, .22, len, .56, .05, w2); p(0, .2, -.05, len - .2, .05, .05, w2);
      for (const s of [-1, 1]) { p(s * len / 2, .45, .02, .07, .9, .5, w2); if (HI) p(s * len / 2, .95, .2, .07, .12, .1, w2); }
      if (HI) p(0, .3, .18, len, .04, .12, w2);   // kneeler
      g.position.set(cx, 0, cz); g.rotation.y = (o.sk || 0) * .9; G.add(g);
      if (o.vine && HI) for (let k = 0; k < 4; k++) { const v = new THREE.Mesh(new THREE.IcosahedronGeometry(.18 + rnd(o.id, k) * .12, 0), mat(['#3f5a2e', '#4a6634', '#36502a'][k % 3])); v.position.set(cx + (rnd(o.id, k, 2) - .5) * len, .5 + rnd(o.id, k, 3) * .4, cz + (rnd(o.id, k, 4) - .3) * .4); v.scale.y = .6; G.add(v); }
    } else if (o.type === 'altar') {
      const cx = (x1 + x2) / 2, cz = z1 + S * .52, w = x2 - x1;
      box(cx, 0, cz, w - .1, 5 * U, S * .75, '#7e776c'); box(cx, 5 * U, cz, w - .5, 23 * U, S * .5, church ? '#6a655c' : '#958d81');
      const cloth = church ? '#56603a' : '#d4cab0'; box(cx, 28 * U, cz, w - .36, .03, S * .62, cloth); box(cx, 12 * U, cz + S * .3, w - .36, 16 * U, .02, cloth);
      if (church) box(cx + .1, 5 * U, cz, .03, 23.5 * U, S * .52, '#2a2622');   // the crack down the middle
      [[.8, 6, 0], [1.5, 9, 1], [2.7, 4, 0], [3.3, 7, 0]].forEach(([u, hh, lit]) => {
        const px = x1 + u * S, py = 28 * U + .03; add(new THREE.CylinderGeometry(.03, .035, hh * U, 6), '#e6dcc0', px, py + hh * U / 2, cz);
        if (lit && !church) { const f = new THREE.Mesh(new THREE.SphereGeometry(.025, 6, 4), new THREE.MeshBasicMaterial({ color: '#ffd58a' })); f.scale.y = 1.8; f.position.set(px, py + hh * U + .04, cz); G.add(f);
          const L = new THREE.PointLight('#ffb060', 1.4, 5, 2); L.position.set(px, py + hh * U + .12, cz); G.add(L); lights.push(L);
          ticks.push(t => { const k = .85 + .15 * Math.sin(t * 13) * Math.sin(t * 7.3); L.intensity = 1.4 * k; f.scale.y = 1.6 + .4 * k; }); }
      });
    } else if (o.type === 'bucket') {
      const cx = x1 + S / 2, cz = z1 + S / 2; add(new THREE.CylinderGeometry(.17, .14, .3, HI ? 12 : 8, 1, true), mat('#6f7a80', { side: THREE.DoubleSide }), cx, .15, cz);
      add(new THREE.CircleGeometry(.155, HI ? 12 : 8), '#3e4e58', cx, .2, cz, 0, -Math.PI / 2);
      const drop = new THREE.Mesh(new THREE.SphereGeometry(.02, 5, 4), new THREE.MeshBasicMaterial({ color: '#aac8d8' })); G.add(drop);
      const ring = new THREE.Mesh(new THREE.RingGeometry(.02, .035, 12), new THREE.MeshBasicMaterial({ color: '#bed7e1', transparent: true, side: THREE.DoubleSide })); ring.rotation.x = -Math.PI / 2; G.add(ring);
      ticks.push(t => { const ph = (t % 1.9) / 1.9; if (ph < .75) { drop.visible = true; ring.visible = false; drop.position.set(cx, H - (H - .2) * ph / .75, cz); }
        else { drop.visible = false; ring.visible = true; const k = (ph - .75) / .25; ring.position.set(cx, .205, cz); ring.scale.setScalar(1 + k * 3); ring.material.opacity = 1 - k; } });
    } else if (o.type === 'plaster') {
      for (let k = 0; k < (HI ? 8 : 4); k++) { const r = .05 + rnd(o.id, k, 1) * .1; add(new THREE.DodecahedronGeometry(r, 0), k % 3 ? '#bdb3a0' : '#9d9382', x1 + .15 * S + rnd(o.id, k, 2) * .7 * S, r * .5, z1 + .15 * S + rnd(o.id, k, 3) * .7 * S, rnd(o.id, k, 4) * 3, rnd(o.id, k, 5) * 3); }
    } else if (o.type === 'rubble') {   // the fallen steeple: stone blocks, slate, a broken cross
      const n = HI ? 26 : 12;
      for (let k = 0; k < n; k++) { const s = .2 + rnd(o.id, k, 1) * .35, px = x1 + .2 + rnd(o.id, k, 2) * (x2 - x1 - .4), pz = z1 + .2 + rnd(o.id, k, 3) * (z2 - z1 + S * .4), hgt = (1 - Math.abs(px - (x1 + x2) / 2) / ((x2 - x1) / 2)) * .7;
        const g = k % 4 === 0 ? new THREE.BoxGeometry(s * 1.4, .04, s) : new THREE.BoxGeometry(s, s * .7, s * .8); add(g, k % 4 === 0 ? '#3a3e44' : ['#6a655c', '#5a564e', '#77716a'][k % 3], px, hgt * rnd(o.id, k, 6) + s * .3, pz, rnd(o.id, k, 4) * 3, rnd(o.id, k, 5) - .5, rnd(o.id, k, 7) - .5); }
      beam(V(x1 + .6, .25, z1 + .3), V(x1 + 1.4, 1.0, z1 + .9), .1, '#3a3530'); beam(V(x1 + .75, .7, z1 + .8), V(x1 + 1.3, .45, z1 + .3), .08, '#3a3530');
    } else if (o.type === 'beam') {
      beam(V(x1 + .1 * S, .15, z1 + .4 * S), V(x2 - .1 * S, 1.45, z2 - .4 * S), .22, '#4a3a2a');
      beam(V(x1 + .3, .1, z2 - .3), V(x1 + 1.7, .15, z2 - .1), .2, '#4a3a2a');
    } else if (o.type === 'vinep') {
      const cx = x1 + S / 2, cz = z1 + S / 2;
      for (let k = 0; k < (HI ? 7 : 3); k++) { const v = add(new THREE.IcosahedronGeometry(.22 + rnd(o.id, k) * .2, 0), ['#3f5a2e', '#4a6634', '#36502a', '#55743a'][k % 4], cx + (rnd(o.id, k, 2) - .5) * .8, .15 + rnd(o.id, k, 3) * 1.2, cz + (rnd(o.id, k, 4) - .5) * .8); v.scale.y = .7; }
    }
  }
  // the broken roof at St Columba's: open sky over the fallen steeple; a shaft of grey daylight and drifting leaves
  // shafts of coloured light from the glass onto the floor (2D CH_BEAMS): soft additive planes from each window
  const shaftM = (col, op) => new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: op, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false });
  const SUN = new THREE.Vector3(.85, -1.05, .42).normalize();
  for (const wd of windows) { if (wd.norm < 0 || wd.axis !== 'z') continue;   // the west windows face the sun (2D SUNW)
    const cols = [GLC[Math.floor(rnd(wd.seed, 1, 5) * 8)], '#f0c860', GLC[Math.floor(rnd(wd.seed, 2, 5) * 8)]];
    for (let i = 0; i < 3; i++) { const top = wd.t - .3, bot = wd.s + (wd.board || 0) * (wd.t - wd.s), mid = (top + bot) / 2, len = (mid) / -SUN.y;
      const w = wd.w / 3, g = new THREE.PlaneGeometry(w, top - bot);
      const m = new THREE.Mesh(g, shaftM(cols[i], church ? .05 : .075)); const L = len * 1.0;
      // a slab leaning from the window down toward the floor
      const pts = [new THREE.Vector3(0, 0, 0), SUN.clone().multiplyScalar(L)];
      const sh = new THREE.Mesh(new THREE.BoxGeometry(.01, top - bot, w), shaftM(cols[i], church ? .04 : .06));
      sh.geometry.translate(0, 0, 0); sh.position.set(wd.fixed + SUN.x * L / 2, mid + SUN.y * L / 2, wd.c - wd.w / 2 + (i + .5) * w + SUN.z * L / 2);
      const pool = new THREE.Mesh(new THREE.PlaneGeometry(w * 1.6, (top - bot) * .75), shaftM(cols[i], church ? .10 : .16)); pool.rotation.x = -Math.PI / 2;
      pool.position.set(wd.fixed + SUN.x * L, .03, wd.c - wd.w / 2 + (i + .5) * w + SUN.z * L); G.add(pool);
      const beamG = new THREE.CylinderGeometry(w * .45, w * .8, L, 4, 1, true); const bm = new THREE.Mesh(beamG, shaftM(cols[i], church ? .03 : .045));
      bm.position.set(wd.fixed + SUN.x * L / 2, mid + SUN.y * L / 2, wd.c - wd.w / 2 + (i + .5) * w + SUN.z * L / 2);
      bm.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), SUN.clone().negate()); G.add(bm);
    }
  }
  if (church) { const sky = new THREE.Mesh(new THREE.CylinderGeometry(.9, 1.6, 9, 6, 1, true), shaftM('#c8d0d8', .07)); sky.position.set(21 * S, 4.5, 15.6 * S); G.add(sky);
    const leaves = []; for (let k = 0; k < (HI ? 14 : 6); k++) { const l = new THREE.Mesh(new THREE.PlaneGeometry(.07, .05), mat(['#6a7a3a', '#8a6a2a', '#5a6a30'][k % 3], { side: THREE.DoubleSide })); G.add(l); leaves.push(l); }
    ticks.push(t => leaves.forEach((l, k) => { const ph = (t * .12 + rnd(k, 9)) % 1; l.position.set(21 * S + Math.sin(t * .7 + k) * .8, 8 * (1 - ph), 15.6 * S + Math.cos(t * .5 + k) * .7); l.rotation.set(t * 2 + k, t * 1.3, k); })); }
  // a dim ambient fill inside (the page's own sun is far brighter; the set looks right with it turned down)
  const amb = new THREE.HemisphereLight(church ? '#b8c0c8' : '#e8dcc8', '#4a4036', church ? 1.3 : 1.0); G.add(amb); lights.push(amb);
  // walls between the camera and the player fade (like the page's walk-ins)
  function tick(t, cam, target) {
    for (const f of ticks) f(t);
    if (cam) for (const W of walls) { if (W.userData.low) continue; const { n, axis, fixed } = W.userData, cp = cam.position.clone().sub(G.position);
      const face = (axis === 'x' ? (cp.z - fixed) : (cp.x - fixed)) * n < 0;   // the camera is outside this wall
      fade(W, face ? .12 : 1); }
    if (cam) { const up = cam.position.y - G.position.y > H + .5; fade(ROOF, up ? .2 : 1); }
  }
  function fade(W, op) { const face = op < 1; {
      W.traverse(m => { if (m.isMesh) { if (!m.material.userData.own) { m.material = m.material.clone(); m.material.userData.own = 1; m.material.transparent = true; } m.material.opacity = Math.min(op, m.material.userData.op0 ?? 1); m.material.depthWrite = !face; } }); } }
  // ---------------------------------------------------------------- Mr. Wen's forge (the basement under the Golden Lantern
  // kitchen; 2D: SC.forge, the forge/anvil/peg/ladder/pickroll drawings). Room x 17-22, y 16-21; sooty brick back walls
  // 3.9 m (2D h 90) on the north and west, low walls on the south and east (the 2D cutaway).
  function forge() {
    const BR = '#4a3a30', WH = 90 * U;
    for (let j = 0; j < T.length; j++) for (let i = 0; i < T[j].length; i++) { if (T[j][i] === 11) continue;
      const v = rnd(i, j, 7); box((X0 + i + .5) * S, 0, (Y0 + j + .5) * S, S - .02, .02, S - .02, ['#4a4440', '#433d39', '#504943'][Math.floor(v * 3)]); }
    // brick walls with mortar courses (thin dark strips) and soot toward the forge
    const wallBox = (x0, z0, x1, z1, h) => { box((x0 + x1) / 2 * S, 0, (z0 + z1) / 2 * S, (x1 - x0) * S, h, (z1 - z0) * S, BR);
      if (h > 1) for (let y = .3; y < h; y += .3) { const N = x1 - x0 > z1 - z0; box((x0 + x1) / 2 * S + (N ? 0 : .01), y, (z0 + z1) / 2 * S + (N ? .01 : 0), (x1 - x0) * S + .005, .025, (z1 - z0) * S + .005, '#2e2420'); } };
    wallBox(16, 15, 24, 16, WH); wallBox(16, 16, 17, 23, WH); wallBox(17, 22, 24, 23, 10 * U); wallBox(23, 16, 24, 22, 10 * U);
    // soot on the back wall above the forge
    const soot = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 2.6), new THREE.MeshBasicMaterial({ color: '#000', transparent: true, opacity: .45, depthWrite: false }));
    soot.position.set(18 * S, 2.2, 16 * S + .02); G.add(soot);
    // the forge: brick hearth (2D #6a3a2e), glowing coals, a hood and flue up the wall
    const fx = 18 * S, fz = 16.5 * S;
    box(fx, 0, fz, 2 * S - .1, 30 * U, S * .8, '#6a3a2e');
    box(fx, 30 * U, fz - S * .3, 2 * S - .1, .12, S * .2, '#5a3024');
    const coalM = new THREE.MeshStandardMaterial({ color: '#2a1408', emissive: '#ff6a1a', emissiveIntensity: 1.2, flatShading: true });
    for (let k = 0; k < 18; k++) { const c = new THREE.Mesh(new THREE.DodecahedronGeometry(.06 + rnd(k, 1) * .05, 0), coalM); c.position.set(fx - .6 + rnd(k, 2) * 1.2, 30 * U + .03, fz - .2 + rnd(k, 3) * .4); G.add(c); }
    const glow = new THREE.Mesh(new THREE.PlaneGeometry(1.3, .45), new THREE.MeshBasicMaterial({ color: '#ff9a3a', transparent: true, opacity: .8 }));
    glow.rotation.x = -Math.PI / 2; glow.position.set(fx, 30 * U + .015, fz); G.add(glow);
    // hood: a sloped brick canopy over the hearth to a flue in the wall
    const hood = new THREE.Mesh(new THREE.CylinderGeometry(.35, 1.05, .9, 4, 1, true), mat('#5a3024', { side: THREE.DoubleSide }));
    hood.rotation.y = Math.PI / 4; hood.scale.set(1.25, 1, .6); hood.position.set(fx, 30 * U + 1.25, fz - .1); G.add(hood);
    box(fx, 30 * U + 1.7, 16 * S + .3, .55, WH - 30 * U - 1.7, .5, '#4a281e');
    const L = new THREE.PointLight('#ff8a3a', 3, 7, 1.6); L.position.set(fx, 30 * U + .5, fz + .3); G.add(L); lights.push(L);
    // sparks rising from the coals
    const SP = []; for (let k = 0; k < 10; k++) { const s = new THREE.Mesh(new THREE.SphereGeometry(.018, 4, 3), new THREE.MeshBasicMaterial({ color: '#ffd070', transparent: true })); G.add(s); SP.push(s); }
    ticks.push(t => { L.intensity = 3 * (.85 + .15 * Math.sin(t * 9) * Math.sin(t * 5.3)); coalM.emissiveIntensity = 1.1 + .25 * Math.sin(t * 3.1);
      SP.forEach((s, k) => { const ph = (t * .9 + k * .137) % 1; s.position.set(fx + (rnd(k, 3, 9) - .5) * .9 + Math.sin(t * 5 + k) * .05, 30 * U + .1 + ph * 1.6, fz + (rnd(k, 4) - .5) * .3); s.material.opacity = 1 - ph; }); });
    // the anvil on a stump at (20,17), worn bright on top; sparks when he strikes it
    const ax = 20.5 * S, az = 17.5 * S;
    add(new THREE.CylinderGeometry(.24, .27, .45, 9), '#4a3424', ax, .225, az);
    box(ax, .45, az, .22, .28, .22, '#2e3034'); box(ax, .73, az, .62, .14, .26, '#4a4e54');
    box(ax, .87, az, .6, .01, .24, mat('#8a8e94', { metalness: .6, roughness: .35 }));
    const horn = add(new THREE.ConeGeometry(.1, .3, 8), '#4a4e54', ax + .45, .8, az); horn.rotation.z = -Math.PI / 2;
    const AS = []; for (let k = 0; k < 8; k++) { const s = new THREE.Mesh(new THREE.SphereGeometry(.015, 4, 3), new THREE.MeshBasicMaterial({ color: '#ffd070', transparent: true })); s.visible = false; G.add(s); AS.push(s); }
    ticks.push(t => { const ph = t % 1.2; AS.forEach((s, k) => { s.visible = ph < .25; if (!s.visible) return; const a = rnd(k, Math.floor(t / 1.2), 5) * 6.28, r = ph * 1.6;
      s.position.set(ax + Math.cos(a) * r * .5, .9 + ph * 1.2 - ph * ph * 3, az + Math.sin(a) * r * .5); s.material.opacity = 1 - ph * 4; }); });
    // tool board on the north wall (x 20-22): tongs, hammers, files and punches on pegs
    const tb = (20 + 1.5) * S, tz = 16 * S + .04;
    box(tb, 1.0, tz, 3 * S - .1, .9, .04, '#7a6a52'); box(tb, 1.9, tz + .02, 3 * S - .1, .08, .06, '#a08a6a');
    for (let k = 0; k < 9; k++) { if (rnd(k, 1, 2) < .25) continue; const px = 20 * S + .3 + k * (3 * S - .6) / 8, c = ['#5a5e62', '#7a3a2a', '#3a3e42', '#8a6a3a'][k % 4], ln = .3 + rnd(k, 3) * .25;
      box(px, 1.75 - ln, tz + .05, .035, ln, .03, c); if (k % 3 === 0) box(px, 1.72 - .06, tz + .05, .14, .07, .05, c); else if (k % 3 === 1) { box(px - .03, 1.75 - ln, tz + .05, .02, ln, .02, c); } }
    // the ladder up to the kitchen trap door at (19,16): two rails, rungs, light from the open hatch above
    const lx = 19.5 * S, lz = 16 * S + .35, LH = 88 * U;
    for (const f of [-.25, .25]) { const r = add(new THREE.BoxGeometry(.07, LH + .3, .07), '#7a5838', lx + f, LH / 2, lz); r.rotation.x = -.18; }
    for (let y = .35; y < LH; y += .45) { const r = add(new THREE.BoxGeometry(.5, .05, .05), '#8a6848', lx, y, lz - Math.sin(.18) * (y - LH / 2)); }
    const hatch = new THREE.Mesh(new THREE.PlaneGeometry(.9, .9), new THREE.MeshBasicMaterial({ color: '#ffecbe', transparent: true, opacity: .55 })); hatch.rotation.x = Math.PI / 2; hatch.position.set(lx, WH - .02, lz - .3); G.add(hatch);
    const HL = new THREE.SpotLight('#ffe6b8', 4, 6, .6, .6, 1.5); HL.position.set(lx, WH, lz - .3); HL.target.position.set(lx, 0, lz + .4); G.add(HL); G.add(HL.target); lights.push(HL);
    // workbench at (22,18) with the leather roll of picks laid open
    const wx = 22.5 * S, wz = 18.5 * S;
    box(wx, 0, wz, S * .8, 16 * U, S * .6, '#4a3a2a'); box(wx, 16 * U, wz, S * .84, .05, S * .64, '#5a4a3a');
    box(wx, 16 * U + .05, wz, S * .55, .012, S * .34, '#7a4e2a');
    for (let k = 0; k < 6; k++) { const u = wx - S * .25 + k * S * .1; box(u, 16 * U + .062, wz - .02, .012, .006, S * .24, mat(k ? '#a9adb2' : '#c8ccd0', { metalness: .7, roughness: .3 })); box(u, 16 * U + .062, wz + S * .14, .022, .012, .03, '#2a2a2a'); }
    // a sack of coal and a quench bucket by the hearth
    add(new THREE.DodecahedronGeometry(.28, 0), '#3a3a34', 17.4 * S, .22, 17.6 * S).scale.set(1, .8, 1);
    add(new THREE.CylinderGeometry(.2, .17, .36, 10), '#5a5a5a', 19.2 * S, .18, 17.3 * S);
    const amb = new THREE.HemisphereLight('#c8b8a8', '#2a201a', .55); G.add(amb); lights.push(amb);
    return { group: G, lights, walls: [], tick: (t) => { for (const f of ticks) f(t); } };
  }
  // ---------------------------------------------------------------- the cave under Marlowe Park (2D: SC.cave: a gravel
  // floor in an oval round (21,16) with a passage south to the mouth at (20-22,29), 'rock' wall lumps round the edge,
  // five stalagmites, five torches; Innocent Lugumamu waits at (21,15)). Rock on the camera's side (south and east) is
  // kept low, like the 2D cutaway. Dark: the torches and a little daylight from the mouth are the light.
  function cave() {
    const ROCK = ['#4a4640', '#3e3a35', '#55504a', '#46423c'];
    for (let j = 0; j < T.length; j++) for (let i = 0; i < T[j].length; i++) { if (T[j][i] === 11) continue;
      const x = X0 + i, y = Y0 + j, v = rnd(x, y, 3);
      const fl = add(new THREE.PlaneGeometry(S + .01, S + .01), ['#5a544c', '#524c45', '#625b52', '#4e4943'][Math.floor(v * 4)], (x + .5) * S, .01 + v * .02, (y + .5) * S); fl.rotation.x = -Math.PI / 2;
      if (rnd(x, y, 8) < .1) add(new THREE.DodecahedronGeometry(.05 + rnd(x, y, 9) * .07, 0), '#6a645a', (x + rnd(x, y, 1)) * S, .04, (y + rnd(x, y, 2)) * S); }
    const lump = (x, y, h, k) => {   // one rock: two or three squashed boulders, tops rough
      const near = (x - 21) + (y - 16) > 5 || y > 24;   // camera side: low
      const hh = (near ? Math.min(h, 14) * .5 : h) * U * 1.6;
      for (let q = 0; q < (near ? 1 : 2); q++) { const r = S * (.5 + rnd(x, y, 20 + q) * .25), g = new THREE.IcosahedronGeometry(r, 0);
        const m = add(g, ROCK[(k + q) % 4], (x + .5 + (rnd(x, y, 30 + q) - .5) * .4) * S, hh * (.3 + q * .35), (y + .5 + (rnd(x, y, 40 + q) - .5) * .4) * S, rnd(x, y, 50 + q) * 6, rnd(x, y, 60 + q));
        m.scale.set(1, Math.max(.35, hh / r * (.55 - q * .1)), 1); } };
    const L = [];
    for (const o of data.objs) {
      if (o.type === 'rock') { if (o.name === 'Stalagmite') { const h = o.h * U * 2.2;
          add(new THREE.ConeGeometry(.22, h, 7), '#5e584e', (o.x1 + .5) * S, h / 2, (o.y1 + .5) * S, rnd(o.x1, o.y1) * 3);
          add(new THREE.ConeGeometry(.12, h * .6, 6), '#665f55', (o.x1 + .75) * S, h * .3, (o.y1 + .3) * S); }
        else lump(o.x1, o.y1, o.h || 30, o.x1 + o.y1); }
      else if (o.type === 'torch') {   // a torch in an iron bracket on a post, a flickering light
        const x = (o.x1 + .5) * S, z = (o.y1 + .5) * S;
        add(new THREE.CylinderGeometry(.035, .045, 1.5, 6), '#3a2a1c', x, .75, z);
        add(new THREE.CylinderGeometry(.07, .05, .14, 6), '#2a2a2c', x, 1.52, z);
        const fl = add(new THREE.ConeGeometry(.07, .26, 6), new THREE.MeshBasicMaterial({ color: '#ffb040' }), x, 1.7, z);
        const P = new THREE.PointLight('#ff9a48', 2.2, 7.5, 1.5); P.position.set(x, 1.9, z); G.add(P); lights.push(P); L.push([P, fl, rnd(o.x1, o.y1) * 10]); }
      else if (o.type === 'cavex') {   // the mouth: daylight on the gravel and a pale haze
        const x = (o.x1 + 1.5) * S, z = (o.y1 + .5) * S;
        const day = new THREE.Mesh(new THREE.PlaneGeometry(3 * S, 2.2 * S), new THREE.MeshBasicMaterial({ color: '#cfd8e0', transparent: true, opacity: .22, depthWrite: false }));
        day.rotation.x = -Math.PI / 2; day.position.set(x, .05, z - .6); G.add(day);
        const D = new THREE.SpotLight('#cfdcea', 3, 12, .7, .8, 1.3); D.position.set(x, 3, z + 2); D.target.position.set(x, 0, z - 3); G.add(D); G.add(D.target); lights.push(D);
        for (const s of [-1, 1]) lump(o.x1 + (s < 0 ? -1 : 3), o.y1, 40, 5); } }
    const amb = new THREE.HemisphereLight('#8a8c96', '#1a1612', .28); G.add(amb); lights.push(amb);
    ticks.push(t => { for (const [P, fl, ph] of L) { const f = .8 + .12 * Math.sin(t * 11 + ph) + .08 * Math.sin(t * 23.7 + ph * 2); P.intensity = 2.2 * f; fl.scale.set(1, f * 1.1, 1); } });
    return { group: G, lights, walls: [], tick: (t) => { for (const f of ticks) f(t); } };
  }
  return { group: G, lights, tick, walls };
}
