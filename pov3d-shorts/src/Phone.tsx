// A phone prop with a readable lock screen (big time + one notification). +z = screen side, +y = top.
import React from "react";
import * as THREE from "three";
import { boxG, canvasTex, cylG, M } from "../inkbeat/core/kit";

export type Screen = { time: string; day: string; from: string; msg: string; lit: number; mode?: "lock" | "rec" | "beat"; sec?: number; play?: number };

const rr = (g: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number) => {
  g.beginPath();
  g.roundRect(x, y, w, h, r);
  g.fill();
};
// voice-memo recorder: big red REC, running timer, live waveform, file name
const drawRec = (g: CanvasRenderingContext2D, w: number, h: number, s: Screen) => {
  g.fillStyle = "#16141c";
  g.fillRect(0, 0, w, h);
  g.textAlign = "center";
  g.fillStyle = "#ffffff";
  g.font = "800 66px Poppins, sans-serif";
  g.fillText("Voice Memo", w / 2, 130);
  g.fillStyle = "#ff2340";
  g.beginPath();
  g.arc(w / 2 - 150, 300, 44, 0, Math.PI * 2);
  g.fill();
  g.font = "800 120px Poppins, sans-serif";
  g.fillText("REC", w / 2 + 50, 342);
  g.fillStyle = "#ffffff";
  g.font = "800 150px Poppins, sans-serif";
  const sec = s.sec ?? 0;
  g.fillText(`0:${String(Math.floor(sec)).padStart(2, "0")}`, w / 2, 540);
  // waveform (louder = his shouting); scrolls with the timer
  g.fillStyle = "#ff4d6a";
  for (let i = 0; i < 15; i++) {
    const k = Math.abs(Math.sin(i * 1.7 + sec * 3.1) * Math.cos(i * 0.6 + sec * 1.3));
    const bh = 30 + 220 * k;
    rr(g, 52 + i * 37, 760 - bh / 2, 22, bh, 11);
  }
  g.fillStyle = "#ffffff";
  g.font = "800 58px Poppins, sans-serif";
  g.fillText("bro_shouting.m4a", w / 2, 1010);
  g.fillStyle = "#ff2340";
  g.beginPath();
  g.arc(w / 2, 1150, 70, 0, Math.PI * 2);
  g.fill();
  g.fillStyle = "#ffffff";
  rr(g, w / 2 - 28, 1150 - 28, 56, 56, 10);
};
// beat maker: AMAPIANO + log drum track + his voice track, big play button
const drawBeat = (g: CanvasRenderingContext2D, w: number, h: number, s: Screen) => {
  const gr = g.createLinearGradient(0, 0, 0, h);
  gr.addColorStop(0, "#7b2cff");
  gr.addColorStop(0.6, "#ff3d8b");
  gr.addColorStop(1, "#ffa42e");
  g.fillStyle = gr;
  g.fillRect(0, 0, w, h);
  g.textAlign = "center";
  g.fillStyle = "#ffffff";
  g.font = "900 104px Poppins, sans-serif";
  g.fillText("AMAPIANO", w / 2, 170);
  // two tracks
  const tr = (y: number, label: string, col: string, seed: number) => {
    g.fillStyle = "rgba(0,0,0,0.35)";
    rr(g, 30, y, w - 60, 200, 30);
    g.fillStyle = "#ffffff";
    g.textAlign = "left";
    g.font = "800 50px Poppins, sans-serif";
    g.fillText(label, 60, y + 66);
    g.fillStyle = col;
    for (let i = 0; i < 16; i++) {
      const k = seed ? Math.abs(Math.sin(i * 2.3 + seed)) : i % 4 === 0 ? 1 : 0.35;
      const bh = 20 + 80 * k;
      rr(g, 60 + i * 33, y + 150 - bh / 2, 20, bh, 8);
    }
  };
  tr(240, "LOG DRUM", "#ffe14d", 0);
  tr(470, "bro_shouting.m4a", "#7dffcf", 1.3);
  g.textAlign = "center";
  // play / playing button
  g.fillStyle = "#ffffff";
  g.beginPath();
  g.arc(w / 2, 900, 150, 0, Math.PI * 2);
  g.fill();
  g.fillStyle = "#ff2e6e";
  if (s.play) {
    rr(g, w / 2 - 55, 840, 38, 120, 10);
    rr(g, w / 2 + 17, 840, 38, 120, 10);
  } else {
    g.beginPath();
    g.moveTo(w / 2 - 45, 830);
    g.lineTo(w / 2 + 75, 900);
    g.lineTo(w / 2 - 45, 970);
    g.closePath();
    g.fill();
  }
  g.fillStyle = "#ffffff";
  g.font = "900 78px Poppins, sans-serif";
  g.fillText(s.play ? "PLAYING..." : "PRESS PLAY", w / 2, 1160);
};

const draw = (g: CanvasRenderingContext2D, w: number, h: number, s: Screen) => {
  if (s.mode === "rec") return drawRec(g, w, h, s);
  if (s.mode === "beat") return drawBeat(g, w, h, s);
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
  const tex = canvasTex(`phone|${s.mode}|${Math.floor(s.sec ?? 0)}|${s.play ?? 0}|${s.time}|${s.day}|${s.from}|${s.msg}`, 640, 1280, (g, w, h) => draw(g, w, h, s));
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
