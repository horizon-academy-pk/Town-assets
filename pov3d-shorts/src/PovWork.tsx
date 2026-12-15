// POV 3D: "Pov: me hyping myself to go to work everyday". Ball guy in his car, lip-syncing the song.
// Shots (cut on song beats): wide -> face CU -> phone buzzes on the dash, he grabs it -> over-the-shoulder phone
// screen -> scream CU (hat pops), throws the phone to the back seat, wails -> WILD DANCE: low hype shot (raise the roof),
// laughing face CU (head-bang, windmill arm), high wide with the car hopping like a lowrider and rolling off.
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import * as THREE from "three";
import { boxG, M } from "../inkbeat/core/kit";
import { useFonts } from "../inkbeat/core/frame";
import { mk, MOODS } from "../inkbeat/core/moods";
import { View } from "../inkbeat/core/View";
import type { Cam } from "../inkbeat/core/View";
import type { V3 } from "../inkbeat/types";
import { BallGuy, handOf } from "./BallGuy";
import type { Eyes, GuyProps, MouthShape } from "./BallGuy";
import { Car, DASH_PHONE, WHEEL_C } from "./Car";
import { Glb, usePreload } from "./glb";
import { PhoneProp } from "./Phone";
import SONG from "./song.json";

export const POV_FPS = 30;
export const POV_FRAMES = Math.floor(SONG.dur * POV_FPS);
const MOUTH = SONG.mouth as number[];

const CUTS = [0, 1.97, 3.13, 4.77, 6.9, 8.53, 9.47, 10.63, 99];
const T = {
  buzz: 3.2,
  reach: 3.55,
  grab: 4.1,
  view: 4.6,
  shock: 6.9,
  windup: 7.55,
  release: 7.85,
  land: 8.3,
  hype: 8.53,
  d2: 9.47,
  d3: 10.63,
  roll: 11.25,
};
/** dance beat period (s): the song's pulse after the drop */
const P = 0.47;

const cl = (x: number) => Math.min(1, Math.max(0, x));
const sm = (a: number, b: number, t: number) => {
  const u = cl((t - a) / (b - a));
  return u * u * (3 - 2 * u);
};
const mix = (a: V3, b: V3, k: number): V3 => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];
const add = (a: V3, b: V3): V3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const pulse = (t: number, beats: number[], w = 0.28) => beats.reduce((m, b) => Math.max(m, t >= b ? Math.exp(-(t - b) / w) : 0), 0);
/** a window that fades in over `e` at a and out over `e` at b */
const win = (a: number, b: number, t: number, e = 0.12) => sm(a - e, a + e * 0.5, t) * (1 - sm(b - e, b + e * 0.5, t));

// bright, saturated cartoon look: black stays black (no lift), less ambient, punchy saturation
const POP = mk({
  note: "pov pop", hemi: ["#d8e8ff", "#6a5a8a", 0.62], key: ["#fff4e0", 3.6, [0.5, 0.7, 0.55]], rim: ["#fff4dc", 1.4, [-0.6, 0.45, -0.7]],
  fill: ["#b8c8ff", 0.35, [-0.7, 0.3, 0.5]], prac: ["#ffd8a0", 3, "#fff0d0"], fog: ["#cfe2ff", 0.003],
  sky: { ...MOODS.day.sky, top: "#2f74f0", mid: "#78b4ff", bottom: "#d8ecff" },
  toon: { shadowTint: [0.86, 0.86, 1.12], hiTint: [1.02, 1.0, 0.96], rimColor: "#ffffff" },
  grade: { exposure: 0.9, contrast: 1.18, saturation: 1.38, shadowTint: "#3a3a90", highlightTint: "#ffffff", gain: "#ffffff" },
  bloomTint: "#fff0d8", ink: "#100c14", camFill: ["#fff4ea", 0.35], cast: { rim: ["#ffffff", 1.2], fill: ["#c8d4ff", 0.3] },
  split: 0.05, vig: 0.18, lift: "#000000", inkPx: 3.2,
});

// ------------------------------------------------------------------ the set (downloaded Kenney suburb, scaled to meters)
const K = (n: string) => `pov/kenney/${n}.glb`;
const MODELS = ["building-type-b", "building-type-d", "building-type-f", "building-type-c", "building-type-e", "building-type-h", "tree-small", "tree-large", "planter", "fence-1x4"].map(K);
const Suburb: React.FC = () => (
  <group>
    <M g={boxG(120, 0.2, 120)} c="#5fae46" tex="grass" p={[0, -0.1, 0]} cast={false} />
    <M g={boxG(3.6, 0.04, 12)} c="#d8d4cc" tex="stone" p={[0.2, 0.02, -2]} cast={false} />
    <M g={boxG(120, 0.06, 1.8)} c="#cfc8be" tex="stone" p={[0, 0.03, 4.9]} cast={false} />
    <M g={boxG(120, 0.05, 7)} c="#4a4850" tex="stone" ts={0.6} p={[0, 0.025, 9.4]} cast={false} />
    {Array.from({ length: 14 }, (_, i) => (
      <M key={i} g={boxG(1.6, 0.012, 0.16)} c="#f2efe6" p={[-26 + i * 4, 0.056, 9.4]} cast={false} />
    ))}
    <Glb url={K("building-type-b")} p={[0, 0, -10.5]} s={6.5} />
    <Glb url={K("building-type-d")} p={[-11.5, 0, -10]} s={6.5} />
    <Glb url={K("building-type-f")} p={[11.5, 0, -10.5]} s={6.5} />
    <Glb url={K("building-type-c")} p={[-6, 0, 19]} r={Math.PI} s={6.5} />
    <Glb url={K("building-type-e")} p={[6, 0, 19]} r={Math.PI} s={6.5} />
    <Glb url={K("building-type-h")} p={[-17, 0, 18]} r={Math.PI} s={6.5} />
    {(
      [
        [-4.2, -5.6, 1.1], [4.8, -6.2, 1.2], [-7.5, -1.8, 1], [7.8, -1.2, 1.15], [-13, -4, 1.2], [14, -3, 1],
        [-3.5, 14.5, 1], [3.2, 14, 1.15], [-11, 13.5, 1.1], [11, 14, 1],
      ] as V3[]
    ).map(([x, z, k], i) => (
      <Glb key={i} url={K(i % 3 === 1 ? "tree-small" : "tree-large")} p={[x, 0, z]} s={6.5 * k} r={i * 1.3} />
    ))}
    <Glb url={K("planter")} p={[-2.6, 0, -6]} s={5} />
    <Glb url={K("planter")} p={[3.0, 0, -6]} s={5} />
    <Glb url={K("fence-1x4")} p={[-5.5, 0, -3]} s={5} />
    <Glb url={K("fence-1x4")} p={[5.9, 0, -3]} s={5} />
  </group>
);

// ------------------------------------------------------------------ the act
type Act = GuyProps & {
  phone: { p: V3; q: THREE.Quaternion; lit: number } | null;
  carZ: number;
  spin: number;
  bounce: number;
  hop: number;
  sway: number;
  beat: number;
};

const HIP: V3 = [0.42, 0.8, -0.13];
const NECK: V3 = [0.42, 1.18, -0.07];
const WHL: V3 = [WHEEL_C[0] - 0.15, WHEEL_C[1] + 0.03, WHEEL_C[2] - 0.02];
const WHR: V3 = [WHEEL_C[0] + 0.15, WHEEL_C[1] + 0.03, WHEEL_C[2] - 0.02];
const PHONE_HOLD: V3 = [0.5, 1.2, 0.3];

const act = (t: number): Act => {
  const fi = Math.min(MOUTH.length - 1, Math.max(0, Math.round(t * POV_FPS)));
  const song = MOUTH[fi];
  const beat = pulse(t, SONG.beats);
  const sway = Math.sin(t * 2.6);

  // dance clock: ph in beats since the drop; impact (down) on every beat
  const dance = sm(T.hype - 0.06, T.hype + 0.1, t);
  const ph = Math.max(0, (t - T.hype) / P);
  const bounceU = 1 - Math.abs(Math.cos(Math.PI * ph)); // 0 on the beat (down), 1 between (up)
  const impact = Math.exp(-((ph % 1) * P) / 0.09) * dance; // sharp hit on each beat
  const d1 = win(T.hype, T.d2, t, 0.1);
  const d2 = win(T.d2, T.d3, t, 0.1);
  const d3 = sm(T.d3 - 0.1, T.d3 + 0.05, t);

  // --- body: reach lean, dance bounce in the seat, side sway
  const reach = sm(T.reach - 0.1, T.grab, t) * (1 - sm(T.grab, T.view, t));
  const scream = win(T.shock, T.windup, t, 0.06);
  let hip: V3 = add(HIP, [0, 0.09 * bounceU * dance, 0]);
  let neck: V3 = add(NECK, [0.02 * sway * (1 - dance), -0.012 * beat * (1 - dance), 0]);
  neck = mix(neck, [0.52, 1.12, 0.12], reach);
  neck = add(neck, [0, 0.03 * scream, -0.03 * scream]);
  const swayD = Math.sin(Math.PI * ph) * dance; // left-right every 2 beats
  neck = add(neck, [0.1 * swayD, 0.09 * bounceU * dance + 0.03 * bounceU * dance, 0.04 * Math.cos(2 * Math.PI * ph) * dance]);
  hip = add(hip, [0.03 * swayD, 0, 0]);

  // --- hands
  let hL: V3 = WHL;
  let hR: V3 = WHR;
  // singing: big dramatic lifts like the reference (one fist to the sky, then the other)
  const liftR = sm(0.85, 1.15, t) * (1 - sm(1.75, 2.05, t));
  const liftL = sm(2.2, 2.45, t) * (1 - sm(2.85, 3.1, t));
  hR = mix(hR, [0.74, 1.6, 0.16], liftR);
  hL = mix(hL, [0.08, 1.58, 0.16], liftL);
  hR = add(hR, [0, 0.04 * Math.sin(t * 9) * liftR, 0]);
  hL = add(hL, [0, 0.04 * Math.sin(t * 9) * liftL, 0]);
  // grab the buzzing phone (dash, right of the wheel) and bring it up
  const toPhone = sm(T.reach, T.grab, t);
  const toFace = sm(T.grab + 0.05, T.view, t);
  hR = mix(hR, add(DASH_PHONE, [0, 0.035, -0.03]), toPhone);
  hR = mix(hR, PHONE_HOLD, toFace);
  // scream: phone hand drops to the chest and shakes, other hand slaps the cheek
  const drop = sm(T.shock - 0.02, T.shock + 0.12, t);
  hR = mix(hR, [0.6, 1.08, 0.3], drop);
  hR = add(hR, [0.012 * Math.sin(t * 47) * scream, 0.01 * Math.sin(t * 39) * scream, 0]);
  hL = mix(hL, [0.22, 1.3, 0.1], scream);
  // wind up over the shoulder and throw to the back seat
  const wind = sm(T.windup, T.release - 0.06, t);
  const fling = sm(T.release - 0.06, T.release + 0.12, t);
  hR = mix(hR, [0.68, 1.52, -0.2], wind * (1 - fling));
  hR = mix(hR, [0.62, 1.3, 0.38], fling * (1 - sm(T.land, T.hype, t)));
  hR = mix(hR, WHR, sm(T.land, T.hype - 0.05, t) * (1 - dance));
  // wail: both hands to the eyes
  const sob = win(T.release + 0.12, T.hype, t, 0.08);
  hL = mix(hL, [0.3, 1.36, 0.14], sob);
  hR = mix(hR, [0.54, 1.36, 0.14], sob * 0.85);
  // DANCE 1: raise the roof (both palms push up on every beat)
  const roofY = 1.5 + 0.2 * bounceU;
  hL = mix(hL, [0.18 - 0.04 * swayD, roofY + 0.06, 0.08], d1);
  hR = mix(hR, [0.66 - 0.04 * swayD, roofY + 0.06, 0.08], d1);
  // DANCE 2: windmill right arm, left fist punches toward the lens on the beat
  const wa = (Math.PI * 2 * (t - T.d2)) / (2 * P);
  const wm: V3 = [0.82 + 0.24 * Math.cos(wa), 1.52 + 0.24 * Math.sin(wa), 0.02];
  const punch = 1 - Math.abs(Math.cos(Math.PI * ph));
  hR = mix(hR, wm, d2);
  hL = mix(hL, [0.12, 1.22 + 0.05 * punch, 0.18 + 0.2 * punch], d2);
  // DANCE 3: both arms waving overhead side to side
  const wave = Math.sin((Math.PI * (t - T.d3)) / P);
  hL = mix(hL, [0.12 + 0.2 * wave, 1.66, 0.04], d3);
  hR = mix(hR, [0.72 + 0.2 * wave, 1.66, 0.04], d3);
  // elbows: out and down normally, up-and-out while dancing (rubber-hose arcs)
  const poleR: V3 = mix([1, -0.6, -0.4], [1, 0.25, 0.1], dance);
  const poleL: V3 = mix([-1, -0.6, -0.4], [-1, 0.25, 0.1], dance);

  // --- head
  const look = sm(T.buzz + 0.1, T.buzz + 0.35, t) * (1 - sm(T.view - 0.2, T.view, t));
  const read = sm(T.view - 0.2, T.view, t) * (1 - sm(T.shock - 0.05, T.shock, t));
  const bang = Math.cos(2 * Math.PI * ph) * dance; // head-bang, down on the beat
  const nod =
    (0.08 * beat + 0.07 * sway) * (1 - dance) + 0.3 * look + 0.2 * read - 0.12 * scream + 0.2 * sob +
    (0.26 * bang - 0.08) * dance * (1 - d3 * 0.4);
  const yaw = 0.45 * look - 0.06 * read + 0.45 * sm(T.windup, T.release, t) * (1 - sm(T.release, T.land, t)) + 0.35 * Math.sin(Math.PI * ph * 0.5) * d2;
  const tilt = 0.16 * Math.sin(t * 2.1) * (1 - dance) + 0.22 * swayD - 0.25 * sob + 0.08 * Math.sin(t * 31) * scream;
  // squash on impacts and the scream stretch
  const squash = 0.1 * impact - 0.16 * scream * Math.exp(-(t - T.shock) / 0.35) - 0.07 * song * (1 - dance) * (1 - scream);
  // hat: pops off the head on the scream, lags behind every dance hit
  const pop = t >= T.shock ? Math.max(0, Math.sin(Math.PI * cl((t - T.shock) / 0.42))) : 0;
  const hatLag = Math.max(0, Math.sin(Math.PI * 2 * ph - 0.9)) * dance;
  const hatOff: V3 = [0, 0.2 * pop + 0.035 * hatLag, 0];
  const hatTilt = 0.35 * pop * Math.sin(t * 20) + 0.12 * swayD;

  // --- face
  let eyes: Eyes = "sad";
  let shape: MouthShape = "sing";
  let open = Math.min(1, song * 1.15);
  let blush = false;
  if (t >= T.buzz + 0.1 && t < T.shock) {
    eyes = "open";
    shape = "o";
    open = 0.15 + song * 0.3;
  }
  if (t >= T.shock && t < T.windup) {
    eyes = "scream";
    shape = "scream";
    open = 0.55 + 0.45 * song;
  }
  if (t >= T.windup && t < T.release + 0.12) {
    eyes = "hype";
    shape = "grin";
    open = 0.2;
  }
  if (t >= T.release + 0.12 && t < T.hype) {
    eyes = "cry";
    shape = "wail";
    open = 0.5 + 0.5 * song;
  }
  if (t >= T.hype) {
    const alt = Math.floor(ph / 2) % 2 === 0;
    eyes = d2 > 0.5 ? "laugh" : alt ? "hype" : "laugh";
    shape = "laugh";
    open = Math.min(1, 0.45 + 0.4 * song + 0.25 * bounceU);
    blush = true;
  }

  // --- phone: dash (buzzing) -> hand -> flies to the back seat
  const head = add(neck, [0, 0.18, 0]);
  let phone: Act["phone"] = null;
  const buzzing = t >= T.buzz && t < T.grab ? 1 : 0;
  const lit = t >= T.buzz ? 1 : 0.15;
  const gp = { hip, neck, handL: hL, handR: hR, poleR, poleL, eyes, mouth: shape, open } as GuyProps;
  if (t < T.grab) {
    const j = buzzing * Math.sin(t * 90) * 0.004;
    const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(-Math.PI / 2, 0, -0.3 + buzzing * Math.sin(t * 70) * 0.05));
    phone = { p: add(DASH_PHONE, [j, 0, 0]), q, lit };
  } else if (t < T.release) {
    const hand = handOf(gp, "R").hand;
    const p: V3 = [hand.x, hand.y + 0.075, hand.z + 0.01];
    const o = new THREE.Object3D();
    o.position.set(...p);
    const flat = new THREE.Quaternion().setFromEuler(new THREE.Euler(-Math.PI / 2, 0, -0.3));
    const ots = mix(head, [0.95, 1.62, -0.45], 0.5);
    o.lookAt(ots[0], ots[1], ots[2]);
    const q = flat.clone().slerp(o.quaternion, sm(T.grab, T.view - 0.1, t));
    phone = { p, q, lit };
  } else {
    const u = cl((t - T.release) / (T.land - T.release));
    const a: V3 = [0.66, 1.56, -0.1];
    const b: V3 = [-0.25, 0.82, -1.18];
    const p: V3 = [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + 0.7 * Math.sin(Math.PI * u) * (u < 1 ? 1 : 0), a[2] + (b[2] - a[2]) * u];
    const spin = Math.min(u, 1) * 9;
    const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(spin, spin * 0.6, 0));
    if (u >= 1) q.setFromEuler(new THREE.Euler(-Math.PI / 2, 0, 0.8));
    phone = { p, q, lit: u >= 1 ? 0.15 : 1 };
  }

  // --- car: idle bounce, dance bounce, lowrider hops in the last shot, then it rolls off
  const roll = Math.max(0, sm(T.roll, T.roll + 0.8, t) * (t - T.roll) * 1.5);
  const hopU = d3 * Math.max(0, Math.sin(Math.PI * ((t - T.d3) / P))) ** 2;
  return {
    hip,
    neck,
    headRot: [nod, yaw, tilt],
    handL: hL,
    handR: hR,
    poleL,
    poleR,
    eyes,
    mouth: shape,
    open,
    blush,
    squash,
    hatOff,
    hatTilt,
    phone,
    carZ: roll,
    spin: roll / 0.36,
    bounce: (0.012 * beat + 0.006 * Math.sin(t * 5.2)) * (1 - dance) + 0.035 * bounceU * dance * (1 - d3),
    hop: 0.16 * hopU,
    sway: 0.035 * swayD,
    beat: impact,
  };
};

// ------------------------------------------------------------------ cameras (car space; z gets the car offset)
type Shot = { a: Cam; b: Cam; follow?: boolean };
const HEAD: V3 = [0.42, 1.36, -0.05];
const SHOTS: Shot[] = [
  { a: { pos: [0.75, 1.58, 4.0], look: [0.32, 1.12, 0], fov: 38 }, b: { pos: [0.7, 1.55, 3.4], look: [0.34, 1.15, 0], fov: 38 } },
  { a: { pos: [0.6, 1.45, 1.3], look: HEAD, fov: 36 }, b: { pos: [0.58, 1.43, 1.12], look: HEAD, fov: 36 } },
  { a: { pos: [1.55, 1.55, 1.45], look: [0.6, 1.13, 0.32], fov: 46 }, b: { pos: [1.4, 1.5, 1.3], look: [0.6, 1.15, 0.3], fov: 44 } },
  { a: { pos: [1.1, 1.64, -0.44], look: [0.52, 1.27, 0.3], fov: 34 }, b: { pos: [0.98, 1.6, -0.38], look: [0.5, 1.27, 0.3], fov: 32 } },
  { a: { pos: [0.3, 1.42, 1.55], look: [0.42, 1.34, -0.05], fov: 46 }, b: { pos: [0.32, 1.4, 1.38], look: [0.42, 1.34, -0.05], fov: 46 } },
  { a: { pos: [1.15, 1.22, 2.6], look: [0.4, 1.46, 0.0], fov: 48 }, b: { pos: [1.05, 1.2, 2.3], look: [0.4, 1.48, 0.0], fov: 48 } },
  { a: { pos: [0.3, 1.3, 1.6], look: [0.46, 1.44, -0.05], fov: 54 }, b: { pos: [0.36, 1.29, 1.4], look: [0.46, 1.44, -0.05], fov: 54 } },
  { a: { pos: [1.4, 3.0, 5.4], look: [0.2, 1.1, 0.3], fov: 42 }, b: { pos: [1.8, 3.5, 7.0], look: [0.2, 0.95, 1.2], fov: 42 }, follow: true },
];
const camAt = (t: number, carZ: number, kick: number): Cam => {
  let i = 0;
  while (t >= CUTS[i + 1]) i++;
  const s = SHOTS[Math.min(i, SHOTS.length - 1)];
  const u = sm(CUTS[i], Math.min(CUTS[i + 1], 12.2), t);
  const c: Cam = { pos: mix(s.a.pos, s.b.pos, u), look: mix(s.a.look, s.b.look, u), fov: s.a.fov + (s.b.fov - s.a.fov) * u };
  // handheld breathing + a punch-in and a shake on every dance hit
  const hh: V3 = [0.012 * Math.sin(t * 1.7 + i) + 0.02 * kick * Math.sin(t * 61), 0.01 * Math.sin(t * 2.3 + 2 * i) + 0.016 * kick * Math.sin(t * 53), 0];
  const z = s.follow ? carZ * 0.5 : carZ;
  return { pos: add(add(c.pos, hh), [0, 0, z]), look: add(c.look, [0, 0, carZ]), fov: c.fov - 4 * kick, roll: 2.5 * kick * Math.sin(t * 7) };
};

// ------------------------------------------------------------------ caption (like the reference: white box, black bold)
const Caption: React.FC = () => (
  <div style={{ position: "absolute", top: 330, left: 0, right: 0, display: "flex", flexDirection: "column", alignItems: "center" }}>
    <div style={{ background: "#ffffff", borderRadius: 26, padding: "14px 30px 10px", maxWidth: 940, textAlign: "center", fontFamily: "Poppins, 'Noto Color Emoji'", fontWeight: 800, fontSize: 60, lineHeight: 1.18, color: "#111" }}>
      Pov: me hyping myself to go to work everyday😭
    </div>
    <div style={{ background: "#ffffff", borderRadius: "0 0 22px 22px", padding: "0px 20px 8px", fontSize: 64, lineHeight: 1.1, fontFamily: "'Noto Color Emoji'" }}>🤣</div>
  </div>
);

// rear-axle pivot for the lowrider hop (nose goes up)
const PIV: V3 = [0, 0.36, -1.35];

export const PovWork: React.FC = () => {
  const fonts = useFonts();
  const models = usePreload(MODELS);
  const ready = fonts && models;
  const f = useCurrentFrame();
  if (!ready) return <AbsoluteFill style={{ background: "#7ab8f0" }} />;
  const t = f / POV_FPS;
  const a = act(t);
  const cam = camAt(t, a.carZ, a.beat);
  const focusW: V3 = t >= CUTS[3] && t < CUTS[4] ? [0.5, 1.27, 0.3 + a.carZ] : [HEAD[0], HEAD[1], HEAD[2] + a.carZ];
  const wide = t < CUTS[1] || t >= CUTS[7];
  return (
    <AbsoluteFill style={{ background: "#7ab8f0" }}>
      <View mood={POP} cam={cam} t={t} focus={focusW} blur={wide ? 0.6 : 1.6}>
        <Suburb />
        <group position={[0, 0, a.carZ]}>
          <group position={PIV} rotation={[-a.hop, 0, a.sway]}>
            <group position={[-PIV[0], -PIV[1], -PIV[2]]}>
              <Car spin={a.spin} bounce={a.bounce} />
              <group position={[0, a.bounce, 0]}>
                <BallGuy {...a} />
                {a.phone ? (
                  <group position={a.phone.p} quaternion={a.phone.q}>
                    <PhoneProp s={{ time: "7:00", day: "Monday", from: "BOSS", msg: "Where are you??\nMeeting NOW 😡", lit: a.phone.lit }} scale={1.5} />
                  </group>
                ) : null}
              </group>
            </group>
          </group>
        </group>
      </View>
      <Caption />
    </AbsoluteFill>
  );
};
