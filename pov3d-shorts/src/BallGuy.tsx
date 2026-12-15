// "Ball guy": the POV-meme stick figure in 3D. White ball head with a drawn face (canvas decal), yellow hard hat,
// black stick body, arms solved with 2-bone IK to hand targets, fists. Everything is a pure function of its props.
import React from "react";
import * as THREE from "three";
import { boxG, canvasTex, cylG, M, sphG, torG } from "../inkbeat/core/kit";
import type { V3 } from "../inkbeat/types";

export type Eyes = "sad" | "open" | "wide" | "cry" | "hype";
export type MouthShape = "sing" | "o" | "grin";

const V = (a: V3) => new THREE.Vector3(...a);
const UP = new THREE.Vector3(0, 1, 0);
const STICK = "#17151a";
const HEAD_R = 0.19;

// ------------------------------------------------------------------ face texture
const drawFace = (g: CanvasRenderingContext2D, eyes: Eyes, shape: MouthShape, lvl: number) => {
  g.clearRect(0, 0, 512, 512);
  g.lineCap = "round";
  g.lineJoin = "round";
  g.strokeStyle = "#141216";
  g.fillStyle = "#141216";
  const ey = 238;
  for (const s of [-1, 1]) {
    const ex = 256 + s * 66;
    g.lineWidth = 9;
    // brows
    g.beginPath();
    if (eyes === "hype") {
      g.moveTo(ex - s * 34, ey - 62);
      g.lineTo(ex + s * 30, ey - 44);
    } else if (eyes === "wide") {
      g.arc(ex, ey - 28, 40, Math.PI * 1.15, Math.PI * 1.85);
    } else {
      // worried: inner end up
      g.moveTo(ex - s * 36, ey - 72);
      g.quadraticCurveTo(ex, ey - 58, ex + s * 34, ey - 44);
    }
    g.stroke();
    // eyes
    if (eyes === "open") {
      g.beginPath();
      g.ellipse(ex, ey, 17, 25, 0, 0, Math.PI * 2);
      g.fill();
      g.fillStyle = "#ffffff";
      g.beginPath();
      g.arc(ex + 6, ey - 9, 6, 0, Math.PI * 2);
      g.fill();
      g.fillStyle = "#141216";
    } else if (eyes === "wide") {
      g.fillStyle = "#ffffff";
      g.lineWidth = 7;
      g.beginPath();
      g.arc(ex, ey, 34, 0, Math.PI * 2);
      g.fill();
      g.stroke();
      g.fillStyle = "#141216";
      g.beginPath();
      g.arc(ex, ey + 2, 9, 0, Math.PI * 2);
      g.fill();
    } else if (eyes === "hype") {
      g.lineWidth = 10;
      g.beginPath();
      g.moveTo(ex - 26, ey - 14);
      g.lineTo(ex + 0, ey + 2);
      g.lineTo(ex - 26 * -1, ey - 14);
      g.stroke();
    } else {
      // sad / cry: heavy closed lids that droop to the outside, small lash line under
      g.lineWidth = 10;
      g.beginPath();
      g.moveTo(ex - 30, ey - 4 + s * 4);
      g.quadraticCurveTo(ex, ey + 16, ex + 30, ey - 4 - s * 4);
      g.stroke();
      g.lineWidth = 6;
      g.beginPath();
      g.moveTo(ex - 22, ey + 16);
      g.quadraticCurveTo(ex, ey + 24, ex + 22, ey + 16);
      g.stroke();
      if (eyes === "cry") {
        g.fillStyle = "rgba(90,170,255,0.92)";
        g.beginPath();
        g.moveTo(ex - 14, ey + 18);
        g.lineTo(ex + 14, ey + 18);
        g.lineTo(ex + 18, 470);
        g.lineTo(ex - 18, 470);
        g.closePath();
        g.fill();
        g.fillStyle = "#141216";
      }
    }
  }
  // mouth
  const my = 350;
  const open = lvl / 5;
  g.lineWidth = 8;
  if (shape === "o") {
    const r = 18 + 22 * open;
    g.fillStyle = "#3a0c14";
    g.beginPath();
    g.ellipse(256, my, r * 0.8, r, 0, 0, Math.PI * 2);
    g.fill();
    g.stroke();
  } else if (shape === "grin") {
    const h = 26 + 46 * open;
    g.fillStyle = "#3a0c14";
    g.beginPath();
    g.moveTo(196, my - 16);
    g.quadraticCurveTo(256, my - 6, 316, my - 16);
    g.quadraticCurveTo(300, my + h, 256, my + h);
    g.quadraticCurveTo(212, my + h, 196, my - 16);
    g.fill();
    g.save();
    g.clip();
    g.fillStyle = "#ffffff";
    g.fillRect(190, my - 30, 140, 24);
    g.fillStyle = "#e0566a";
    g.beginPath();
    g.ellipse(256, my + h, 34, 20, 0, 0, Math.PI * 2);
    g.fill();
    g.restore();
    g.stroke();
  } else {
    // sad singing: a downturned mouth that opens with the song
    const w = 30 + 12 * open;
    const h = 6 + 52 * open;
    g.fillStyle = "#3a0c14";
    g.beginPath();
    g.moveTo(256 - w, my + 10);
    g.quadraticCurveTo(256, my - 14 - h * 0.15, 256 + w, my + 10);
    g.quadraticCurveTo(256 + w * 0.7, my + 10 + h, 256, my + 10 + h);
    g.quadraticCurveTo(256 - w * 0.7, my + 10 + h, 256 - w, my + 10);
    g.fill();
    if (open > 0.3) {
      g.save();
      g.clip();
      g.fillStyle = "#e0566a";
      g.beginPath();
      g.ellipse(256, my + 10 + h, w * 0.7, h * 0.4, 0, 0, Math.PI * 2);
      g.fill();
      g.restore();
    }
    g.stroke();
  }
};

const faceMats = new Map<string, THREE.MeshBasicMaterial>();
const faceMat = (eyes: Eyes, shape: MouthShape, m: number) => {
  const lvl = Math.max(0, Math.min(5, Math.round(m * 5)));
  const key = `${eyes}|${shape}|${lvl}`;
  let mat = faceMats.get(key);
  if (!mat) {
    const tex = canvasTex(`face|${key}`, 512, 512, (g) => drawFace(g, eyes, shape, lvl));
    mat = new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 });
    faceMats.set(key, mat);
  }
  return mat;
};
const FACE_GEO = new THREE.SphereGeometry(HEAD_R * 1.004, 40, 30, Math.PI / 2 - 0.95, 1.9, 0.55, 1.95);
const DOME_GEO = new THREE.SphereGeometry(HEAD_R * 1.07, 32, 14, 0, Math.PI * 2, 0, Math.PI / 2);

// ------------------------------------------------------------------ sticks and IK
const Stick: React.FC<{ a: THREE.Vector3; b: THREE.Vector3; r?: number }> = ({ a, b, r = 0.02 }) => {
  const d = b.clone().sub(a);
  const len = Math.max(0.001, d.length());
  const q = new THREE.Quaternion().setFromUnitVectors(UP, d.clone().normalize());
  const mid = a.clone().add(b).multiplyScalar(0.5);
  return <mesh geometry={cylG(r, r, len, 10)} material={stickMat()} position={mid} quaternion={q} castShadow />;
};
let _sm: THREE.Material | null = null;
const stickMat = () => (_sm ??= new THREE.MeshBasicMaterial({ color: STICK }));

/** 2-bone IK: shoulder s, target t, bone lengths a,b, pole hint p (world direction the elbow bends toward) */
export const ik = (s: THREE.Vector3, t: THREE.Vector3, a: number, b: number, pole: THREE.Vector3) => {
  const d = t.clone().sub(s);
  const dir = d.clone().normalize();
  const L = Math.min(d.length(), a + b - 1e-3);
  const x = (a * a - b * b + L * L) / (2 * L);
  const h = Math.sqrt(Math.max(0, a * a - x * x));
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
  eyes: Eyes;
  mouth: MouthShape;
  open: number;
  /** knees forward direction length */
  seated?: boolean;
  /** called with the solved right hand (world in the parent frame) so props can follow */
  children?: React.ReactNode;
};

export const ARM = 0.27;

export const handOf = (p: GuyProps, side: "L" | "R") => {
  const n = V(p.neck);
  const s = n.clone().add(new THREE.Vector3(side === "R" ? 0.11 : -0.11, -0.05, 0));
  const pole = new THREE.Vector3(side === "R" ? 1 : -1, -0.6, -0.4);
  return ik(s, V(side === "R" ? p.handR : p.handL), ARM, ARM, pole);
};

export const BallGuy: React.FC<GuyProps> = (p) => {
  const hip = V(p.hip);
  const neck = V(p.neck);
  const up = neck.clone().sub(hip).normalize();
  const headC = neck.clone().add(up.clone().multiplyScalar(HEAD_R * 0.92));
  const r = p.headRot ?? [0, 0, 0];
  const arms = (["L", "R"] as const).map((side) => {
    const sh = neck.clone().add(new THREE.Vector3(side === "R" ? 0.11 : -0.11, -0.05, 0));
    const { elbow, hand } = handOf(p, side);
    return { side, sh, elbow, hand };
  });
  const legs = [-1, 1].map((s) => {
    const h = hip.clone().add(new THREE.Vector3(s * 0.07, 0, 0));
    const knee = h.clone().add(new THREE.Vector3(s * 0.03, 0.05, 0.4));
    const foot = knee.clone().add(new THREE.Vector3(0, -0.42, 0.08));
    return { h, knee, foot };
  });
  return (
    <group>
      {/* body: one stick from hip to neck, shoulders bar */}
      <Stick a={hip} b={neck} r={0.024} />
      <Stick a={arms[0].sh} b={arms[1].sh} r={0.02} />
      {arms.map((a) => (
        <group key={a.side}>
          <Stick a={a.sh} b={a.elbow} />
          <Stick a={a.elbow} b={a.hand} />
          <mesh geometry={sphG(0.02, 10)} material={stickMat()} position={a.elbow} />
          {/* fist */}
          <mesh geometry={sphG(0.036, 14)} material={stickMat()} position={a.hand} scale={[1, 0.9, 1.1]} castShadow />
        </group>
      ))}
      {legs.map((l, i) => (
        <group key={i}>
          <Stick a={l.h} b={l.knee} />
          <Stick a={l.knee} b={l.foot} />
          <mesh geometry={boxG(0.07, 0.04, 0.14)} material={stickMat()} position={l.foot.clone().add(new THREE.Vector3(0, 0, 0.04))} />
        </group>
      ))}
      {/* head */}
      <group position={headC} rotation={[r[0], r[1], r[2]]}>
        <M g={sphG(HEAD_R, 40)} c="#f3f0ea" />
        <mesh geometry={FACE_GEO} material={faceMat(p.eyes, p.mouth, p.open)} renderOrder={2} />
        {/* hard hat: dome, brim, ridge */}
        <group position={[0, HEAD_R * 0.32, -0.012]} rotation={[-0.12, 0, 0.05]}>
          <M g={DOME_GEO} c="#d88a00" s={[1, 0.82, 1]} />
          <M g={cylG(HEAD_R * 1.13, HEAD_R * 1.16, 0.014, 32)} c="#c87800" p={[0, 0.004, 0.02]} />
          <M g={torG(HEAD_R * 1.05, 0.013, Math.PI)} c="#b86c00" r={[0, Math.PI / 2, 0]} s={[1, 0.82, 1]} />
        </group>
      </group>
      {p.children}
    </group>
  );
};
