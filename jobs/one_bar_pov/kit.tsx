import React from 'react'
import * as THREE from 'three'
const geoCache = new Map<string, THREE.BufferGeometry>();
const geo = (key: string, make: () => THREE.BufferGeometry) => {
  let g = geoCache.get(key);
  if (!g) {
    if (geoCache.size > 300) geoCache.clear();
    g = make();
    geoCache.set(key, g);
  }
  return g;
};
export const boxG = (w: number, h: number, d: number) => geo(`b${w}|${h}|${d}`, () => new THREE.BoxGeometry(w, h, d));
export const cylG = (rt: number, rb: number, h: number, n = 24, open = false, a0 = 0, arc = Math.PI * 2) =>
  geo(`c${rt}|${rb}|${h}|${n}|${open}|${a0}|${arc}`, () => new THREE.CylinderGeometry(rt, rb, h, n, 1, open, a0, arc));
export const sphG = (r: number, n = 24) => geo(`s${r}|${n}`, () => new THREE.SphereGeometry(r, n, Math.max(8, Math.round(n * 0.6))));
export const coneG = (r: number, h: number, n = 16) => geo(`k${r}|${h}|${n}`, () => new THREE.ConeGeometry(r, h, n));
export const torG = (r: number, t: number, arc = Math.PI * 2) => geo(`t${r}|${t}|${arc}`, () => new THREE.TorusGeometry(r, t, 10, 28, arc));


const mc=new Map()
export function mat({c}){
 if(!mc.has(c))mc.set(c,new THREE.MeshLambertMaterial({color:c}))
 return mc.get(c)
}
export const M=({g,p,r,s,c})=><mesh geometry={g} material={mat({c})} position={p} rotation={r} scale={s} />
const texCache = new Map<string, THREE.CanvasTexture>();
export const canvasTex = (key: string, w: number, h: number, draw: (g: CanvasRenderingContext2D, w: number, h: number) => void) => {
  let t = texCache.get(key);
  if (!t) {
    if (texCache.size > 120) texCache.clear();
    const c = document.createElement("canvas");
    c.width = w;
    c.height = h;
    draw(c.getContext("2d")!, w, h);
    t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = 8;
    texCache.set(key, t);
  }
  return t;
};

