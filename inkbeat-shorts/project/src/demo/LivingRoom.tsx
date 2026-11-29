// A cinematic living room: window sun from the left (light shafts + drifting dust), a warm floor-lamp practical,
// dressing in three depth layers. The left wall casts no shadow (the window light reaches the room); every other
// surface has a painted texture, nothing coplanar (>= 1 cm offsets). Key object: Mom's vase on the console table.
import React from "react";
import { boxG, coreMat, cylG, h1, Label, M, sphG, torG } from "../inkbeat/core/kit";
import type { V3 } from "../inkbeat/types";

export const ROOM = { back: -4.2, left: -3.6, right: 3.6, h: 3.2 };
export const CONSOLE: V3 = [1.9, 0, -3.85];
export const CONSOLE_TOP = 0.86;
export const VASE_HOME: V3 = [1.75, CONSOLE_TOP, -3.85];
export const VASE_FLOOR: V3 = [2.0, 0, -3.25];
export const RADIO: V3 = [-2.35, 0.62, -3.45];

const Plant: React.FC<{ p: V3; s?: number }> = ({ p, s = 1 }) => (
  <group position={p} scale={s}>
    <M g={cylG(0.2, 0.15, 0.36, 18)} c="#c8643a" tex="stone" p={[0, 0.18, 0]} />
    <M g={cylG(0.205, 0.205, 0.05, 18)} c="#a84e2c" p={[0, 0.35, 0]} />
    {[[0, 0.62, 0, 0.26], [0.16, 0.8, 0.05, 0.2], [-0.15, 0.78, -0.04, 0.21], [0.05, 0.98, -0.05, 0.17], [-0.06, 0.5, 0.14, 0.16]].map(([x, y, z, r], i) => (
      <M key={i} g={sphG(r, 16)} c={i % 2 ? "#3f8a52" : "#2f7444"} p={[x, y, z]} />
    ))}
  </group>
);

const Frame: React.FC<{ p: V3; w: number; h: number; art: string; art2: string }> = ({ p, w, h, art, art2 }) => (
  <group position={p}>
    <M g={boxG(w, h, 0.04)} c="#3a2a22" tex="wood" />
    <M g={boxG(w - 0.1, h - 0.1, 0.012)} c={art} tex="paper" p={[0, 0, 0.022]} />
    <M g={sphG(Math.min(w, h) * 0.22, 14)} c={art2} p={[w * 0.12, h * 0.05, 0.03]} s={[1, 1, 0.12]} />
  </group>
);

const Sofa: React.FC<{ p: V3 }> = ({ p }) => (
  <group position={p}>
    <M g={boxG(2.3, 0.42, 0.95)} c="#1f6a70" tex="fabric" p={[0, 0.33, 0]} />
    <M g={boxG(2.3, 0.62, 0.24)} c="#1c6066" tex="fabric" p={[0, 0.74, -0.36]} />
    {[-1, 1].map((s) => (
      <M key={s} g={boxG(0.24, 0.58, 0.95)} c="#1a585e" tex="fabric" p={[s * 1.2, 0.47, 0]} />
    ))}
    {[-0.55, 0.55].map((x) => (
      <M key={x} g={boxG(1.02, 0.14, 0.72)} c="#24767c" tex="fabric" p={[x, 0.61, 0.08]} />
    ))}
    <M g={boxG(0.42, 0.4, 0.14)} c="#e8a23a" tex="fabric" p={[-0.78, 0.86, -0.18]} r={[-0.2, 0.25, 0.1]} />
    <M g={boxG(0.4, 0.38, 0.14)} c="#d8583a" tex="fabric" p={[0.8, 0.85, -0.18]} r={[-0.2, -0.2, -0.08]} />
    {[-1.05, 1.05].map((x) => [-0.35, 0.35].map((z) => <M key={`${x}${z}`} g={cylG(0.04, 0.03, 0.12, 8)} c="#3a2418" p={[x, 0.06, z]} />))}
  </group>
);

/** shafts of window light: unlit warm planes, very low opacity, never written to depth */
const Shafts: React.FC<{ k: number }> = ({ k }) => (
  <group>
    {[[-2.4, 1.6, -2.9, 0.75], [-2.0, 1.4, -2.5, 0.55], [-1.6, 1.2, -2.1, 0.45]].map(([x, y, z, w], i) => (
      <mesh key={i} geometry={boxG(w, 3.4, 0.01)} material={coreMat("#ffcf8a", 1.0, 0.07 * k)} position={[x, y, z]} rotation={[0, 0.9, -0.85]} userData={{ outline: false }} />
    ))}
  </group>
);

/** dust motes drifting in the sun (deterministic) */
const Dust: React.FC<{ t: number; k: number }> = ({ t, k }) => (
  <group>
    {Array.from({ length: 26 }, (_, i) => {
      const u = (t * 0.03 + h1(i)) % 1;
      const x = -2.9 + h1(i + 40) * 1.9 + Math.sin(t * 0.4 + i) * 0.05;
      const z = -3.3 + h1(i + 80) * 1.6;
      const y = 0.4 + ((h1(i + 120) + u * 0.25) % 1) * 2.2;
      return <mesh key={i} geometry={sphG(0.009, 6)} material={coreMat("#ffe6b8", 1.05, 0.75 * k)} position={[x, y, z]} userData={{ outline: false }} />;
    })}
  </group>
);

export const LivingRoom: React.FC<{ t: number; lamp?: number; sun?: number; radioOn?: number }> = ({ t, lamp = 1, sun = 1, radioOn = 0 }) => (
  <group>
    {/* shell */}
    <M g={boxG(7.4, 0.1, 6.4)} c="#b07a4e" tex="planks" ts={1.2} p={[0, -0.05, -1.2]} cast={false} />
    <M g={boxG(7.4, ROOM.h, 0.12)} c="#d9c3a0" tex="plaster" p={[0, ROOM.h / 2, ROOM.back - 0.06]} cast={false} />
    <M g={boxG(7.4, 0.14, 0.03)} c="#f2e8d8" p={[0, 0.07, ROOM.back + 0.015]} />
    <M g={boxG(7.4, 1.0, 0.02)} c="#7a9a8a" tex="planks" p={[0, 0.5, ROOM.back + 0.011]} cast={false} />
    <M g={boxG(7.4, 0.06, 0.05)} c="#f2e8d8" p={[0, 1.02, ROOM.back + 0.025]} />
    <M g={boxG(0.12, ROOM.h, 6.4)} c="#cdb48e" tex="plaster" p={[ROOM.left - 0.06, ROOM.h / 2, -1.2]} cast={false} />
    <M g={boxG(0.12, ROOM.h, 6.4)} c="#d2bb96" tex="plaster" p={[ROOM.right + 0.06, ROOM.h / 2, -1.2]} cast={false} />
    <M g={boxG(7.4, 0.1, 6.4)} c="#e8dcc8" tex="plaster" p={[0, ROOM.h + 0.05, -1.2]} cast={false} />
    {/* window on the left wall: bright sky core, frame, curtains */}
    <group position={[ROOM.left + 0.01, 1.6, -2.6]} rotation={[0, Math.PI / 2, 0]}>
      <mesh geometry={boxG(1.5, 1.6, 0.02)} material={coreMat("#ffe2b0", 1.15 * sun + 0.3)} userData={{ outline: false }} />
      {[[0, 0.83, 1.62, 0.07], [0, -0.83, 1.62, 0.07]].map(([x, y, w, h], i) => (
        <M key={i} g={boxG(w, h, 0.06)} c="#f4ece0" p={[x, y, 0.02]} />
      ))}
      {[-0.78, 0.78].map((x) => (
        <M key={x} g={boxG(0.07, 1.6, 0.06)} c="#f4ece0" p={[x, 0, 0.02]} />
      ))}
      <M g={boxG(0.05, 1.6, 0.05)} c="#f4ece0" p={[0, 0, 0.025]} />
      {[-1, 1].map((s) => (
        <M key={s} g={boxG(0.42, 2.3, 0.08)} c="#b8402e" tex="fabric" p={[s * 1.0, -0.15, 0.08]} />
      ))}
      <M g={cylG(0.025, 0.025, 2.6, 8)} c="#3a2a22" tex="metal" p={[0, 1.08, 0.12]} r={[0, 0, Math.PI / 2]} />
    </group>
    <Shafts k={sun} />
    <Dust t={t} k={sun} />
    {/* back wall dressing */}
    <Sofa p={[-0.9, 0, -3.55]} />
    <Frame p={[-1.5, 1.85, ROOM.back + 0.03]} w={0.7} h={0.55} art="#f0c070" art2="#d0503a" />
    <Frame p={[-0.4, 1.95, ROOM.back + 0.03]} w={0.55} h={0.75} art="#8ac0c8" art2="#2f6a70" />
    <Frame p={[2.0, 1.9, ROOM.back + 0.03]} w={0.9} h={0.6} art="#e8d8b0" art2="#5a8a4a" />
    {/* wall clock */}
    <group position={[0.75, 2.25, ROOM.back + 0.04]}>
      <M g={cylG(0.2, 0.2, 0.04, 28)} c="#f4ece0" r={[Math.PI / 2, 0, 0]} />
      <M g={torG(0.2, 0.025)} c="#3a2a22" />
      <M g={boxG(0.018, 0.13, 0.01)} c="#1a1416" p={[0, 0.05, 0.03]} />
      <M g={boxG(0.1, 0.016, 0.01)} c="#1a1416" p={[0.045, 0, 0.03]} />
    </group>
    {/* the console table with Mom's vase */}
    <group position={CONSOLE}>
      <M g={boxG(1.2, 0.06, 0.38)} c="#5a3420" tex="wood" p={[0, CONSOLE_TOP - 0.03, 0]} />
      <M g={boxG(1.12, 0.14, 0.34)} c="#6a4028" tex="wood" p={[0, CONSOLE_TOP - 0.13, 0]} />
      {[-0.54, 0.54].map((x) => [-0.14, 0.14].map((z) => <M key={`${x}${z}`} g={cylG(0.025, 0.02, CONSOLE_TOP - 0.06, 8)} c="#3a2418" p={[x, (CONSOLE_TOP - 0.06) / 2, z]} />))}
      <M g={boxG(0.22, 0.05, 0.16)} c="#2a4a6a" p={[0.4, CONSOLE_TOP + 0.025, 0.02]} />
      <M g={boxG(0.2, 0.04, 0.15)} c="#c83a3a" p={[0.41, CONSOLE_TOP + 0.07, 0.02]} />
    </group>
    {/* tag card on a little stand by the vase (a key-object sound-off tag, anchored) */}
    <M g={boxG(0.05, 0.12, 0.05)} c="#3a2418" p={[2.25, CONSOLE_TOP + 0.06, -3.8]} />
    <Label text="MOM'S FAVE" p={[2.25, CONSOLE_TOP + 0.2, -3.77]} w={0.38} h={0.13} fg="#b8283a" bg="#fff6e8" font={0.62} />
    {/* floor lamp: the warm practical */}
    <group position={[-2.9, 0, -3.6]}>
      <M g={cylG(0.18, 0.2, 0.04, 18)} c="#2a2a30" tex="metal" p={[0, 0.02, 0]} />
      <M g={cylG(0.02, 0.02, 1.6, 8)} c="#2a2a30" tex="metal" p={[0, 0.82, 0]} />
      <M g={cylG(0.2, 0.3, 0.32, 20, true)} c="#f0d8a8" tex="fabric" p={[0, 1.72, 0]} side={2} />
      <mesh geometry={sphG(0.07, 12)} material={coreMat("#ffd890", 0.7 + 0.5 * lamp)} position={[0, 1.66, 0]} />
      <pointLight position={[0, 1.6, 0.25]} color="#ffb860" intensity={5 * lamp} distance={5} decay={2} />
    </group>
    {/* side table + radio (Uncle Joe's music) */}
    <group position={[RADIO[0], 0, RADIO[2]]}>
      <M g={cylG(0.28, 0.28, 0.04, 22)} c="#6a4028" tex="wood" p={[0, 0.58, 0]} />
      <M g={cylG(0.04, 0.05, 0.56, 10)} c="#3a2418" p={[0, 0.28, 0]} />
      <M g={boxG(0.4, 0.24, 0.16)} c="#c8783a" tex="wood" p={[0, 0.72, 0]} />
      <M g={cylG(0.07, 0.07, 0.012, 18)} c="#2a2420" p={[-0.08, 0.72, 0.085]} r={[Math.PI / 2, 0, 0]} s={1 + 0.12 * radioOn * Math.abs(Math.sin(t * 9))} />
      <M g={boxG(0.12, 0.05, 0.012)} c="#f4ece0" p={[0.1, 0.75, 0.085]} />
      <mesh geometry={sphG(0.014, 8)} material={coreMat(radioOn > 0.5 ? "#7aff9a" : "#3a4a3a", radioOn > 0.5 ? 1.1 : 0.6)} position={[0.14, 0.68, 0.085]} />
      <M g={cylG(0.006, 0.006, 0.3, 6)} c="#9a9aa2" tex="metal" p={[0.15, 0.97, -0.04]} r={[0, 0, -0.35]} />
    </group>
    {/* rug + coffee table */}
    <M g={cylG(1.5, 1.5, 0.014, 40)} c="#c8a46a" tex="fabric" p={[0, 0.007, -2.2]} cast={false} />
    <M g={cylG(1.2, 1.2, 0.016, 40)} c="#a8502e" tex="fabric" p={[0, 0.009, -2.2]} cast={false} />
    <M g={cylG(0.7, 0.7, 0.018, 40)} c="#e8c890" tex="fabric" p={[0, 0.011, -2.2]} cast={false} />
    <group position={[-0.2, 0, -2.75]}>
      <M g={boxG(1.0, 0.05, 0.5)} c="#5a3420" tex="wood" p={[0, 0.4, 0]} />
      {[-0.45, 0.45].map((x) => [-0.2, 0.2].map((z) => <M key={`${x}${z}`} g={cylG(0.025, 0.02, 0.38, 8)} c="#3a2418" p={[x, 0.19, z]} />))}
      <M g={cylG(0.045, 0.04, 0.1, 14)} c="#f4ece0" p={[0.25, 0.475, 0.05]} />
      <M g={boxG(0.3, 0.04, 0.22)} c="#2f6a70" p={[-0.2, 0.445, 0]} r={[0, 0.3, 0]} />
      <M g={boxG(0.28, 0.035, 0.2)} c="#e8a23a" p={[-0.2, 0.485, 0]} r={[0, 0.1, 0]} />
    </group>
    {/* right wall: bookshelf */}
    <group position={[ROOM.right - 0.2, 0, -2.4]} rotation={[0, -Math.PI / 2, 0]}>
      <M g={boxG(1.1, 2.0, 0.34)} c="#6a4028" tex="wood" p={[0, 1.0, 0]} />
      {[0.45, 0.95, 1.45].map((y, r) => (
        <group key={y}>
          <M g={boxG(1.0, 0.03, 0.3)} c="#4a2a18" p={[0, y, 0.03]} />
          {Array.from({ length: 7 }, (_, i) => (
            <M key={i} g={boxG(0.09, 0.3 + h1(i + r * 9) * 0.1, 0.22)} c={["#c83a3a", "#2f6a70", "#e8a23a", "#4a5aa0", "#f4ece0", "#5a8a4a", "#8a3a6a"][(i + r * 3) % 7]} p={[-0.38 + i * 0.12, y + 0.17, 0.05]} r={[0, 0, i === 6 ? 0.25 : 0]} />
          ))}
        </group>
      ))}
    </group>
    <Plant p={[3.0, 0, -3.75]} s={1.1} />
    <Plant p={[-3.15, 0, -1.2]} s={0.95} />
    {/* foreground (falls into the depth of field): an armchair edge and a floor cushion */}
    <M g={boxG(0.9, 0.85, 0.9)} c="#c8643a" tex="fabric" p={[2.9, 0.42, 0.4]} r={[0, 0.5, 0]} />
    <M g={cylG(0.32, 0.32, 0.14, 20)} c="#e8a23a" tex="fabric" p={[-2.2, 0.07, 0.2]} />
  </group>
);

/** Mom's vase: whole on the table, tipping off, or in pieces on the floor. `fall` 0..1 = the fall; >= 1 = shattered */
export const Vase: React.FC<{ fall: number; t: number }> = ({ fall }) => {
  const body = (
    <group>
      <M g={sphG(0.12, 22)} c="#2a6ab8" p={[0, 0.13, 0]} s={[1, 1.1, 1]} />
      <M g={cylG(0.05, 0.08, 0.14, 20)} c="#2a6ab8" p={[0, 0.3, 0]} />
      <M g={cylG(0.075, 0.05, 0.05, 20)} c="#2a6ab8" p={[0, 0.39, 0]} />
      <M g={torG(0.122, 0.012)} c="#f0c060" p={[0, 0.14, 0]} r={[Math.PI / 2, 0, 0]} />
      <M g={sphG(0.03, 10)} c="#ff7aa8" p={[0, 0.45, 0]} />
      <M g={sphG(0.026, 10)} c="#ffd04a" p={[0.04, 0.43, 0.02]} />
      <M g={cylG(0.005, 0.005, 0.1, 6)} c="#3f8a52" p={[0.01, 0.42, 0]} />
    </group>
  );
  if (fall <= 0) return <group position={VASE_HOME}>{body}</group>;
  if (fall < 1) {
    // tips over the front edge, then drops with gravity toward the floor mark, spinning
    const u = fall;
    const tip = Math.min(1, u / 0.22);
    const drop = Math.max(0, (u - 0.22) / 0.78);
    const x = VASE_HOME[0] + tip * 0.08 + (VASE_FLOOR[0] - VASE_HOME[0] - 0.08) * drop;
    const z = VASE_HOME[2] + (VASE_FLOOR[2] - VASE_HOME[2]) * drop + tip * 0.04;
    const y = VASE_HOME[1] - (VASE_HOME[1] - 0.12) * drop * drop;
    return (
      <group position={[x, y, z]} rotation={[tip * 0.25 + drop * 1.6, 0, -tip * 0.8 - drop * 1.4]}>
        {body}
      </group>
    );
  }
  // shattered: curved shards and the spilled flowers, a little apart
  const shards = Array.from({ length: 9 }, (_, i) => {
    const a = i * 2.39 + 0.4;
    const r = 0.08 + h1(i + 7) * 0.22;
    return { p: [VASE_FLOOR[0] + Math.cos(a) * r, 0.02 + h1(i) * 0.02, VASE_FLOOR[2] + Math.sin(a) * r * 0.8] as V3, s: 0.6 + h1(i + 3) * 0.7, ry: a, rx: h1(i + 5) * 1.2 };
  });
  return (
    <group>
      {shards.map((s, i) => (
        <M key={i} g={sphG(0.07, 10)} c={i % 3 === 0 ? "#f0c060" : "#2a6ab8"} p={s.p} r={[s.rx, s.ry, 0]} s={[s.s, s.s * 0.25, s.s * 0.7]} />
      ))}
      <M g={cylG(0.005, 0.005, 0.12, 6)} c="#3f8a52" p={[VASE_FLOOR[0] + 0.15, 0.02, VASE_FLOOR[2] + 0.1]} r={[Math.PI / 2, 0.6, 0]} />
      <M g={sphG(0.03, 10)} c="#ff7aa8" p={[VASE_FLOOR[0] + 0.2, 0.03, VASE_FLOOR[2] + 0.16]} />
      <M g={sphG(0.026, 10)} c="#ffd04a" p={[VASE_FLOOR[0] + 0.1, 0.026, VASE_FLOOR[2] + 0.2]} />
      {/* a small water puddle, a few mm above the planks */}
      <M g={cylG(0.26, 0.26, 0.004, 24)} c="#7ab8d8" p={[VASE_FLOOR[0] + 0.05, 0.004, VASE_FLOOR[2]]} s={[1, 1, 0.7]} cast={false} />
    </group>
  );
};
