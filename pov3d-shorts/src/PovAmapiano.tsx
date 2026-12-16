// POV 3D: "Pov: how dialogues are made in amapiano". Bro (hard hat) is yelling on the phone on the sidewalk.
// His producer friend (backwards cap + headphones) hides behind a planter and records him (REC screen), drops the
// voice memo on an AMAPIANO log-drum track, presses play on a big speaker -> bro hears his own shouting as a banger,
// is shocked (hat pops), tries to resist, then both go wild dancing (amapiano bounce, vosho squat, arms up).
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import * as THREE from "three";
import { boxG, cylG, M, sphG } from "../inkbeat/core/kit";
import { useFonts } from "../inkbeat/core/frame";
import { mk, MOODS } from "../inkbeat/core/moods";
import { View } from "../inkbeat/core/View";
import type { Cam } from "../inkbeat/core/View";
import type { V3 } from "../inkbeat/types";
import { BallGuy, handOf } from "./BallGuy";
import type { Eyes, GuyProps, MouthShape } from "./BallGuy";
import { Glb, usePreload } from "./glb";
import { PhoneProp } from "./Phone";
import SONG from "./song.json";

export const AMA_FPS = 30;
export const AMA_FRAMES = Math.floor(SONG.dur * AMA_FPS);
const MOUTH = SONG.mouth as number[];

export const CUTS = [0, 1.4, 3.0, 4.03, 6.13, 8.27, 9.83, 11.93, 14.03, 16.67, 99];
export const T = { raise: 2.55, tap: 7.73, drop: 8.27, turn: 8.32, shock: 8.77, resist: 9.83, join: 10.9, vosho: 13.0, arms: 14.03, sync: 16.67 };
const P = 0.533; // beat period (113 bpm)

const cl = (x: number) => Math.min(1, Math.max(0, x));
const sm = (a: number, b: number, t: number) => {
  const u = cl((t - a) / (b - a));
  return u * u * (3 - 2 * u);
};
const mix = (a: V3, b: V3, k: number): V3 => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];
const add = (a: V3, b: V3): V3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const win = (a: number, b: number, t: number, e = 0.12) => sm(a - e, a + e * 0.5, t) * (1 - sm(b - e, b + e * 0.5, t));
const pulse = (t: number, beats: number[], w = 0.28) => beats.reduce((m, b) => Math.max(m, t >= b ? Math.exp(-(t - b) / w) : 0), 0);

export const POP = mk({
  note: "pov pop", hemi: ["#d8e8ff", "#6a5a8a", 0.62], key: ["#fff4e0", 3.6, [0.5, 0.7, 0.55]], rim: ["#fff4dc", 1.4, [-0.6, 0.45, -0.7]],
  fill: ["#b8c8ff", 0.35, [-0.7, 0.3, 0.5]], prac: ["#ffd8a0", 3, "#fff0d0"], fog: ["#cfe2ff", 0.003],
  sky: { ...MOODS.day.sky, top: "#2f74f0", mid: "#78b4ff", bottom: "#d8ecff" },
  toon: { shadowTint: [0.86, 0.86, 1.12], hiTint: [1.02, 1.0, 0.96], rimColor: "#ffffff" },
  grade: { exposure: 0.9, contrast: 1.18, saturation: 1.38, shadowTint: "#3a3a90", highlightTint: "#ffffff", gain: "#ffffff" },
  bloomTint: "#fff0d8", ink: "#100c14", camFill: ["#fff4ea", 0.35], cast: { rim: ["#ffffff", 1.2], fill: ["#c8d4ff", 0.3] },
  split: 0.05, vig: 0.18, lift: "#000000", inkPx: 3.2,
});

// ------------------------------------------------------------------ world layout
const A0: V3 = [0.3, 0, 4.9]; // bro on the sidewalk, faces +z (the street)
const B0: V3 = [-1.65, 0, 4.75]; // producer behind the planter, faces +x (bro) while hiding
const PLANTER: V3 = [-1.0, 0, 4.75];
const SPK: V3 = [-2.2, 0, 4.25];

const K = (n: string) => `pov/kenney/${n}.glb`;
const MODELS = ["building-type-b", "building-type-d", "building-type-f", "building-type-c", "building-type-e", "building-type-h", "tree-small", "tree-large", "fence-1x4"].map(K);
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
    <Glb url={K("fence-1x4")} p={[-5.5, 0, -3]} s={5} />
    <Glb url={K("fence-1x4")} p={[5.9, 0, -3]} s={5} />
  </group>
);

// brick planter with a round bush (the producer's hiding spot)
const Planter: React.FC = () => (
  <group position={PLANTER}>
    <M g={boxG(0.42, 0.56, 0.95)} c="#c4583a" tex="brick" p={[0, 0.28, 0]} />
    {(
      [
        [0, 0.7, 0, 0.27], [0, 0.72, 0.28, 0.22], [0, 0.7, -0.28, 0.23], [0.05, 0.86, 0.1, 0.2], [-0.04, 0.84, -0.14, 0.19],
      ] as [number, number, number, number][]
    ).map(([x, y, z, r], i) => (
      <M key={i} g={sphG(r, 20)} c={i % 2 ? "#3f9a2e" : "#4fb236"} p={[x, y, z]} />
    ))}
  </group>
);

// big party speaker; cones pump on the beat once the track drops
const Speaker: React.FC<{ thump: number; on: number }> = ({ thump, on }) => (
  <group position={SPK} rotation={[0, 0.45, 0]}>
    <M g={boxG(0.58, 1.02, 0.44)} c="#22202a" p={[0, 0.53, 0]} />
    <M g={boxG(0.5, 0.06, 0.36)} c="#ff2e6e" p={[0, 1.07, 0]} e="#ff2e6e" ei={0.6 * on} />
    {(
      [
        [0.33, 0.2],
        [0.78, 0.11],
      ] as [number, number][]
    ).map(([y, r], i) => (
      <group key={i} position={[0, y, 0.225]} rotation={[Math.PI / 2, 0, 0]}>
        <M g={cylG(r + 0.025, r + 0.025, 0.02, 32)} c="#3a3846" />
        <M g={cylG(r, r * 0.55, 0.03 + 0.05 * thump, 32)} c="#55536a" p={[0, 0.012 + 0.025 * thump, 0]} />
        <M g={cylG(r * 0.3, r * 0.3, 0.05 + 0.06 * thump, 20)} c="#ffb400" p={[0, 0.02 + 0.03 * thump, 0]} e="#ffb400" ei={0.3 * on} />
      </group>
    ))}
    {/* little status light strip */}
    <M g={boxG(0.4, 0.03, 0.01)} c="#7dffcf" p={[0, 0.98, 0.222]} e="#7dffcf" ei={on} />
  </group>
);

// ------------------------------------------------------------------ the act
type PhoneState = { p: V3; q: THREE.Quaternion; mode: "rec" | "beat" | "lock"; sec: number; play: number; lit: number };
type Guy = GuyProps & { pos: V3; rotY: number; phone: PhoneState | null };
type Act = { A: Guy; B: Guy; thump: number; on: number; kick: number };

const yQ = (e: THREE.Euler) => new THREE.Quaternion().setFromEuler(e);
/** local (character space) -> world */
const toW = (l: V3, pos: V3, ry: number): V3 => [pos[0] + l[0] * Math.cos(ry) + l[2] * Math.sin(ry), pos[1] + l[1], pos[2] - l[0] * Math.sin(ry) + l[2] * Math.cos(ry)];
/** world -> local */
const toL = (w: V3, pos: V3, ry: number): V3 => {
  const x = w[0] - pos[0];
  const z = w[2] - pos[2];
  return [x * Math.cos(ry) - z * Math.sin(ry), w[1] - pos[1], x * Math.sin(ry) + z * Math.cos(ry)];
};

// OTS camera behind the producer's right shoulder (used for the phone screens; phone turns toward it)
const B_HIDE_RY = Math.PI / 2;
const OTS_L: V3 = [0.7, 1.3, -0.2];

const act = (t: number): Act => {
  const fi = Math.min(MOUTH.length - 1, Math.max(0, Math.round(t * AMA_FPS)));
  const voc = MOUTH[fi];
  void pulse;
  const ph = Math.max(0, (t - T.drop) / P); // beats since the drop
  const bounceU = 1 - Math.abs(Math.cos(Math.PI * ph)); // 0 on the beat (down), 1 between
  const impact = Math.exp(-((ph % 1) * P) / 0.09) * sm(T.drop - 0.05, T.drop + 0.05, t);
  const on = sm(T.drop - 0.05, T.drop + 0.05, t);

  // ================================================================ A: the bro
  const danceA = sm(T.join - 0.08, T.join + 0.12, t);
  const v1 = win(T.join, T.vosho, t, 0.1);
  const v2 = win(T.vosho, T.arms, t, 0.1);
  const v3 = win(T.arms, T.sync, t, 0.1);
  const v4 = sm(T.sync - 0.1, T.sync + 0.05, t);
  const yell = 1 - sm(T.drop, T.drop + 0.15, t);
  const talk = Math.max(voc, 0.55 * Math.abs(Math.sin(t * 9.5) * Math.sin(t * 6.1)));
  const gest = 0.5 + 0.5 * Math.sin(t * 4.4 + 1);
  const shock = win(T.shock, T.resist, t, 0.06);
  const resist = win(T.resist, T.join, t, 0.08);
  const turnA = sm(T.turn, T.turn + 0.3, t) * (1 - sm(T.join - 0.1, T.join + 0.2, t));

  // body
  const vDown = v2 * Math.max(0, Math.sin(Math.PI * cl((t - T.vosho) / (2 * P)))); // squat over 2 beats
  let hipA: V3 = [0.03 * Math.sin(t * 2) * yell, 0.8 - 0.05 * bounceU * danceA - 0.3 * vDown, 0];
  let neckA: V3 = [0.02 * Math.sin(t * 2) * yell, 1.22 - 0.05 * bounceU * danceA - 0.28 * vDown, 0.03 + 0.07 * talk * yell];
  const swayA = Math.sin(Math.PI * ph) * danceA;
  hipA = add(hipA, [0.06 * swayA, 0, 0]);
  neckA = add(neckA, [0.1 * swayA, 0.03 * resist * bounceU, 0.04 * Math.cos(2 * Math.PI * ph) * danceA]);
  neckA = add(neckA, [0, 0.03 * shock, -0.05 * shock]);
  // side steps in the arms-up move
  const step = v3 + v4;
  const stepX = 0.12 * Math.sin(Math.PI * ph) * step;
  hipA = add(hipA, [stepX, 0, 0]);
  neckA = add(neckA, [stepX, 0, 0]);
  const fA: [V3, V3] = [
    [-0.13 + stepX + 0.04 * Math.max(0, -Math.sin(Math.PI * ph)) * step, 0.04, 0.04],
    [0.13 + stepX - 0.04 * Math.max(0, Math.sin(Math.PI * ph)) * step, 0.04, 0.04],
  ];
  fA[0][1] += 0.06 * Math.max(0, Math.sin(Math.PI * ph)) * step;
  fA[1][1] += 0.06 * Math.max(0, -Math.sin(Math.PI * ph)) * step;

  // hands: phone at the ear, free hand chopping the air
  let aR: V3 = [0.2, 1.42 + 0.0 * talk, 0.02];
  let aL: V3 = mix([-0.25, 0.98, 0.24], [-0.4, 1.5, 0.3], gest);
  aL = add(aL, [0, 0.05 * voc, 0.05 * voc]);
  // drop: phone slides off the ear, free hand falls
  const off = sm(T.turn, T.turn + 0.3, t);
  aR = mix(aR, [0.26, 1.0, 0.16], off);
  aL = mix(aL, [-0.24, 0.92, 0.1], off);
  // shock: both hands to the cheeks
  aR = mix(aR, [0.17, 1.33, 0.14], shock);
  aL = mix(aL, [-0.17, 1.33, 0.14], shock);
  // resist: arms down, little shoulder bounce sneaking in
  aR = mix(aR, [0.25, 0.96 + 0.05 * bounceU, 0.12], resist);
  aL = mix(aL, [-0.25, 0.96 + 0.05 * bounceU, 0.12], resist);
  // v1 amapiano bounce: bent arms pumping alternately
  const alt = Math.sin(Math.PI * ph);
  aR = mix(aR, [0.3, 1.15 - 0.14 * alt, 0.3], v1);
  aL = mix(aL, [-0.3, 1.15 + 0.14 * alt, 0.3], v1);
  // v2 vosho: arms wide out, hands open while squatting
  aR = mix(aR, add([0.52, 1.2, 0.15], [0, -0.28 * vDown, 0]), v2);
  aL = mix(aL, add([-0.52, 1.2, 0.15], [0, -0.28 * vDown, 0]), v2);
  // v3 arms up alternating, pointing to the sky
  aR = mix(aR, add([0.24 + stepX, 1.62 + 0.12 * Math.max(0, alt), 0.1], [0, 0, 0]), v3);
  aL = mix(aL, add([-0.24 + stepX, 1.62 + 0.12 * Math.max(0, -alt), 0.1], [0, 0, 0]), v3);
  // v4 both arms waving overhead together
  const wave = Math.sin((Math.PI * (t - T.sync)) / P);
  aR = mix(aR, [0.26 + 0.2 * wave + stepX, 1.68, 0.06], v4);
  aL = mix(aL, [-0.26 + 0.2 * wave + stepX, 1.68, 0.06], v4);
  const dA = danceA;
  const poleRA: V3 = mix([1, -0.5, -0.5], [1, 0.2, -0.1], Math.max(dA, shock));
  const poleLA: V3 = mix([-1, -0.5, -0.5], [-1, 0.2, -0.1], Math.max(dA, shock));

  // head
  const bang = Math.cos(2 * Math.PI * ph);
  const nodA = (0.12 * talk - 0.05) * yell + 0.1 * resist * bounceU + (0.22 * bang - 0.06) * danceA - 0.1 * shock;
  const yawA = -0.85 * turnA + 0.25 * Math.sin(t * 1.3) * yell * 0.4;
  const tiltA = 0.14 * Math.sin(t * 3.1) * yell + 0.2 * swayA + 0.07 * Math.sin(t * 31) * shock;
  const squashA = 0.1 * impact * danceA - 0.18 * shock * Math.exp(-(t - T.shock) / 0.35) - 0.06 * talk * yell;
  const pop = t >= T.shock ? Math.max(0, Math.sin(Math.PI * cl((t - T.shock) / 0.45))) : 0;
  const hatLag = Math.max(0, Math.sin(Math.PI * 2 * ph - 0.9)) * danceA;

  let eA: Eyes = "angry";
  let mA: MouthShape = "scream";
  let oA = Math.min(1, 0.2 + 0.85 * talk);
  let blA = false;
  if (t >= T.turn) {
    eA = "open";
    mA = "o";
    oA = 0.25;
  }
  if (t >= T.shock) {
    eA = "scream";
    mA = "scream";
    oA = 0.7 + 0.3 * voc;
  }
  if (t >= T.resist) {
    eA = "wide";
    mA = "smile";
    oA = 0.15 + 0.2 * bounceU;
  }
  if (t >= T.resist + 2 * P) {
    eA = "happy";
    mA = "grin";
    oA = 0.3;
  }
  if (t >= T.join) {
    eA = Math.floor(ph / 2) % 2 === 0 ? "laugh" : "hype";
    mA = "laugh";
    oA = Math.min(1, 0.45 + 0.4 * voc + 0.25 * bounceU);
    blA = true;
  }

  const A: Guy = {
    pos: A0,
    rotY: -0.25 * turnA,
    hip: hipA,
    neck: neckA,
    feet: fA,
    headRot: [nodA, yawA, tiltA],
    handL: aL,
    handR: aR,
    poleL: poleLA,
    poleR: poleRA,
    eyes: eA,
    mouth: mA,
    open: oA,
    blush: blA,
    squash: squashA,
    hatOff: [0, 0.22 * pop + 0.035 * hatLag, 0],
    hatTilt: 0.4 * pop * Math.sin(t * 20) + 0.1 * swayA,
    phone: null,
  };
  {
    const hand = handOf(A, "R").hand;
    const atEar = 1 - off;
    const ear = yQ(new THREE.Euler(0.15, -Math.PI / 2, 0.25));
    const low = yQ(new THREE.Euler(-0.4, 0, -0.2));
    A.phone = { p: [hand.x + 0.03 * atEar, hand.y + 0.03, hand.z + 0.01], q: low.clone().slerp(ear, atEar), mode: "lock", sec: 0, play: 0, lit: 0.15 };
  }

  // ================================================================ B: the producer
  const stand = sm(T.drop, T.drop + 0.4, t);
  const danceB = sm(T.drop + 0.35, T.drop + 0.55, t);
  const ryB = B_HIDE_RY + (0.55 - B_HIDE_RY) * sm(T.drop + 0.05, T.drop + 0.55, t);
  const peek = 0.03 * Math.sin(t * 2.4);
  let hipB: V3 = mix([0, 0.5, -0.06], [0, 0.8, 0], stand);
  let neckB: V3 = mix([0, 0.87 + peek, 0.1], [0, 1.22, 0.02], stand);
  // B dance: deeper bounce + shoulder shimmy
  const swayB = Math.sin(Math.PI * ph + 0.6) * danceB;
  const vDownB = v2 * Math.max(0, Math.sin(Math.PI * cl((t - T.vosho) / (2 * P))));
  hipB = add(hipB, [0.06 * swayB, -0.07 * bounceU * danceB - 0.3 * vDownB, 0]);
  neckB = add(neckB, [0.1 * swayB, -0.07 * bounceU * danceB - 0.28 * vDownB, 0.04 * Math.cos(2 * Math.PI * ph) * danceB]);
  const stepB = 0.12 * Math.sin(Math.PI * ph) * step;
  hipB = add(hipB, [stepB, 0, 0]);
  neckB = add(neckB, [stepB, 0, 0]);
  const fB: [V3, V3] = [
    [-0.14 + stepB, 0.04 + 0.06 * Math.max(0, Math.sin(Math.PI * ph)) * step, mix([0, 0, 0.1], [0, 0, 0.04], stand)[2]],
    [0.14 + stepB, 0.04 + 0.06 * Math.max(0, -Math.sin(Math.PI * ph)) * step, mix([0, 0, 0.1], [0, 0, 0.04], stand)[2]],
  ];

  // hands: on the planter edge -> phone up recording -> finger taps play
  const raise = sm(T.raise, T.raise + 0.35, t);
  let bR: V3 = mix([0.14, 0.62, 0.34], [0.22, 1.1, 0.4], raise);
  let bL: V3 = mix([-0.14, 0.62, 0.34], [-0.12, 0.66, 0.34], raise);
  // tap: left index comes in and pokes the screen on the beat
  const reachTap = sm(T.tap - 0.45, T.tap - 0.05, t) * (1 - sm(T.tap + 0.12, T.tap + 0.4, t));
  const poke = Math.exp(-Math.abs(t - T.tap) / 0.06);
  bL = mix(bL, add([0.16, 1.16, 0.36], [0, 0, 0.02 * poke]), reachTap);
  // drop: stands up, evil-laugh, phone to the side
  bR = mix(bR, [0.3, 1.0, 0.18], stand * (1 - danceB));
  bL = mix(bL, [-0.3, 1.02, 0.18], stand * (1 - danceB));
  // dance: right fist pumps the sky on the beat, left hand holds the headphone
  const fist = bounceU;
  const b1 = danceB * (1 - v2) * (1 - v3) * (1 - v4);
  bR = mix(bR, [0.26, 1.45 + 0.25 * fist, 0.12], b1);
  bL = mix(bL, [-0.2, 1.4, 0.0], b1);
  bR = mix(bR, add([0.52, 1.2, 0.15], [0, -0.28 * vDownB, 0]), v2);
  bL = mix(bL, add([-0.52, 1.2, 0.15], [0, -0.28 * vDownB, 0]), v2);
  bR = mix(bR, [0.24 + stepB, 1.62 + 0.12 * Math.max(0, -alt), 0.1], v3);
  bL = mix(bL, [-0.24 + stepB, 1.62 + 0.12 * Math.max(0, alt), 0.1], v3);
  bR = mix(bR, [0.26 + 0.2 * wave + stepB, 1.68, 0.06], v4);
  bL = mix(bL, [-0.26 + 0.2 * wave + stepB, 1.68, 0.06], v4);
  const poleRB: V3 = mix([1, -0.6, -0.3], [1, 0.25, -0.1], Math.max(danceB, raise * 0.6));
  const poleLB: V3 = mix([-1, -0.6, -0.3], [-1, 0.25, -0.1], Math.max(danceB, reachTap));

  const lookPhone = raise * (1 - stand);
  const nodB = 0.05 * Math.sin(t * 2.2) * (1 - stand) + 0.22 * lookPhone * win(T.drop - 2.3, T.drop, t, 0.15) + (0.24 * bang - 0.06) * danceB;
  const yawB = 0.1 * Math.sin(t * 1.7) * (1 - stand) + 0.25 * Math.sin(Math.PI * ph * 0.5) * danceB;
  const tiltB = 0.12 * Math.sin(t * 1.9) * (1 - stand) + 0.2 * swayB;
  let eB: Eyes = "hype";
  let mB: MouthShape = "grin";
  let oB = 0.3 + 0.1 * Math.sin(t * 3);
  if (t >= T.drop) {
    eB = "laugh";
    mB = "laugh";
    oB = Math.min(1, 0.5 + 0.35 * voc + 0.2 * bounceU);
  }
  const B: Guy = {
    pos: B0,
    rotY: ryB,
    hip: hipB,
    neck: neckB,
    feet: fB,
    headRot: [nodB, yawB, tiltB],
    handL: bL,
    handR: bR,
    poleL: poleLB,
    poleR: poleRB,
    eyes: eB,
    mouth: mB,
    open: oB,
    blush: t >= T.drop,
    squash: 0.1 * impact * danceB,
    hat: "cap",
    hatColor: "#7a2cff",
    hatOff: [0, 0.03 * Math.max(0, Math.sin(Math.PI * 2 * ph - 0.9)) * danceB, 0],
    hatTilt: 0.08 * swayB,
    phone: null,
  };
  {
    const hand = handOf(B, "R").hand;
    const p: V3 = [hand.x, hand.y + 0.13 - 0.06 * stand, hand.z + 0.05];
    const o = new THREE.Object3D();
    o.position.set(...p);
    const head: V3 = add(neckB, [0, 0.18, 0]);
    const tgt = mix(head, OTS_L, 0.6);
    o.lookAt(tgt[0], tgt[1], tgt[2]);
    const flat = yQ(new THREE.Euler(-Math.PI / 2, 0, 0.3));
    const q = flat.clone().slerp(o.quaternion, raise);
    // at the drop the phone swings down to his side
    const side = yQ(new THREE.Euler(-0.3, Math.PI / 2, 0));
    q.slerp(side, stand);
    const mode = t < T.raise + 3.58 - 0.0 ? "rec" : "beat";
    const recMode = t < CUTS[4] ? "rec" : "beat";
    B.phone = { p, q, mode: recMode === "rec" && mode === "rec" ? "rec" : "beat", sec: Math.max(0, t - T.raise), play: t >= T.tap ? 1 : 0, lit: raise > 0.1 ? 1 : 0.2 };
  }

  return { A, B, thump: impact * on, on, kick: impact * on * (t >= T.join ? 1 : 0.6) };
};

// ------------------------------------------------------------------ cameras (world space)
type Shot = { a: Cam; b: Cam };
const AH: V3 = [A0[0], 1.4, A0[2]];
const BPH: V3 = toW([0.22, 1.17, 0.41], B0, B_HIDE_RY); // the phone while recording
const OTS: V3 = toW(OTS_L, B0, B_HIDE_RY);
const SHOTS: Shot[] = [
  // 1 wide: bro yelling on the sidewalk, producer peeking behind the bush
  { a: { pos: [-0.55, 1.7, 10.0], look: [-0.6, 0.98, 4.75], fov: 42 }, b: { pos: [-0.55, 1.62, 9.4], look: [-0.6, 1.0, 4.75], fov: 42 } },
  // 2 bro CU yelling, phone at the ear
  { a: { pos: [0.95, 1.32, 6.65], look: [0.36, 1.36, 4.9], fov: 36 }, b: { pos: [0.88, 1.32, 6.4], look: [0.36, 1.37, 4.9], fov: 36 } },
  // 3 producer CU behind the bush, sly grin, phone comes up
  { a: { pos: [-0.25, 1.14, 5.95], look: [-1.5, 1.02, 4.72], fov: 38 }, b: { pos: [-0.4, 1.13, 5.8], look: [-1.5, 1.02, 4.72], fov: 38 } },
  // 4 OTS: REC screen, bro yelling in the background
  { a: { pos: OTS, look: mix(BPH, AH, 0.28), fov: 46 }, b: { pos: mix(OTS, BPH, 0.1), look: mix(BPH, AH, 0.26), fov: 46 } },
  // 5 closer OTS: beat app, he presses play
  { a: { pos: mix(OTS, BPH, 0.26), look: add(mix(BPH, AH, 0.14), [0, 0.05, 0]), fov: 42 }, b: { pos: mix(OTS, BPH, 0.33), look: add(mix(BPH, AH, 0.12), [0, 0.05, 0]), fov: 42 } },
  // 6 bro reaction: hears his own voice, turns, SCREAMS (hat pops)
  { a: { pos: [-0.55, 1.38, 6.55], look: [0.3, 1.42, 4.9], fov: 36 }, b: { pos: [-0.45, 1.38, 6.3], look: [0.3, 1.44, 4.9], fov: 36 } },
  // 7 diagonal two-shot: speaker pumping, producer dancing, bro resisting then breaks
  { a: { pos: [-4.6, 1.5, 8.6], look: [-0.95, 1.0, 4.6], fov: 50 }, b: { pos: [-4.3, 1.45, 8.3], look: [-0.9, 1.0, 4.6], fov: 50 } },
  // 8 bro low hype shot, amapiano bounce + vosho
  { a: { pos: [0.55, 0.85, 6.45], look: [0.3, 1.2, 4.9], fov: 52 }, b: { pos: [0.5, 0.82, 6.25], look: [0.3, 1.15, 4.9], fov: 52 } },
  // 9 low front two-shot, arms up
  { a: { pos: [-1.0, 0.95, 6.55], look: [-1.6, 1.22, 4.75], fov: 48 }, b: { pos: [-1.05, 0.92, 6.3], look: [-1.6, 1.2, 4.75], fov: 48 } },
  // 10 high wide crane out: both waving arms, speaker pumping
  { a: { pos: [-0.68, 1.9, 10.2], look: [-0.68, 1.0, 4.7], fov: 48 }, b: { pos: [-0.68, 4.4, 13.4], look: [-0.68, 0.8, 4.7], fov: 48 } },
];
const shotIdx = (t: number) => {
  let i = 0;
  while (t >= CUTS[i + 1]) i++;
  return Math.min(i, SHOTS.length - 1);
};
const camAt = (t: number, kick: number): Cam => {
  const i = shotIdx(t);
  const s = SHOTS[i];
  const end = Math.min(CUTS[i + 1], SONG.dur);
  const u = sm(CUTS[i], end, t);
  const c: Cam = { pos: mix(s.a.pos, s.b.pos, u), look: mix(s.a.look, s.b.look, u), fov: s.a.fov + (s.b.fov - s.a.fov) * u };
  const ots = i === 3 || i === 4;
  const hk = ots ? 0.4 : 1;
  const hh: V3 = [hk * 0.012 * Math.sin(t * 1.7 + i) + 0.02 * kick * Math.sin(t * 61), hk * 0.01 * Math.sin(t * 2.3 + 2 * i) + 0.016 * kick * Math.sin(t * 53), 0];
  return { pos: add(c.pos, hh), look: c.look, fov: c.fov - 4 * kick, roll: 2.5 * kick * Math.sin(t * 7) };
};

// ------------------------------------------------------------------ caption
const Caption: React.FC = () => (
  <div style={{ position: "absolute", top: 300, left: 0, right: 0, display: "flex", flexDirection: "column", alignItems: "center" }}>
    <div style={{ background: "#ffffff", borderRadius: 26, padding: "14px 30px 10px", maxWidth: 940, textAlign: "center", fontFamily: "Poppins, 'Noto Color Emoji'", fontWeight: 800, fontSize: 60, lineHeight: 1.18, color: "#111" }}>
      Pov: how dialogues are made in amapiano💀
    </div>
    <div style={{ background: "#ffffff", borderRadius: "0 0 22px 22px", padding: "0px 20px 8px", fontSize: 64, lineHeight: 1.1, fontFamily: "'Noto Color Emoji'" }}>🤣🔥</div>
  </div>
);

const GuyR: React.FC<{ g: Guy }> = ({ g }) => (
  <group position={g.pos} rotation={[0, g.rotY, 0]}>
    <BallGuy {...g} />
    {g.phone ? (
      <group position={g.phone.p} quaternion={g.phone.q}>
        <PhoneProp s={{ time: "4:20", day: "Friday", from: "", msg: "", lit: g.phone.lit, mode: g.phone.mode, sec: g.phone.sec, play: g.phone.play }} scale={1.5} />
      </group>
    ) : null}
  </group>
);

export const PovAmapiano: React.FC = () => {
  const fonts = useFonts();
  const models = usePreload(MODELS);
  const f = useCurrentFrame();
  if (!(fonts && models)) return <AbsoluteFill style={{ background: "#7ab8f0" }} />;
  const t = f / AMA_FPS;
  const a = act(t);
  const cam = camAt(t, a.kick);
  const i = shotIdx(t);
  const focus: V3 = i === 2 ? toW([0, 1.05, 0.1], B0, B_HIDE_RY) : i === 3 || i === 4 ? BPH : i === 8 ? [-1.6, 1.3, 4.75] : i === 6 || i === 9 ? [-0.9, 1.2, 4.7] : AH;
  const blur = i === 0 || i === 6 || i === 9 ? 0.6 : i === 3 || i === 4 ? 2.0 : 1.5;
  return (
    <AbsoluteFill style={{ background: "#7ab8f0" }}>
      <View mood={POP} cam={cam} t={t} focus={focus} blur={blur}>
        <Suburb />
        <Planter />
        <Speaker thump={a.thump} on={a.on} />
        <GuyR g={a.A} />
        <GuyR g={a.B} />
      </View>
      <Caption />
    </AbsoluteFill>
  );
};
// silence unused helper warnings
void toL;
