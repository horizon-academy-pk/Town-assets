// A phone prop with a readable lock screen (big time + one notification). +z = screen side, +y = top.
import React from "react";
import * as THREE from "three";
import { boxG, canvasTex, cylG, M } from "../inkbeat/core/kit";

export type Screen = { time: string; day: string; from: string; msg: string; lit: number };

const draw = (g: CanvasRenderingContext2D, w: number, h: number, s: Screen) => {
  const gr = g.createLinearGradient(0, 0, 0, h);
  gr.addColorStop(0, "#5b3cff");
  gr.addColorStop(0.55, "#ff4f9a");
  gr.addColorStop(1, "#ffb347");
  g.fillStyle = gr;
  g.fillRect(0, 0, w, h);
  g.fillStyle = "#ffffff";
  g.textAlign = "center";
  g.font = "700 64px Poppins, sans-serif";
  g.fillText(s.day, w / 2, 190);
  g.font = "800 230px Poppins, sans-serif";
  g.fillText(s.time, w / 2, 410);
  // notification card
  const x = 40, y = 540, cw = w - 80, ch = 400;
  g.fillStyle = "rgba(255,255,255,0.96)";
  g.beginPath();
  g.roundRect(x, y, cw, ch, 48);
  g.fill();
  g.fillStyle = "#e8344a";
  g.beginPath();
  g.roundRect(x + 36, y + 40, 96, 96, 24);
  g.fill();
  g.fillStyle = "#fff";
  g.font = "800 64px Poppins, sans-serif";
  g.fillText("!", x + 84, y + 112);
  g.textAlign = "left";
  g.fillStyle = "#1a1420";
  g.font = "800 70px Poppins, sans-serif";
  g.fillText(s.from, x + 160, y + 112);
  g.font = "700 62px Poppins, sans-serif";
  const lines = s.msg.split("\n");
  lines.forEach((l, i) => g.fillText(l, x + 40, y + 220 + i * 78));
};

export const PhoneProp: React.FC<{ s: Screen; scale?: number }> = ({ s, scale = 1 }) => {
  const tex = canvasTex(`phone|${s.time}|${s.day}|${s.from}|${s.msg}`, 640, 1280, (g, w, h) => draw(g, w, h, s));
  const mat = React.useMemo(() => new THREE.MeshBasicMaterial({ map: tex, toneMapped: false }), [tex]);
  mat.color.setScalar(0.25 + 0.85 * s.lit);
  return (
    <group scale={scale}>
      <M g={boxG(0.082, 0.165, 0.011)} c="#121218" />
      <mesh geometry={boxG(0.074, 0.152, 0.001)} material={mat} position={[0, 0, 0.0058]} />
      <M g={cylG(0.008, 0.008, 0.004, 14)} c="#2a2a36" p={[0.024, 0.06, -0.007]} r={[Math.PI / 2, 0, 0]} />
    </group>
  );
};
