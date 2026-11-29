// "Who Broke It?": Mom's vase lies in pieces. Three suspects (Sam + football, Grandma + duster, Uncle Joe dancing).
// Viewers guess in the comments (3-2-1 countdown on the suspects), then a sepia REWIND shows Uncle Joe's music,
// Grandma's dance and the duster knocking the vase off. Busted. Every frame is a pure function of the frame number.
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { CAST } from "../inkbeat/char/cast";
import { Character3D, headOf } from "../inkbeat/char/Character3D";
import { Captions, makeChunks } from "../inkbeat/core/captions";
import type { Word } from "../inkbeat/core/captions";
import { CastLight } from "../inkbeat/core/castLight";
import { subFrame, useFonts } from "../inkbeat/core/frame";
import { moodOf } from "../inkbeat/core/moods";
import { aim, poseAt, withShake } from "../inkbeat/core/rig";
import type { Beat, BeatPrm, Cam } from "../inkbeat/core/rig";
import { View } from "../inkbeat/core/View";
import type { V3 } from "../inkbeat/types";
import { LivingRoom, RADIO, Vase, VASE_FLOOR, VASE_HOME } from "./LivingRoom";
import WJ from "./broke.json";

const WORDS = WJ.words as Word[];
const norm = (s: string) => s.replace(/[^a-z]/g, "");
const W = (w: string, k = 1) => WORDS.filter((x) => norm(x[0]) === w)[k - 1][1];
export const BROKE_END = WORDS[WORDS.length - 1][2] + 1.1;
export const BROKE_FRAMES = Math.ceil(BROKE_END * 30);
const CHUNKS = makeChunks(WORDS, BROKE_END);

const GRAN = CAST.elder;
const KID = CAST.kid;
const UNC = CAST.adult;
const sm = (a: number, b: number, t: number) => {
  const u = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return u * u * (3 - 2 * u);
};
const lerp3 = (a: V3, b: V3, u: number): V3 => [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u];
const add = (a: V3, b: V3): V3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];

// ---- timeline (word onsets)
const T_SUS = W("three");
const T_SAM = W("sam");
const T_GRAN = W("grandma");
const T_UNC = W("uncle");
const T_DANCE = W("dancing");
const T_WHO = W("who");
const T_3 = W("three", 2);
const T_2 = W("two");
const T_1 = W("one");
const T_REW = W("rewind");
const T_MUSIC = W("uncle", 2);
const T_DANCED = W("danced");
const T_DUSTER = W("duster");
const T_HIT = W("rest") - 0.1;
const T_BUST = W("busted");
const FLASH_A = T_REW - 0.12;
const FLASH_B = T_BUST - 0.35;
const inFlash = (t: number) => t >= FLASH_A && t < FLASH_B;

// ---- marks
const SAM_P: V3 = [-0.8, 0, -1.85];
const GRAN_P: V3 = [0.15, 0, -2.05];
const UNC_P: V3 = [1.0, 0, -1.9];
const UNC_F: V3 = [-1.85, 0, -3.0];
const GRAN_F0: V3 = [0.35, 0, -2.75];
const GRAN_F1: V3 = [1.15, 0, -3.45];
const SAMH = headOf(SAM_P, KID.height, KID.build);
const GRANH = headOf(GRAN_P, GRAN.height, GRAN.build);
const UNCH = headOf(UNC_P, UNC.height, UNC.build);
const UNCFH = headOf(UNC_F, UNC.height, UNC.build);
const GRANF1H = headOf(GRAN_F1, GRAN.height, GRAN.build);

// ---- setups
const L_OPEN = aim([1.35, 0.8, -1.45], add(VASE_FLOOR, [0, 0.06, 0]), 42, 0.5);
const L_WIDE = aim([0.1, 1.55, 2.5], [0.1, 0.95, -2.2], 56, 0.44);
const L_SAM = aim([-0.55, 1.0, -0.35], SAMH, 40, 0.4);
const L_GRAN = aim([0.4, 1.35, -0.4], GRANH, 40, 0.38);
const L_UNC = aim([1.55, 1.45, -0.25], UNCH, 42, 0.38);
const L_WIDE2 = aim([0.1, 1.4, 2.2], [0.1, 0.95, -2.0], 54, 0.44);
const L_C3 = aim([-0.65, 0.95, -0.5], SAMH, 40, 0.42);
const L_C2 = aim([0.25, 1.3, -0.55], GRANH, 40, 0.42);
const L_C1 = aim([1.1, 1.45, -0.5], UNCH, 40, 0.42);
const L_FLASH = aim([0.3, 1.65, 1.1], [-0.2, 0.9, -3.0], 56, 0.42);
const L_RADIO = aim([-0.85, 1.3, -1.0], add(UNCFH, [-0.15, -0.3, 0]), 48, 0.42);
const L_DANCE = aim([0.65, 1.25, -1.35], [1.3, 0.95, -3.45], 46, 0.45);
const L_HIT = aim([2.85, 1.25, -1.3], [1.6, 0.75, -3.5], 50, 0.45);
const L_BUST = aim([0.25, 1.4, 0.7], [0.15, 1.05, -2.0], 46, 0.42);

const B: [Beat, BeatPrm?][] = [
  [{ t: W("vase"), move: "PUSH", dur: 0.6 }, { frac: 0.14 }],
  [{ t: W("broken"), move: "PUNCH", dur: 0.2 }, { frac: 0.12 }],
  [{ t: T_SUS - 0.25, move: "TO", dur: 0.7 }, { to: L_WIDE }],
  [{ t: T_SAM - 0.25, move: "TO", dur: 0.5 }, { to: L_SAM }],
  [{ t: T_GRAN - 0.25, move: "TO", dur: 0.5 }, { to: L_GRAN }],
  [{ t: T_UNC - 0.25, move: "TO", dur: 0.5 }, { to: L_UNC }],
  [{ t: T_DANCE, move: "ORBIT_L", dur: 0.7 }, { deg: 10 }],
  [{ t: T_WHO - 0.25, move: "TO", dur: 0.6 }, { to: L_WIDE2 }],
  [{ t: W("comment"), move: "PUSH", dur: 0.5 }, { frac: 0.12 }],
  [{ t: T_3 - 0.2, move: "TO", dur: 0.35 }, { to: L_C3 }],
  [{ t: T_2 - 0.2, move: "TO", dur: 0.35 }, { to: L_C2 }],
  [{ t: T_1 - 0.2, move: "TO", dur: 0.35 }, { to: L_C1 }],
  [{ t: FLASH_A, move: "TO", dur: 0.45 }, { to: L_FLASH }],
  [{ t: T_MUSIC - 0.25, move: "TO", dur: 0.55 }, { to: L_RADIO }],
  [{ t: T_DANCED - 0.3, move: "TO", dur: 0.55 }, { to: L_DANCE }],
  [{ t: T_DUSTER - 0.2, move: "TO", dur: 0.45 }, { to: L_HIT }],
  [{ t: T_HIT + 0.35, move: "PUNCH", dur: 0.2 }, { frac: 0.1 }],
  [{ t: T_HIT + 0.42, move: "SHAKE", dur: 0.3 }],
  [{ t: FLASH_B, move: "TO", dur: 0.4 }, { to: L_BUST }],
  [{ t: T_BUST, move: "PUNCH", dur: 0.2 }, { frac: 0.16 }],
  [{ t: T_BUST + 0.02, move: "SHAKE", dur: 0.4 }],
];
const BEATS = B.map((b) => b[0]);
const PRMS = B.map((b) => b[1]);

export const WhoBroke: React.FC<{ sub?: boolean }> = ({ sub = false }) => {
  const ready = useFonts();
  const g = useCurrentFrame();
  if (!ready) return <AbsoluteFill style={{ background: "#0e1418" }} />;
  const { n, fp } = sub ? subFrame(g) : { n: g, fp: g };
  const t = fp / 30;
  const p = poseAt(L_OPEN, BEATS, 0, t, PRMS);
  const cam = withShake(p, p.shake) as Cam;
  const fl = inFlash(t);
  const m = moodOf(fl ? "rewind" : "home");
  const flash = Math.max(0, 1 - Math.abs(t - FLASH_A) / 0.12) + Math.max(0, 1 - Math.abs(t - FLASH_B) / 0.12);
  const busted = t >= FLASH_B;

  // vase: shattered in the present, whole in the flashback until the duster hits it
  const fall = fl ? sm(T_HIT, T_HIT + 0.45, t) * (t < T_HIT + 0.45 ? 1 : 0) + (t >= T_HIT + 0.45 ? 1 : 0) : 1;
  const V0 = T_HIT - 0.12;
  const vaseFall = fl ? (t < V0 ? 0 : t < V0 + 0.5 ? (t - V0) / 0.5 : 1) : 1;
  void fall;

  // ---- Sam (present only)
  const samPose = {
    armL: [10, 12] as [number, number],
    armR: (t > T_SAM && t < T_GRAN ? [40, 70] : [22, 60]) as [number, number],
    armRFwd: 35,
    bob: t > T_SAM && t < T_GRAN ? Math.abs(Math.sin((t - T_SAM) * 7)) * 3 : 0,
    headTilt: busted ? -8 : 0,
  };
  // ---- Grandma
  const danceU = fl ? sm(T_DANCED - 0.4, T_DANCED + 0.2, t) : 0;
  const granPosF = lerp3(GRAN_F0, GRAN_F1, sm(T_MUSIC + 0.2, T_DANCED + 0.1, t));
  const swing = fl && t > T_DANCED - 0.4 && t < T_HIT + 0.5 ? Math.sin((t - T_HIT) * 6.5 + Math.PI / 2) : 0;
  const granPos = fl ? granPosF : GRAN_P;
  const granYaw = fl ? 0.35 + 0.35 * swing * danceU : busted ? 0.15 : 0.1;
  // ---- Uncle
  const uncPos = fl ? UNC_F : UNC_P;
  const uncDance = (!fl && t > T_DANCE - 0.1 && t < T_WHO) || (fl && t > T_MUSIC + 0.5);
  const uncYaw = fl ? (t < T_MUSIC + 0.5 ? -2.3 : 0.4) : busted ? -1.1 : -0.15;

  return (
    <AbsoluteFill style={{ background: "#0e1418" }}>
      <View
        mood={m}
        cam={cam}
        t={t}
        sky={false}
        focus={t < T_SUS - 0.2 ? VASE_FLOOR : t < T_WHO ? (t < T_GRAN - 0.1 ? SAMH : t < T_UNC - 0.1 ? GRANH : UNCH) : t < T_3 - 0.1 ? GRANH : t < T_2 - 0.1 ? SAMH : t < T_1 - 0.1 ? GRANH : t < FLASH_A ? UNCH : t < T_DANCED - 0.3 ? UNCFH : t < T_DUSTER - 0.2 ? GRANF1H : t < FLASH_B ? VASE_HOME : GRANH}
        blur={2.4}
      >
        <LivingRoom t={t} lamp={1} sun={1} radioOn={fl && t > T_MUSIC + 0.3 ? 1 : 0} />
        <Vase fall={vaseFall} t={t} />
        {!fl ? (
          <Character3D
            {...KID}
            position={SAM_P}
            yaw={busted ? 1.2 : 0.35}
            t={t}
            hold="ball"
            face={{
              eyes: busted ? "angry" : t > T_3 - 0.1 && t < T_2 ? "wide" : "open",
              mouth: busted ? "o" : t > T_SAM && t < T_GRAN ? "grin" : t > T_3 - 0.1 && t < T_2 ? "flat" : "smile",
              brows: busted ? "angry" : t > T_3 - 0.1 && t < T_2 ? "raised" : "neutral",
              sweat: t > T_3 - 0.1 && t < T_2,
              look: busted ? 0.6 : 0,
            }}
            pose={samPose}
            faceCamera={busted ? undefined : cam.pos}
            faceCameraAmount={0.35}
          />
        ) : null}
        <Character3D
          {...GRAN}
          position={granPos}
          yaw={granYaw}
          t={t}
          hold="duster"
          face={{
            eyes: busted ? "wide" : fl ? (danceU > 0.5 ? "closed" : "half") : t > T_2 - 0.1 && t < T_1 ? "half" : "open",
            mouth: busted ? "flat" : fl ? "grin" : t > T_2 - 0.1 && t < T_1 ? "smile" : "smile",
            brows: busted ? "raised" : t > T_2 - 0.1 && t < T_1 ? "raised" : "neutral",
            sweat: busted,
            flush: busted ? 0.5 : fl ? 0.3 : 0,
          }}
          pose={{
            armL: (fl && danceU > 0 ? [100 + 30 * swing, 50] : busted ? [30, 70] : [12, 30]) as [number, number],
            armR: (fl && danceU > 0 ? [50 + 30 * swing, 20] : t > T_GRAN && t < T_UNC ? [55, 50] : [30, 50]) as [number, number],
            armRFwd: fl ? 20 + 10 * swing : 35,
            bob: fl ? Math.abs(Math.sin((t - T_DANCED) * 6.5)) * 5 * danceU : 0,
            headTilt: fl ? 10 * swing * danceU : busted ? 8 : 0,
            walk: fl && t > T_MUSIC + 0.2 && t < T_DANCED + 0.1 ? t * Math.PI * 2 * 1.5 : undefined,
          }}
          faceCamera={fl && danceU > 0.2 ? undefined : cam.pos}
          faceCameraAmount={0.3}
        />
        <Character3D
          {...UNC}
          position={uncPos}
          yaw={uncYaw}
          t={t}
          face={{
            eyes: busted ? "angry" : uncDance ? "closed" : t > T_1 - 0.1 && t < FLASH_A ? "wide" : "open",
            mouth: busted ? "frown" : uncDance ? "grin" : t > T_1 - 0.1 && t < FLASH_A ? "o" : "smile",
            brows: busted ? "angry" : uncDance ? "raised" : "neutral",
            look: busted ? -0.6 : 0,
          }}
          pose={{
            armL: (uncDance ? [130 + 25 * Math.sin(t * 8), 40] : [10, 14]) as [number, number],
            armR: (uncDance ? [130 - 25 * Math.sin(t * 8), 40] : fl && t < T_MUSIC + 0.5 ? [60, 40] : [14, 18]) as [number, number],
            armRFwd: fl && t < T_MUSIC + 0.5 ? 60 : 0,
            bob: uncDance ? Math.abs(Math.sin(t * 8)) * 6 : 0,
            headTilt: uncDance ? 9 * Math.sin(t * 4) : 0,
          }}
          faceCamera={busted || (fl && t < T_MUSIC + 0.5) ? undefined : cam.pos}
          faceCameraAmount={0.3}
        />
        <CastLight
          at={t < T_WHO ? (t < T_GRAN - 0.1 ? SAMH : t < T_UNC - 0.1 ? GRANH : UNCH) : t < FLASH_A ? GRANH : t < T_DANCED - 0.3 ? UNCFH : t < FLASH_B ? GRANF1H : GRANH}
          cam={cam.pos}
          mood={m}
        />
      </View>
      {fl ? (
        // rewind: a soft film border + REC-style marker for the flashback
        <AbsoluteFill style={{ boxShadow: "inset 0 0 160px 40px rgba(30,14,4,0.55)", pointerEvents: "none" }}>
          <div style={{ position: "absolute", top: 120, left: 80, fontFamily: "Poppins", fontWeight: 800, fontSize: 64, color: "#fff2dc", textShadow: "0 0 12px rgba(0,0,0,0.6)", opacity: Math.floor(t * 2) % 2 === 0 ? 1 : 0.55 }}>
            ◀◀ REWIND
          </div>
        </AbsoluteFill>
      ) : null}
      {flash > 0 ? <AbsoluteFill style={{ background: "#fff8ec", opacity: Math.min(1, flash) * 0.85 }} /> : null}
      <Captions chunks={CHUNKS} t={n / 30} until={BROKE_END - 0.35} accent={new Set(["vase.", "vase", "broken.", "three.", "two.", "one.", "busted.", "rest."])} accentColor="#ffd84a" />
    </AbsoluteFill>
  );
};
void RADIO;
