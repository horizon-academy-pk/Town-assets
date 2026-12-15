// POV 3D test: "Pov: me hyping myself to go to work everyday". Ball guy in his car, lip-syncing the song.
// Shots (cut on song beats): wide -> face CU -> phone buzzes on the dash, he grabs it -> over-the-shoulder phone
// screen -> shock CU, throws the phone to the back seat -> low hype shot (fist pumps) -> high wide, car rolls off.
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

const CUTS = [0, 1.97, 3.13, 4.77, 6.9, 8.53, 10.17, 99];
const T = {
  buzz: 3.2,
  reach: 3.75,
  grab: 4.25,
  view: 4.72,
  shock: 6.15,
  windup: 7.5,
  release: 7.85,
  land: 8.3,
  hype: 8.53,
  slump: 10.3,
  lift: 10.95,
  roll: 11.1,
};

const cl = (x: number) => Math.min(1, Math.max(0, x));
const sm = (a: number, b: number, t: number) => {
  const u = cl((t - a) / (b - a));
  return u * u * (3 - 2 * u);
};
const mix = (a: V3, b: V3, k: number): V3 => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];
const add = (a: V3, b: V3): V3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const pulse = (t: number, beats: number[], w = 0.28) => beats.reduce((m, b) => Math.max(m, t >= b ? Math.exp(-(t - b) / w) : 0), 0);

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
type Act = GuyProps & { phone: { p: V3; q: THREE.Quaternion; lit: number } | null; carZ: number; spin: number; bounce: number };

const HIP: V3 = [0.42, 0.8, -0.13];
const NECK: V3 = [0.42, 1.18, -0.07];
const WHL: V3 = [WHEEL_C[0] - 0.15, WHEEL_C[1] + 0.03, WHEEL_C[2] - 0.02];
const WHR: V3 = [WHEEL_C[0] + 0.15, WHEEL_C[1] + 0.03, WHEEL_C[2] - 0.02];

const act = (t: number): Act => {
  const fi = Math.min(MOUTH.length - 1, Math.max(0, Math.round(t * POV_FPS)));
  const song = MOUTH[fi];
  const beat = pulse(t, SONG.beats);
  const sway = Math.sin(t * 2.6);

  // --- body lean (reach for the phone, slump on the wheel)
  const reach = sm(T.reach - 0.15, T.grab, t) * (1 - sm(T.grab, T.view, t));
  const slump = sm(T.slump, T.slump + 0.3, t) * (1 - sm(T.lift, T.lift + 0.35, t));
  const hype = sm(T.hype - 0.08, T.hype + 0.12, t) * (1 - sm(T.slump - 0.15, T.slump, t));
  let neck = add(NECK, [0.02 * sway, -0.01 * beat, 0]);
  neck = mix(neck, [0.3, 1.1, 0.16], reach);
  neck = mix(neck, [0.42, 1.1, 0.2], slump);
  neck = add(neck, [0, 0.04 * hype * beat, 0]);
  const hip = HIP;

  // --- hands: on the wheel, dramatic lifts, the phone, the throw, the hype pumps
  let hL: V3 = WHL;
  let hR: V3 = WHR;
  const liftR = sm(0.85, 1.15, t) * (1 - sm(1.75, 2.05, t));
  const liftL = sm(2.2, 2.45, t) * (1 - sm(2.85, 3.1, t));
  hR = mix(hR, [0.7, 1.5, 0.12], liftR);
  hL = mix(hL, [0.12, 1.48, 0.14], liftL);
  // grab: reach to the dash phone, bring it in front of the face
  const toPhone = sm(T.reach, T.grab, t);
  const toFace = sm(T.grab + 0.05, T.view, t);
  const phoneHold: V3 = [0.5, 1.2, 0.3];
  hR = mix(hR, add(DASH_PHONE, [0, 0.03, -0.02]), toPhone);
  hR = mix(hR, phoneHold, toFace);
  // shock: the phone drops to the chest so the face reads, the hand shakes; then wind up and throw
  hR = mix(hR, [0.56, 1.06, 0.32], sm(T.shock - 0.05, T.shock + 0.15, t));
  const shake = sm(T.shock, T.shock + 0.1, t) * (1 - sm(T.windup - 0.1, T.windup, t));
  hR = add(hR, [0.01 * Math.sin(t * 40) * shake, 0.008 * Math.sin(t * 33) * shake, 0]);
  const wind = sm(T.windup, T.release - 0.08, t);
  const fling = sm(T.release - 0.08, T.release + 0.12, t);
  hR = mix(hR, [0.66, 1.45, -0.18], wind * (1 - fling));
  hR = mix(hR, [0.62, 1.3, 0.36], fling * (1 - sm(T.land, T.hype, t)));
  hR = mix(hR, WHR, sm(T.land, T.hype - 0.05, t));
  // hands to face while crying (8.0 - 8.5)
  const sob = sm(T.release + 0.1, T.land, t) * (1 - sm(T.hype - 0.12, T.hype, t));
  hL = mix(hL, [0.3, 1.32, 0.16], sob);
  // hype: alternating fist pumps on the beats
  const pumpA = 0.5 + 0.5 * Math.sin((t - T.hype) * Math.PI * 2 * 1.6);
  const upL: V3 = [0.12, 1.4 + 0.24 * pumpA, 0.1];
  const upR: V3 = [0.74, 1.4 + 0.24 * (1 - pumpA), 0.1];
  hL = mix(hL, upL, hype);
  hR = mix(hR, upR, hype);
  // slump: forearms on the wheel
  hL = mix(hL, [0.26, 1.12, 0.34], slump);
  hR = mix(hR, [0.58, 1.12, 0.34], slump);

  // --- head
  const look = sm(T.buzz + 0.1, T.buzz + 0.35, t) * (1 - sm(T.view - 0.2, T.view, t));
  const read = sm(T.view - 0.2, T.view, t) * (1 - sm(T.windup, T.windup + 0.1, t));
  const nod = 0.06 * beat + 0.05 * sway + 0.32 * look + 0.18 * read + 0.55 * slump - 0.25 * hype * beat - 0.15 * sob;
  const yaw = -0.55 * look - 0.06 * read + 0.4 * sm(T.windup, T.release, t) * (1 - sm(T.release, T.land, t));
  const tilt = 0.14 * Math.sin(t * 2.1) * (1 - hype) + 0.18 * hype * Math.sin(t * 9.0) - 0.2 * sob;

  // --- face
  let eyes: Eyes = "sad";
  let shape: MouthShape = "sing";
  let open = song;
  if (t >= T.buzz + 0.1 && t < T.shock) {
    eyes = "open";
    open = song * 0.35;
  }
  if (t >= T.shock && t < T.windup + 0.2) {
    eyes = "wide";
    shape = "o";
    open = 0.4 + 0.6 * song;
  }
  if (t >= T.windup + 0.2 && t < T.hype) {
    eyes = "cry";
    open = Math.max(0.5, song);
  }
  if (t >= T.hype && t < T.slump) {
    eyes = "hype";
    shape = "grin";
    open = 0.3 + 0.7 * song;
  }
  if (t >= T.slump) {
    eyes = "cry";
    open = song;
  }

  // --- phone: dash (buzzing) -> hand -> flies to the back seat
  const head = add(neck, [0, 0.18, 0]);
  let phone: Act["phone"] = null;
  const buzzing = t >= T.buzz && t < T.grab ? 1 : 0;
  const lit = t >= T.buzz ? 1 : 0.15;
  if (t < T.grab) {
    const j = buzzing * Math.sin(t * 90) * 0.004;
    const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(-Math.PI / 2, 0, 0.3 + buzzing * Math.sin(t * 70) * 0.05));
    phone = { p: add(DASH_PHONE, [j, 0, 0]), q, lit };
  } else if (t < T.release) {
    const gp = { hip, neck, handL: hL, handR: hR, eyes, mouth: shape, open } as GuyProps;
    const hand = handOf(gp, "R").hand;
    const p: V3 = [hand.x - 0.0, hand.y + 0.075, hand.z + 0.01];
    const o = new THREE.Object3D();
    o.position.set(...p);
    const flat = new THREE.Quaternion().setFromEuler(new THREE.Euler(-Math.PI / 2, 0, 0.3));
    const ots = mix(head, [0.95, 1.62, -0.45], 0.5);
    o.lookAt(ots[0], ots[1], ots[2]);
    const q = flat.clone().slerp(o.quaternion, sm(T.grab, T.view - 0.1, t));
    phone = { p, q, lit };
  } else {
    const u = cl((t - T.release) / (T.land - T.release));
    const a: V3 = [0.62, 1.5, 0.3];
    const b: V3 = [-0.25, 0.82, -1.18];
    const p: V3 = [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + 0.9 * Math.sin(Math.PI * u) * (u < 1 ? 1 : 0), a[2] + (b[2] - a[2]) * u];
    const spin = Math.min(u, 1) * 9;
    const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(spin, spin * 0.6, 0));
    if (u >= 1) q.setFromEuler(new THREE.Euler(-Math.PI / 2, 0, 0.8));
    phone = { p, q, lit: u >= 1 ? 0.15 : 1 };
  }

  // --- car rolls off at the end; idle bounce with the beat
  const roll = sm(T.roll, T.roll + 0.9, t) * (t - T.roll) * 1.2;
  const carZ = Math.max(0, roll);
  return {
    hip,
    neck,
    headRot: [nod, yaw, tilt],
    handL: hL,
    handR: hR,
    eyes,
    mouth: shape,
    open,
    phone,
    carZ,
    spin: carZ / 0.36,
    bounce: 0.012 * beat + 0.006 * Math.sin(t * 5.2),
  };
};

// ------------------------------------------------------------------ cameras (car space; z gets the car offset)
type Shot = { a: Cam; b: Cam; follow?: boolean };
const HEAD: V3 = [0.42, 1.36, -0.05];
const SHOTS: Shot[] = [
  { a: { pos: [0.75, 1.58, 4.0], look: [0.32, 1.12, 0], fov: 38 }, b: { pos: [0.7, 1.55, 3.4], look: [0.34, 1.15, 0], fov: 38 } },
  { a: { pos: [0.6, 1.45, 1.3], look: HEAD, fov: 36 }, b: { pos: [0.58, 1.43, 1.12], look: HEAD, fov: 36 } },
  { a: { pos: [-0.95, 1.6, 1.35], look: [0.25, 1.14, 0.3], fov: 48 }, b: { pos: [-0.85, 1.55, 1.2], look: [0.28, 1.14, 0.28], fov: 46 } },
  { a: { pos: [1.1, 1.64, -0.44], look: [0.52, 1.27, 0.3], fov: 34 }, b: { pos: [0.98, 1.6, -0.38], look: [0.5, 1.27, 0.3], fov: 32 } },
  { a: { pos: [0.15, 1.42, 1.45], look: [0.45, 1.3, -0.05], fov: 48 }, b: { pos: [0.2, 1.4, 1.3], look: [0.43, 1.32, -0.1], fov: 50 } },
  { a: { pos: [1.15, 1.22, 2.6], look: [0.4, 1.42, 0.0], fov: 46 }, b: { pos: [1.05, 1.2, 2.25], look: [0.4, 1.44, 0.0], fov: 46 } },
  { a: { pos: [1.4, 3.2, 5.6], look: [0.2, 1.0, 0.3], fov: 42 }, b: { pos: [1.8, 3.6, 7.0], look: [0.2, 0.9, 1.0], fov: 42 }, follow: true },
];
const camAt = (t: number, carZ: number): Cam => {
  let i = 0;
  while (t >= CUTS[i + 1]) i++;
  const s = SHOTS[Math.min(i, SHOTS.length - 1)];
  const u = sm(CUTS[i], Math.min(CUTS[i + 1], 12.2), t);
  const c: Cam = { pos: mix(s.a.pos, s.b.pos, u), look: mix(s.a.look, s.b.look, u), fov: s.a.fov + (s.b.fov - s.a.fov) * u };
  // a little handheld breathing
  const hh: V3 = [0.012 * Math.sin(t * 1.7 + i), 0.01 * Math.sin(t * 2.3 + 2 * i), 0];
  const z = s.follow ? carZ * 0.5 : carZ;
  return { pos: add(add(c.pos, hh), [0, 0, z]), look: add(c.look, [0, 0, carZ]), fov: c.fov };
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

export const PovWork: React.FC = () => {
  const fonts = useFonts();
  const models = usePreload(MODELS);
  const ready = fonts && models;
  const f = useCurrentFrame();
  if (!ready) return <AbsoluteFill style={{ background: "#7ab8f0" }} />;
  const t = f / POV_FPS;
  const a = act(t);
  const cam = camAt(t, a.carZ);
  const focusW: V3 = t >= CUTS[3] && t < CUTS[4] ? [0.5, 1.27, 0.3 + a.carZ] : [HEAD[0], HEAD[1], HEAD[2] + a.carZ];
  const wide = t < CUTS[1] || t >= CUTS[6];
  return (
    <AbsoluteFill style={{ background: "#7ab8f0" }}>
      <View mood={POP} cam={cam} t={t} focus={focusW} blur={wide ? 0.6 : 1.6}>
        <Suburb />
        <group position={[0, 0, a.carZ]}>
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
      </View>
      <Caption />
    </AbsoluteFill>
  );
};
