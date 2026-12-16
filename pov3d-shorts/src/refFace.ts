// "Before vs after marriage" reference-style face, drawn on the BallGuy face patch (512x512 canvas).
// Ported from the 2D cairo rig (stick-couple-2d/rig.py): big white eyes with heavy upper lids, pupils with a shine,
// curvy brows, lashes for her, bloodshot shock eyes with bags, teeth-grid scream/shout, small lips.
import * as THREE from "three";
import { canvasTex } from "../inkbeat/core/kit";

export type RefEyes = "calm" | "happy" | "worried" | "shock" | "angry" | "sleep";
export type RefMouth = "talk" | "smile" | "small" | "grin" | "scream" | "shout";
export type RefFace = { eyes: RefEyes; brows?: RefEyes; mouth: RefMouth; o?: number; look?: [number, number]; lashes?: boolean; blink?: boolean; blush?: boolean };

const INK = "#121114";
const R = 174; // head radius in canvas px (eye spacing matches the BallGuy patch)
const CX = 256;
const CY = 239;

const ell = (g: CanvasRenderingContext2D, x: number, y: number, rx: number, ry: number) => {
  g.beginPath();
  g.ellipse(x, y, Math.max(0.1, rx), Math.max(0.1, ry), 0, 0, Math.PI * 2);
};

const eye = (g: CanvasRenderingContext2D, x: number, y: number, r: number, mode: RefEyes, side: number, look: [number, number], lashes: boolean) => {
  g.strokeStyle = INK;
  if (mode === "sleep") {
    g.lineWidth = r * 0.22;
    g.beginPath();
    g.moveTo(x - r, y);
    g.bezierCurveTo(x - r * 0.4, y + r * 0.7, x + r * 0.4, y + r * 0.7, x + r, y);
    g.stroke();
    return;
  }
  if (mode === "happy") {
    g.lineWidth = r * 0.24;
    g.beginPath();
    g.moveTo(x - r * 0.9, y + r * 0.2);
    g.bezierCurveTo(x - r * 0.4, y - r * 0.8, x + r * 0.4, y - r * 0.8, x + r * 0.9, y + r * 0.2);
    g.stroke();
    return;
  }
  let rx = r * 0.85;
  let ry = r;
  if (mode === "shock") {
    rx = r * 1.25;
    ry = r * 1.3;
  }
  if (mode === "angry") ry = r * 0.62;
  ell(g, x, y, rx, ry);
  g.fillStyle = "#ffffff";
  g.fill();
  g.lineWidth = r * 0.13;
  g.stroke();
  if (mode === "shock") {
    g.strokeStyle = "#d63a3a";
    g.lineWidth = r * 0.05;
    g.beginPath();
    for (let k = 0; k < 6; k++) {
      const a = k * 1.05 + 0.3;
      g.moveTo(x + Math.cos(a) * rx * 0.95, y + Math.sin(a) * ry * 0.95);
      g.lineTo(x + Math.cos(a + 0.12) * rx * 0.55, y + Math.sin(a + 0.12) * ry * 0.55);
    }
    g.stroke();
    g.strokeStyle = INK;
  }
  const pr = r * (mode === "shock" ? 0.18 : 0.36);
  const px = x + look[0] * rx * 0.4;
  const py = y + look[1] * ry * 0.35 + (mode === "angry" ? r * 0.12 : 0);
  ell(g, px, py, pr, pr * 1.1);
  g.fillStyle = INK;
  g.fill();
  ell(g, px - pr * 0.35, py - pr * 0.4, pr * 0.3, pr * 0.3);
  g.fillStyle = "#ffffff";
  g.fill();
  if (mode !== "angry") {
    g.lineWidth = r * 0.2;
    g.beginPath();
    g.arc(x, y, rx * 1.02, Math.PI * 1.12, Math.PI * 1.88);
    g.stroke();
  }
  if (mode === "worried" || mode === "calm") {
    g.lineWidth = r * 0.14;
    g.beginPath();
    g.moveTo(x - rx, y - ry * 0.15);
    g.bezierCurveTo(x - rx * 0.4, y - ry * 0.5, x + rx * 0.4, y - ry * 0.5, x + rx, y - ry * 0.15);
    g.stroke();
  }
  if (lashes) {
    g.lineWidth = r * 0.12;
    g.beginPath();
    for (const k of [-1, 0]) {
      const ax = x + side * rx * (0.75 + 0.18 * k);
      g.moveTo(ax, y - ry * (0.65 - 0.25 * k));
      g.lineTo(ax + side * r * 0.38, y - ry * (0.95 - 0.25 * k));
    }
    g.stroke();
  }
  if (mode === "shock") {
    g.strokeStyle = "#5a5a60";
    g.lineWidth = r * 0.06;
    g.beginPath();
    g.arc(x, y + ry * 0.25, rx * 1.05, Math.PI * 0.2, Math.PI * 0.8);
    g.stroke();
    g.strokeStyle = INK;
  }
};

const brow = (g: CanvasRenderingContext2D, x: number, y: number, r: number, mode: RefEyes, side: number) => {
  const inner = x - side * r * 0.8;
  const outer = x + side * r * 0.9;
  let li = -r * 1.45;
  let lo = -r * 1.35;
  if (mode === "worried") [li, lo] = [-r * 1.75, -r * 1.25];
  else if (mode === "shock") [li, lo] = [-r * 2.2, -r * 1.85];
  else if (mode === "angry") [li, lo] = [-r * 0.85, -r * 1.65];
  else if (mode === "happy") [li, lo] = [-r * 1.55, -r * 1.55];
  g.lineWidth = r * (mode === "angry" ? 0.26 : 0.18);
  g.beginPath();
  g.moveTo(inner, y + li);
  g.bezierCurveTo(inner + (outer - inner) * 0.3, y + li - r * 0.3, inner + (outer - inner) * 0.7, y + lo - r * 0.25, outer, y + lo);
  g.stroke();
};

const teethMouth = (g: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, lw: number) => {
  const path = () => {
    g.beginPath();
    g.moveTo(x - w / 2, y - h * 0.2);
    g.bezierCurveTo(x - w * 0.3, y - h * 0.55, x + w * 0.3, y - h * 0.55, x + w / 2, y - h * 0.2);
    g.bezierCurveTo(x + w * 0.45, y + h * 0.6, x - w * 0.45, y + h * 0.6, x - w / 2, y - h * 0.2);
    g.closePath();
  };
  path();
  g.fillStyle = "#5a1418";
  g.fill();
  g.save();
  path();
  g.clip();
  g.fillStyle = "#ffffff";
  g.strokeStyle = INK;
  g.lineWidth = lw * 0.4;
  for (const [yy, hh] of [
    [y - h * 0.45, h * 0.32],
    [y + h * 0.22, h * 0.3],
  ]) {
    g.fillRect(x - w / 2, yy, w, hh);
    g.beginPath();
    for (let k = 1; k < 7; k++) {
      g.moveTo(x - w / 2 + (w * k) / 7, yy);
      g.lineTo(x - w / 2 + (w * k) / 7, yy + hh);
    }
    g.stroke();
  }
  g.restore();
  path();
  g.lineWidth = lw;
  g.strokeStyle = INK;
  g.stroke();
};

const mouth = (g: CanvasRenderingContext2D, x: number, y: number, r: number, mode: RefMouth, o: number, lips: boolean) => {
  g.strokeStyle = INK;
  if (mode === "talk") {
    if (o < 0.12) mode = lips ? "small" : "smile";
    else {
      ell(g, x, y + r * 0.1, r * (0.75 - 0.15 * o), r * (0.2 + 0.75 * o));
      g.fillStyle = "#661a20";
      g.fill();
      g.lineWidth = r * 0.16;
      g.stroke();
      ell(g, x, y + r * (0.1 + 0.45 * o), r * 0.4, r * 0.22 * o);
      g.fillStyle = "#e07884";
      g.fill();
      return;
    }
  }
  if (mode === "smile") {
    g.lineWidth = r * 0.2;
    g.beginPath();
    g.moveTo(x - r * 1.2, y - r * 0.15);
    g.bezierCurveTo(x - r * 0.5, y + r * 0.55, x + r * 0.5, y + r * 0.55, x + r * 1.2, y - r * 0.2);
    g.stroke();
  } else if (mode === "grin") {
    g.beginPath();
    g.moveTo(x - r * 1.3, y - r * 0.2);
    g.bezierCurveTo(x - r * 0.6, y + r * 1.1, x + r * 0.6, y + r * 1.1, x + r * 1.3, y - r * 0.25);
    g.closePath();
    g.fillStyle = "#ffffff";
    g.fill();
    g.lineWidth = r * 0.18;
    g.stroke();
  } else if (mode === "small") {
    g.strokeStyle = lips ? "#c0606a" : INK;
    g.lineWidth = r * 0.18;
    g.beginPath();
    g.moveTo(x - r * 0.55, y);
    g.bezierCurveTo(x - r * 0.2, y + r * 0.15, x + r * 0.2, y + r * 0.15, x + r * 0.55, y - r * 0.05);
    g.stroke();
  } else {
    const big = mode === "scream" ? [1.9, 1.5] : [2.3, 1.4];
    const k = 0.75 + 0.25 * o;
    teethMouth(g, x, y, r * big[0] * (mode === "shout" ? k : 1), r * big[1] * (mode === "shout" ? k : 1), r * 0.16);
  }
};

const draw = (g: CanvasRenderingContext2D, f: RefFace) => {
  g.clearRect(0, 0, 512, 512);
  g.lineCap = "round";
  g.lineJoin = "round";
  if (f.blush) {
    for (const s of [-1, 1]) {
      const gr = g.createRadialGradient(CX + s * 108, CY + 62, 4, CX + s * 108, CY + 62, 40);
      gr.addColorStop(0, "rgba(255,120,140,0.55)");
      gr.addColorStop(1, "rgba(255,120,140,0)");
      g.fillStyle = gr;
      g.fillRect(CX + s * 108 - 50, CY + 12, 100, 100);
    }
  }
  const er = R * 0.25;
  const look = f.look ?? [0, 0];
  const em: RefEyes = f.blink && (f.eyes === "calm" || f.eyes === "worried") ? "sleep" : f.eyes;
  for (const side of [-1, 1]) {
    const ex = CX + side * R * 0.38;
    const ey = CY - R * 0.04;
    eye(g, ex, ey, er, em, side, look, !!f.lashes);
    brow(g, ex, ey, er, f.brows ?? f.eyes, side);
  }
  const big = f.mouth === "scream" || f.mouth === "shout";
  mouth(g, CX, CY + R * (big ? 0.55 : 0.5), R * (big ? 0.34 : 0.22), f.mouth, f.o ?? 0, !!f.lashes);
};

const mats = new Map<string, THREE.MeshBasicMaterial>();
export const refFaceMat = (f: RefFace) => {
  const o = Math.round((f.o ?? 0) * 6) / 6;
  const lk = f.look ? `${Math.round(f.look[0] * 4)},${Math.round(f.look[1] * 4)}` : "0,0";
  const key = `${f.eyes}|${f.brows}|${f.mouth}|${o}|${lk}|${f.lashes ? 1 : 0}|${f.blink ? 1 : 0}|${f.blush ? 1 : 0}`;
  let m = mats.get(key);
  if (!m) {
    if (mats.size > 400) mats.clear();
    const ff: RefFace = { ...f, o, look: f.look ? [Math.round(f.look[0] * 4) / 4, Math.round(f.look[1] * 4) / 4] : [0, 0] };
    const tex = canvasTex(`refface|${key}`, 512, 512, (g) => draw(g, ff));
    m = new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 });
    mats.set(key, m);
  }
  return m;
};
