// Load downloaded GLB models (Kenney etc.) inside Remotion: delayRender until loaded, toon materials, cached.
import React, { useEffect, useMemo, useState } from "react";
import { continueRender, delayRender, staticFile } from "remotion";
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { toonRamp } from "../inkbeat/mat/materials";
import type { V3 } from "../inkbeat/types";

const done = new Map<string, THREE.Group>();
const pending = new Map<string, Promise<THREE.Group>>();

const load = (url: string) => {
  let p = pending.get(url);
  if (!p) {
    p = new GLTFLoader().loadAsync(staticFile(url)).then((g) => {
      const s = g.scene;
      s.traverse((o) => {
        const m = o as THREE.Mesh;
        if (!m.isMesh) return;
        const old = m.material as THREE.MeshStandardMaterial;
        const map = old.map ?? null;
        if (map) map.colorSpace = THREE.SRGBColorSpace;
        m.material = new THREE.MeshToonMaterial({ color: old.color ?? new THREE.Color("#ffffff"), map, gradientMap: toonRamp() });
        m.castShadow = true;
        m.receiveShadow = true;
      });
      done.set(url, s);
      return s;
    });
    pending.set(url, p);
  }
  return p;
};

/** call outside the canvas: delays the render until every model is loaded (then <Glb> is synchronous) */
export const usePreload = (urls: string[]) => {
  const [ok, setOk] = useState(() => urls.every((u) => done.has(u)));
  const [h] = useState(() => (ok ? null : delayRender("glbs", { timeoutInMilliseconds: 120000 })));
  useEffect(() => {
    if (ok) return;
    Promise.all(urls.map(load)).then(() => {
      setOk(true);
      if (h !== null) continueRender(h);
    });
  }, [ok, h, urls]);
  return ok;
};

export const Glb: React.FC<{ url: string; p?: V3; r?: number; s?: number }> = ({ url, p = [0, 0, 0], r = 0, s = 1 }) => {
  const g = done.get(url);
  const obj = useMemo(() => (g ? g.clone(true) : null), [g]);
  if (!obj) return null;
  return <primitive object={obj} position={p} rotation={[0, r, 0]} scale={s} />;
};
