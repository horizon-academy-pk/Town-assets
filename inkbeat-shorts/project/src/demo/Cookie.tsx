// "The Last Cookie": Sam wants Grandma's last cookie. Plan A (walk in) fails, Plan B (hide) fails, Plan C (Uncle Joe)
// ... Uncle Joe eats it. Revenge. Every frame is a pure function of the frame number.
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { CAST } from "../inkbeat/char/cast";
import { Character3D, headOf } from "../inkbeat/char/Character3D";
import { Captions, makeChunks } from "../inkbeat/core/captions";
import type { Word } from "../inkbeat/core/captions";
import { CastLight } from "../inkbeat/core/castLight";
import { subFrame, useFonts } from "../inkbeat/core/frame";
import { boxG, cylG, Label, M } from "../inkbeat/core/kit";
import { moodOf } from "../inkbeat/core/moods";
import { aim, poseAt, withShake } from "../inkbeat/core/rig";
import type { Beat, BeatPrm, Cam } from "../inkbeat/core/rig";
import { View } from "../inkbeat/core/View";
import type { V3 } from "../inkbeat/types";
import { Crate, Street } from "./Street";
import WJ from "./words2.json";

const WORDS = WJ.words as Word[];
const norm = (s: string) => s.replace(/[^a-z]/g, "");
/** onset of the k-th occurrence of a word */
const W = (w: string, k = 1) => WORDS.filter((x) => norm(x[0]) === w)[k - 1][1];
export const COOKIE_END = WORDS[WORDS.length - 1][2] + 1.2;
export const COOKIE_FRAMES = Math.ceil(COOKIE_END * 30);
const CHUNKS = makeChunks(WORDS, COOKIE_END);

const GRAN = CAST.elder;
const KID = CAST.kid;
const UNCLE = CAST.adult;
const TB: V3 = [2.2, 0.16, -4.2]; // the crate "table" with the cookie
const TOP = 0.16 + 0.55;
const PLATE: V3 = [TB[0], TOP, TB[2]];
const GP: V3 = [3.05, 0.16, -4.05];
const S0: V3 = [-0.15, 0.16, -3.3];
const S1: V3 = [1.05, 0.16, -3.45];
const S2: V3 = [0.55, 0.16, -4.95];
const HIDE: V3 = [0.55, 0.16, -4.35];
const U0: V3 = [4.3, 0.16, -3.2];
const U1: V3 = [2.05, 0.16, -3.45];
const GH = headOf(GP, GRAN.height, GRAN.build);

const sm = (a: number, b: number, t: number) => {
  const u = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return u * u * (3 - 2 * u);
};
const lerp3 = (a: V3, b: V3, u: number): V3 => [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u];

// timeline (all from word onsets)
const T_WALK0 = W("walk");
const T_WALK1 = W("casually") + 0.7;
const T_SAW = W("saw");
const T_HIDE0 = W("hide") - 0.1;
const T_HIDE1 = W("crates") + 0.2;
const T_KNEW = W("knew");
const T_SEND = W("send");
const T_U1 = W("joe", 2) - 0.1;
const T_ATE = W("ate");
const T_GOAL = W("goal", 2);
const T_REV = W("revenge");

const samPos = (t: number): V3 => (t < T_HIDE0 ? lerp3(S0, S1, sm(T_WALK0, T_WALK1, t)) : lerp3(S1, S2, sm(T_HIDE0, T_HIDE1, t)));
const unclePos = (t: number): V3 => lerp3(U0, U1, sm(T_SEND, T_U1, t));
const SH0 = headOf(S0, KID.height, KID.build);
const SH2: V3 = [S2[0], 0.16 + 0.82, S2[2]];
const UH = headOf(U1, UNCLE.height, UNCLE.build);

const L_SAM = aim([0.6, 1.0, -1.75], SH0, 44, 0.38);
const L_COOKIE = aim([2.1, 1.1, -2.75], [PLATE[0] + 0.08, 0.9, PLATE[2]], 44, 0.45);
const L_WIDE = aim([0.45, 1.55, -0.3], [0.5, 0.9, -3.8], 58, 0.42);
const L_GRAN = aim([2.25, 1.3, -2.25], GH, 42, 0.38);
const L_HIDE = aim([1.0, 1.05, -2.5], SH2, 44, 0.4);
const L_GRAN2 = aim([2.6, 1.35, -2.6], GH, 38, 0.38);
const L_UNCLE = aim([3.0, 1.5, -0.2], [3.0, 0.95, -3.6], 56, 0.42);
const L_EAT = aim([1.25, 1.5, -2.0], UH, 42, 0.36);
const L_REACT = aim([1.0, 1.05, -2.75], SH2, 42, 0.4);

const B: [Beat, BeatPrm?][] = [
  [{ t: W("goal"), move: "PUSH", dur: 0.5 }, { frac: 0.12 }],
  [{ t: W("last") - 0.25, move: "TO", dur: 0.7 }, { to: L_COOKIE }],
  [{ t: W("cookie"), move: "PUSH", dur: 0.5 }, { frac: 0.14 }],
  [{ t: W("bakery"), move: "CRANE_UP", dur: 0.6 }, { up: 0.25 }],
  [{ t: W("plan") - 0.25, move: "TO", dur: 0.7 }, { to: L_WIDE }],
  [{ t: W("casually"), move: "DOLLY_R", dur: 0.7 }, { side: 0.35 }],
  [{ t: T_SAW - 0.2, move: "TO", dur: 0.45 }, { to: L_GRAN }],
  [{ t: W("instantly"), move: "PUNCH", dur: 0.2 }, { frac: 0.12 }],
  [{ t: W("plan", 2) - 0.25, move: "TO", dur: 0.7 }, { to: L_HIDE }],
  [{ t: W("crates"), move: "PUSH", dur: 0.5 }, { frac: 0.1 }],
  [{ t: T_KNEW - 0.2, move: "TO", dur: 0.4 }, { to: L_GRAN2 }],
  [{ t: T_KNEW + 0.1, move: "PUNCH", dur: 0.2 }, { frac: 0.1 }],
  [{ t: W("plan", 3) - 0.25, move: "TO", dur: 0.7 }, { to: L_UNCLE }],
  [{ t: W("joe"), move: "ORBIT_L", dur: 0.7 }, { deg: 10 }],
  [{ t: T_ATE - 0.25, move: "TO", dur: 0.45 }, { to: L_EAT }],
  [{ t: W("cookie", 2), move: "PUNCH", dur: 0.2 }, { frac: 0.1 }],
  [{ t: W("cookie", 2) + 0.75, move: "TO", dur: 0.45 }, { to: L_REACT }],
  [{ t: T_GOAL, move: "PUSH", dur: 0.6 }, { frac: 0.12 }],
  [{ t: T_REV - 0.05, move: "PUNCH", dur: 0.2 }, { frac: 0.16 }],
  [{ t: T_REV, move: "SHAKE", dur: 0.4 }],
];
const BEATS = B.map((b) => b[0]);
const PRMS = B.map((b) => b[1]);

const Cookie3D: React.FC<{ p: V3 }> = ({ p }) => (
  <group position={p}>
    <M g={cylG(0.13, 0.11, 0.025, 24)} c="#f4ead6" p={[0, 0.0125, 0]} />
    <M g={cylG(0.085, 0.085, 0.03, 20)} c="#c88a3a" p={[0, 0.04, 0]} />
    {[[-0.03, 0.02], [0.035, -0.01], [0.0, -0.045], [0.03, 0.04]].map(([x, z], i) => (
      <M key={i} g={boxG(0.022, 0.012, 0.022)} c="#3a2418" p={[x, 0.058, z]} />
    ))}
  </group>
);

export const Cookie: React.FC<{ sub?: boolean }> = ({ sub = false }) => {
  const ready = useFonts();
  const g = useCurrentFrame();
  if (!ready) return <AbsoluteFill style={{ background: "#1a1220" }} />;
  const { n, fp } = sub ? subFrame(g) : { n: g, fp: g };
  const t = fp / 30;
  const p = poseAt(L_SAM, BEATS, 0, t, PRMS);
  const cam = withShake(p, p.shake) as Cam;
  const m = moodOf(t >= T_REV - 0.05 ? "dusk" : "golden");

  // --- Sam
  const sp = samPos(t);
  const walking = (t > T_WALK0 && t < T_WALK1) || (t > T_HIDE0 && t < T_HIDE1);
  const caught = sm(T_SAW, T_SAW + 0.15, t) * (1 - sm(T_HIDE0 - 0.1, T_HIDE0, t));
  const hiding = sm(T_HIDE1 - 0.2, T_HIDE1, t);
  const casual = t > T_WALK0 && t < T_SAW ? 1 : 0;
  const shock = sm(T_ATE + 0.3, T_ATE + 0.5, t);
  const angry = sm(T_GOAL - 0.1, T_GOAL + 0.2, t);
  const thumbs = sm(T_SEND, T_SEND + 0.2, t) * (1 - shock);
  const samYaw = t < T_WALK0 ? 1.0 : t < T_HIDE0 ? (walking ? 1.57 : 0.9 - 0.5 * caught) : t < T_HIDE1 ? -2.6 : 0.3;
  const samArmR: [number, number] = caught > 0.5 ? [70, 80] : casual ? [12, 20] : thumbs > 0.5 ? [120, 40] : shock > 0.5 ? [160, 20] : angry > 0.5 ? [40, 110] : [10, 12];
  const samArmL: [number, number] = caught > 0.5 ? [70, 80] : shock > 0.5 ? [160, 20] : angry > 0.5 ? [40, 110] : [10, 12];

  // --- Grandma
  const granLook = t > T_SAW - 0.1 && t < T_HIDE0 ? -1.2 : t >= T_KNEW - 0.1 && t < T_SEND ? -1.4 : t >= T_ATE ? -0.5 : -0.75;
  const granAngry = (t > T_SAW && t < T_HIDE0) || (t > T_KNEW && t < T_SEND + 0.3);
  const granShock = t > T_ATE + 0.2;

  // --- Uncle Joe
  const up = unclePos(t);
  const uWalk = t > T_SEND && t < T_U1;
  const eating = t > T_ATE - 0.1;
  const chew = eating && Math.floor((t - T_ATE) * 6) % 2 === 0;
  const cookieGone = t > T_ATE + 0.1;

  return (
    <AbsoluteFill style={{ background: "#1a1220" }}>
      <View mood={m} cam={cam} t={t} focus={t < W("last") ? SH0 : t < W("plan") ? PLATE : t < T_SEND ? (t < T_SAW || (t > T_HIDE0 && t < T_KNEW) ? sp : GH) : t < W("cookie", 2) + 0.7 ? UH : SH2} blur={1.1}>
        <Street lamp={t >= T_REV - 0.05 ? 1 : 0.2} />
        <Crate p={TB} s={0.55} yaw={0.1} />
        <Crate p={HIDE} s={0.62} yaw={-0.15} />
        <Crate p={[-0.1, 0.16, -4.6]} s={0.45} yaw={0.4} />
        {!cookieGone ? <Cookie3D p={PLATE} /> : <M g={cylG(0.13, 0.11, 0.025, 24)} c="#f4ead6" p={[PLATE[0], PLATE[1] + 0.0125, PLATE[2]]} />}
        {/* the sound-off tag sits on a stick planted in the crate */}
        <M g={cylG(0.012, 0.012, 0.26, 8)} c="#5a3a2a" p={[TB[0] + 0.2, TOP + 0.13, TB[2] - 0.15]} />
        <Label text={cookieGone ? "EMPTY" : "LAST ONE"} p={[TB[0] + 0.2, TOP + 0.3, TB[2] - 0.14]} w={0.42} h={0.14} fg={cookieGone ? "#c83a3a" : "#3a2a4a"} bg="#f4ead6" font={0.7} />
        <Character3D
          {...GRAN}
          position={GP}
          yaw={granLook}
          t={t}
          face={{ eyes: granShock ? "wide" : granAngry ? (t > T_KNEW ? "squint" : "angry") : "half", mouth: granShock ? "o" : granAngry ? "frown" : "smile", brows: granShock ? "raised" : granAngry ? "angry" : "neutral" }}
          pose={{ armL: granAngry ? [35, 75] : [12, 30], armR: granAngry ? [35, 75] : [12, 30], headTilt: granAngry ? 6 : 0 }}
          faceCamera={cam.pos}
          faceCameraAmount={0.3}
        />
        <Character3D
          {...KID}
          position={sp}
          yaw={samYaw}
          t={t}
          face={{
            eyes: angry > 0.5 ? "angry" : shock > 0.5 ? "wide" : caught > 0.5 ? "wide" : hiding > 0.5 ? "half" : "open",
            mouth: angry > 0.5 ? "frown" : shock > 0.5 ? "yell" : caught > 0.5 ? "flat" : casual ? "o" : "grin",
            brows: angry > 0.5 ? "angry" : caught > 0.5 || shock > 0.5 ? "raised" : "neutral",
            sweat: caught > 0.5,
            flush: angry * 0.9,
            look: t < T_WALK0 ? 0.5 : hiding > 0.5 && shock < 0.5 ? 0.4 : 0,
          }}
          pose={{
            armL: samArmL,
            armR: samArmR,
            armLFwd: caught > 0.5 ? 30 : 0,
            armRFwd: thumbs > 0.5 ? 40 : caught > 0.5 ? 30 : 0,
            walk: walking ? t * Math.PI * 2 * 1.9 : undefined,
            lean: hiding * 12 * (1 - shock),
            headTilt: casual ? 6 * Math.sin(t * 3) : 0,
            bob: angry * Math.abs(Math.sin(t * 9)) * 4,
          }}
          faceCamera={walking ? undefined : cam.pos}
          faceCameraAmount={0.35}
        />
        {t > T_SEND - 0.1 ? (
          <Character3D
            {...UNCLE}
            position={up}
            yaw={uWalk ? -1.57 : -0.35}
            t={t}
            face={{ eyes: eating ? (chew ? "closed" : "half") : "open", mouth: eating ? (chew ? "grin" : "o") : "smile", brows: eating ? "raised" : "neutral", flush: eating ? 0.35 : 0 }}
            pose={{
              armL: [10, 14],
              armR: eating && t < T_ATE + 0.6 ? [150, 110] : [14, 18],
              armRFwd: eating && t < T_ATE + 0.6 ? 70 : 0,
              walk: uWalk ? t * Math.PI * 2 * 1.6 : undefined,
              bob: eating ? (chew ? 3 : 0) : 0,
            }}
            faceCamera={uWalk ? undefined : cam.pos}
            faceCameraAmount={0.35}
          />
        ) : null}
        <CastLight at={t < W("plan") ? SH0 : t < T_SEND ? GH : t < W("cookie", 2) + 0.7 ? UH : SH2} cam={cam.pos} mood={m} />
      </View>
      <Captions chunks={CHUNKS} t={n / 30} until={COOKIE_END - 0.4} accent={new Set(["cookie", "cookie.", "revenge", "revenge."])} accentColor="#ffd84a" />
    </AbsoluteFill>
  );
};
