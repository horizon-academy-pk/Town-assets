// 3D "Before marriage vs After marriage" (user's reference Short, rebuilt in 3D): white-body stick husband with a
// maroon cap and a black-dress wife with a bun, reference-style faces, bright simple interiors (pale blue slatted living
// room, white bedroom), karaoke captions + top label, original voice audio. Lip-sync gated per speaker.
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import * as THREE from "three";
import { boxG, cylG, M, sphG } from "../inkbeat/core/kit";
import { useFonts } from "../inkbeat/core/frame";
import { mk, MOODS } from "../inkbeat/core/moods";
import { View } from "../inkbeat/core/View";
import type { Cam } from "../inkbeat/core/View";
import type { V3 } from "../inkbeat/types";
import { BallGuy } from "./BallGuy";
import type { GuyProps } from "./BallGuy";
import CURVE from "./marriage.json";

export const MAR_FPS = 30;
export const MAR_FRAMES = Math.floor(21.7 * MAR_FPS);
const MOUTH = CURVE.mouth as number[];

const SOFT = mk({
  note: "bright interior", hemi: ["#f4f8ff", "#b8a898", 0.95], key: ["#fff6ea", 2.6, [0.75, 0.65, 0.45]], rim: ["#ffffff", 0.9, [-0.5, 0.5, -0.7]],
  fill: ["#e8f0ff", 0.55, [-0.7, 0.3, 0.6]], prac: ["#fff0d8", 1.5, "#fff6e8"], fog: ["#eef3f8", 0.002],
  sky: { ...MOODS.day.sky, top: "#cfe0f0", mid: "#e6eef6", bottom: "#f4f6f8" },
  toon: { shadowTint: [0.9, 0.92, 1.02], hiTint: [1.02, 1.01, 1.0], rimColor: "#ffffff" },
  grade: { exposure: 1.0, contrast: 1.08, saturation: 1.05, shadowTint: "#6a7088", highlightTint: "#ffffff", gain: "#ffffff" },
  bloomTint: "#ffffff", ink: "#121114", camFill: ["#ffffff", 0.45], cast: { rim: ["#ffffff", 0.9], fill: ["#eef2ff", 0.4] },
  split: 0.0, vig: 0.08, lift: "#000000", inkPx: 3.4,
});

// ------------------------------------------------------------------ script (timings read from the reference's karaoke)
const WORDS: [number, string][] = [
  [0.2, "WHAT'S"], [0.6, "YOUR"], [0.8, "NAME"], [1.6, "PRETTY"], [3.2, "WHAT'S"], [3.8, "THAT"], [5.0, "PRETTY"], [5.9, "I"], [6.2, "CAN"],
  [6.4, "BARELY"], [6.8, "HEAR"], [7.0, "YOU"], [7.2, "IS"], [7.3, "THAT"], [7.4, "HOW"], [7.6, "YOU"], [7.8, "TALK"], [8.8, "YEAH"],
  [9.4, "THAT'S"], [9.8, "HOW"], [10.6, "MY"], [10.8, "VOICE"], [11.0, "IS"], [11.2, "YOU"], [11.4, "SOUND"], [11.6, "LIKE"], [11.8, "YOU'RE"],
  [12.0, "SOFT"], [12.2, "SPOKEN"], [13.6, "I"], [13.7, "DON'T"], [13.8, "GIVE"], [14.0, "A"], [14.1, "DAMN"], [14.2, "WHO"], [14.4, "HAD"],
  [14.6, "IT"], [14.8, "I"], [15.0, "KNOW"], [15.2, "I"], [15.4, "DIDN'T"], [15.6, "I"], [16.0, "WANT"], [16.2, "MY"], [16.4, "HOUSE"],
  [16.8, "BACK"], [17.0, "I"], [17.2, "SHOULD"], [17.3, "BE"], [17.4, "THE"], [17.6, "ONLY"], [17.8, "ONE"], [18.2, "IN"], [18.4, "HERE"],
];
const LINES: [number, number][] = [
  [0, 3], [3, 4], [4, 6], [6, 9], [9, 12], [12, 15], [15, 18], [18, 21], [21, 24], [24, 27], [27, 29], [29, 32], [32, 35], [35, 37], [37, 40],
  [40, 43], [43, 46], [46, 49], [49, 52], [52, 54],
];
const HIM: [number, number][] = [[0.15, 1.5], [3.1, 4.9], [5.85, 8.75], [11.15, 13.4]];
const HER: [number, number][] = [[1.5, 3.05], [4.95, 5.85], [8.75, 11.15], [13.5, 19.0]];
const T = { s2: 13.5, s3: 16.3, s4: 17.35, s5: 18.95 };

const cl = (x: number) => Math.min(1, Math.max(0, x));
const sm = (a: number, b: number, t: number) => {
  const u = cl((t - a) / (b - a));
  return u * u * (3 - 2 * u);
};
const mix = (a: V3, b: V3, k: number): V3 => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];
const gate = (t: number, sp: [number, number][]) => sp.some(([a, b]) => t >= a && t < b);
const talk = (t: number, who: "him" | "her") => {
  if (!gate(t, who === "him" ? HIM : HER)) return 0;
  const i = Math.min(MOUTH.length - 1, Math.round(t * MAR_FPS));
  return Math.min(1, MOUTH[i] * 1.15);
};
const blinkAt = (t: number, seed: number) => (t + seed) % 3.6 < 0.11;

// ------------------------------------------------------------------ sets
const Slats: React.FC<{ w: number; h: number; z: number; c: string }> = ({ w, h, z, c }) => (
  <group>
    <M g={boxG(w, h, 0.05)} c={c} p={[0, h / 2, z]} cast={false} />
    {Array.from({ length: Math.floor(w / 0.16) }, (_, i) => (
      <M key={i} g={boxG(0.014, h, 0.012)} c="#a8bcc8" p={[-w / 2 + 0.16 * (i + 0.5), h / 2, z + 0.03]} cast={false} />
    ))}
  </group>
);
const Sofa: React.FC<{ p: V3 }> = ({ p }) => {
  const C = "#ecebe6";
  return (
    <group position={p}>
      <M g={boxG(2.1, 0.3, 0.85)} c={C} tex="fabric" p={[0, 0.22, 0]} />
      {[-0.66, 0, 0.66].map((x) => (
        <group key={x}>
          <M g={boxG(0.64, 0.12, 0.66)} c="#f2f1ec" tex="fabric" p={[x, 0.43, 0.08]} />
          <M g={boxG(0.64, 0.42, 0.18)} c="#f2f1ec" tex="fabric" p={[x, 0.62, -0.3]} r={[-0.12, 0, 0]} />
        </group>
      ))}
      {[-1, 1].map((k) => (
        <M key={k} g={boxG(0.18, 0.56, 0.85)} c={C} tex="fabric" p={[k * 1.13, 0.33, 0]} />
      ))}
      <M g={boxG(2.25, 0.3, 0.16)} c={C} tex="fabric" p={[0, 0.5, -0.36]} />
      {[-1, 1].map((k) => [-1, 1].map((j) => <M key={`${k}${j}`} g={cylG(0.025, 0.02, 0.07, 10)} c="#c8a070" p={[k * 1.1, 0.035, j * 0.35]} />))}
    </group>
  );
};
const Plant: React.FC<{ p: V3; s?: number }> = ({ p, s = 1 }) => (
  <group position={p} scale={s}>
    <M g={cylG(0.09, 0.07, 0.16, 18)} c="#e8e2d8" p={[0, 0.08, 0]} />
    {(
      [
        [0, 0.24, 0, 0.09], [0.07, 0.3, 0.03, 0.07], [-0.07, 0.29, -0.02, 0.075], [0.02, 0.36, -0.04, 0.06], [-0.03, 0.33, 0.06, 0.06],
      ] as [number, number, number, number][]
    ).map(([x, y, z, r], i) => (
      <M key={i} g={sphG(r, 14)} c={i % 2 ? "#4f9a4a" : "#5fae54"} p={[x, y, z]} s={[1, 0.8, 1]} />
    ))}
  </group>
);
const Window: React.FC<{ x: number }> = ({ x }) => (
  <group position={[x, 0, 0]}>
    <M g={boxG(0.06, 2.9, 4)} c="#f6f6f4" p={[0, 1.45, 0]} cast={false} />
    <M g={boxG(0.07, 1.7, 1.0)} c="#ffffff" p={[-0.01, 1.45, 0.4]} e="#eef6ff" ei={0.9} cast={false} />
    <M g={boxG(0.08, 0.05, 1.04)} c="#f4f4f2" p={[-0.02, 1.45, 0.4]} />
    <M g={boxG(0.08, 1.72, 0.05)} c="#f4f4f2" p={[-0.02, 1.45, 0.4]} />
    {/* sheer curtains */}
    {[-0.3, 1.1].map((z) => (
      <M key={z} g={boxG(0.05, 2.7, 0.42)} c="#ffffff" p={[-0.08, 1.4, z]} op={0.78} />
    ))}
  </group>
);
const Floor: React.FC = () => (
  <group>
    <M g={boxG(8, 0.1, 8)} c="#d8b088" tex="planks" ts={0.6} p={[0, -0.05, 0]} cast={false} />
  </group>
);

const LivingRoom: React.FC<{ blanket?: boolean; pillows?: boolean; table?: boolean }> = ({ blanket, pillows, table = true }) => (
  <group>
    <Floor />
    <Slats w={3.2} h={2.9} z={-0.98} c="#bccdd6" />
    <M g={boxG(3, 2.9, 0.05)} c="#f3f3f1" p={[-3.1, 1.45, -0.98]} cast={false} />
    <Window x={1.62} />
    {/* black-framed mirror */}
    <M g={boxG(0.56, 0.56, 0.03)} c="#1c1c20" p={[0, 1.62, -0.93]} />
    <M g={boxG(0.5, 0.5, 0.02)} c="#dfe6ea" p={[0, 1.62, -0.91]} e="#eef4f8" ei={0.25} />
    <Sofa p={[0, 0, -0.5]} />
    {/* knitted rug */}
    <M g={boxG(2.4, 0.02, 1.6)} c="#efe9de" tex="fabric" p={[0, 0.01, 0.55]} cast={false} />
    {table ? (
      <group position={[0.1, 0, 0.72]}>
        <M g={boxG(0.95, 0.02, 0.62)} c="#d8f0f0" p={[0, 0.42, 0]} op={0.35} />
        {[-1, 1].map((k) => [-1, 1].map((j) => <M key={`${k}${j}`} g={boxG(0.025, 0.42, 0.025)} c="#1c1c20" p={[k * 0.44, 0.21, j * 0.28]} />))}
        <Plant p={[0.05, 0.43, 0]} s={0.6} />
      </group>
    ) : null}
    {/* side table + plant */}
    <M g={cylG(0.22, 0.22, 0.03, 24)} c="#c8a070" p={[-1.45, 0.55, -0.6]} />
    <M g={cylG(0.03, 0.03, 0.55, 10)} c="#c8a070" p={[-1.45, 0.27, -0.6]} />
    <Plant p={[-1.45, 0.56, -0.6]} s={0.8} />
    {blanket ? (
      <group position={[-0.38, 0.5, -0.4]}>
        {(
          [
            [0, 0.06, 0.05, 0.32], [0.3, 0.07, 0.02, 0.27], [-0.3, 0.07, 0.04, 0.3], [0.5, 0.05, 0.05, 0.22], [-0.58, 0.06, 0.02, 0.3],
          ] as [number, number, number, number][]
        ).map(([x, y, z, r], i) => (
          <M key={i} g={sphG(r, 22)} c="#f7f6f1" tex="fabric" p={[x, y, z]} s={[1.3, 0.42, 1.0]} />
        ))}
      </group>
    ) : null}
    {pillows ? (
      <group>
        <M g={boxG(0.42, 0.11, 0.42)} c="#e9e1d4" tex="fabric" p={[0.55, 0.06, 0.55]} r={[0, 0.5, 0.15]} />
        <M g={boxG(0.4, 0.1, 0.4)} c="#ece6dc" tex="fabric" p={[0.95, 0.05, 0.35]} r={[0, -0.3, 0.1]} />
      </group>
    ) : null}
  </group>
);

const Frame: React.FC<{ p: V3 }> = ({ p }) => (
  <group position={p}>
    <M g={boxG(0.42, 0.56, 0.03)} c="#b88c5a" />
    <M g={boxG(0.36, 0.5, 0.02)} c="#f4f2ec" p={[0, 0, 0.01]} />
    {[0, 1, 2, 3, 4].map((i) => (
      <M key={i} g={sphG(0.04, 10)} c="#6fa070" p={[(i % 2 ? 1 : -1) * 0.045, -0.15 + i * 0.07, 0.025]} s={[1.4, 0.5, 0.3]} r={[0, 0, (i % 2 ? -1 : 1) * 0.5]} />
    ))}
  </group>
);
const Bedroom: React.FC = () => (
  <group>
    <Floor />
    <M g={boxG(4.5, 2.9, 0.05)} c="#f3f2ef" p={[0, 1.45, -1.6]} cast={false} />
    <M g={boxG(0.05, 2.9, 4)} c="#f0efec" p={[-2.2, 1.45, 0]} cast={false} />
    <Window x={1.7} />
    <Frame p={[-0.55, 1.75, -1.55]} />
    <Frame p={[0.05, 1.75, -1.55]} />
    {/* dark grey upholstered bed with a messy duvet */}
    <group position={[-0.3, 0, -0.65]}>
      <M g={boxG(1.75, 0.9, 0.1)} c="#4a4b50" tex="fabric" p={[0, 0.65, -0.9]} />
      <M g={boxG(1.75, 0.28, 1.95)} c="#4a4b50" tex="fabric" p={[0, 0.22, 0.05]} />
      <M g={boxG(1.68, 0.16, 1.88)} c="#f7f7f4" tex="fabric" p={[0, 0.44, 0.05]} />
      {[-0.5, 0.0, 0.45].map((x, i) => (
        <M key={i} g={boxG(0.5, 0.16, 0.3)} c={i === 1 ? "#e8e0d4" : "#f8f8f6"} tex="fabric" p={[x, 0.6, -0.68]} r={[-0.4, 0.1 * (i - 1), 0.05]} />
      ))}
      {(
        [
          [0, 0.55, 0.1, 0.42], [0.4, 0.58, 0.45, 0.36], [-0.4, 0.56, 0.4, 0.35], [0.2, 0.6, -0.25, 0.32], [0.65, 0.5, 0.75, 0.28],
        ] as [number, number, number, number][]
      ).map(([x, y, z, r], i) => (
        <M key={i} g={sphG(r, 22)} c="#e9e0d2" tex="fabric" p={[x, y, z]} s={[1.3, 0.28, 1.1]} />
      ))}
      {[-1, 1].map((k) => [-1, 1].map((j) => <M key={`${k}${j}`} g={boxG(0.05, 0.1, 0.05)} c="#1c1c20" p={[k * 0.82, 0.05, j * 0.92]} />))}
    </group>
    <Plant p={[0.9, 0, -1.3]} s={1.6} />
    <Plant p={[1.45, 0, 0.9]} s={2.0} />
    {/* clothes on the floor */}
    <group position={[-0.55, 0.012, 1.15]} rotation={[0, 0.35, 0]}>
      <M g={boxG(0.42, 0.015, 0.38)} c="#a9abb0" tex="fabric" />
      {[-1, 1].map((k) => (
        <M key={k} g={boxG(0.16, 0.014, 0.14)} c="#a9abb0" tex="fabric" p={[k * 0.27, 0, -0.12]} r={[0, k * 0.5, 0]} />
      ))}
    </group>
    <group position={[0.25, 0.012, 1.35]} rotation={[0, -0.25, 0]}>
      <M g={boxG(0.38, 0.016, 0.2)} c="#8a96a8" tex="fabric" p={[0, 0, -0.2]} />
      {[-1, 1].map((k) => (
        <M key={k} g={boxG(0.16, 0.015, 0.62)} c="#8a96a8" tex="fabric" p={[k * 0.1, 0, 0.18]} r={[0, k * 0.08, 0]} />
      ))}
    </group>
  </group>
);

// ------------------------------------------------------------------ characters
type Who = GuyProps & { pos: V3; rot: V3 };
const SIT_FEET = (k = 1): [V3, V3] => [
  [-0.12 * k, 0.04, 0.56],
  [0.12 * k, 0.04, 0.56],
];

const actS1 = (t: number): { her: Who; him: Who } => {
  const oh = talk(t, "him");
  const oe = talk(t, "her");
  const herTalk = gate(t, HER);
  const curious = (t >= 3.1 && t < 4.9) || (t >= 5.85 && t < 8.75);
  const charm = t >= 12.6;
  const shyLook: [number, number] = herTalk || Math.floor(t * 0.7) % 2 ? [0.7, 0.1] : [0.2, 0.5];
  const her: Who = {
    pos: [-0.27, 0, -0.42],
    rot: [0, 0.22, 0],
    hip: [0, 0.5, 0],
    neck: [0.02, 0.92, 0.04],
    feet: SIT_FEET(0.8),
    headRot: [0.12 + 0.04 * Math.sin(t * 1.4), 0.25 + 0.08 * Math.sin(t * 0.8), -0.16 + 0.05 * Math.sin(t * 1.3)],
    handL: [-0.03, 0.74, 0.2],
    handR: [0.05, 0.77, 0.21],
    poleL: [-0.3, -1, 0.4],
    poleR: [0.3, -1, 0.4],
    eyes: "open",
    mouth: "smile",
    open: 0,
    look: "refwoman",
    hat: "bun",
    ref: { eyes: "worried", mouth: oe > 0 ? "talk" : charm ? "small" : "small", o: oe, look: shyLook, lashes: true, blink: blinkAt(t, 0.7), blush: charm || t < 3.1 },
  };
  const lean = gate(t, HIM) ? 1 : 0.4;
  const him: Who = {
    pos: [0.27, 0, -0.42],
    rot: [0, -0.22, 0],
    hip: [0, 0.5, 0],
    neck: [-0.05 * lean, 0.93, 0.04 + 0.03 * lean],
    feet: SIT_FEET(1.1),
    headRot: [0.06 + 0.05 * Math.sin(t * 1.7), -0.3 - 0.06 * lean, 0.12 + 0.05 * Math.sin(t * 1.1)],
    handL: [-0.6, 0.9, -0.08],
    handR: [0.2, 0.58, 0.34],
    poleL: [0, 1, -0.4],
    poleR: [1, -0.6, -0.2],
    eyes: "open",
    mouth: "smile",
    open: 0,
    look: "refman",
    hat: "baseball",
    ref: {
      eyes: charm ? "happy" : "calm",
      brows: curious ? "worried" : "happy",
      mouth: oh > 0 ? "talk" : charm ? "grin" : "smile",
      o: oh,
      look: [-0.8, 0.1],
      blink: blinkAt(t, 2.1),
    },
  };
  return { her, him };
};

const actS2 = (t: number): Who => {
  const lt = t - T.s2;
  const o = talk(t, "her");
  const stomp = Math.abs(Math.sin(t * 6.5)) * 0.04;
  const arm = Math.sin(t * 7);
  const fists = t >= 14.8 && t < 15.6;
  return {
    pos: [0.05, 0, 0.45],
    rot: [0, -0.1, 0],
    hip: [0, 0.8 - stomp * 0.4, 0],
    neck: [0.03 * Math.sin(t * 8), 1.22 - stomp * 0.4, 0.06],
    feet: [
      [-0.13, 0.04, 0.03],
      [0.13, 0.04 + stomp, 0.05],
    ],
    headRot: [0.1 + 0.12 * o, -0.15 + 0.1 * Math.sin(t * 5), -0.1 + 0.08 * Math.sin(t * 9)],
    handL: fists ? [-0.22, 1.55, 0.12] : [-0.17, 0.82, -0.02],
    handR: fists ? [0.22, 1.55, 0.12] : [0.5, 1.2 + 0.08 * arm, 0.25],
    poleL: fists ? [-1, 0, -0.3] : [-1, 0.3, -0.6],
    poleR: [1, -0.2, -0.3],
    eyes: "open",
    mouth: "smile",
    open: 0,
    squash: 0.05 * o * Math.sin(lt * 20),
    look: "refwoman",
    hat: "bun",
    ref: { eyes: "angry", mouth: o > 0.12 ? "shout" : "talk", o, look: [0.2, 0.2], lashes: true },
  };
};

// S3 he sleeps on the sofa (lying along +x, head on the right arm rest); S4 sits up in horror; S5 jumps up, flails, trips
const actS3 = (t: number): Who => {
  const b = 0.01 * Math.sin(t * 3.2);
  return {
    pos: [-0.85, 0.52, -0.4],
    rot: [0, 0, -Math.PI / 2 + 0.1],
    hip: [0, 0.8, 0],
    neck: [0, 1.22 + b, 0.02],
    feet: [
      [-0.1, 0.06, 0.04],
      [0.1, 0.06, 0.04],
    ],
    headRot: [0.0, 0.2, 0.55],
    handL: [0.04, 0.8, 0.2],
    handR: [0.06, 0.92, 0.2],
    poleL: [1, 0, 0.3],
    poleR: [1, 0, 0.3],
    eyes: "open",
    mouth: "smile",
    open: 0,
    look: "refman",
    hat: "baseball",
    ref: { eyes: "sleep", brows: "happy", mouth: "smile" },
  };
};
const actS4 = (t: number): Who => {
  const lt = t - T.s4;
  const tr = 0.012 * Math.sin(lt * 61);
  return {
    pos: [0.15, 0, -0.42],
    rot: [0, 0, 0],
    hip: [0, 0.5, 0],
    neck: [tr, 0.93, 0.05],
    feet: SIT_FEET(1),
    headRot: [-0.05, 0.05 * Math.sin(lt * 7), 0.1 + 0.03 * Math.sin(lt * 17)],
    handL: [-0.3, 0.78, 0.2],
    handR: [0.3, 0.78, 0.2],
    eyes: "open",
    mouth: "smile",
    open: 0,
    look: "refman",
    hat: "baseball",
    ref: { eyes: "shock", mouth: "scream", o: 1, look: [0.15 * Math.sin(lt * 5), 0] },
  };
};
const actS5 = (t: number): Who => {
  const lt = t - T.s5;
  const up = sm(0, 0.3, lt);
  const hop = 0.12 * Math.abs(Math.sin(lt * 9)) * up * (1 - sm(1.5, 1.7, lt));
  const fl = Math.sin(lt * 14);
  const trip = sm(1.6, 2.15, lt);
  return {
    pos: [0.1 + 0.06 * Math.sin(lt * 3), hop, 0.25],
    rot: [0, 0.3 * Math.sin(lt * 4) * (1 - trip), 0.75 * trip],
    hip: [0, 0.5 + 0.25 * up, 0],
    neck: [0.03 * fl, 0.93 + 0.27 * up, 0.04],
    feet: up < 0.5 ? SIT_FEET(1) : [
      [-0.2, 0.04, 0.08 + 0.05 * fl],
      [0.2, 0.04 + 0.05 * Math.max(0, fl), 0.05],
    ],
    headRot: [-0.1, 0.4 * Math.sin(lt * 6), 0.2 * Math.sin(lt * 7)],
    handL: [-0.45 - 0.08 * fl, 1.3 + 0.2 * fl, 0.15],
    handR: [0.45 + 0.08 * fl, 1.3 - 0.2 * fl, 0.15],
    poleL: [-1, 0, -0.4],
    poleR: [1, 0, -0.4],
    eyes: "open",
    mouth: "smile",
    open: 0,
    look: "refman",
    hat: "baseball",
    hatOff: [0.05 * trip, 0.25 * trip, 0],
    ref: { eyes: "shock", mouth: "scream", o: 1, look: [Math.sin(lt * 6), 0] },
  };
};

// ------------------------------------------------------------------ cameras
type Shot = [number, Cam, Cam];
const SHOTS: Shot[] = [
  [0, { pos: [0, 1.05, 3.0], look: [0, 0.82, -0.4], fov: 36 }, { pos: [0, 1.03, 2.7], look: [0, 0.84, -0.4], fov: 36 }],
  [6.4, { pos: [0.05, 1.0, 2.3], look: [0, 0.9, -0.4], fov: 34 }, { pos: [0.05, 1.0, 2.15], look: [0, 0.9, -0.4], fov: 34 }],
  [9.4, { pos: [-0.75, 1.08, 1.95], look: [-0.15, 0.9, -0.4], fov: 34 }, { pos: [-0.72, 1.08, 1.82], look: [-0.15, 0.9, -0.4], fov: 34 }],
  [11.4, { pos: [0.75, 1.08, 1.95], look: [0.15, 0.9, -0.4], fov: 34 }, { pos: [0.72, 1.08, 1.82], look: [0.15, 0.9, -0.4], fov: 34 }],
  [12.6, { pos: [0.05, 1.02, 2.5], look: [0, 0.88, -0.4], fov: 34 }, { pos: [0.05, 1.02, 2.35], look: [0, 0.88, -0.4], fov: 34 }],
  [T.s2, { pos: [0.25, 1.3, 3.3], look: [0.0, 1.0, 0.2], fov: 40 }, { pos: [0.22, 1.3, 3.0], look: [0.0, 1.02, 0.2], fov: 40 }],
  [14.8, { pos: [0.1, 1.38, 2.2], look: [0.05, 1.22, 0.45], fov: 38 }, { pos: [0.1, 1.38, 2.05], look: [0.05, 1.22, 0.45], fov: 38 }],
  [T.s3, { pos: [0.2, 1.15, 2.0], look: [0.15, 0.66, -0.4], fov: 42 }, { pos: [0.25, 1.12, 1.8], look: [0.2, 0.68, -0.4], fov: 42 }],
  [T.s4, { pos: [0.2, 1.0, 0.42], look: [0.15, 1.02, -0.4], fov: 44 }, { pos: [0.2, 1.0, 0.34], look: [0.15, 1.02, -0.4], fov: 44 }],
  [T.s5, { pos: [0.0, 1.1, 3.6], look: [-0.1, 0.75, 0], fov: 42 }, { pos: [-0.1, 1.1, 3.4], look: [-0.35, 0.62, 0], fov: 42 }],
  [99, { pos: [0, 0, 0], look: [0, 0, -1], fov: 40 }, { pos: [0, 0, 0], look: [0, 0, -1], fov: 40 }],
];
const camAt = (t: number): Cam => {
  let i = 0;
  while (t >= SHOTS[i + 1][0]) i++;
  const [a, A, B] = SHOTS[i];
  const b = Math.min(SHOTS[i + 1][0], 21.7);
  const u = sm(a, b, t);
  const c: Cam = { pos: mix(A.pos, B.pos, u), look: mix(A.look, B.look, u), fov: A.fov };
  // shake: when she shouts, and when he panics
  const k = t >= T.s2 && t < T.s3 ? 0.012 * talk(t, "her") : t >= T.s4 && t < T.s5 ? 0.006 : 0;
  return { ...c, pos: [c.pos[0] + k * Math.sin(t * 53), c.pos[1] + k * Math.sin(t * 41), c.pos[2]] };
};

// ------------------------------------------------------------------ overlay
const TopLabel: React.FC<{ text: string }> = ({ text }) => (
  <div style={{ position: "absolute", top: 120, left: 0, right: 0, display: "flex", justifyContent: "center" }}>
    <div style={{ background: "rgba(10,10,10,0.92)", color: "#fff", fontFamily: "Inter, sans-serif", fontWeight: 500, fontSize: 56, padding: "10px 30px", borderRadius: 16, letterSpacing: 1 }}>{text}</div>
  </div>
);
const Caption: React.FC<{ t: number }> = ({ t }) => {
  if (t >= 19.0) return null;
  let li = -1;
  for (let i = 0; i < LINES.length; i++) if (t >= WORDS[LINES[i][0]][0]) li = i;
  if (li < 0) return null;
  const [a, b] = LINES[li];
  let cur = a;
  for (let j = a; j < b; j++) if (t >= WORDS[j][0]) cur = j;
  return (
    <div style={{ position: "absolute", top: 1500, left: 0, right: 0, textAlign: "center", fontFamily: "Anton, sans-serif", fontSize: 96, letterSpacing: 1 }}>
      {WORDS.slice(a, b).map(([, w], j) => (
        <span key={j} style={{ color: a + j === cur ? "#ff6a12" : "#ffffff", WebkitTextStroke: "14px #000", paintOrder: "stroke fill", margin: "0 12px" }}>
          {w}
        </span>
      ))}
    </div>
  );
};

const Guy: React.FC<{ g: Who }> = ({ g }) => (
  <group position={g.pos} rotation={new THREE.Euler(...g.rot, "YXZ")}>
    <BallGuy {...g} />
  </group>
);

export const PovMarriage: React.FC = () => {
  const fonts = useFonts();
  const f = useCurrentFrame();
  if (!fonts) return <AbsoluteFill style={{ background: "#eef2f6" }} />;
  const t = f / MAR_FPS;
  const cam = camAt(t);
  let scene: React.ReactNode;
  let focus: V3 = [0, 1, -0.4];
  if (t < T.s2) {
    const { her, him } = actS1(t);
    scene = (
      <>
        <LivingRoom />
        <Guy g={her} />
        <Guy g={him} />
      </>
    );
    focus = t >= 9.4 && t < 11.4 ? [-0.27, 1.0, -0.4] : t >= 11.4 && t < 12.6 ? [0.27, 1.0, -0.4] : [0, 1.0, -0.4];
  } else if (t < T.s3) {
    scene = (
      <>
        <Bedroom />
        <Guy g={actS2(t)} />
      </>
    );
    focus = [0.05, 1.3, 0.45];
  } else if (t < T.s4) {
    scene = (
      <>
        <LivingRoom blanket pillows table={false} />
        <Guy g={actS3(t)} />
      </>
    );
    focus = [0.3, 0.65, -0.4];
  } else if (t < T.s5) {
    scene = (
      <>
        <LivingRoom pillows table={false} />
        <Guy g={actS4(t)} />
      </>
    );
    focus = [0.15, 1.04, -0.38];
  } else {
    scene = (
      <>
        <LivingRoom pillows table={false} />
        <Guy g={actS5(t)} />
      </>
    );
    focus = [0.1, 1.0, 0.25];
  }
  return (
    <AbsoluteFill style={{ background: "#eef2f6" }}>
      <View mood={SOFT} cam={cam} t={t} focus={focus} blur={0.5}>
        {scene}
      </View>
      <TopLabel text={t < T.s2 ? "BEFORE MARRIAGE VS..." : "AFTER MARRIAGE"} />
      <Caption t={t} />
    </AbsoluteFill>
  );
};
