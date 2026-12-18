import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { mergeVertices } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
const S = 1.15, ROCK = ['#4a4640', '#3e3a35', '#55504a', '#46423c'];
const cv = document.getElementById('c');
const R = new THREE.WebGLRenderer({ canvas: cv, antialias: true }); R.setPixelRatio(Math.min(2, devicePixelRatio)); R.shadowMap.enabled = true;
R.toneMapping = THREE.ACESFilmicToneMapping; R.outputColorSpace = THREE.SRGBColorSpace;
const scene = new THREE.Scene(); scene.background = new THREE.Color('#17140f'); scene.fog = new THREE.Fog('#17140f', 22, 40);
const cam = new THREE.PerspectiveCamera(40, 1, .1, 100); const OC = new OrbitControls(cam, cv); OC.target.set(0, .6, 0); OC.enableDamping = true;
function gameCam() { cam.position.set(7.2, 8.6, 7.2); OC.target.set(0, .6, 0); }
gameCam();
scene.add(new THREE.HemisphereLight('#a8a49c', '#2a2622', 1.0));
const sun = new THREE.DirectionalLight('#e8e2d8', 1.4); sun.position.set(4, 10, 3); sun.castShadow = true; sun.shadow.mapSize.set(1024, 1024);
Object.assign(sun.shadow.camera, { left: -6, right: 6, top: 6, bottom: -6 }); scene.add(sun);
const torch = new THREE.PointLight('#ffa850', 9, 10, 1.6); torch.position.set(-3.2, 2.4, -2.6); scene.add(torch);
// seeded random
let seed = 7; const rnd = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
// floor: 9x9 tiles of gravel, faint tile pattern like the game's
const N = 9, floor = new THREE.Group(); scene.add(floor);
for (let x = 0; x < N; x++) for (let z = 0; z < N; z++) {
  const c = new THREE.Color((x + z) % 2 ? '#57524b' : '#5e5850').offsetHSL(0, 0, (rnd() - .5) * .03);
  const t = new THREE.Mesh(new THREE.PlaneGeometry(S, S), new THREE.MeshStandardMaterial({ color: c, roughness: 1 }));
  t.rotation.x = -Math.PI / 2; t.position.set((x - 4) * S, 0, (z - 4) * S); t.receiveShadow = true; floor.add(t);
}
// wall lumps round the back edges (like sets.js cave lumps)
function lump(x, z, h, k) {
  for (let q = 0; q < 3; q++) {
    const g = new THREE.IcosahedronGeometry(.75, 1); const p = g.attributes.position;
    for (let i = 0; i < p.count; i++) { const f = .8 + rnd() * .4; p.setXYZ(i, p.getX(i) * f, p.getY(i) * f, p.getZ(i) * f); }
    g.computeVertexNormals();
    const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: ROCK[(k + q) % 4], roughness: 1, flatShading: true }));
    m.scale.set(1.1, h * (.5 + q * .3), 1.1); m.position.set(x + (rnd() - .5) * .5, h * (.3 + q * .3), z + (rnd() - .5) * .5); m.rotation.y = rnd() * 6;
    m.castShadow = m.receiveShadow = true; scene.add(m);
  }
}
for (let i = 0; i < N; i++) { lump((i - 4) * S, -5.4 * S, 2.2 + rnd(), i); lump(-5.4 * S, (i - 4) * S, 2.2 + rnd(), i + 2); }
// player stand-in (the game draws your character here)
const pl = new THREE.Group(); scene.add(pl);
{ const m = new THREE.MeshStandardMaterial({ color: '#4c5a3a', roughness: 1 }), mh = new THREE.MeshStandardMaterial({ color: '#8a6a50', roughness: 1 });
  const b = new THREE.Mesh(new THREE.CapsuleGeometry(.2, .95, 4, 10), m); b.position.y = .72; const h = new THREE.Mesh(new THREE.SphereGeometry(.13, 12, 10), mh); h.position.y = 1.5;
  [b, h].forEach(o => { o.castShadow = true; pl.add(o); }); }
const PT = [0, 0];   // your tile
// ---------- the boulders (designed by Claude, no reference)
const LOOKS = {
  A: { name: 'A Ceiling chunk', note: 'a broken slab off the cave roof: flat fracture faces, sharp edges' },
  B: { name: 'B Round boulder', note: 'a weathered lump like the wall rocks, smooth and heavy' },
  C: { name: 'C Shard cluster', note: 'three jagged pieces falling together' },
};
const SIZES = { full: 'Full', fewer: 'Fewer', fewest: 'Fewest' };
function rock(detail, rad, cut, smooth, sd) {
  seed = sd; let g = new THREE.IcosahedronGeometry(rad, detail); g.deleteAttribute('normal'); g.deleteAttribute('uv'); g = mergeVertices(g);
  const p = g.attributes.position, v = new THREE.Vector3();
  const planes = []; for (let i = 0; i < cut; i++) { const n = new THREE.Vector3(rnd() - .5, rnd() - .5, rnd() - .5).normalize(); planes.push([n, rad * (.55 + rnd() * .25)]); }
  const bump = []; for (let i = 0; i < 6; i++) bump.push([new THREE.Vector3(rnd() - .5, rnd() - .5, rnd() - .5).normalize(), (rnd() - .5) * .25]);
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i); const d = v.clone().normalize(); let r = rad;
    for (const [n, a] of bump) r *= 1 + a * Math.max(0, d.dot(n)) ** 2;
    v.copy(d).multiplyScalar(r);
    for (const [n, o] of planes) { const k = v.dot(n); if (k > o) v.addScaledVector(n, o - k); }   // flat fracture faces
    p.setXYZ(i, v.x, v.y * .82, v.z);
  }
  g = g.toNonIndexed(); g.computeVertexNormals(); g.userData.smooth = smooth; return g;
}
const BCACHE = {};
function boulderGeo(look, size) {
  const k = look + size; if (BCACHE[k]) return BCACHE[k];
  const det = { full: 2, fewer: 1, fewest: 0 }[size];
  let parts;
  if (look === 'A') parts = [[rock(det, .56, 6, false, 11), [0, 0, 0], [1.35, .58, 1.1]]];
  else if (look === 'B') parts = [[rock(det, .46, 0, true, 23), [0, 0, 0], [1, 1.1, .95]]];
  else { const d2 = Math.max(0, det - 1); parts = [[rock(d2, .3, 4, false, 31), [-.12, .05, 0], [1, 1.2, .9]], [rock(d2, .24, 4, false, 37), [.22, -.08, .1], [1, 1.3, .8]], [rock(d2, .2, 4, false, 41), [.02, -.05, -.22], [1.1, 1, 1]]];
    if (size === 'fewest') parts = parts.slice(0, 2); }
  let tris = 0; for (const [g] of parts) tris += g.attributes.position.count / 3;
  return BCACHE[k] = { parts, tris };
}
const matFor = (look, i) => new THREE.MeshStandardMaterial({ color: new THREE.Color(ROCK[i % 4]).offsetHSL(0, 0, look === 'A' ? .02 : 0), roughness: 1, metalness: 0, flatShading: look !== 'B', transparent: true });
function makeBoulder(look, size) {
  const B = boulderGeo(look, size), g = new THREE.Group();
  B.parts.forEach(([geo, pos, sc], i) => { const m = new THREE.Mesh(geo, matFor(look, i + 1)); m.position.set(...pos); m.scale.set(...sc); m.castShadow = true; m.receiveShadow = true; g.add(m); });
  g.userData.tris = B.tris; return g;
}
// ---------- warnings
function radTex(inner, outer, col) {
  const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d');
  const gr = x.createRadialGradient(64, 64, 64 * inner, 64, 64, 64 * outer); gr.addColorStop(0, col); gr.addColorStop(1, 'rgba(0,0,0,0)');
  x.fillStyle = gr; x.fillRect(0, 0, 128, 128); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
const SHADOW = radTex(.25, 1, 'rgba(0,0,0,0.85)'), DUST = radTex(0, 1, 'rgba(190,170,140,0.9)');
const WARN = { W1: 'Shadow grows', W2: 'Shadow + dust from the roof', W3: 'Shadow + tile outline' };
function tileOutline() {
  const s = S * .48, pts = [[-s, -s], [s, -s], [s, s], [-s, s], [-s, -s]].map(([a, b]) => new THREE.Vector3(a, .02, b));
  const l = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({ color: '#ff7a2a', transparent: true }));
  const f = new THREE.Mesh(new THREE.PlaneGeometry(S * .96, S * .96), new THREE.MeshBasicMaterial({ color: '#ff5a1a', transparent: true, opacity: .0, depthWrite: false }));
  f.rotation.x = -Math.PI / 2; f.position.y = .015; const g = new THREE.Group(); g.add(l, f); return g;
}
// ---------- one drop: warning at t=0, lands at T_LAND (3 ticks = 1.8 s), breaks, clears
const T_LAND = 1.8, H0 = 6, FALL = .55;
const drops = []; let L = { look: 'A', size: 'fewer', warn: 'W1' }, loop = true, slow = 1;
function addDrop(tx, tz, delay) {
  const pos = new THREE.Vector3(tx * S, 0, tz * S), g = new THREE.Group(); g.position.copy(pos); scene.add(g);
  const sh = new THREE.Mesh(new THREE.PlaneGeometry(S * 1.1, S * 1.1), new THREE.MeshBasicMaterial({ map: SHADOW, transparent: true, depthWrite: false, opacity: 0 }));
  sh.rotation.x = -Math.PI / 2; sh.position.y = .012; g.add(sh);
  let out = null; if (L.warn === 'W3') { out = tileOutline(); g.add(out); }
  let dust = null; if (L.warn === 'W2') {
    const n = 40, a = new Float32Array(n * 3), sp = []; for (let i = 0; i < n; i++) { sp.push([(Math.random() - .5) * .5, Math.random() * H0, (Math.random() - .5) * .5, .8 + Math.random() * 1.5]); }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(a, 3));
    dust = new THREE.Points(geo, new THREE.PointsMaterial({ map: DUST, size: .09, transparent: true, depthWrite: false, opacity: 0, color: '#c8b8a0' })); dust.userData.sp = sp; g.add(dust);
  }
  const b = makeBoulder(L.look, L.size); b.visible = false; b.rotation.set(Math.random() * 3, Math.random() * 6, Math.random() * 3); scene.add(b);
  drops.push({ t: -delay, g, sh, out, dust, b, pos, frag: null, puff: null, spin: new THREE.Vector3(Math.random() - .5, Math.random() - .5, Math.random() - .5).multiplyScalar(4), hitShown: 0 });
}
function breakUp(d) {
  // the boulder splits into pieces that tumble out and sink, and a dust puff rolls out
  d.b.visible = false; const fr = [];
  const k = L.size === 'fewest' ? 4 : 6;
  for (let i = 0; i < k; i++) {
    const m = new THREE.Mesh(rock(0, .12 + Math.random() * .1, 3, false, 100 + i * 7 + Math.floor(Math.random() * 50)), matFor('A', i)); m.castShadow = true;
    m.position.copy(d.pos).add(new THREE.Vector3((Math.random() - .5) * .3, .15, (Math.random() - .5) * .3)); scene.add(m);
    const a = Math.random() * Math.PI * 2, sp = .8 + Math.random() * 1.4; fr.push({ m, v: new THREE.Vector3(Math.cos(a) * sp, 1.2 + Math.random() * 1.5, Math.sin(a) * sp), w: new THREE.Vector3(Math.random() * 8, Math.random() * 8, 0) });
  }
  d.frag = fr;
  const pf = []; for (let i = 0; i < 9; i++) { const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: DUST, transparent: true, depthWrite: false, opacity: .0, color: '#b8ad9c' }));
    const a = i / 9 * Math.PI * 2 + Math.random() * .4; sp.position.copy(d.pos).setY(.25); sp.userData = { dx: Math.cos(a), dz: Math.sin(a), sp: .9 + Math.random() * .8, s0: .35 + Math.random() * .25 }; scene.add(sp); pf.push(sp); }
  d.puff = pf;
}
// hit splat over the player when a boulder lands on your tile
const splat = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const t = new THREE.CanvasTexture(c); const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, depthTest: false, transparent: true })); s.scale.set(.42, .42, 1); s.visible = false; s.renderOrder = 9; scene.add(s); s.userData = { c, t, T: 0 }; return s; })();
function showSplat(n) { const { c, t } = splat.userData, x = c.getContext('2d'); x.clearRect(0, 0, 64, 64); x.fillStyle = '#c01818'; x.beginPath();
  for (let i = 0; i < 7; i++) { const a = i / 7 * Math.PI * 2 - Math.PI / 2; x.lineTo(32 + Math.cos(a) * 28, 32 + Math.sin(a) * 28); } x.fill(); x.fillStyle = '#fff'; x.font = 'bold 26px sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(n, 32, 34); t.needsUpdate = true;
  splat.position.set(PT[0] * S, 1.25, PT[1] * S); splat.visible = true; splat.userData.T = 1.1; }
function frameDrop(d, dt) {
  d.t += dt; const t = d.t; if (t < 0) return true;
  const k = Math.min(1, t / T_LAND);
  // shadow: grows and darkens until it lands
  d.sh.material.opacity = t < T_LAND ? .25 + .65 * k * k : Math.max(0, .9 - (t - T_LAND) * 2.5); const s = .35 + .75 * k; d.sh.scale.set(s, s, 1);
  if (d.out) { const pul = .5 + .5 * Math.sin(t * 12); d.out.children[0].material.opacity = t < T_LAND ? .55 + .45 * pul : Math.max(0, 1 - (t - T_LAND) * 3); d.out.children[1].material.opacity = t < T_LAND ? .12 + .18 * pul * k : 0; }
  if (d.dust) { const p = d.dust.geometry.attributes.position, sp = d.dust.userData.sp;
    for (let i = 0; i < sp.length; i++) { let y = sp[i][1] - t * sp[i][3] * 2.2; y = ((y % H0) + H0) % H0; p.setXYZ(i, sp[i][0], y, sp[i][2]); } p.needsUpdate = true;
    d.dust.material.opacity = t < T_LAND ? Math.min(.85, t * 1.5) : Math.max(0, .85 - (t - T_LAND) * 3); }
  // the boulder: drops out of the roof for the last FALL seconds, spinning a little
  const tf = t - (T_LAND - FALL);
  if (tf >= 0 && t < T_LAND) { const f = tf / FALL; d.b.visible = true; d.b.position.copy(d.pos).setY(.45 + (H0 - .45) * (1 - f * f)); d.b.rotation.x += d.spin.x * dt; d.b.rotation.y += d.spin.y * dt; }
  if (t >= T_LAND && !d.frag) { breakUp(d); shake = .18; if (Math.round(d.pos.x / S) === PT[0] && Math.round(d.pos.z / S) === PT[1]) showSplat(8 + Math.floor(Math.random() * 15)); }
  if (d.frag) { const u = t - T_LAND;
    for (const f of d.frag) { f.v.y -= 9.8 * dt; f.m.position.addScaledVector(f.v, dt); if (f.m.position.y < .06) { f.m.position.y = .06; f.v.multiplyScalar(.45); f.v.y = Math.abs(f.v.y) * .3; } f.m.rotation.x += f.w.x * dt * (f.v.length() > .2 ? 1 : 0); f.m.rotation.y += f.w.y * dt * (f.v.length() > .2 ? 1 : 0);
      if (u > 1.1) { f.m.material.opacity = Math.max(0, 1 - (u - 1.1) / .6); f.m.position.y -= dt * .1; } }
    for (const c of d.puff) { const q = c.userData, e = 1 - Math.exp(-u * 3); c.position.set(d.pos.x + q.dx * q.sp * e, .25 + u * .35, d.pos.z + q.dz * q.sp * e);
      const ss = q.s0 + u * .9; c.scale.set(ss, ss, 1); c.material.opacity = u < .08 ? u / .08 * .55 : Math.max(0, .55 * (1 - (u - .08) / 1.3)); }
    if (u > 1.8) { scene.remove(d.g, d.b, ...d.puff); for (const f of d.frag) scene.remove(f.m); return false; } }
  return true;
}
let shake = 0, nextT = .3;
function volley() {   // like the game: your tile plus a few more
  addDrop(PT[0], PT[1], 0); const used = new Set([PT.join()]);
  for (let i = 0; i < 4; i++) { let x, z; do { x = Math.floor(Math.random() * 7) - 3; z = Math.floor(Math.random() * 7) - 3; } while (used.has(x + ',' + z)); used.add(x + ',' + z); addDrop(x, z, Math.random() * .15); }
}
// ---------- UI
function btns(id, map, key) {
  const el = document.getElementById(id); el.textContent = '';
  for (const k in map) { const b = document.createElement('button'); b.textContent = typeof map[k] === 'string' ? map[k] : map[k].name; b.className = L[key] === k ? 'on' : ''; b.onclick = () => { L[key] = k; draw(); }; el.appendChild(b); }
}
function draw() {
  btns('bk', LOOKS, 'look'); btns('bw', WARN, 'warn');
  const zs = {}; for (const k in SIZES) zs[k] = SIZES[k] + ' ' + boulderGeo(L.look, k).tris + ' tris'; btns('bz', zs, 'size');
  document.getElementById('info').textContent = LOOKS[L.look].name + ': ' + LOOKS[L.look].note + '. ' + boulderGeo(L.look, L.size).tris + ' triangles per boulder (up to 5 at once).';
  window.__rv = { L, tris: boulderGeo(L.look, L.size).tris, drops };
}
draw();
document.getElementById('drop').onclick = () => volley();
document.getElementById('loop').onclick = e => { loop = !loop; e.target.className = loop ? 'on' : ''; };
document.getElementById('slow').onclick = e => { slow = slow === 1 ? .3 : 1; e.target.className = slow < 1 ? 'on' : ''; };
document.getElementById('cam').onclick = () => gameCam();
document.getElementById('hide').onclick = e => { const u = document.getElementById('ui'); const h = u.style.display !== 'none'; u.style.display = h ? 'none' : ''; e.target.textContent = h ? 'Show panel' : 'Hide panel'; };
// ---------- loop
const clk = new THREE.Clock(); window.__step = (T) => { for (let t = 0; t < T; t += 1 / 60) tick(1 / 60); };
function tick(dt) {
  dt *= slow;
  if (loop) { nextT -= dt; if (nextT <= 0) { volley(); nextT = 4.2; } }
  for (let i = drops.length - 1; i >= 0; i--) if (!frameDrop(drops[i], dt)) drops.splice(i, 1);
  if (splat.visible) { splat.userData.T -= dt; splat.position.y += dt * .25; if (splat.userData.T <= 0) splat.visible = false; }
  torch.intensity = 9 + Math.sin(performance.now() * .013) * 1.5;
}
function resize() { const w = innerWidth, h = innerHeight; R.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); }
addEventListener('resize', resize); resize();
R.setAnimationLoop(() => { const dt = Math.min(.05, clk.getDelta()); if (!window.__manual) tick(dt); OC.update();
  if (shake > 0) { shake = Math.max(0, shake - dt * .9); cam.position.x += (Math.random() - .5) * shake * .3; cam.position.y += (Math.random() - .5) * shake * .3; }
  R.render(scene, cam); });
