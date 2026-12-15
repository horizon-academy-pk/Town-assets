// A cartoon convertible car (open cockpit so the driver reads in every angle). Faces +z, origin on the ground at
// the car's center. Driver seat at x = +0.42 (left-hand drive). Built from extruded side profiles + toon parts.
import React from "react";
import * as THREE from "three";
import { boxG, coreMat, cylG, M, sphG, torG } from "../inkbeat/core/kit";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";

const rbc = new Map<string, THREE.BufferGeometry>();
const rb = (w: number, h: number, d: number, r = 0.05) => {
  const k = `${w}|${h}|${d}|${r}`;
  let g = rbc.get(k);
  if (!g) {
    g = new RoundedBoxGeometry(w, h, d, 4, r);
    rbc.set(k, g);
  }
  return g;
};

export const BODY = "#1a32c8";
export const SEAT = "#e0146a";
export const WHEEL_C: [number, number, number] = [0.42, 1.05, 0.36];
export const WHEEL_R = 0.17;
export const DASH_PHONE: [number, number, number] = [0.1, 1.018, 0.56];

const extrude = (pts: [number, number][], depth: number, bevel = 0.05) => {
  const s = new THREE.Shape();
  s.moveTo(pts[0][0], pts[0][1]);
  for (const p of pts.slice(1)) s.lineTo(p[0], p[1]);
  s.closePath();
  const g = new THREE.ExtrudeGeometry(s, { depth, bevelEnabled: bevel > 0, bevelSize: bevel, bevelThickness: bevel, bevelSegments: 4, curveSegments: 16 });
  g.rotateY(-Math.PI / 2);
  g.translate(depth / 2, 0, 0);
  g.computeVertexNormals();
  return g;
};
const arch = (cz: number, cy: number, r: number, n = 14): [number, number][] =>
  Array.from({ length: n + 1 }, (_, i) => {
    const a = Math.PI - (i / n) * Math.PI;
    return [cz + Math.cos(a) * r, cy + Math.sin(a) * r];
  });

let geos: Record<string, THREE.BufferGeometry> | null = null;
const G = () => {
  if (geos) return geos;
  const body = extrude(
    [
      [-2.0, 0.3],
      [-1.86, 0.24],
      ...arch(-1.35, 0.3, 0.46),
      [0.89, 0.24],
      ...arch(1.35, 0.3, 0.46),
      [1.92, 0.26],
      [2.04, 0.42],
      [2.02, 0.7],
      [1.84, 0.82],
      [1.2, 0.88],
      [0.74, 0.92],
      [0.7, 0.62],
      [-0.98, 0.62],
      [-1.02, 0.95],
      [-1.86, 0.92],
      [-2.03, 0.8],
      [-2.05, 0.5],
    ],
    1.66,
    0.06,
  );
  const door = extrude(
    [
      [-1.0, 0.6],
      [0.72, 0.6],
      [0.74, 0.93],
      [0.5, 0.98],
      [-1.0, 0.98],
    ],
    0.06,
    0.025,
  );
  const tire = new THREE.CylinderGeometry(0.36, 0.36, 0.26, 32);
  tire.rotateZ(Math.PI / 2);
  const rim = new THREE.CylinderGeometry(0.22, 0.22, 0.272, 28);
  rim.rotateZ(Math.PI / 2);
  const hub = new THREE.CylinderGeometry(0.06, 0.06, 0.29, 16);
  hub.rotateZ(Math.PI / 2);
  const lamp = new THREE.CylinderGeometry(0.13, 0.13, 0.05, 24);
  lamp.rotateX(Math.PI / 2);
  lamp.scale(1.5, 0.8, 1);
  geos = { body, door, tire, rim, hub, lamp };
  return geos;
};

const Wheel: React.FC<{ p: [number, number, number]; spin: number; side: number }> = ({ p, spin, side }) => {
  const g = G();
  return (
    <group position={p}>
      <group rotation={[spin, 0, 0]}>
        <M g={g.tire} c="#1c1c22" />
        <M g={g.rim} c="#e6e8ee" />
        <M g={g.hub} c="#7a7e8a" />
        {Array.from({ length: 6 }, (_, i) => (
          <M key={i} g={boxG(0.02, 0.17, 0.045)} c="#2a2c34" p={[side * 0.137, Math.cos((i / 6) * Math.PI * 2) * 0.12, Math.sin((i / 6) * Math.PI * 2) * 0.12]} r={[(i / 6) * Math.PI * 2, 0, 0]} />
        ))}
      </group>
    </group>
  );
};


export const Car: React.FC<{ spin?: number; bounce?: number }> = ({ spin = 0, bounce = 0 }) => {
  const g = G();
  return (
    <group>
      {[-1, 1].map((sx) =>
        [-1.35, 1.35].map((z) => <Wheel key={`${sx}${z}`} p={[sx * 0.82, 0.36, z]} spin={spin} side={sx} />),
      )}
      {/* everything above the wheels rides the suspension */}
      <group position={[0, bounce, 0]}>
        <M g={g.body} c={BODY} />
        {[-1, 1].map((s) => (
          <M key={s} g={g.door} c={BODY} p={[s * 0.82, 0, 0]} />
        ))}
        {/* side stripe */}
        {[-1, 1].map((s) => (
          <M key={s} g={boxG(0.01, 0.03, 3.2)} c="#4fd0e0" p={[s * 0.9, 0.66, 0.05]} />
        ))}
        {/* cockpit floor + dash */}
        <M g={boxG(1.6, 0.04, 1.66)} c="#2a2230" p={[0, 0.63, -0.14]} />
        <M g={rb(1.62, 0.18, 0.28, 0.06)} c="#2c2a36" p={[0, 0.92, 0.62]} />
        <mesh geometry={boxG(0.3, 0.07, 0.01)} material={coreMat("#6ad0ff", 0.7)} position={[0.42, 0.95, 0.488]} />
        {/* steering column + wheel */}
        <M g={cylG(0.025, 0.025, 0.34, 10)} c="#222" p={[0.42, 0.98, 0.5]} r={[1.0, 0, 0]} />
        <group position={WHEEL_C} rotation={[0.55, 0, 0]}>
          <M g={torG(WHEEL_R, 0.022)} c="#1d1b22" />
          <M g={boxG(WHEEL_R * 2, 0.03, 0.02)} c="#1d1b22" />
          <M g={boxG(0.03, WHEEL_R, 0.02)} c="#1d1b22" p={[0, -WHEEL_R / 2, 0]} />
          <M g={cylG(0.05, 0.05, 0.04, 16)} c="#c83030" r={[Math.PI / 2, 0, 0]} />
        </group>
        {/* seats */}
        {[-0.42, 0.42].map((x) => (
          <group key={x} position={[x, 0, 0]}>
            <M g={rb(0.6, 0.16, 0.56, 0.06)} c={SEAT} tex="fabric" p={[0, 0.72, -0.06]} />
            <M g={rb(0.6, 0.66, 0.16, 0.07)} c={SEAT} tex="fabric" p={[0, 1.06, -0.38]} r={[-0.16, 0, 0]} />
            {[-0.2, 0, 0.2].map((sx) => <M key={sx} g={boxG(0.012, 0.56, 0.01)} c="#a80c4c" p={[sx, 1.06, -0.296]} r={[-0.16, 0, 0]} />)}
            <M g={rb(0.34, 0.18, 0.13, 0.06)} c="#c00e5a" tex="fabric" p={[0, 1.5, -0.47]} r={[-0.16, 0, 0]} />
          </group>
        ))}
        <M g={rb(1.5, 0.16, 0.5, 0.06)} c={SEAT} tex="fabric" p={[0, 0.72, -1.15]} />
        <M g={rb(1.5, 0.5, 0.15, 0.06)} c="#c8106a" tex="fabric" p={[0, 0.98, -1.45]} r={[-0.12, 0, 0]} />
        {/* windshield: frame + faint glass */}
        {[-1, 1].map((s) => (
          <M key={s} g={cylG(0.025, 0.025, 0.44, 10)} c="#15151c" p={[s * 0.8, 1.17, 0.62]} r={[-0.5, 0, s * 0.04]} />
        ))}
        {/* mirrors */}
        {[-1, 1].map((s) => (
          <group key={s} position={[s * 0.98, 1.02, 0.62]}>
            <M g={boxG(0.16, 0.1, 0.06)} c={BODY} />
            <M g={boxG(0.13, 0.075, 0.01)} c="#c8d8e8" p={[0, 0, -0.032]} />
          </group>
        ))}
        {/* front: lights, grille, plate, bumper */}
        {[-1, 1].map((s) => (
          <group key={s}>
            <mesh geometry={g.lamp} material={coreMat("#fff3c0", 1.15)} position={[s * 0.6, 0.6, 2.07]} />
            <M g={boxG(0.16, 0.07, 0.04)} c="#ff7a2a" e="#ff7a2a" ei={0.4} p={[s * 0.62, 0.42, 2.05]} />
            <mesh geometry={boxG(0.22, 0.1, 0.03)} material={coreMat("#ff2a3a", 0.9)} position={[s * 0.62, 0.68, -2.08]} />
          </group>
        ))}
        <M g={boxG(0.7, 0.2, 0.04)} c="#202028" p={[0, 0.58, 2.07]} />
        {[0.54, 0.6, 0.66].map((y) => (
          <M key={y} g={boxG(0.64, 0.018, 0.02)} c="#55586a" p={[0, y - 0.02, 2.095]} />
        ))}
        <M g={boxG(0.44, 0.13, 0.02)} c="#f6f6f0" p={[0, 0.4, 2.1]} />
        <M g={rb(1.86, 0.14, 0.18, 0.05)} c="#2a2a32" p={[0, 0.3, 2.06]} />
        <M g={rb(1.86, 0.14, 0.18, 0.05)} c="#2a2a32" p={[0, 0.32, -2.06]} />
        <mesh geometry={sphG(0.001)} />
      </group>
    </group>
  );
};
