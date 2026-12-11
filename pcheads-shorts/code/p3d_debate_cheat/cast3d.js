// PC-Heads 3D cast: same simple look as the 2D cast (monitor head, CPU body, thin black stick limbs,
// white mittens + sneakers, thick black outlines), but built in three.js so it walks, turns its head,
// looks back over its shoulder, falls, and the camera can go behind it.
import * as THREE from 'three';

const RED = [255, 38, 38], BLUE = [90, 166, 255], GREEN = [77, 255, 115];
const grad = new THREE.DataTexture(new Uint8Array([110, 185, 255]), 3, 1, THREE.RedFormat);
grad.minFilter = grad.magFilter = THREE.NearestFilter; grad.needsUpdate = true;
export const toon = (col) => new THREE.MeshToonMaterial({ color: col, gradientMap: grad });
const INKM = new THREE.MeshBasicMaterial({ color: 0x0d0d10, side: THREE.BackSide });
const LIMB = new THREE.MeshBasicMaterial({ color: 0x111114 });

// box with an inverted-hull outline of fixed thickness th
export function obox(w, h, d, mat, th = 0.012) {
  const g = new THREE.Group();
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); m.castShadow = true; m.receiveShadow = true; g.add(m);
  const o = new THREE.Mesh(new THREE.BoxGeometry(w + 2 * th, h + 2 * th, d + 2 * th), INKM); g.add(o);
  g.userData.mesh = m; return g;
}
function osphere(r, mat, sx = 1, sy = 1, sz = 1, th = 0.012) {
  const g = new THREE.Group();
  const m = new THREE.Mesh(new THREE.SphereGeometry(r, 20, 14), mat); m.castShadow = true; g.add(m);
  const o = new THREE.Mesh(new THREE.SphereGeometry(r + th, 20, 14), INKM); g.add(o);
  g.scale.set(sx, sy, sz); return g;
}
function stick(len, r = 0.017) {           // thin black limb hanging down from its pivot
  const g = new THREE.Group();
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, len, 8), LIMB); m.position.y = -len / 2; m.castShadow = true; g.add(m);
  const j = new THREE.Mesh(new THREE.SphereGeometry(r * 1.05, 8, 6), LIMB); g.add(j);
  return g;
}

// ---------- 2D face (ported from pcheads_lib.face) ----------
function glow(c, paths, col, lw = 8) {
  c.lineCap = 'round'; c.lineJoin = 'round';
  for (const [wd, al] of [[lw * 3.4, 0.14], [lw * 2, 0.32], [lw, 1]]) {
    c.strokeStyle = `rgba(${col[0]},${col[1]},${col[2]},${al})`; c.lineWidth = wd;
    for (const p of paths) { c.beginPath(); c.moveTo(...p[0]); for (const q of p.slice(1)) c.lineTo(...q); c.stroke(); }
  }
}
function rng(seed) { let s = seed | 0; return () => ((s = (s * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff); }
function heart(cx, cy, s) { const p = []; for (let k = 0; k <= 24; k++) { const a = k / 24 * 2 * Math.PI; p.push([cx + s * Math.sin(a) ** 3, cy - s * (13 * Math.cos(a) - 5 * Math.cos(2 * a) - 2 * Math.cos(3 * a) - Math.cos(4 * a)) / 16]); } return p; }
export function drawFace(c, who, ex, m, t, blink, noEyes = false, crumbs = false) {
  const col = who === 'vil' ? RED : BLUE; const P = []; const by = -40;
  const finish = () => { glow(c, P, col); if (who === 'cop') glow(c, [[[-50, 24], [-20, 16], [0, 22], [20, 16], [50, 24]]], BLUE, 5);
    if (crumbs) { c.fillStyle = '#f0d39a'; for (const [x, y, r] of [[-20, 70, 6], [12, 78, 5], [30, 64, 6], [-38, 80, 4], [4, 60, 4], [46, 78, 5], [-6, 86, 4]]) { c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); } } };
  if (ex === 'love' || ex === 'raise' || ex === 'chew') {
    const o = 6 + 34 * m;
    if (ex === 'love') {
      if (!noEyes) { const s = 30 * (1 + 0.15 * Math.sin(t * 14)); P.push(heart(-60, -4, s), heart(60, -4, s)); }
      P.push([[-58, 38], [58, 38], [42, 44 + o + 16], [-42, 44 + o + 16], [-58, 38]]);
    } else if (ex === 'raise') {
      P.push([[-90, by + 6], [-30, by + 6]], [[30, by - 8], [60, by - 30], [92, by - 14]]);
      if (!noEyes) P.push(...(blink ? [[[-78, -6], [-42, -6]], [[42, -10], [78, -10]]] : [[[-80, -8], [-40, -8], [-44, 2], [-76, 2], [-80, -8]], [[40, -16], [80, -16], [76, 6], [44, 6], [40, -16]]]));
      P.push(m < 0.15 ? [[-45, 50], [30, 50], [45, 42]] : [[-45, 46], [45, 46], [38, 46 + o], [-38, 46 + o], [-45, 46]]);
    } else {   // chew
      P.push([[-90, by + 4], [-30, by - 4]], [[30, by - 4], [90, by + 4]]);
      if (!noEyes) P.push([[-80, -6], [-40, -6]], [[40, -6], [80, -6]]);
      const pts = []; for (let x = -42; x <= 42; x += 6) pts.push([x, 50 + 8 * Math.sin(x / 9 + t * 22) * (0.5 + 0.5 * Math.abs(Math.sin(t * 9)))]); P.push(pts);
    }
    finish(); return;
  }
  if (ex === 'angry') P.push([[-90, by + 2], [-30, by + 18]], [[30, by + 18], [90, by + 2]]);
  else if (ex === 'sus') P.push([[-90, by + 10], [-30, by + 10]], [[30, by - 2], [90, by - 14]]);
  else if (ex === 'smug') P.push([[-90, by + 4], [-30, by - 6]], [[30, by - 10], [90, by + 2]]);
  else if (ex === 'panic' || ex === 'shock') P.push([[-90, by - 4], [-30, by - 22]], [[30, by - 22], [90, by - 4]]);
  else if (ex === 'deadpan') P.push([[-90, by + 4], [-30, by + 4]], [[30, by + 4], [90, by + 4]]);
  else if (ex === 'dizzy') {}
  if (ex === 'dizzy') {
    for (const sx of [-60, 60]) { const pts = []; for (let a = 0; a < 14; a += 0.4) pts.push([sx + a * 2.2 * Math.cos(a + t * 6), -6 + a * 2.2 * Math.sin(a + t * 6)]); P.push(pts); }
  } else if (ex !== 'glitch' && !noEyes) {
    if (blink || ex === 'sleep') P.push([[-78, -6], [-42, -6]], [[42, -6], [78, -6]]);
    else if (ex === 'smug' || ex === 'deadpan') P.push([[-80, -8], [-40, -8], [-44, 2], [-76, 2], [-80, -8]], [[40, -8], [80, -8], [76, 2], [44, 2], [40, -8]]);
    else if (ex === 'sus') P.push([[-80, -6], [-40, -6]], [[40, -12], [80, -12], [76, 4], [44, 4], [40, -12]]);
    else if (ex === 'panic' || ex === 'shock') {
      const r = ex === 'shock' ? 30 : 18;
      for (const sx of [-60, 60]) { const pts = []; for (let k = 0; k <= 14; k++) { const a = k / 14 * 2 * Math.PI; pts.push([sx + r * Math.cos(a), -6 + r * Math.sin(a)]); } P.push(pts); }
    } else P.push([[-80, -12], [-40, -2], [-44, 6], [-78, 0], [-80, -12]], [[40, -2], [80, -12], [78, 0], [44, 6], [40, -2]]);
  }
  const o = 6 + 34 * m;
  if (ex === 'glitch') {
    const R = rng(Math.floor(t * 24) + 7);
    for (let i = 0; i < 8; i++) { const y = -70 + i * 19 + (R() - 0.5) * 10, x0 = -120 + R() * 90; P.push([[x0, y], [x0 + 70 + R() * 100, y - R() * 9]]); }
  } else if (ex === 'smug') P.push(m < 0.15 ? [[-55, 52], [45, 40], [55, 30]] : [[-55, 48], [50, 34], [46, 34 + o * 0.8], [-46, 48 + o * 0.5], [-55, 48]]);
  else if (ex === 'shock') P.push([[-26, 40], [26, 40], [30, 40 + o + 26], [-30, 40 + o + 26], [-26, 40]]);
  else if (ex === 'panic') { P.push([[-40, 40], [40, 40], [46, 40 + o + 10], [-46, 40 + o + 10], [-40, 40]]); P.push([[-30, 44], [-15, 50], [0, 44], [15, 50], [30, 44]]); }
  else if (ex === 'angry') P.push([[-55, 46], [55, 46], [48, 46 + o], [-48, 46 + o], [-55, 46]]);
  else if (ex === 'dizzy') P.push([[-45, 50], [-22, 42], [0, 50], [22, 42], [45, 50]]);
  else P.push(m < 0.15 ? [[-45, 50], [45, 50]] : [[-45, 46], [45, 46], [38, 46 + o], [-38, 46 + o], [-45, 46]]);
  finish();
}

// ---------- podcast host faces (Blaze 'gta' orange shades, Bloxy 'rbx' green pixel eyes) ----------
const ORANGE=[255,140,31], GREEN2=[77,255,115];
export function drawHostFace(c, who, ex, m, t, blink) {
  const P = []; const o = 6 + 34 * m;
  if (who === 'gta') {
    const shades = !(ex === 'panic' || ex === 'shock' || ex === 'cry');
    if (shades) {
      for (const sx of [-62, 62]) { c.fillStyle = '#0c0c0e'; c.beginPath(); c.moveTo(sx - 46, -44); c.lineTo(sx + 46, -44); c.lineTo(sx + 38, 0); c.lineTo(sx - 38, 0); c.closePath(); c.fill();
        P.push([[sx - 46, -44], [sx + 46, -44], [sx + 38, 0], [sx - 38, 0], [sx - 46, -44]]); }
      P.push([[-16, -40], [16, -40]]);
      c.fillStyle = 'rgba(255,255,255,0.25)'; for (const sx of [-62, 62]) { c.beginPath(); c.moveTo(sx - 30, -38); c.lineTo(sx - 18, -38); c.lineTo(sx - 30, -10); c.closePath(); c.fill(); }
    } else {   // shades pushed up on the forehead, big round eyes
      P.push([[-100, -78], [-20, -78], [-26, -58], [-94, -58], [-100, -78]], [[20, -78], [100, -78], [94, -58], [26, -58], [20, -78]]);
      const r = ex === 'shock' ? 30 : 22;
      for (const sx of [-60, 60]) { const pts = []; for (let k = 0; k <= 14; k++) { const a = k / 14 * 2 * Math.PI; pts.push([sx + r * Math.cos(a), -10 + r * Math.sin(a)]); } P.push(pts); }
      if (ex === 'cry') { c.fillStyle = 'rgba(120,200,255,0.9)'; for (const sx of [-60, 60]) { const y = 20 + ((t * 140) % 60); c.beginPath(); c.ellipse(sx + 14, y, 7, 11, 0, 0, 7); c.fill(); c.fillRect(sx + 10, 12, 8, y - 12); } }
    }
    if (ex === 'angry' || ex === 'shout' || ex === 'laugh') P.push([[-104, -64], [-28, -50]], [[28, -50], [104, -64]]);
    if (ex === 'smug') P.push(m < 0.15 ? [[-50, 50], [40, 40], [55, 26]] : [[-50, 44], [48, 34], [42, 34 + o * 0.8], [-44, 44 + o * 0.5], [-50, 44]]);
    else if (ex === 'quiet') P.push(m < 0.12 ? [[-22, 52], [22, 52]] : [[-20, 48], [20, 48], [16, 48 + o * 0.5], [-16, 48 + o * 0.5], [-20, 48]]);
    else if (ex === 'panic' || ex === 'cry') { P.push([[-40, 40], [40, 40], [46, 50 + o], [-46, 50 + o], [-40, 40]]); P.push([[-30, 44], [-15, 50], [0, 44], [15, 50], [30, 44]]); }
    else if (ex === 'shock') P.push([[-24, 42], [24, 42], [28, 42 + o + 26], [-28, 42 + o + 26], [-24, 42]]);
    else if (ex === 'laugh') { P.push([[-62, 30], [62, 30], [40, 40 + o + 22], [-40, 40 + o + 22], [-62, 30]]); P.push([[-50, 36], [50, 36]]); }
    else P.push([[-50, 44], [50, 44], [42, 44 + o], [-42, 44 + o], [-50, 44]]);
    glow(c, P, ORANGE);
  } else {
    const ey = -26;
    for (const sx of [-60, 60]) {
      if (blink) P.push([[sx - 22, ey], [sx + 22, ey]]);
      else if (ex === 'deadpan' || ex === 'smug') P.push([[sx - 22, ey - 4], [sx + 22, ey - 4], [sx + 22, ey + 10], [sx - 22, ey + 10], [sx - 22, ey - 4]]);
      else if (ex === 'shock') { P.push([[sx - 30, ey - 30], [sx + 30, ey - 30], [sx + 30, ey + 30], [sx - 30, ey + 30], [sx - 30, ey - 30]]); P.push([[sx - 6, ey - 6], [sx + 6, ey - 6], [sx + 6, ey + 6], [sx - 6, ey + 6], [sx - 6, ey - 6]]); }
      else if (ex === 'love') { P.push([[sx - 20, ey - 8], [sx - 10, ey - 18], [sx, ey - 8], [sx + 10, ey - 18], [sx + 20, ey - 8], [sx, ey + 14], [sx - 20, ey - 8]]); }
      else { P.push([[sx - 20, ey - 20], [sx + 20, ey - 20], [sx + 20, ey + 20], [sx - 20, ey + 20], [sx - 20, ey - 20]]); P.push([[sx - 6, ey - 6], [sx + 6, ey - 6], [sx + 6, ey + 6], [sx - 6, ey + 6], [sx - 6, ey - 6]]); }
    }
    if (ex === 'deadpan') P.push([[-85, -60], [-35, -60]], [[35, -60], [85, -60]]);
    else if (ex === 'smug' || ex === 'raise') P.push([[-85, -58], [-35, -58]], [[35, -72], [60, -82], [85, -72]]);
    else if (ex === 'shock') P.push([[-90, -78], [-30, -86]], [[30, -86], [90, -78]]);
    const o2 = 4 + 30 * m;
    if (ex === 'smug' && m < 0.15) P.push([[-40, 52], [20, 52], [20, 42], [48, 42]]);
    else if (ex === 'shock') P.push([[-22, 40], [22, 40], [22, 40 + o2 + 22], [-22, 40 + o2 + 22], [-22, 40]]);
    else if (m < 0.12) P.push([[-40, 50], [40, 50]]);
    else P.push([[-40, 44], [40, 44], [40, 44 + o2], [-40, 44 + o2], [-40, 44]]);
    glow(c, P, GREEN2);
  }
}
// ---------- FX sprites ----------
function spriteTex(draw, w = 128, h = 128) { const cv = document.createElement('canvas'); cv.width = w; cv.height = h; const c = cv.getContext('2d'); draw(c, w, h); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t; }
const TEX = {};
function texes() {
  if (TEX.heart) return TEX;
  TEX.heart = spriteTex((c) => { c.translate(64, 60); c.beginPath(); for (let k = 0; k <= 40; k++) { const a = k / 40 * 2 * Math.PI; c.lineTo(46 * Math.sin(a) ** 3, -46 * (13 * Math.cos(a) - 5 * Math.cos(2 * a) - 2 * Math.cos(3 * a) - Math.cos(4 * a)) / 16); } c.closePath(); c.fillStyle = '#ff4d7a'; c.fill(); c.lineWidth = 8; c.strokeStyle = '#111'; c.stroke(); });
  TEX.sweat = spriteTex((c) => { c.translate(64, 64); c.beginPath(); c.moveTo(0, -50); c.bezierCurveTo(34, -4, 30, 44, 0, 44); c.bezierCurveTo(-30, 44, -34, -4, 0, -50); c.fillStyle = '#8fd6ff'; c.fill(); c.lineWidth = 8; c.strokeStyle = '#111'; c.stroke(); c.fillStyle = 'rgba(255,255,255,0.85)'; c.beginPath(); c.arc(-10, 16, 9, 0, 7); c.fill(); });
  TEX.z = spriteTex((c) => { c.font = 'bold 110px Poppins, sans-serif'; c.textAlign = 'center'; c.lineWidth = 12; c.strokeStyle = '#111'; c.strokeText('Z', 64, 104); c.fillStyle = '#ffffff'; c.fillText('Z', 64, 104); });
  TEX.excl = spriteTex((c) => { c.font = 'bold 120px Poppins, sans-serif'; c.textAlign = 'center'; c.lineWidth = 14; c.strokeStyle = '#111'; c.strokeText('!', 64, 112); c.fillStyle = '#ffd21a'; c.fillText('!', 64, 112); });
  TEX.smoke = spriteTex((c) => { const g = c.createRadialGradient(64, 64, 5, 64, 64, 62); g.addColorStop(0, 'rgba(200,200,205,0.95)'); g.addColorStop(0.6, 'rgba(150,150,158,0.6)'); g.addColorStop(1, 'rgba(120,120,128,0)'); c.fillStyle = g; c.fillRect(0, 0, 128, 128); });
  for (const [k, col] of [['eyeR', [255, 38, 38]], ['eyeB', [90, 166, 255]]]) TEX[k] = spriteTex((c) => { c.fillStyle = '#18181b'; c.beginPath(); c.arc(64, 64, 58, 0, 7); c.fill(); glow(c, [[...Array(25)].map((_, i) => [64 + 40 * Math.cos(i / 24 * 6.2832), 64 + 40 * Math.sin(i / 24 * 6.2832)])], col, 9); c.fillStyle = `rgb(${col})`; c.beginPath(); c.arc(64, 64, 12, 0, 7); c.fill(); c.lineWidth = 6; c.strokeStyle = '#0d0d10'; c.beginPath(); c.arc(64, 64, 60, 0, 7); c.stroke(); });
  return TEX;
}
function spr(tex, parent, n = 1) { const a = []; for (let i = 0; i < n; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false })); s.visible = false; parent.add(s); a.push(s); } return a; }
// deterministic emitter: particles spawn every gap sec from t0 while active, live for life sec
function emit(pool, t, t0, t1, cfg) {
  pool.forEach((s, i) => {
    s.visible = false; if (t0 == null || t < t0) return;
    const n = pool.length, per = cfg.gap * n; let age = ((t - t0 - i * cfg.gap) % per + per) % per;
    const born = t - age; if (t - t0 < i * cfg.gap || born > t1 || age > cfg.life) return;
    const k = age / cfg.life, sd = (i % 2 ? 1 : -1);
    s.visible = true; s.position.set(cfg.p[0] * (cfg.mirror ? sd : 1) + cfg.v[0] * age * (cfg.mirror ? sd : 1) + (cfg.wob || 0) * Math.sin(age * 9 + i), cfg.p[1] + cfg.v[1] * age, cfg.p[2] + cfg.v[2] * age);
    s.scale.setScalar(cfg.s0 + (cfg.s1 - cfg.s0) * k); s.material.opacity = k < 0.15 ? k / 0.15 : (k > 0.7 ? (1 - k) / 0.3 : 1) * (cfg.a || 1);
  });
}

// ---------- character ----------
export function makeChar(who) {
  const isV = who === 'vil'; const isHost = who === 'gta' || who === 'rbx';
  const root = new THREE.Group();            // on the floor, rotation.y = heading
  const tilt = new THREE.Group(); root.add(tilt);   // falls (rotation.x)
  const hips = new THREE.Group(); hips.position.y = 0.42; tilt.add(hips);
  const bodyCol = { vil: 0x242428, cop: 0x262c40, gta: 0x7a1c1e, rbx: 0x1d7590 }[who];
  // legs
  const legs = [];
  for (const s of [1, -1]) {
    const thigh = new THREE.Group(); thigh.position.set(0.09 * s, 0, 0); hips.add(thigh); thigh.add(stick(0.21, 0.02));
    const knee = new THREE.Group(); knee.position.y = -0.21; thigh.add(knee); knee.add(stick(0.19, 0.02));
    const foot = obox(0.095, 0.06, 0.17, toon(0xf2f2f4), 0.01); foot.position.set(0, -0.2, 0.035); knee.add(foot);
    const sole = new THREE.Mesh(new THREE.BoxGeometry(0.097, 0.018, 0.172), toon(0x2a2a30)); sole.position.set(0, -0.225, 0.035); knee.add(sole);
    legs.push({ thigh, knee });
  }
  // torso
  const torso = new THREE.Group(); hips.add(torso);
  const body = obox(0.40, 0.52, 0.30, toon(bodyCol), 0.014); body.position.y = 0.26; torso.add(body);
  const bc = document.createElement('canvas'); bc.width = 256; bc.height = 333;
  const btex = new THREE.CanvasTexture(bc); btex.colorSpace = THREE.SRGBColorSpace;
  const bfront = new THREE.Mesh(new THREE.PlaneGeometry(0.385, 0.505), new THREE.MeshBasicMaterial({ map: btex }));
  bfront.position.set(0, 0.26, 0.151); torso.add(bfront);
  // arms
  const arms = [];
  for (const s of [1, -1]) {
    const sh = new THREE.Group(); sh.position.set(0.215 * s, 0.45, 0); torso.add(sh); sh.add(stick(0.2));
    const el = new THREE.Group(); el.position.y = -0.2; sh.add(el); el.add(stick(0.19));
    const hand = osphere(0.05, toon(0xeeeef2), 1, 0.9, 0.85, 0.011); hand.position.y = -0.21; el.add(hand);
    arms.push({ sh, el, hand, s });
  }
  // neck + head
  const neck = obox(0.08, 0.1, 0.07, toon(0x26262a), 0.01); neck.position.y = 0.56; torso.add(neck);
  const head = new THREE.Group(); head.position.y = 0.6; torso.add(head);
  const mon = obox(0.66, 0.45, 0.1, toon(0x19191c), 0.016); mon.position.y = 0.24; head.add(mon);
  const back = obox(0.42, 0.29, 0.1, toon(0x2c2c31), 0.012); back.position.set(0, 0.24, -0.09); head.add(back);
  for (let i = 0; i < 4; i++) { const v = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.012, 0.004), LIMB); v.position.set(0, 0.17 + i * 0.045, -0.142); head.add(v); }
  const fc = document.createElement('canvas'); fc.width = 600; fc.height = 385;
  const ftex = new THREE.CanvasTexture(fc); ftex.colorSpace = THREE.SRGBColorSpace;
  const screen = new THREE.Mesh(new THREE.PlaneGeometry(0.58, 0.372), new THREE.MeshBasicMaterial({ map: ftex }));
  screen.position.set(0, 0.24, 0.051); head.add(screen);
  const glowL = new THREE.PointLight({ vil: 0xff3030, cop: 0x4f9dff, gta: 0xff8c1f, rbx: 0x4dff73 }[who], 0.45, 1.1, 2); glowL.position.set(0, 0.24, 0.25); head.add(glowL);
  if (isHost) {   // headphones: band over the monitor + cups
    const hcol = who === 'gta' ? 0xff8c1f : 0x4dff73;
    const bandH = new THREE.Mesh(new THREE.TorusGeometry(0.355, 0.022, 8, 28, Math.PI), toon(0x18181b)); bandH.position.set(0, 0.26, -0.01); head.add(bandH);
    const bandO = new THREE.Mesh(new THREE.TorusGeometry(0.355, 0.034, 8, 28, Math.PI), INKM); bandO.position.copy(bandH.position); head.add(bandO);
    for (const s of [1, -1]) { const cup = obox(0.07, 0.17, 0.13, toon(0x232327), 0.01); cup.position.set(0.365 * s, 0.24, 0); head.add(cup);
      const rim = new THREE.Mesh(new THREE.BoxGeometry(0.075, 0.1, 0.06), new THREE.MeshBasicMaterial({ color: hcol })); rim.position.set(0.37 * s, 0.24, 0); head.add(rim); }
    if (who === 'gta') {   // backwards red cap (brim behind) + gold chain
      const dome = new THREE.Mesh(new THREE.SphereGeometry(0.2, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), toon(0xd81f1f)); dome.scale.set(1.45, 0.7, 0.75); dome.position.set(0, 0.47, -0.01); head.add(dome);
      const domeO = new THREE.Mesh(new THREE.SphereGeometry(0.212, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), INKM); domeO.scale.copy(dome.scale); domeO.position.copy(dome.position); head.add(domeO);
      const brimB = obox(0.26, 0.018, 0.16, toon(0xa51212), 0.008); brimB.position.set(0, 0.475, -0.2); brimB.rotation.x = -0.12; head.add(brimB);
      const btn = new THREE.Mesh(new THREE.SphereGeometry(0.018, 8, 6), toon(0xffffff)); btn.position.set(0, 0.6, -0.01); head.add(btn);
      const chain = new THREE.Mesh(new THREE.TorusGeometry(0.13, 0.016, 8, 24, Math.PI), toon(0xf2c636)); chain.rotation.z = Math.PI; chain.position.set(0, 0.5, 0.155); torso.add(chain);
      const pend = osphere(0.035, toon(0xf2c636), 1, 1, 0.4, 0.008); pend.position.set(0, 0.36, 0.165); torso.add(pend);
    }
  } else if (!isV) {   // police cap
    const crown = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.16, 0.13, 28), toon(0x1e2645)); crown.scale.set(1.35, 1, 1);
    crown.position.set(0, 0.53, 0); head.add(crown);
    const crO = new THREE.Mesh(new THREE.CylinderGeometry(0.213, 0.173, 0.145, 28), INKM); crO.scale.set(1.35, 1, 1); crO.position.copy(crown.position); head.add(crO);
    const band = new THREE.Mesh(new THREE.CylinderGeometry(0.165, 0.165, 0.045, 28), toon(0x111526)); band.scale.set(1.35, 1, 1); band.position.set(0, 0.48, 0); head.add(band);
    const brim = obox(0.3, 0.018, 0.13, toon(0x111526), 0.008); brim.position.set(0, 0.47, 0.13); brim.rotation.x = 0.18; head.add(brim);
    const badge = osphere(0.032, toon(0xf2c636), 1, 1.1, 0.4, 0.008); badge.position.set(0, 0.54, 0.165); head.add(badge);
  }
  // prop slots
  const prop = new THREE.Group(); arms[1].hand.add(prop); const propL = new THREE.Group(); arms[0].hand.add(propL);
  const T = texes();
  const fx = { eyes: spr(isV || who === 'gta' ? T.eyeR : T.eyeB, head, 2), excl: spr(T.excl, head, 1)[0], hearts: spr(T.heart, head, 4), sweat: spr(T.sweat, head, 4), zzz: spr(T.z, head, 3), smoke: spr(T.smoke, torso, 5) };
  const ch = { who, root, tilt, hips, torso, head, legs, arms, fc, ftex, bc, btex, prop, propL, glowL, neck, fx, phase: 0 };
  return ch;
}

function drawBody(ch, t, fan) {
  const c = ch.bc.getContext('2d'); const k = 256 / 190; c.setTransform(k, 0, 0, k, 95 * k, 260 * k);
  const fill = (col) => { c.fillStyle = col; c.fill(); c.lineWidth = 5; c.strokeStyle = '#121214'; c.stroke(); };
  c.fillStyle = { vil: '#242428', cop: '#262c40', gta: '#7a1c1e', rbx: '#1d7590' }[ch.who]; c.fillRect(-95, -260, 190, 260);
  if (ch.who === 'gta') { c.fillStyle = 'rgba(0,0,0,0.18)'; c.fillRect(-95, -40, 190, 40); c.fillStyle = '#ff8c1f'; c.fillRect(-95, -46, 190, 6); }
  else if (ch.who === 'rbx') { c.beginPath(); c.roundRect(-28, -200, 56, 56, 8); fill('#33e680'); c.fillStyle = '#0d4d33'; c.fillRect(-13, -185, 26, 26); c.fillStyle = 'rgba(0,0,0,0.18)'; c.fillRect(-95, -40, 190, 40); c.fillStyle = '#4dff73'; c.fillRect(-95, -46, 190, 6); }
  else if (ch.who === 'vil') {
    for (let i = 0; i < 2; i++) {
      c.beginPath(); c.roundRect(-62, -235 + i * 40, 124, 28, 7); fill('#38383d');
      c.beginPath(); c.arc(40, -221 + i * 40, 5, 0, 7); c.fillStyle = '#ff2626'; c.fill();
    }
    c.beginPath(); c.arc(0, -140, 34, 0, 7); fill('#333338');
    c.strokeStyle = 'rgba(255,38,38,0.95)'; c.lineWidth = 7; c.lineCap = 'round';
    for (let j = 0; j < 5; j++) { const a = t * fan * 8 + j * 2 * Math.PI / 5; c.beginPath(); c.moveTo(0, -140); c.lineTo(28 * Math.cos(a), -140 + 28 * Math.sin(a)); c.stroke(); }
    for (let j = 0; j < 4; j++) { c.fillStyle = '#18181b'; c.fillRect(-60, -80 + j * 14, 120, 6); }
  } else {
    c.beginPath(); c.moveTo(-12, -250); c.lineTo(12, -250); c.lineTo(18, -120); c.lineTo(0, -100); c.lineTo(-18, -120); c.closePath(); fill('#1f3373');
    c.beginPath(); c.moveTo(-60, -215); c.lineTo(-30, -215); c.lineTo(-30, -190); c.quadraticCurveTo(-30, -172, -45, -166); c.quadraticCurveTo(-60, -172, -60, -190); c.closePath(); fill('#f2c636');
    for (let j = 0; j < 3; j++) { c.beginPath(); c.arc(-55 + j * 0, -140 + j * 34, 0, 0, 7); }
  }
  ch.btex.needsUpdate = true;
}
function drawScreen(ch, st, t) {
  const c = ch.fc.getContext('2d'); const k = 600 / 296; c.setTransform(1, 0, 0, 1, 0, 0);
  c.fillStyle = '#303035'; c.fillRect(0, 0, 600, 385);
  c.setTransform(k, 0, 0, k, 148 * k, 100 * k);
  c.fillStyle = 'rgba(255,255,255,0.05)'; c.beginPath(); c.moveTo(60, -100); c.lineTo(120, -100); c.lineTo(20, 90); c.lineTo(-40, 90); c.closePath(); c.fill();
  if (st.screen) st.screen(c, t); else if (ch.who === 'gta' || ch.who === 'rbx') drawHostFace(c, ch.who, st.ex || 'smug', st.m || 0, t, st.blink); else drawFace(c, ch.who, st.ex || 'smug', st.m || 0, t, st.blink, (st.eyePop || 0) > 0.04, st.crumbs);
  if (st.wet) st.wet(c, t);
  if (ch.who === 'vil') {
    c.strokeStyle = 'rgba(255,255,255,0.35)'; c.lineWidth = 2; c.beginPath();
    c.moveTo(148, -100); c.lineTo(118, -72); c.lineTo(126, -52); c.moveTo(118, -72); c.lineTo(96, -80); c.stroke();
  }
  ch.ftex.needsUpdate = true;
}

// Gaits: stride (m per half cycle), thigh swing, knee bend, lean, bob, arm style
export const GAITS = {
  tiptoe: { stride: 0.26, th: 0.62, kn: 1.25, lean: 0.22, bob: 0.035, arms: 'sneak' },
  sneak: { stride: 0.36, th: 0.5, kn: 0.95, lean: 0.14, bob: 0.03, arms: 'sneak' },
  walk: { stride: 0.5, th: 0.42, kn: 0.6, lean: 0.04, bob: 0.025, arms: 'swing' },
  zombie: { stride: 0.34, th: 0.3, kn: 0.15, lean: 0.12, bob: 0.02, arms: 'zombie' },
  run: { stride: 0.8, th: 0.8, kn: 1.4, lean: 0.25, bob: 0.06, arms: 'run' },
};

// st: {x,z,heading,moving,gait,phase,headYaw,headPitch,headRoll,twist,ex,m,blink,arms:{L,R override},hop,fall,lean,fan,screen}
export function pose(ch, st, t) {
  ch.root.position.set(st.x, 0, st.z); ch.root.rotation.y = st.heading;
  ch.tilt.rotation.set(st.fall || 0, 0, st.roll || 0);
  const G = GAITS[st.gait || 'walk']; const ph = st.phase || 0; const mv = st.moving ? 1 : 0;
  const breathe = Math.sin(t * 2.4 + (ch.who === 'vil' ? 0 : 2)) * 0.006;
  ch.hips.position.y = 0.42 + breathe + (st.hop || 0) - mv * G.bob * (1 - Math.abs(Math.sin(ph))) ;
  ch.torso.rotation.set((st.lean ?? (mv ? G.lean : 0.02)), st.twist || 0, mv * 0.05 * Math.sin(ph) + (st.gait === 'zombie' && mv ? 0.08 * Math.sin(ph) : 0));
  ch.legs.forEach((L, i) => {
    const p = ph + (i ? Math.PI : 0);
    if (mv) { L.thigh.rotation.x = -G.th * Math.sin(p) - 0.05; L.knee.rotation.x = G.kn * Math.max(0, Math.cos(p)); }
    else { const sv = +(st.sit || 0); L.thigh.rotation.x = -1.5 * sv + (st.legsKick ? 0.3 * Math.sin(t * 30 + i * 3) * sv : 0); L.knee.rotation.x = 1.5 * sv; }
    L.thigh.rotation.z = (i ? -1 : 1) * 0.04;
  });
  const style = st.armStyle || (mv ? G.arms : 'idle');
  ch.arms.forEach((A, i) => {
    const s = A.s; const p = ph + (i ? 0 : Math.PI);
    let shx = 0, shz = 0.12 * s, elx = -0.25;
    if (style === 'swing') { shx = 0.45 * Math.sin(p); elx = -0.35; }
    else if (style === 'run') { shx = 0.9 * Math.sin(p); elx = -1.4; }
    else if (style === 'sneak') { shx = -0.75 + 0.12 * Math.sin(p); shz = 0.35 * s; elx = -1.7; }
    else if (style === 'zombie') { shx = -1.45 + 0.05 * Math.sin(p * 2); shz = 0.45 * s; elx = -0.1; }
    else if (style === 'cross') { shx = -0.5; shz = 0.1 * s; elx = -2.2; }
    else if (style === 'idle') { shx = 0.03 * Math.sin(t * 2 + i); elx = -0.3; }
    else if (style === 'panic') { shx = -2.6 + 0.3 * Math.sin(t * 30 + i * 2); shz = 0.5 * s; elx = -0.6; }
    const o = st.arms && st.arms[i ? 'R' : 'L'];   // i=0 -> character's LEFT (+x), i=1 -> RIGHT (-x)
    if (o) { shx = o[0]; shz = o[1] * s; elx = o[2]; }
    A.sh.rotation.set(shx, 0, shz); A.el.rotation.x = elx;
  });
  ch.head.rotation.set(st.headPitch || 0, st.headYaw || 0, st.headRoll || 0);
  ch.head.scale.setScalar(st.headScale || 1);
  // squash & stretch of the whole body, neck stretch ("take")
  const q = st.squash || 1; ch.tilt.scale.set(1 / Math.sqrt(q), q, 1 / Math.sqrt(q));
  const nk = st.neck || 0; ch.head.position.y = 0.6 + nk; ch.neck.scale.y = (0.1 + nk) / 0.1; ch.neck.position.y = 0.51 + (0.1 + nk) / 2;
  // popping eyes
  const ep = st.eyePop || 0;
  ch.fx.eyes.forEach((e, i) => { e.visible = ep > 0.04; e.position.set((i ? 1 : -1) * 0.1175 * (1 + 0.45 * ep), 0.242 + 0.03 * ep, 0.06 + 0.22 * ep); e.scale.setScalar(0.075 * (1 + 1.3 * ep)); });
  const ex = st.excl || 0; ch.fx.excl.visible = ex > 0.02; ch.fx.excl.position.set(0.3, 0.62, 0.05); ch.fx.excl.scale.setScalar(0.26 * ex);
  const F = st.fx || {};
  emit(ch.fx.hearts, t, F.hearts?.[0], F.hearts?.[1] ?? 1e9, { gap: 0.2, life: 0.8, p: [0.17, 0.42, 0.1], v: [0.05, 0.42, 0.06], s0: 0.05, s1: 0.1, mirror: true, wob: 0.03 });
  emit(ch.fx.sweat, t, F.sweat?.[0], F.sweat?.[1] ?? 1e9, { gap: 0.13, life: 0.5, p: [0.36, 0.4, 0.04], v: [0.08, -0.55, 0.0], s0: 0.06, s1: 0.075, mirror: true });
  emit(ch.fx.zzz, t, F.zzz?.[0], F.zzz?.[1] ?? 1e9, { gap: 0.35, life: 1.05, p: [0.22, 0.5, 0.02], v: [0.12, 0.32, 0], s0: 0.05, s1: 0.12, wob: 0.03 });
  emit(ch.fx.smoke, t, F.smoke?.[0], F.smoke?.[1] ?? 1e9, { gap: 0.14, life: 0.7, p: [0, 0.28, 0.18], v: [0.04, 0.55, 0.12], s0: 0.06, s1: 0.24, wob: 0.05, a: 0.8 });
  drawScreen(ch, st, t); drawBody(ch, t, st.fan || 1);
}
