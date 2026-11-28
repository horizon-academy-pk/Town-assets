// Sample Short "The Lost Key": grandma lost the bakery key, Sam searches the crates, finds it in his own pocket.
// One continuous camera (beats, no hard cuts). Every frame is a pure function of the frame number.
import React from "react";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from "remotion";
import { CAST } from "../inkbeat/char/cast";
import { Character3D, headOf } from "../inkbeat/char/Character3D";
import { Captions, makeChunks } from "../inkbeat/core/captions";
import type { Word } from "../inkbeat/core/captions";
import { CastLight } from "../inkbeat/core/castLight";
import { subFrame, useFonts } from "../inkbeat/core/frame";
import { moodOf } from "../inkbeat/core/moods";
import { aim, poseAt, withShake } from "../inkbeat/core/rig";
import type { Beat, BeatPrm } from "../inkbeat/core/rig";
import { View } from "../inkbeat/core/View";
import type { V3 } from "../inkbeat/types";
import { Barrel, Crate, Street } from "./Street";
import WJ from "./words.json";

const WORDS = WJ.words as Word[];
const W = (w: string) => WORDS.find((x) => x[0].replace(/[^a-z]/g, "") === w)![1];
export const KEY_END = WORDS[WORDS.length - 1][2] + 0.75;
export const KEY_FRAMES = Math.ceil(KEY_END * 30);
const CHUNKS = makeChunks(WORDS, KEY_END);

const GRAN = CAST.elder;
const KID = CAST.kid;
const GP: V3 = [1.0, 0.16, -3.3];
const KP: V3 = [3.1, 0.16, -3.6];
const GH = headOf(GP, GRAN.height, GRAN.build);
const KH = headOf(KP, KID.height, KID.build);
const MID: V3 = [(GH[0] + KH[0]) / 2, 1.2, (GH[2] + KH[2]) / 2];

const L1 = aim([0.2, 1.45, -0.9], GH, 44, 0.38);
const L2 = aim([2.0, 1.05, -1.4], KH, 46, 0.36);
const L4 = aim([4.4, 1.15, -1.5], KH, 44, 0.36);
const L5 = aim([6.0, 1.4, -1.2], [2.35, 1.05, -3.45], 46, 0.4);

const BEATS: Beat[] = [
  { t: W("lost"), move: "PUSH", dur: 0.63 },
  { t: W("key"), move: "PUNCH", dur: 0.2 },
  { t: W("sam") - 0.2, move: "TO", dur: 0.7 },
  { t: W("searched"), move: "ORBIT_R", dur: 0.63 },
  { t: W("crate"), move: "PUSH", dur: 0.5 },
  { t: W("nothing") - 0.1, move: "PUNCH", dur: 0.2 },
  { t: W("nothing"), move: "SHAKE", dur: 0.4 },
  { t: W("then") - 0.2, move: "TO", dur: 0.7 },
  { t: W("checked"), move: "PUSH", dur: 0.5 },
  { t: W("pocket"), move: "PUSH", dur: 0.4 },
  { t: W("oops") - 0.2, move: "TO", dur: 0.6 },
  { t: W("oops") + 0.45, move: "PUSH", dur: 0.6 },
];
const PRMS: (BeatPrm | undefined)[] = [
  { frac: 0.14 }, { frac: 0.08 }, { to: L2 }, { deg: 16 }, { frac: 0.12 }, { frac: 0.1 }, undefined,
  { to: L4 }, { frac: 0.08 }, { frac: 0.06 }, { to: L5 }, { frac: 0.1 },
];

const sm = (a: number, b: number, t: number) => {
  const u = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return u * u * (3 - 2 * u);
};

export const LostKey: React.FC<{ sub?: boolean }> = ({ sub = false }) => {
  const ready = useFonts();
  const g = useCurrentFrame();
  if (!ready) return <AbsoluteFill style={{ background: "#1a1220" }} />;
  const { n, fp } = sub ? subFrame(g) : { n: g, fp: g };
  const t = fp / 30;
  const p = poseAt(L1, BEATS, 0, t, PRMS);
  const cam = withShake(p, p.shake);
  const m = moodOf("golden");

  // grandma: worried hands to cheeks, then angry hands on hips at the reveal
  const reveal = sm(W("oops") - 0.1, W("oops") + 0.25, t);
  const gWorry = 1 - reveal;
  const gArm: [number, number] = [20 * gWorry + 38 * reveal, 120 * gWorry + 70 * reveal];
  // kid: bends into the crates, shrugs on "nothing", looks down at "pocket", raises the key on "oops"
  const search = sm(W("sam"), W("searched"), t) * (1 - sm(W("nothing") - 0.15, W("nothing"), t));
  const shrug = sm(W("nothing") - 0.15, W("nothing") + 0.05, t) * (1 - sm(W("then"), W("checked"), t));
  const down = sm(W("checked") - 0.1, W("pocket"), t) * (1 - reveal);
  const raise = reveal;
  const rummage = Math.sin(t * 9) * 8 * search;
  const kArmR: [number, number] = [
    12 + 40 * search + rummage + 55 * shrug + 6 * down + 150 * raise,
    10 + 30 * search + 70 * shrug + 60 * down + 10 * raise,
  ];
  const kArmL: [number, number] = [12 + 40 * search - rummage + 55 * shrug, 10 + 30 * search + 70 * shrug];

  return (
    <AbsoluteFill style={{ background: "#1a1220" }}>
      <View mood={m} cam={cam} t={t} focus={t < W("sam") ? GH : t < W("oops") - 0.2 ? KH : MID} blur={1.2}>
        <Street lamp={0.3} />
        <Crate p={[2.6, 0.16, -4.2]} s={0.5} yaw={0.2} />
        <Crate p={[4.1, 0.16, -4.4]} s={0.42} yaw={-0.4} />
        <Barrel p={[4.6, 0.16, -3.6]} />
        <Character3D
          {...GRAN}
          position={GP}
          yaw={0.35}
          t={t}
          face={{ eyes: reveal > 0.5 ? "angry" : "wide", mouth: reveal > 0.5 ? "frown" : "o", brows: reveal > 0.5 ? "angry" : "worried", sweat: reveal < 0.5 }}
          pose={{ armL: gArm, armR: gArm, armLFwd: 75 * gWorry, armRFwd: 75 * gWorry, headTilt: 4 * Math.sin(t * 2) * gWorry }}
          faceCamera={cam.pos}
        />
        <Character3D
          {...KID}
          position={KP}
          yaw={-0.5 + 0.9 * search}
          t={t}
          face={{
            eyes: raise > 0.5 ? "wide" : down > 0.5 ? "wide" : shrug > 0.5 ? "half" : "open",
            mouth: raise > 0.5 ? "grin" : down > 0.5 ? "o" : shrug > 0.5 ? "flat" : "open",
            brows: raise > 0.5 ? "raised" : shrug > 0.5 ? "neutral" : "worried",
            look: -0.3 * raise,
            flush: 0.6 * raise,
          }}
          pose={{
            armL: kArmL,
            armR: kArmR,
            armLFwd: 30 * search,
            armRFwd: 30 * search + 50 * down + 10 * raise,
            lean: 18 * search + 8 * down,
            headNod: 22 * down + 10 * search,
            headTilt: 8 * shrug,
            bob: raise * Math.abs(Math.sin(t * 6)) * 6,
          }}
          hold={t > W("checked") ? "key" : null}
          faceCamera={cam.pos}
        />
        <CastLight at={t < W("sam") ? GH : KH} cam={cam.pos} mood={m} />
      </View>
      <Captions chunks={CHUNKS} t={n / 30} until={KEY_END - 0.35} accent={new Set(["key.", "oops."])} accentColor="#ffd84a" />
      {!sub ? <Audio src={staticFile("vo.wav")} /> : null}
    </AbsoluteFill>
  );
};
