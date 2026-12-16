// "Ball guy": the POV-meme stick figure in 3D. White ball head with a drawn cartoon face (canvas decal), orange hard
// hat, black RUBBER-HOSE body: spine, arms and legs are smooth bezier tubes (no visible joints), arms solved with a
// stretchy 2-bone IK. Head squash & stretch, hat lag/pop. Everything is a pure function of its props.
import React from "react";
import * as THREE from "three";
import { canvasTex, cylG, M, mat, sphG, torG } from "../inkbeat/core/kit";
const toonMat = (c: string) => mat({ c });
import type { V3 } from "../inkbeat/types";
import { refFaceMat } from "./refFace";
import type { RefFace } from "./refFace";

export type Eyes = "sad" | "open" | "wide" | "cry" | "hype" | "laugh" | "scream" | "happy" | "angry";
export type MouthShape = "sing" | "o" | "grin" | "laugh" | "scream" | "wail" | "smile";

const V = (a: V3) => new THREE.Vector3(...a);
const STICK = "#141218";
export const HEAD_R = 0.19;
const LIMB_R = 0.021;
// t-shirt body (lathe: wider at the chest, slightly narrower at the waist) and shorts
const SHIRT_GEO = new THREE.LatheGeometry(
  [[0.0, -0.17], [0.1, -0.17], [0.098, -0.1], [0.104, 0.04], [0.112, 0.13], [0.095, 0.19], [0.045, 0.22], [0.0, 0.22]].map(([x, y]) => new THREE.Vector2(x, y)),
  28,
);
// reference-style bodies: his narrow white block torso, her black dress flaring over the knees
const REF_TORSO = new THREE.LatheGeometry(
  [[0.0, -0.215], [0.058, -0.215], [0.062, -0.18], [0.062, 0.12], [0.056, 0.19], [0.03, 0.22], [0.0, 0.225]].map(([x, y]) => new THREE.Vector2(x, y)),
  24,
);
const REF_DRESS = new THREE.LatheGeometry(
  [[0.0, -0.34], [0.15, -0.34], [0.12, -0.2], [0.075, -0.02], [0.06, 0.1], [0.06, 0.17], [0.035, 0.215], [0.0, 0.22]].map(([x, y]) => new THREE.Vector2(x, y)),
  28,
);
const SLEEVE_GEO = new THREE.CylinderGeometry(0.042, 0.05, 0.13, 18);
const SHORTS_GEO = new THREE.CylinderGeometry(0.1, 0.12, 0.13, 24);

// ------------------------------------------------------------------ face texture
const INK = "#141216";
const MOUTH_IN = "#4a0e1a";
const TONGUE = "#ff5a78";

const drawFace = (g: CanvasRenderingContext2D, eyes: Eyes, shape: MouthShape, lvl: number, blush: boolean) => {
  g.clearRect(0, 0, 512, 512);
  g.lineCap = "round";
  g.lineJoin = "round";
  g.strokeStyle = INK;
  g.fillStyle = INK;
  const open = lvl / 7;
  const ey = 232;
  if (blush) {
    for (const s of [-1, 1]) {
      const gr = g.createRadialGradient(256 + s * 118, 318, 4, 256 + s * 118, 318, 46);
      gr.addColorStop(0, "rgba(255,90,120,0.75)");
      gr.addColorStop(1, "rgba(255,90,120,0)");
      g.fillStyle = gr;
      g.beginPath();
      g.ellipse(256 + s * 118, 318, 52, 34, 0, 0, Math.PI * 2);
      g.fill();
    }
    g.fillStyle = INK;
  }
  for (const s of [-1, 1]) {
    const ex = 256 + s * 66;
    // ---- brows
    g.lineWidth = 10;
    g.beginPath();
    if (eyes === "angry") {
      g.lineWidth = 14;
      g.moveTo(ex - s * 38, ey - 40);
      g.lineTo(ex + s * 34, ey - 76);
    } else if (eyes === "hype") {
      g.moveTo(ex - s * 34, ey - 70);
      g.lineTo(ex + s * 30, ey - 48);
    } else if (eyes === "wide" || eyes === "scream") {
      g.arc(ex, ey - 46, 38, Math.PI * 1.2, Math.PI * 1.8);
    } else if (eyes === "laugh" || eyes === "happy") {
      g.arc(ex, ey - 40, 34, Math.PI * 1.15, Math.PI * 1.85);
    } else {
      g.moveTo(ex - s * 36, ey - 74);
      g.quadraticCurveTo(ex, ey - 60, ex + s * 34, ey - 44);
    }
    g.stroke();
    // ---- eyes
    if (eyes === "open" || eyes === "happy" || eyes === "angry") {
      const h = eyes === "happy" ? 30 : 26;
      g.beginPath();
      g.ellipse(ex, ey, 18, h, 0, 0, Math.PI * 2);
      g.fill();
      g.fillStyle = "#ffffff";
      g.beginPath();
      g.arc(ex + 6, ey - 10, 7, 0, Math.PI * 2);
      g.fill();
      g.beginPath();
      g.arc(ex - 6, ey + 10, 3.5, 0, Math.PI * 2);
      g.fill();
      g.fillStyle = INK;
    } else if (eyes === "wide" || eyes === "scream") {
      const r = eyes === "scream" ? 44 : 36;
      g.fillStyle = "#ffffff";
      g.lineWidth = 7;
      g.beginPath();
      g.arc(ex, ey - 4, r, 0, Math.PI * 2);
      g.fill();
      g.stroke();
      g.fillStyle = INK;
      g.beginPath();
      g.arc(ex, ey - 2, eyes === "scream" ? 6 : 9, 0, Math.PI * 2);
      g.fill();
    } else if (eyes === "hype") {
      g.lineWidth = 11;
      g.beginPath();
      g.moveTo(ex - 26, ey - 16);
      g.lineTo(ex, ey + 2);
      g.lineTo(ex + 26, ey - 16);
      g.stroke();
    } else if (eyes === "laugh") {
      // squeezed ^ ^ arcs + tears of joy
      g.lineWidth = 12;
      g.beginPath();
      g.arc(ex, ey + 14, 28, Math.PI * 1.1, Math.PI * 1.9);
      g.stroke();
      g.fillStyle = "rgba(90,180,255,0.95)";
      g.beginPath();
      g.ellipse(ex + s * 38, ey + 14, 9, 14, s * 0.4, 0, Math.PI * 2);
      g.fill();
      g.fillStyle = INK;
    } else {
      // sad / cry: heavy droopy closed lids
      g.lineWidth = 11;
      g.beginPath();
      g.moveTo(ex - 30, ey - 4 + s * 5);
      g.quadraticCurveTo(ex, ey + 18, ex + 30, ey - 4 - s * 5);
      g.stroke();
      g.lineWidth = 6;
      g.beginPath();
      g.moveTo(ex - 22, ey + 18);
      g.quadraticCurveTo(ex, ey + 26, ex + 22, ey + 18);
      g.stroke();
      if (eyes === "cry") {
        // two waterfalls
        g.fillStyle = "rgba(80,170,255,0.95)";
        g.beginPath();
        g.moveTo(ex - 16, ey + 20);
        g.lineTo(ex + 16, ey + 20);
        g.bezierCurveTo(ex + 20, 360, ex + 30, 430, ex + 26, 512);
        g.lineTo(ex - 26, 512);
        g.bezierCurveTo(ex - 30, 430, ex - 20, 360, ex - 16, ey + 20);
        g.fill();
        g.fillStyle = "rgba(255,255,255,0.7)";
        g.fillRect(ex - 4, ey + 40, 5, 160);
        g.fillStyle = INK;
      }
    }
  }
  // ---- mouth
  const my = 330;
  g.lineWidth = 8;
  const fillOpen = (path: () => void, tongueY: number, tongueW: number, teeth: number) => {
    g.fillStyle = MOUTH_IN;
    g.beginPath();
    path();
    g.fill();
    g.save();
    g.clip();
    if (teeth > 0) {
      g.fillStyle = "#ffffff";
      g.fillRect(150, my - 40, 212, teeth + 40);
    }
    g.fillStyle = TONGUE;
    g.beginPath();
    g.ellipse(256, tongueY, tongueW, tongueW * 0.6, 0, 0, Math.PI * 2);
    g.fill();
    g.restore();
    g.beginPath();
    path();
    g.stroke();
  };
  if (shape === "o") {
    const r = 18 + 30 * open;
    fillOpen(() => g.ellipse(256, my + 10, r * 0.78, r, 0, 0, Math.PI * 2), my + 10 + r * 0.7, r * 0.55, 0);
  } else if (shape === "scream") {
    const h = 60 + 90 * open;
    fillOpen(() => g.ellipse(256, my + h * 0.45, 44 + 14 * open, h * 0.6, 0, 0, Math.PI * 2), my + h * 0.85, 34, 0);
  } else if (shape === "laugh" || shape === "grin") {
    // big cartoon D-mouth: flat-ish top lip with teeth, deep round bottom with tongue
    const big = shape === "laugh" ? 1 : 0.7;
    const w = (78 + 22 * open) * big;
    const h = (40 + 110 * open) * big;
    fillOpen(
      () => {
        g.moveTo(256 - w, my - 18);
        g.quadraticCurveTo(256, my - 4, 256 + w, my - 18);
        g.bezierCurveTo(256 + w * 0.95, my + h * 0.9, 256 + w * 0.35, my + h, 256, my + h);
        g.bezierCurveTo(256 - w * 0.35, my + h, 256 - w * 0.95, my + h * 0.9, 256 - w, my - 18);
      },
      my + h * 0.92,
      w * 0.52,
      14,
    );
  } else if (shape === "wail") {
    // crying "WAAAH": big downturned open mouth
    const w = 60 + 16 * open;
    const h = 50 + 80 * open;
    fillOpen(
      () => {
        g.moveTo(256 - w, my + 30);
        g.quadraticCurveTo(256, my - 36, 256 + w, my + 30);
        g.bezierCurveTo(256 + w * 0.8, my + h, 256 - w * 0.8, my + h, 256 - w, my + 30);
      },
      my + h * 0.8,
      w * 0.45,
      0,
    );
  } else if (shape === "smile") {
    g.lineWidth = 10;
    g.beginPath();
    g.arc(256, my - 30, 60, Math.PI * 0.2, Math.PI * 0.8);
    g.stroke();
  } else {
    // sad singing: a downturned mouth that opens with the song (bigger range)
    const w = 32 + 22 * open;
    const h = 6 + 90 * open;
    fillOpen(
      () => {
        g.moveTo(256 - w, my + 14);
        g.quadraticCurveTo(256, my - 14 - h * 0.12, 256 + w, my + 14);
        g.bezierCurveTo(256 + w * 0.85, my + 14 + h, 256 - w * 0.85, my + 14 + h, 256 - w, my + 14);
      },
      my + 14 + h * 0.85,
      w * 0.55,
      0,
    );
  }
};

const faceMats = new Map<string, THREE.MeshBasicMaterial>();
const faceMat = (eyes: Eyes, shape: MouthShape, m: number, blush: boolean) => {
  const lvl = Math.max(0, Math.min(7, Math.round(m * 7)));
  const key = `${eyes}|${shape}|${lvl}|${blush ? 1 : 0}`;
  let mat = faceMats.get(key);
  if (!mat) {
    const tex = canvasTex(`face2|${key}`, 512, 512, (g) => drawFace(g, eyes, shape, lvl, blush));
    mat = new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 });
    faceMats.set(key, mat);
  }
  return mat;
};
const FACE_GEO = new THREE.SphereGeometry(HEAD_R * 1.004, 48, 36, Math.PI / 2 - 0.95, 1.9, 0.55, 2.0);
const DOME_GEO = new THREE.SphereGeometry(HEAD_R * 1.07, 36, 16, 0, Math.PI * 2, 0, Math.PI / 2);

// ------------------------------------------------------------------ rubber-hose tubes
const hoseCache = new Map<string, THREE.TubeGeometry>();
const q3 = (v: THREE.Vector3) => `${v.x.toFixed(3)},${v.y.toFixed(3)},${v.z.toFixed(3)}`;
const hoseGeo = (a: THREE.Vector3, c: THREE.Vector3, b: THREE.Vector3, r: number) => {
  const key = `${q3(a)}|${q3(c)}|${q3(b)}|${r}`;
  let g = hoseCache.get(key);
  if (!g) {
    if (hoseCache.size > 600) {
      hoseCache.forEach((x) => x.dispose());
      hoseCache.clear();
    }
    g = new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(a, c, b), 28, r, 12, false);
    hoseCache.set(key, g);
  }
  return g;
};
let _sm: THREE.Material | null = null;
const stickMat = () => (_sm ??= new THREE.MeshBasicMaterial({ color: STICK }));
/** a smooth bent limb from a through (≈) mid to b, with round caps */
const Hose: React.FC<{ a: THREE.Vector3; mid: THREE.Vector3; b: THREE.Vector3; r?: number }> = ({ a, mid, b, r = LIMB_R }) => {
  // control point so the quadratic curve passes through `mid` at its middle
  const c = mid.clone().multiplyScalar(2).sub(a.clone().add(b).multiplyScalar(0.5));
  return (
    <>
      <mesh geometry={hoseGeo(a, c, b, r)} material={stickMat()} castShadow />
      <mesh geometry={sphG(r, 12)} material={stickMat()} position={a} />
      <mesh geometry={sphG(r, 12)} material={stickMat()} position={b} />
    </>
  );
};

/** stretchy 2-bone IK: shoulder s, target t, bones a,b, pole = direction the elbow bends toward.
 *  Past full reach the limb stretches (cartoon) up to 1.3x. */
export const ik = (s: THREE.Vector3, t: THREE.Vector3, a: number, b: number, pole: THREE.Vector3) => {
  const d = t.clone().sub(s);
  const dir = d.clone().normalize();
  const reach = a + b;
  const L = Math.min(d.length(), reach * 1.3);
  const k = L > reach * 0.999 ? L / (reach * 0.999) : 1;
  const A = a * k;
  const B = b * k;
  const Lc = Math.min(L, (A + B) * 0.999);
  const x = (A * A - B * B + Lc * Lc) / (2 * Lc);
  const h = Math.sqrt(Math.max(0, A * A - x * x));
  const p = pole.clone().sub(dir.clone().multiplyScalar(pole.dot(dir))).normalize();
  const elbow = s.clone().add(dir.clone().multiplyScalar(x)).add(p.multiplyScalar(h));
  const hand = s.clone().add(dir.clone().multiplyScalar(L));
  return { elbow, hand };
};

export type GuyProps = {
  hip: V3;
  neck: V3;
  /** head rotation: nod (x), yaw (y), tilt (z), radians */
  headRot?: V3;
  handL: V3;
  handR: V3;
  /** elbow bend hints (world directions); default out, down and back */
  poleL?: V3;
  poleR?: V3;
  eyes: Eyes;
  mouth: MouthShape;
  open: number;
  blush?: boolean;
  /** head squash (+) / stretch (-) */
  squash?: number;
  /** hat offset relative to the head (lag / pop): [x, y, z] and extra tilt */
  hatOff?: V3;
  hatTilt?: number;
  /** standing: world feet positions (legs solved with IK, knees bend forward). Omit = seated legs */
  feet?: [V3, V3];
  /** headwear: orange hard hat (default) or a backwards cap + big headphones */
  hat?: "hard" | "cap" | "none" | "baseball" | "bun";
  /** funny extras */
  headScale?: number;
  nose?: string; // colour of a round cartoon nose
  ears?: boolean;
  mustache?: boolean;
  hair?: "three" | "spike";
  glasses?: boolean;
  belly?: string; // colour of a round belly / vest
  bellySize?: number;
  hatColor?: string;
  /** look: classic stick (default) | gloves (white cartoon gloves + sneakers) | outfit (gloves + sneakers + t-shirt & shorts) */
  look?: "classic" | "gloves" | "outfit" | "refman" | "refwoman";
  /** reference-style face (before/after marriage) instead of the meme face */
  ref?: RefFace;
  shirt?: string;
  shoe?: string;
  children?: React.ReactNode;
};

export const ARM = 0.27;
const shoulder = (p: GuyProps, side: "L" | "R") => V(p.neck).add(new THREE.Vector3(side === "R" ? 0.1 : -0.1, -0.06, 0));
export const handOf = (p: GuyProps, side: "L" | "R") => {
  const pole = p[side === "R" ? "poleR" : "poleL"] ?? [side === "R" ? 1 : -1, -0.6, -0.4];
  return ik(shoulder(p, side), V(side === "R" ? p.handR : p.handL), ARM, ARM, V(pole));
};

export const BallGuy: React.FC<GuyProps> = (p) => {
  const hip = V(p.hip);
  const neck = V(p.neck);
  const up = neck.clone().sub(hip).normalize();
  const hs = p.headScale ?? 1;
  const headC = neck.clone().add(up.clone().multiplyScalar(HEAD_R * 0.9 * hs));
  const r = p.headRot ?? [0, 0, 0];
  const sq = p.squash ?? 0;
  // spine bends with the lean: the middle sits a little behind the straight line
  const spineMid = hip.clone().add(neck).multiplyScalar(0.5).add(new THREE.Vector3(0, 0, -0.03));
  const arms = (["L", "R"] as const).map((side) => {
    const sh = shoulder(p, side);
    const { elbow, hand } = handOf(p, side);
    return { side, sh, elbow, hand };
  });
  const legs = [-1, 1].map((s, i) => {
    const h = hip.clone().add(new THREE.Vector3(s * ((p.look ?? "classic") === "classic" ? 0.07 : 0.035), 0, 0));
    if (p.feet) {
      const foot = V(p.feet[i]);
      const { elbow: knee } = ik(h, foot, 0.41, 0.41, new THREE.Vector3(s * 0.15, 0, 1));
      // hose mid-point: push the knee a bit further so the bend reads as a smooth rubber arc
      return { h, knee: knee.clone().add(new THREE.Vector3(0, 0, 0.02)), foot: foot.clone().add(new THREE.Vector3(0, 0.0, 0.03)) };
    }
    const foot = h.clone().add(new THREE.Vector3(s * 0.05, -0.38, 0.5));
    const knee = h.clone().add(new THREE.Vector3(s * 0.04, 0.06, 0.38));
    return { h, knee, foot };
  });
  const hatOff = p.hatOff ?? [0, 0, 0];
  const look = p.look ?? "classic";
  const limb = look === "classic" ? LIMB_R : look === "refman" || look === "refwoman" ? 0.017 : 0.026;
  return (
    <group>
      <Hose a={hip} mid={spineMid} b={neck} r={0.025} />
      {look === "refman" ? (
        <mesh geometry={REF_TORSO} material={toonMat("#ffffff")} position={hip.clone().add(neck).multiplyScalar(0.5)} quaternion={new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), up)} castShadow />
      ) : null}
      {look === "refwoman" ? (
        <mesh geometry={REF_DRESS} material={toonMat("#16151a")} position={hip.clone().add(neck).multiplyScalar(0.5)} quaternion={new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), up)} castShadow />
      ) : null}
      {p.belly ? (
        <mesh geometry={sphG(0.16 * (p.bellySize ?? 1), 28)} material={toonMat(p.belly)} position={hip.clone().lerp(neck, 0.42).add(new THREE.Vector3(0, 0, 0.03 * (p.bellySize ?? 1)))} scale={[1, 1.12, 0.95]} castShadow />
      ) : null}
      {(p.look ?? "classic") !== "classic" ? <mesh geometry={sphG(0.03, 14)} material={stickMat()} position={hip} /> : null}
      {look !== "classic" ? (
        <>
          {/* t-shirt: tapered body around the spine + short sleeves on the shoulders */}
          {look === "outfit" ? (
            <group>
              <mesh geometry={SHIRT_GEO} material={toonMat(p.shirt ?? "#19b8a6")} position={hip.clone().add(neck).multiplyScalar(0.5).add(new THREE.Vector3(0, -0.01, -0.005))} quaternion={new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), up)} castShadow />
              {arms.map((a) => (
                <mesh key={a.side} geometry={SLEEVE_GEO} material={toonMat(p.shirt ?? "#19b8a6")} position={a.sh.clone().lerp(a.elbow, 0.3)} quaternion={new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), a.elbow.clone().sub(a.sh).normalize())} castShadow />
              ))}
              {/* shorts */}
              <mesh geometry={SHORTS_GEO} material={toonMat("#2f3d8f")} position={hip.clone().add(new THREE.Vector3(0, -0.03, 0))} castShadow />
            </group>
          ) : null}
        </>
      ) : null}
      {arms.map((a) => (
        <group key={a.side}>
          {look === "classic" ? (
            <Hose a={neck.clone().add(new THREE.Vector3(0, -0.06, 0))} mid={a.sh.clone().add(new THREE.Vector3(0, 0.01, 0)).lerp(neck, 0.35)} b={a.sh} r={limb} />
          ) : (
            // straight, level shoulder line (no hunched arc); round joint so the arm leaves it smoothly
            <>
            <mesh geometry={sphG(limb * 1.05, 14)} material={stickMat()} position={a.sh} />
            <Hose a={neck.clone().add(new THREE.Vector3(0, -0.06, 0))} mid={neck.clone().add(new THREE.Vector3(0, -0.06, 0)).lerp(a.sh, 0.5)} b={a.sh} r={limb} />
            </>
          )}
          <Hose a={a.sh} mid={a.elbow} b={a.hand} r={limb} />
          {look === "classic" || look === "refman" || look === "refwoman" ? (
            <mesh geometry={sphG(0.034, 16)} material={stickMat()} position={a.hand} scale={[1, 0.92, 1.1]} castShadow />
          ) : (
            <group position={a.hand}>
              {/* white cartoon glove: puffy palm, cuff ring and a thumb */}
              <mesh geometry={sphG(0.05, 20)} material={toonMat("#ffffff")} scale={[1, 1.05, 0.85]} castShadow />
              <mesh geometry={sphG(0.022, 12)} material={toonMat("#ffffff")} position={[a.side === "R" ? -0.035 : 0.035, 0.022, 0.02]} castShadow />
              <mesh geometry={cylG(0.03, 0.034, 0.03, 16)} material={toonMat("#ffffff")} position={a.sh.clone().sub(a.hand).normalize().multiplyScalar(0.05)} quaternion={new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), a.sh.clone().sub(a.hand).normalize())} />
            </group>
          )}
        </group>
      ))}
      {legs.map((l, i) => (
        <group key={i}>
          <Hose a={l.h} mid={l.knee} b={l.foot} r={limb} />
          {look === "classic" || look === "refman" || look === "refwoman" ? (
            <mesh geometry={sphG(0.045, 14)} material={stickMat()} position={l.foot} scale={[0.8, 0.55, 1.5]} />
          ) : (
            <group position={l.foot}>
              {/* chunky sneaker: coloured upper + white sole */}
              <mesh geometry={sphG(0.075, 22)} material={toonMat(p.shoe ?? "#e8182f")} position={[0, 0.03, 0.045]} scale={[0.9, 0.7, 1.55]} castShadow />
              <mesh geometry={sphG(0.075, 22)} material={toonMat("#f4f4f4")} position={[0, 0.0, 0.05]} scale={[0.98, 0.32, 1.66]} castShadow />
              <mesh geometry={sphG(0.02, 10)} material={toonMat("#ffffff")} position={[0, 0.07, 0.07]} scale={[1.6, 0.5, 1]} />
            </group>
          )}
        </group>
      ))}
      {/* head (squash & stretch around its bottom) */}
      <group position={headC} rotation={[r[0], r[1], r[2]]} scale={[hs, hs, hs]}>
        <group scale={[1 + sq * 0.6, 1 - sq, 1 + sq * 0.6]}>
          <M g={sphG(HEAD_R, 48)} c="#f4f1ea" />
          <mesh geometry={FACE_GEO} material={p.ref ? refFaceMat(p.ref) : faceMat(p.eyes, p.mouth, p.open, !!p.blush)} renderOrder={2} />
        </group>
        {p.ears ? [-1, 1].map((k) => <M key={k} g={sphG(0.062, 18)} c="#f4f1ea" p={[k * HEAD_R * 0.98, -0.005, -0.01]} s={[0.42, 0.85, 0.62]} />) : null}
        {p.nose ? <M g={sphG(0.042, 20)} c={p.nose} p={[0, -0.012, HEAD_R * 0.99]} s={[1.05, 0.9, 0.95]} /> : null}
        {p.mustache
          ? [-1, 1].map((k) => <M key={k} g={sphG(0.05, 18)} c="#1a1214" p={[k * 0.045, -0.052, HEAD_R * 0.93]} r={[0, 0, k * 0.35]} s={[1.25, 0.42, 0.55]} />)
          : null}
        {p.glasses ? (
          <group position={[0, 0.03, HEAD_R * 0.97]}>
            {[-1, 1].map((k) => (
              <M key={k} g={torG(0.05, 0.008, Math.PI * 2)} c="#1a1214" p={[k * 0.062, 0, 0]} />
            ))}
            <M g={cylG(0.006, 0.006, 0.026, 8)} c="#1a1214" p={[0, 0.006, 0.004]} r={[0, 0, Math.PI / 2]} />
          </group>
        ) : null}
        {p.hair === "three"
          ? [-1, 0, 1].map((k) => (
              <Hose key={k} a={new THREE.Vector3(k * 0.035, HEAD_R * 0.97, 0)} mid={new THREE.Vector3(k * 0.06, HEAD_R * 1.25, 0.02)} b={new THREE.Vector3(k * 0.1 + 0.03, HEAD_R * 1.32, 0.05)} r={0.006} />
            ))
          : null}
        {p.hair === "spike"
          ? [-2, -1, 0, 1, 2].map((k) => (
              <mesh key={k} geometry={cylG(0.0, 0.035, 0.13, 10)} material={stickMat()} position={[k * 0.045, HEAD_R * 0.95 + 0.04 - Math.abs(k) * 0.015, -0.01]} rotation={[-0.25, 0, -k * 0.32]} />
            ))
          : null}
        {p.hat === "baseball" ? (
          <group position={[hatOff[0], HEAD_R * 0.22 + hatOff[1], -0.01 + hatOff[2]]} rotation={[-0.2, 0, 0.12 + (p.hatTilt ?? 0)]}>
            <M g={DOME_GEO} c={p.hatColor ?? "#5e2414"} s={[1.0, 0.86, 1.0]} />
            <group position={[0.05, 0.012, HEAD_R * 0.86]} rotation={[0.12, 0.55, 0]}>
              <M g={cylG(HEAD_R * 0.72, HEAD_R * 0.72, 0.014, 32, false, 0, Math.PI)} c="#4a1a0e" r={[0, -Math.PI / 2, 0]} s={[1, 1, 1.25]} />
            </group>
            <M g={sphG(0.016, 10)} c="#6e2a16" p={[0, HEAD_R * 0.92, 0]} />
          </group>
        ) : null}
        {p.hat === "bun" ? (
          <group>
            <group rotation={[-0.95, 0, 0.22]}>
              <M g={DOME_GEO} c="#16151a" s={[0.97, 0.97, 0.97]} />
            </group>
            <M g={sphG(HEAD_R * 0.46, 24)} c="#16151a" p={[-HEAD_R * 0.35, HEAD_R * 0.78, -HEAD_R * 0.55]} />
          </group>
        ) : null}
        {p.hat === "none" || p.hat === "baseball" || p.hat === "bun" ? null : p.hat === "cap" ? (
          <group position={[hatOff[0], HEAD_R * 0.3 + hatOff[1], hatOff[2]]} rotation={[-0.18, Math.PI, (p.hatTilt ?? 0)]}>
            <M g={DOME_GEO} c={p.hatColor ?? "#7a2cff"} s={[1.0, 0.7, 1.0]} />
            <M g={cylG(HEAD_R * 0.62, HEAD_R * 0.62, 0.016, 28)} c={p.hatColor ?? "#7a2cff"} p={[0, 0.0, HEAD_R * 0.78]} s={[1, 1, 1.25]} />
            {/* headphones: band over the top + two big cups */}
            <M g={torG(HEAD_R * 1.08, 0.022, Math.PI)} c="#1c1c24" r={[0, 0, 0]} p={[0, -HEAD_R * 0.3, 0.02]} />
            {[-1, 1].map((k) => (
              <group key={k} position={[k * HEAD_R * 1.04, -HEAD_R * 0.32, 0.02]} rotation={[0, 0, Math.PI / 2]}>
                <M g={cylG(0.085, 0.085, 0.07, 28)} c="#ff2e4d" />
                <M g={cylG(0.06, 0.06, 0.076, 24)} c="#1c1c24" />
              </group>
            ))}
          </group>
        ) : (
          <group position={[hatOff[0], HEAD_R * 0.32 * (1 - sq) + hatOff[1], -0.012 + hatOff[2]]} rotation={[-0.12, 0, 0.05 + (p.hatTilt ?? 0)]}>
            <M g={DOME_GEO} c={p.hatColor ?? "#d88a00"} s={[1, 0.82, 1]} />
            <M g={cylG(HEAD_R * 1.13, HEAD_R * 1.16, 0.014, 36)} c="#c87800" p={[0, 0.004, 0.02]} />
            <M g={torG(HEAD_R * 1.05, 0.013, Math.PI)} c="#b86c00" r={[0, Math.PI / 2, 0]} s={[1, 0.82, 1]} />
          </group>
        )}
      </group>
      {p.children}
    </group>
  );
};
