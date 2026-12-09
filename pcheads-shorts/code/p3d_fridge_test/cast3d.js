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
export function drawFace(c, who, ex, m, t, blink) {
  const col = who === 'vil' ? RED : BLUE; const P = []; const by = -40;
  if (ex === 'angry') P.push([[-90, by + 2], [-30, by + 18]], [[30, by + 18], [90, by + 2]]);
  else if (ex === 'sus') P.push([[-90, by + 10], [-30, by + 10]], [[30, by - 2], [90, by - 14]]);
  else if (ex === 'smug') P.push([[-90, by + 4], [-30, by - 6]], [[30, by - 10], [90, by + 2]]);
  else if (ex === 'panic' || ex === 'shock') P.push([[-90, by - 4], [-30, by - 22]], [[30, by - 22], [90, by - 4]]);
  else if (ex === 'deadpan') P.push([[-90, by + 4], [-30, by + 4]], [[30, by + 4], [90, by + 4]]);
  else if (ex === 'dizzy') {}
  if (ex === 'dizzy') {
    for (const sx of [-60, 60]) { const pts = []; for (let a = 0; a < 14; a += 0.4) pts.push([sx + a * 2.2 * Math.cos(a + t * 6), -6 + a * 2.2 * Math.sin(a + t * 6)]); P.push(pts); }
  } else if (ex !== 'glitch') {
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
  glow(c, P, col);
  if (who === 'cop') glow(c, [[[-50, 24], [-20, 16], [0, 22], [20, 16], [50, 24]]], BLUE, 5);
}

// ---------- character ----------
export function makeChar(who) {
  const isV = who === 'vil';
  const root = new THREE.Group();            // on the floor, rotation.y = heading
  const tilt = new THREE.Group(); root.add(tilt);   // falls (rotation.x)
  const hips = new THREE.Group(); hips.position.y = 0.42; tilt.add(hips);
  const bodyCol = isV ? 0x242428 : 0x262c40;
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
  const glowL = new THREE.PointLight(isV ? 0xff3030 : 0x4f9dff, 0.45, 1.1, 2); glowL.position.set(0, 0.24, 0.25); head.add(glowL);
  if (!isV) {   // police cap
    const crown = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.16, 0.13, 28), toon(0x1e2645)); crown.scale.set(1.35, 1, 1);
    crown.position.set(0, 0.53, 0); head.add(crown);
    const crO = new THREE.Mesh(new THREE.CylinderGeometry(0.213, 0.173, 0.145, 28), INKM); crO.scale.set(1.35, 1, 1); crO.position.copy(crown.position); head.add(crO);
    const band = new THREE.Mesh(new THREE.CylinderGeometry(0.165, 0.165, 0.045, 28), toon(0x111526)); band.scale.set(1.35, 1, 1); band.position.set(0, 0.48, 0); head.add(band);
    const brim = obox(0.3, 0.018, 0.13, toon(0x111526), 0.008); brim.position.set(0, 0.47, 0.13); brim.rotation.x = 0.18; head.add(brim);
    const badge = osphere(0.032, toon(0xf2c636), 1, 1.1, 0.4, 0.008); badge.position.set(0, 0.54, 0.165); head.add(badge);
  }
  // prop slots
  const prop = new THREE.Group(); arms[1].hand.add(prop);
  const ch = { who, root, tilt, hips, torso, head, legs, arms, fc, ftex, bc, btex, prop, glowL, phase: 0 };
  return ch;
}

function drawBody(ch, t, fan) {
  const c = ch.bc.getContext('2d'); const k = 256 / 190; c.setTransform(k, 0, 0, k, 95 * k, 260 * k);
  const fill = (col) => { c.fillStyle = col; c.fill(); c.lineWidth = 5; c.strokeStyle = '#121214'; c.stroke(); };
  c.fillStyle = ch.who === 'vil' ? '#242428' : '#262c40'; c.fillRect(-95, -260, 190, 260);
  if (ch.who === 'vil') {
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
  if (st.screen) st.screen(c, t); else drawFace(c, ch.who, st.ex || 'smug', st.m || 0, t, st.blink);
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
    else { L.thigh.rotation.x = st.sit ? -1.5 : 0; L.knee.rotation.x = st.sit ? 1.5 : 0; }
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
  drawScreen(ch, st, t); drawBody(ch, t, st.fan || 1);
}
