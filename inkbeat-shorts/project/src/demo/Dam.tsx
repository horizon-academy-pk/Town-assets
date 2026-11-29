// "How do you stop a river?": a dam explainer in the try-fail-REWIND format. River flows +x in a cutaway channel
// (z -3..3, near side open toward the lens). Brick wall bursts -> rewind -> triangle gravity dam poured in layers ->
// heat cracks -> rewind -> small blocks with cooling pipes -> gates, turbine, power line, city lights at dusk.
// Every frame is a pure function of the frame number.
import React from "react";
import * as THREE from "three";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { Character3D, headOf } from "../inkbeat/char/Character3D";
import { CLOTH, HAIR, SKIN } from "../inkbeat/char/family";
import type { CharacterSpec } from "../inkbeat/char/Character3D";
import { Captions, makeChunks } from "../inkbeat/core/captions";
import type { Word } from "../inkbeat/core/captions";
import { CastLight } from "../inkbeat/core/castLight";
import { subFrame, useFonts } from "../inkbeat/core/frame";
import { boxG, coneG, coreMat, cylG, Label, M, Smoke, sphG, torG } from "../inkbeat/core/kit";
import { LiquidPour } from "../inkbeat/core/liquid";
import { moodOf } from "../inkbeat/core/moods";
import { aim, poseAt, withShake } from "../inkbeat/core/rig";
import type { Beat, BeatPrm, Cam } from "../inkbeat/core/rig";
import { View } from "../inkbeat/core/View";
import type { V3 } from "../inkbeat/types";
import WJ from "./dam.json";

const WORDS = WJ.words as Word[];
const LINES = WJ.lines as [string, number, number][];
const L = (i: number) => LINES[i][1];
const LE = (i: number) => LINES[i][2];
const norm = (s: string) => s.replace(/[^a-z]/g, "");
const W = (w: string, k = 1) => WORDS.filter((x) => norm(x[0]) === w)[k - 1][1];
export const DAM_END = WORDS[WORDS.length - 1][2] + 1.0;
export const DAM_FRAMES = Math.ceil(DAM_END * 30);
const CHUNKS = makeChunks(WORDS, DAM_END);

const MAX: CharacterSpec = {
  height: 1.74,
  build: { torso: "block", torsoWidth: 1.04 },
  look: {
    skin: SKIN.medium,
    outfit: "vest",
    colors: { top: "#f07a1e", inner: CLOTH.cream, bottom: CLOTH.denim, shoes: CLOTH.chestnut, accent: "#f4f0d0" },
    hair: "swoop",
    hairColor: HAIR.espresso,
    hat: "cap",
    hatColor: "#e09a00",
    face: { nose: "hook", blush: 0.25, brow: 1.15 },
    seed: 11,
  },
};

const sm = (a: number, b: number, t: number) => {
  const u = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return u * u * (3 - 2 * u);
};
const cl = (x: number) => Math.min(1, Math.max(0, x));
const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
const mixHex = (a: string, b: string, u: number) => "#" + new THREE.Color(a).lerp(new THREE.Color(b), Math.round(u * 8) / 8).getHexString();

// ---- timeline
const T_CRACK = W("cracked");
const T_BOOM = W("boom");
const REW1 = L(6) - 0.12;
const T_SECRET = L(7);
const T_THICK = W("thick");
const T_TRI = W("triangle");
const T_POUR = W("poured");
const T_POUR_END = LE(10) + 0.3;
const T_WEIGHT = W("weight");
const T_GRAV = W("gravity");
const T_PROB = L(14);
const T_HOT = W("hot");
const T_CRACKS = W("cracks");
const REW2 = L(18) - 0.12;
const T_BLOCKS = W("blocks");
const T_PIPES = W("pipes");
const T_BL_END = LE(21);
const T_GATES = W("gates");
const T_TURB = W("turbines");
const T_ELEC = W("electricity");
const T_LIT = W("lit");
const T_DARE = W("dare");
const REW_LEN = 0.85;
const inRew = (t: number) => (t >= REW1 && t < REW1 + REW_LEN) || (t >= REW2 && t < REW2 + REW_LEN);
const phase = (t: number) => (t < REW1 + 0.12 ? 0 : t < REW2 + 0.12 ? 1 : 2);

// ---- dam geometry: vertical upstream face at x = 0, base B, crest TT, height H, spanning z -3.2..3
const H = 3.0;
const B = 2.6;
const TT = 0.45;
const Z0 = -3.2;
const Z1 = 3.0;
const wAt = (y: number) => B - ((B - TT) * y) / H;
const gcache = new Map<string, THREE.BufferGeometry>();
const cellGeo = (xa: number, xb: number, ya: number, yb: number, z0 = Z0, z1 = Z1) => {
  const key = `${xa}|${xb}|${ya}|${yb}|${z0}|${z1}`;
  let g = gcache.get(key);
  if (g) return g;
  // clip the rectangle against x <= wAt(y) (Sutherland-Hodgman, one edge)
  const pts: [number, number][] = [[xa, ya], [xb, ya], [xb, yb], [xa, yb]];
  const inside = (p: [number, number]) => p[0] <= wAt(p[1]) + 1e-6;
  const cross = (p: [number, number], q: [number, number]): [number, number] => {
    // solve x(s) = wAt(y(s))
    const fp = p[0] - wAt(p[1]);
    const fq = q[0] - wAt(q[1]);
    const s = fp / (fp - fq);
    return [p[0] + (q[0] - p[0]) * s, p[1] + (q[1] - p[1]) * s];
  };
  const out: [number, number][] = [];
  for (let i = 0; i < 4; i++) {
    const p = pts[i];
    const q = pts[(i + 1) % 4];
    if (inside(p)) {
      out.push(p);
      if (!inside(q)) out.push(cross(p, q));
    } else if (inside(q)) out.push(cross(p, q));
  }
  const sh = new THREE.Shape(out.map(([x, y]) => new THREE.Vector2(x, y)));
  g = new THREE.ExtrudeGeometry(sh, { depth: z1 - z0, bevelEnabled: false });
  g.translate(0, 0, z0);
  gcache.set(key, g);
  return g;
};
const LAYERS = 8;
const COLS = 4;
const ROWS = 5;

// ---- world
const Tree: React.FC<{ p: V3; s?: number; c?: string }> = ({ p, s = 1, c = "#3f8a4a" }) => (
  <group position={p} scale={s}>
    <M g={cylG(0.08, 0.11, 0.7, 8)} c="#6a4a32" tex="wood" p={[0, 0.35, 0]} />
    <M g={coneG(0.55, 1.2, 10)} c={c} p={[0, 1.1, 0]} />
    <M g={coneG(0.42, 0.9, 10)} c={c} p={[0, 1.6, 0]} />
  </group>
);
const TREES: [number, number, number, number][] = Array.from({ length: 26 }, (_, i) => {
  const h = (n: number) => {
    const x = Math.sin(n * 91.3 + 17.1) * 43758.5;
    return x - Math.floor(x);
  };
  return [-16 + i * 1.3 + h(i) * 0.6, -4.2 - h(i + 40) * 3.5, 0.8 + h(i + 80) * 0.6, h(i + 7)];
});

const City: React.FC<{ lit: number }> = ({ lit }) => (
  <group position={[12.5, 0, -1.6]}>
    {[[-2, 3.2, 1.2], [-0.6, 4.6, 1.1], [0.8, 2.6, 1.3], [2.2, 5.4, 1.0], [3.6, 3.4, 1.2], [5.0, 4.0, 1.1]].map(([x, h, w], i) => (
      <group key={i} position={[x, 0, (i % 2) * 0.8]}>
        <M g={boxG(w, h, 1.1)} c={["#8a92a8", "#a88a7a", "#7a8aa0", "#9a9aa8", "#a8987a", "#8090a0"][i]} tex="plaster" p={[0, h / 2, 0]} />
        {Array.from({ length: Math.floor(h / 0.7) }, (_, r) =>
          [-0.25, 0.25].map((dx) => (
            <mesh key={`${r}${dx}`} geometry={boxG(0.22, 0.3, 0.02)} material={coreMat(lit > 0.5 && (r + i + (dx > 0 ? 1 : 0)) % 3 !== 0 ? "#ffd27a" : "#3a4660", lit > 0.5 ? 1.1 : 0.7)} position={[dx * w * 1.4, 0.55 + r * 0.7, 0.57]} />
          )),
        )}
      </group>
    ))}
  </group>
);

const Pylon: React.FC<{ p: V3 }> = ({ p }) => (
  <group position={p}>
    <M g={cylG(0.05, 0.08, 3.2, 8)} c="#5a6068" tex="metal" p={[0, 1.6, 0]} />
    <M g={boxG(1.0, 0.07, 0.07)} c="#5a6068" p={[0, 3.0, 0]} />
  </group>
);
const PYL: V3[] = [[4.4, 0, -1.6], [7.0, 0, -2.2], [9.6, 0, -2.4]];

const Arrow: React.FC<{ p: V3; len: number; r?: V3; c: string }> = ({ p, len, r, c }) => (
  <group position={p} rotation={r}>
    <M g={cylG(0.045, 0.045, len, 10)} c={c} p={[0, len / 2, 0]} cast={false} />
    <M g={coneG(0.13, 0.26, 12)} c={c} p={[0, len + 0.13, 0]} cast={false} />
  </group>
);

const Turbine: React.FC<{ p: V3; t: number; spin: number }> = ({ p, t, spin }) => (
  <group position={p}>
    {/* powerhouse: a cutaway shed, the wheel visible on its open near side */}
    <M g={boxG(1.6, 1.5, 1.4)} c="#c8bca8" tex="plaster" p={[0, 0.75, -0.9]} />
    <M g={boxG(1.8, 0.12, 1.6)} c="#7a4a3a" tex="roofTiles" p={[0, 1.56, -0.9]} />
    <group position={[0, 0.85, -0.12]} rotation={[0, 0, -spin]}>
      <M g={torG(0.42, 0.05)} c="#d8a43a" tex="metal" />
      {Array.from({ length: 8 }, (_, i) => (
        <M key={i} g={boxG(0.08, 0.4, 0.12)} c="#3a4a5a" tex="metal" p={[0.22 * Math.cos((i * Math.PI) / 4), 0.22 * Math.sin((i * Math.PI) / 4), 0]} r={[0, 0, (i * Math.PI) / 4 + Math.PI / 2]} />
      ))}
      <M g={cylG(0.08, 0.08, 0.2, 12)} c="#2a3038" p={[0, 0, 0]} r={[Math.PI / 2, 0, 0]} />
    </group>
    <Label text="TURBINE" p={[0, 1.85, -0.18]} w={1.2} h={0.3} fg="#1a1416" bg="#f4ead6" />
    <M g={cylG(0.025, 0.025, 0.3, 6)} c="#4a4a52" p={[0, 1.62, -0.2]} />
    {void t}
  </group>
);

// ---- marks
const MAX_P0: V3 = [1.5, 0, 2.0];
const MAX_P: V3 = [3.2, 0, 2.3];
const MAXH0 = headOf(MAX_P0, MAX.height, MAX.build);
const MAXH = headOf(MAX_P, MAX.height, MAX.build);
const DAMC: V3 = [1.2, 1.4, 0.8];

// ---- setups (all from the open +z side, like a cutaway diagram)
const S_OPEN = aim([-3.0, 2.8, 9.8], [0.4, 1.3, 0], 54, 0.45);
const S_WALL = aim([1.4, 1.8, 8.0], [0.8, 1.3, 0.6], 54, 0.45);
const S_MAX0 = aim([3.0, 1.6, 6.0], MAXH0, 46, 0.4);
const S_BOOM = aim([3.6, 2.6, 9.6], [2.2, 1.0, 0.5], 56, 0.45);
const S_PRESS = aim([-0.8, 1.6, 7.4], [-0.5, 1.3, 1.5], 52, 0.45);
const S_SIDE = aim([2.0, 1.9, 9.8], [1.8, 1.5, 0.8], 54, 0.45);
const S_POUR = aim([3.8, 3.6, 8.4], [1.3, 1.4, 0.5], 54, 0.45);
const S_LOW = aim([3.0, 0.8, 7.4], [1.4, 1.8, 0.5], 54, 0.42);
const S_MAX = aim([4.2, 1.6, 5.4], MAXH, 46, 0.42);
const S_HEAT = aim([2.0, 1.7, 7.0], [1.4, 1.4, 1.5], 50, 0.45);
const S_BLOCK = aim([1.6, 2.0, 9.2], [1.7, 1.4, 0.8], 54, 0.45);
const S_GATE = aim([5.6, 1.9, 7.0], [3.6, 0.9, 0.2], 52, 0.45);
const S_LINE = aim([3.0, 2.4, 7.0], [7.5, 2.4, -2.0], 54, 0.45);
const S_CITY = aim([4.6, 2.8, 9.5], [13.5, 2.6, -1.2], 52, 0.42);
const S_END = aim([4.8, 2.6, 9.4], [2.0, 1.8, 0.6], 56, 0.45);

const B_: [Beat, BeatPrm?][] = [
  [{ t: W("river") - 0.1, move: "PUSH", dur: 0.6 }, { frac: 0.1 }],
  [{ t: W("millions") - 0.2, move: "DOLLY_R", dur: 0.8 }, { side: 1.2 }],
  [{ t: W("pushing") - 0.1, move: "PULL", dur: 0.6 }, { frac: -0.08 }],
  [{ t: L(2) - 0.25, move: "TO", dur: 0.7 }, { to: S_MAX0 }],
  [{ t: W("brick"), move: "PULL", dur: 0.5 }, { frac: -0.12 }],
  [{ t: L(3) - 0.25, move: "TO", dur: 0.6 }, { to: S_WALL }],
  [{ t: W("pushed") - 0.15, move: "ORBIT_L", dur: 0.6 }, { deg: 8 }],
  [{ t: T_CRACK, move: "PUNCH", dur: 0.2 }, { frac: 0.08 }],
  [{ t: T_BOOM - 0.25, move: "TO", dur: 0.4 }, { to: S_BOOM }],
  [{ t: T_BOOM + 0.05, move: "SHAKE", dur: 0.5 }],
  [{ t: L(5) - 0.2, move: "TO", dur: 0.6 }, { to: aim([4.8, 1.4, 5.4], [3.7, 0.9, 2.2], 46, 0.42) }],
  [{ t: W("swim"), move: "PUNCH", dur: 0.2 }, { frac: 0.08 }],
  [{ t: REW1, move: "TO", dur: 0.6 }, { to: S_PRESS }],
  [{ t: W("secret"), move: "PUSH", dur: 0.5 }, { frac: 0.08 }],
  [{ t: W("hardest") - 0.1, move: "CRANE_DOWN", dur: 0.6 }, { up: 0.4 }],
  [{ t: W("bottom") - 0.1, move: "PUNCH", dur: 0.2 }, { frac: 0.08 }],
  [{ t: L(8) - 0.25, move: "TO", dur: 0.7 }, { to: S_SIDE }],
  [{ t: T_THICK, move: "PUSH", dur: 0.5 }, { frac: 0.08 }],
  [{ t: W("thin") - 0.1, move: "CRANE_UP", dur: 0.6 }, { up: 0.4 }],
  [{ t: T_TRI - 0.1, move: "PUNCH", dur: 0.2 }, { frac: 0.08 }],
  [{ t: L(10) - 0.25, move: "TO", dur: 0.7 }, { to: S_POUR }],
  [{ t: W("tons"), move: "ORBIT_R", dur: 0.8 }, { deg: 10 }],
  [{ t: L(11) - 0.25, move: "TO", dur: 0.7 }, { to: S_LOW }],
  [{ t: T_WEIGHT, move: "PUSH", dur: 0.5 }, { frac: 0.08 }],
  [{ t: W("glue") - 0.1, move: "ORBIT_L", dur: 0.6 }, { deg: 7 }],
  [{ t: W("magic") - 0.1, move: "ORBIT_R", dur: 0.6 }, { deg: 7 }],
  [{ t: W("weight", 2) - 0.1, move: "PUNCH", dur: 0.2 }, { frac: 0.08 }],
  [{ t: L(13) - 0.25, move: "TO", dur: 0.7 }, { to: S_SIDE }],
  [{ t: T_GRAV, move: "PUSH", dur: 0.6 }, { frac: 0.1 }],
  [{ t: T_PROB - 0.2, move: "TO", dur: 0.6 }, { to: S_MAX }],
  [{ t: W("problem"), move: "PUNCH", dur: 0.2 }, { frac: 0.06 }],
  [{ t: L(15) - 0.25, move: "TO", dur: 0.7 }, { to: S_HEAT }],
  [{ t: T_HOT, move: "PUSH", dur: 0.5 }, { frac: 0.08 }],
  [{ t: W("oven") - 0.1, move: "ORBIT_L", dur: 0.7 }, { deg: 8 }],
  [{ t: W("traps") - 0.1, move: "PULL", dur: 0.6 }, { frac: -0.08 }],
  [{ t: T_CRACKS, move: "PUNCH", dur: 0.2 }, { frac: 0.1 }],
  [{ t: T_CRACKS + 0.05, move: "SHAKE", dur: 0.4 }],
  [{ t: REW2, move: "TO", dur: 0.6 }, { to: S_BLOCK }],
  [{ t: T_BLOCKS, move: "PUSH", dur: 0.5 }, { frac: 0.08 }],
  [{ t: T_PIPES - 0.1, move: "PUSH", dur: 0.6 }, { frac: 0.1 }],
  [{ t: W("cool") - 0.1, move: "ORBIT_R", dur: 0.6 }, { deg: 7 }],
  [{ t: L(21) - 0.25, move: "TO", dur: 0.8 }, { to: S_POUR }],
  [{ t: W("layer") - 0.1, move: "CRANE_UP", dur: 0.6 }, { up: 0.3 }],
  [{ t: W("years") - 0.1, move: "PULL", dur: 0.6 }, { frac: -0.1 }],
  [{ t: L(22) - 0.25, move: "TO", dur: 0.7 }, { to: S_GATE }],
  [{ t: W("rushing") - 0.1, move: "DOLLY_R", dur: 0.7 }, { side: 0.5 }],
  [{ t: T_TURB - 0.1, move: "PUSH", dur: 0.6 }, { frac: 0.12 }],
  [{ t: L(24) - 0.25, move: "TO", dur: 0.8 }, { to: S_LINE }],
  [{ t: T_ELEC, move: "PUSH", dur: 0.5 }, { frac: 0.08 }],
  [{ t: L(25) - 0.25, move: "TO", dur: 0.8 }, { to: S_CITY }],
  [{ t: T_LIT, move: "PUNCH", dur: 0.25 }, { frac: 0.1 }],
  [{ t: L(26) - 0.25, move: "TO", dur: 0.8 }, { to: S_END }],
  [{ t: T_DARE, move: "PUSH", dur: 0.7 }, { frac: 0.08 }],
];
const BEATS = B_.map((b) => b[0]);
const PRMS = B_.map((b) => b[1]);

// brick wall shards: 4 x 6 bricks, each with its own tumble
const SHARDS = Array.from({ length: 24 }, (_, i) => {
  const zi = i % 4;
  const yi = Math.floor(i / 4);
  const h = (n: number) => {
    const x = Math.sin((i + 1) * n * 12.9898) * 43758.5;
    return x - Math.floor(x);
  };
  return { z: -2.4 + zi * 1.6, y: 0.25 + yi * 0.5, vx: 3 + h(3) * 4, vy: 1 + h(5) * 3, vz: (h(7) - 0.5) * 2, spin: (h(9) - 0.5) * 12 };
});

export const Dam: React.FC<{ sub?: boolean }> = ({ sub = false }) => {
  const ready = useFonts();
  const g = useCurrentFrame();
  if (!ready) return <AbsoluteFill style={{ background: "#0e1418" }} />;
  const { n, fp } = sub ? subFrame(g) : { n: g, fp: g };
  const t = fp / 30;
  const p = poseAt(S_OPEN, BEATS, 0, t, PRMS);
  const cam = withShake(p, p.shake) as Cam;
  const ph = phase(t);
  const rw = inRew(t);
  const dusk = sm(T_LIT - 0.15, T_LIT + 0.25, t);
  const m = moodOf(rw ? "rewind" : t >= T_LIT ? "dusk" : "day");
  const flash = [REW1, REW1 + REW_LEN, REW2, REW2 + REW_LEN, T_LIT].reduce((a, x) => a + Math.max(0, 1 - Math.abs(t - x) / 0.12), 0);

  // ---- phase 0: brick wall bursts
  const burst = ph === 0 ? sm(T_BOOM - 0.05, T_BOOM + 1.2, t) : 0;
  const tb = Math.max(0, t - T_BOOM);
  const upLevel = ph === 0 ? lerp(2.5, 0.55, burst) : 2.5;
  const downLevel = ph === 0 ? lerp(0, 0.55, burst) : 0;
  const cracked = ph === 0 && t > T_CRACK;
  const wallOn = ph === 0 ? t < T_BOOM : true;

  // ---- phase 1: triangle dam
  const p1 = ph === 1;
  const press = p1 ? sm(T_SECRET + 0.6, T_SECRET + 1.4, t) : 0;
  const form = p1 ? sm(T_THICK - 0.3, T_THICK + 0.5, t) : 0;
  const pour = p1 ? cl((t - T_POUR) / (T_POUR_END - T_POUR)) : 0;
  const weightArrow = p1 ? sm(T_WEIGHT - 0.2, T_WEIGHT + 0.3, t) * (1 - sm(T_PROB - 0.3, T_PROB, t)) : 0;
  const gravTag = p1 && t > T_GRAV - 0.3 && t < T_PROB + 0.2;
  const heat = p1 ? sm(T_HOT, W("oven") + 0.6, t) : 0;
  const crack2 = p1 && t > T_CRACKS;
  const thermo = p1 && t > T_HOT - 0.2;

  // ---- phase 2: blocks, gates, turbine, city
  const p2 = ph === 2;
  const nBlocks = COLS * ROWS;
  const blk = p2 ? cl((t - (T_BLOCKS - 0.3)) / (T_BL_END - T_BLOCKS + 0.3)) * nBlocks : 0;
  const pipes = p2 && t > T_PIPES - 0.2;
  const gate = p2 ? sm(T_GATES, T_GATES + 0.6, t) : 0;
  const spin = p2 ? Math.max(0, t - (T_GATES + 0.4)) * 7 : 0;
  const power = p2 ? sm(T_ELEC - 0.2, T_ELEC + 0.6, t) : 0;
  const cityLit = p2 && t > T_LIT - 0.05 ? 1 : 0;

  // ---- Max
  const swept = ph === 0 ? sm(T_BOOM + 0.1, T_BOOM + 0.9, t) : 0;
  const maxPos: V3 = ph === 0 ? [MAX_P0[0] + 2.2 * swept, -0.95 * swept + 0.06 * Math.sin(t * 5) * swept, MAX_P0[2] + 0.2 * swept] : MAX_P;
  const scared = (ph === 0 && t > T_CRACK && t < REW1) || crack2;
  const happy = (p1 && t > T_POUR_END && t < T_PROB) || (p2 && t > T_BL_END);
  const pointing = (p1 && t > T_SECRET && t < T_POUR) || (p2 && t > T_GATES && t < T_LIT);
  const wave = p2 && t > T_DARE - 0.3;
  const sw = Math.sin(t * 9);

  // caption accents
  const acc = new Set(["boom.", "rewind.", "bottom.", "triangle.", "weight.", "gravity", "hot", "cracks.", "pipes", "turbines.", "electricity.", "lit", "up."]);

  return (
    <AbsoluteFill style={{ background: "#0e1418" }}>
      <View mood={m} cam={cam} t={t} focus={t > L(25) - 0.2 && t < L(26) - 0.2 ? [13.5, 2.6, -1.2] : t > L(24) - 0.2 && t < L(25) - 0.2 ? [7.5, 2.4, -2.0] : DAMC} blur={1.0}>
        {/* ground: riverbed, near bank (low, cutaway), far hill with trees */}
        <M g={boxG(80, 0.2, 60)} c="#7aa04a" tex="grass" ts={2} p={[0, -0.1, 10]} cast={false} />
        <M g={boxG(40, 0.02, 6.4)} c="#a89070" tex="sand" p={[0, 0.011, 0]} cast={false} />
        <M g={boxG(60, 3.6, 4)} c="#6a9a48" tex="grass" p={[0, 1.8, -5.2]} />
        <M g={boxG(60, 0.6, 0.3)} c="#8a7a6a" tex="rock" p={[0, 3.3, -3.25]} />
        {TREES.map(([x, z, s, c], i) => (
          <Tree key={i} p={[x, 3.6, z]} s={s} c={c > 0.5 ? "#3f8a4a" : "#2f7a52"} />
        ))}
        {/* upstream water (cutaway near face at z = 2.98) */}
        <M g={boxG(14, upLevel, 6.18)} c="#2f86c8" tex="none" p={[-7.06, upLevel / 2 + 0.02, -0.11]} cast={false} />
        <M g={boxG(14, 0.02, 6.18)} c="#8ad0f0" p={[-7.06, upLevel + 0.03, -0.11]} cast={false} />
        {/* downstream flood after the burst */}
        {downLevel > 0.01 ? <M g={boxG(14, downLevel, 6.18)} c="#3a8ed0" p={[7.32, downLevel / 2 + 0.02, -0.11]} cast={false} /> : null}

        {/* brick wall */}
        {wallOn && !(p1 && pour >= 1) && !(p2 && blk >= nBlocks) ? <M g={boxG(0.3, 2.9, 6.2)} c="#b0583a" tex="brick" p={[0.15, 1.45, -0.1]} /> : null}
        {cracked && wallOn ? (
          <group>
            {[[0.6, 0.3, 0.6], [1.6, -0.5, -0.4], [2.2, 0.4, 0.3]].map(([y, z, r], i) => (
              <M key={i} g={boxG(0.02, 0.9, 0.06)} c="#1a1010" p={[0.31, y, z + 2.2]} r={[r, 0, 0]} />
            ))}
            {/* jets through the cracks */}
            <LiquidPour from={[0.32, 1.6, 2.5]} to={[1.6, 0.05, 2.6]} r0={0.05} r1={0.08} t={t} color="#5ab0e8" />
            <LiquidPour from={[0.32, 0.9, 1.6]} to={[1.3, 0.05, 1.6]} r0={0.05} r1={0.08} t={t} color="#5ab0e8" />
          </group>
        ) : null}
        {ph === 0 && t >= T_BOOM && tb < 2.5
          ? SHARDS.map((s, i) => (
              <M key={i} g={boxG(0.3, 0.45, 1.5)} c="#b0583a" tex="brick" p={[0.15 + s.vx * tb, Math.max(0.2, s.y + s.vy * tb - 4.9 * tb * tb), s.z + s.vz * tb]} r={[s.spin * tb, s.spin * tb * 0.5, 0]} />
            ))
          : null}
        

        {/* pressure arrows on the upstream face, longer at the bottom */}
        {press > 0 && p1 && pour < 0.5
          ? [0.4, 1.1, 1.8].map((y, i) => <Arrow key={i} p={[-0.25 - (1.4 - i * 0.45) * press, y, 3.2]} len={(1.4 - i * 0.45) * press} r={[0, 0, -Math.PI / 2]} c="#f4f4f4" />)
          : null}
        {/* formwork: a wooden triangle outline */}
        {form > 0 && pour < 1 ? (
          <group>
            <M g={boxG(B * form, 0.08, 0.08)} c="#c8945a" tex="planks" p={[0.3 + (B * form) / 2 - 0.15, 0.06, 3.05]} />
            <group position={[TT, H, 3.05]} rotation={[0, 0, Math.atan2(-(B - TT), -H)]}>
              <M g={boxG(0.08, Math.hypot(H, B - TT) * form, 0.08)} c="#c8945a" tex="planks" p={[0, (Math.hypot(H, B - TT) * form) / 2, 0]} />
            </group>
          </group>
        ) : null}
        {/* poured layers */}
        {p1
          ? Array.from({ length: LAYERS }, (_, i) => {
              const u = cl(pour * LAYERS - i);
              if (u <= 0) return null;
              const y0 = (i * H) / LAYERS;
              const y1 = y0 + (u * H) / LAYERS;
              const hc = mixHex(i % 2 ? "#c8c4bc" : "#bcb8b0", heat > 0 ? "#ff6a2a" : "#bcb8b0", heat * (1 - Math.abs(i - LAYERS / 2) / (LAYERS / 1.4)));
              return <M key={i} g={cellGeo(-0.03, B, y0, Math.max(y0 + 0.01, +y1.toFixed(2)))} c={hc} tex="stone" e={heat > 0.3 ? "#ff4a1a" : undefined} ei={heat > 0.3 ? 0.25 * heat : undefined} />;
            })
          : null}
        {p1 && pour > 0 && pour < 1 ? <LiquidPour from={[1.2, H + 1.6, 1.0]} to={[1.0, (pour * H) + 0.05, 1.0]} r0={0.12} r1={0.16} t={t} color="#9a968e" /> : null}
        {p1 && pour > 0 && pour < 1 ? <M g={cylG(0.14, 0.14, 1.0, 12)} c="#2a2a30" p={[1.2, H + 2.1, 1.0]} /> : null}
        {weightArrow > 0 ? <Arrow p={[1.0, H + 0.4 + 1.1 * weightArrow, 3.1]} len={1.0 * weightArrow} r={[Math.PI, 0, 0]} c="#e8322a" /> : null}
        {gravTag ? (
          <group>
            <Label text="GRAVITY DAM" p={[1.9, 3.4, 3.1]} w={1.8} h={0.42} fg="#1a1416" bg="#f4ead6" />
            <M g={cylG(0.025, 0.025, 2.0, 6)} c="#4a4a52" p={[1.9, 2.2, 3.05]} />
          </group>
        ) : null}
        {thermo ? (
          <group position={[3.3, 2.5, 2.4]} scale={0.7}>
            <M g={cylG(0.11, 0.11, 1.0, 14)} c="#f4f4f4" />
            <M g={sphG(0.17, 14)} c="#e02a1a" p={[0, -0.55, 0]} />
            <mesh geometry={cylG(0.06, 0.06, 0.9 * Math.max(0.1, heat), 10)} material={coreMat("#ff3a1a", 0.9)} position={[0, -0.45 + (0.9 * Math.max(0.1, heat)) / 2, 0.08]} />
            <M g={cylG(0.025, 0.025, 1.8, 6)} c="#4a4a52" p={[0, -1.5, -0.1]} />
          </group>
        ) : null}
        {crack2 ? (
          <group>
            {[[1.2, 0.8, 0.5], [1.5, 1.4, -0.6], [0.9, 1.9, 0.9], [1.8, 0.9, -0.2]].map(([x, y, r], i) => (
              <M key={i} g={boxG(0.05, 0.8, 0.02)} c="#1a0a08" p={[x, y, 3.02]} r={[0, 0, r]} />
            ))}
            <Smoke p={[1.3, 1.2, 3.1]} s={1.0} t={t} color="#d8d0c8" n={5} />
          </group>
        ) : null}

        {/* blocks with cooling pipes */}
        {p2
          ? Array.from({ length: nBlocks }, (_, k) => {
              const r = Math.floor(k / COLS);
              const c = k % COLS;
              const u = cl(blk - k);
              if (u <= 0) return null;
              const ya = (r * H) / ROWS;
              const yb = ya + H / ROWS;
              const xa = c === 0 ? -0.03 : (c * B) / COLS;
              const xb = ((c + 1) * B) / COLS;
              if (xa >= wAt(ya) - 0.02) return null;
              const drop = (1 - u) * 1.2;
              return (
                <group key={k} position={[0, drop, 0]}>
                  <M g={cellGeo(xa + 0.012, xb - 0.012, ya + 0.006, yb - 0.006)} c={(r + c) % 2 ? "#c4c6c8" : "#b6babe"} tex="stone" />
                  {pipes && xa + 0.18 < wAt(ya + 0.3) ? <mesh geometry={cylG(0.07, 0.07, 0.06, 12)} material={coreMat("#4ac0ff", 0.9)} position={[xa + 0.2, ya + 0.3, 3.03]} rotation={[Math.PI / 2, 0, 0]} /> : null}
                </group>
              );
            })
          : null}
        {pipes && p2 && t < T_GATES ? <Label text="COOLING PIPES" p={[3.4, 2.7, 3.1]} w={2.0} h={0.42} fg="#f4f8ff" bg="#2a5a8a" /> : null}
        {pipes && p2 && t < T_GATES ? <M g={cylG(0.025, 0.025, 1.8, 6)} c="#4a4a52" p={[3.4, 1.55, 3.05]} /> : null}
        {/* gate outlet + jet + turbine */}
        {p2 ? <M g={boxG(0.5, 0.55, 0.06)} c="#5a6068" tex="metal" p={[B + 0.05, 0.3 + gate * 0.6, 0.6]} /> : null}
        {p2 && gate > 0.3 ? <LiquidPour from={[B - 0.4, 0.3, 0.6]} to={[3.6, 0.05, -0.2]} r0={0.16} r1={0.2} t={t} arch={0.2} color="#6ab8ee" /> : null}
        {p2 ? <Turbine p={[4.4, 0, 0.2]} t={t} spin={spin} /> : null}
        {/* power line to the city */}
        {p2 ? PYL.map((q, i) => <Pylon key={i} p={q} />) : null}
        {p2
          ? [[4.4, -1.0], [4.4, -1.6], [7.0, -2.2], [9.6, -2.4], [10.8, -2.4]].slice(0, -1).map((a, i, arr) => {
              const b = i + 1 < arr.length ? arr[i + 1] : [10.8, -2.4];
              const A: V3 = [a[0], 3.0, a[1]];
              const Bp: V3 = [b[0], 3.0, b[1]];
              const len = Math.hypot(Bp[0] - A[0], Bp[2] - A[2]);
              if (len < 0.01) return null;
              const mid: V3 = [(A[0] + Bp[0]) / 2, 2.98, (A[2] + Bp[2]) / 2];
              const yaw = Math.atan2(Bp[0] - A[0], Bp[2] - A[2]);
              return (
                <group key={i} position={mid} rotation={[0, yaw, 0]}>
                  <M g={cylG(0.015, 0.015, len, 5)} c="#1a1a20" r={[Math.PI / 2, 0, 0]} />
                </group>
              );
            })
          : null}
        {power > 0 && p2
          ? [0, 1, 2].map((k) => {
              const u = ((t - T_ELEC) * 0.7 + k / 3) % 1;
              const P0: V3 = [4.4, 3.0, -1.6];
              const P1: V3 = [10.8, 3.0, -2.4];
              return <mesh key={k} geometry={sphG(0.12, 12)} material={coreMat("#ffe86a", 1.15)} position={[lerp(P0[0], P1[0], u), 3.05, lerp(P0[2], P1[2], u)]} />;
            })
          : null}
        <City lit={cityLit} />

        <Character3D
          {...MAX}
          position={maxPos}
          yaw={-0.5}
          t={t}
          face={{
            eyes: scared ? "wide" : happy ? "closed" : "open",
            mouth: scared ? "o" : happy ? "grin" : rw ? "flat" : "smile",
            brows: scared ? "worried" : "neutral",
            sweat: (p1 && heat > 0.4) || scared,
            flush: p1 ? heat * 0.5 : 0,
          }}
          pose={{
            armL: (wave ? [150 + 20 * sw, 30] : scared ? [120, 40] : [12, 18]) as [number, number],
            armR: (pointing ? [85, 20] : happy ? [140, 30] : scared ? [120, 40] : [14, 18]) as [number, number],
            armRFwd: pointing ? 50 : 0,
            bob: swept > 0.2 && ph === 0 ? Math.abs(Math.sin(t * 6)) * 5 : happy ? Math.abs(Math.sin(t * 6)) * 3 : 0,
            headTilt: scared ? 6 * Math.sin(t * 10) : 0,
          }}
          faceCamera={cam.pos}
          faceCameraAmount={0.4}
        />
        <CastLight at={headOf(maxPos, MAX.height, MAX.build)} cam={cam.pos} mood={m} />
        {void dusk}
      </View>
      {rw ? (
        <AbsoluteFill style={{ boxShadow: "inset 0 0 160px 40px rgba(30,14,4,0.55)", pointerEvents: "none" }}>
          <div style={{ position: "absolute", top: 140, left: 80, fontFamily: "Poppins", fontWeight: 800, fontSize: 72, color: "#fff2dc", textShadow: "0 0 12px rgba(0,0,0,0.6)", opacity: Math.floor(t * 4) % 2 === 0 ? 1 : 0.55 }}>
            ◀◀ REWIND
          </div>
        </AbsoluteFill>
      ) : null}
      {flash > 0 ? <AbsoluteFill style={{ background: "#fff8ec", opacity: Math.min(1, flash) * 0.85 }} /> : null}
      <Captions chunks={CHUNKS} t={n / 30} until={DAM_END - 0.35} accent={acc} accentColor="#ffd84a" />
    </AbsoluteFill>
  );
};
