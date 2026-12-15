<!doctype html><html><body style="margin:0;background:#000">
<script type="importmap">{"imports":{"three":"/node_modules/three/build/three.module.js","three/addons/":"/node_modules/three/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {makeChar, pose, obox, toon, GAITS, drawFace} from '/cast3d.js';
const W=720,H=1280;
const R=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
R.setSize(W,H); R.setPixelRatio(1); R.shadowMap.enabled=true; R.shadowMap.type=THREE.PCFSoftShadowMap;
R.outputColorSpace=THREE.SRGBColorSpace; R.toneMapping=THREE.ACESFilmicToneMapping; R.toneMappingExposure=1.15;
document.body.appendChild(R.domElement);
const scene=new THREE.Scene(); scene.background=new THREE.Color(0xbfe3ff);
const cam=new THREE.PerspectiveCamera(50,W/H,0.02,60);
const TL=await (await fetch('/timeline.json')).json();
const L=new GLTFLoader(); const cache={};
const INKM=new THREE.MeshBasicMaterial({color:0x0d0d10,side:THREE.BackSide});
async function QM(n,x,z,ry=0,Hh=null,Wd=null,y=0){ if(!cache[n]) cache[n]=(await L.loadAsync('/qm/house_interior_pack/'+n+'.glb')).scene; const o=cache[n].clone(true);
 o.traverse(m=>{if(m.isMesh){m.castShadow=m.receiveShadow=true;}});
 const s=new THREE.Box3().setFromObject(o).getSize(new THREE.Vector3()); o.scale.multiplyScalar(Hh?Hh/s.y:(Wd?Wd/Math.max(s.x,s.z):1));
 const g=new THREE.Group(); g.add(o); const b=new THREE.Box3().setFromObject(o), c=b.getCenter(new THREE.Vector3());
 o.position.set(-c.x,-b.min.y,-c.z); g.position.set(x,y,z); g.rotation.y=ry; scene.add(g); return g;}
function canvasTex(w,h,draw,rep=null){ const cv=document.createElement('canvas'); cv.width=w; cv.height=h; draw(cv.getContext('2d'),w,h); const t=new THREE.CanvasTexture(cv); t.colorSpace=THREE.SRGBColorSpace; if(rep){t.wrapS=t.wrapT=THREE.RepeatWrapping; t.repeat.set(...rep);} return t; }
function tint(g,col){ g.traverse(m=>{if(m.isMesh){m.material=m.material.clone(); m.material.color=new THREE.Color(col);}}); }
// ---------- room 6x6 (x 0..6, z 0..-6): bright Christmas kitchen ----------
const tiles=canvasTex(512,512,(c)=>{ for(let i=0;i<8;i++) for(let j=0;j<8;j++){ c.fillStyle=(i+j)%2?'#f4efe6':'#d8483f'; c.fillRect(i*64,j*64,64,64);} c.strokeStyle='rgba(0,0,0,0.12)'; c.lineWidth=2; for(let i=0;i<=8;i++){ c.beginPath(); c.moveTo(i*64,0); c.lineTo(i*64,512); c.stroke(); c.beginPath(); c.moveTo(0,i*64); c.lineTo(512,i*64); c.stroke(); } },[3,3]);
const floor=new THREE.Mesh(new THREE.PlaneGeometry(6,6),new THREE.MeshStandardMaterial({map:tiles,roughness:0.6}));
floor.rotation.x=-Math.PI/2; floor.position.set(3,0,-3); floor.receiveShadow=true; scene.add(floor);
const paper=canvasTex(256,256,(c)=>{ c.fillStyle='#fff4dc'; c.fillRect(0,0,256,256); c.fillStyle='#ffe3b0'; for(let i=0;i<4;i++) c.fillRect(i*64,0,22,256);
  c.fillStyle='#2f9d5b'; for(let i=0;i<4;i++) for(let j=0;j<4;j++){ const x=i*64+43,y=j*64+32; c.beginPath(); c.moveTo(x,y-9); c.lineTo(x+7,y+6); c.lineTo(x-7,y+6); c.fill(); } },[6,3]);
const wallM=new THREE.MeshStandardMaterial({map:paper,roughness:0.9}), wallG=new THREE.MeshStandardMaterial({color:0xffd27a,roughness:0.9});
function wall(w,h,x,y,z,ry,m=wallM){const p=new THREE.Mesh(new THREE.PlaneGeometry(w,h),m); p.position.set(x,y,z); p.rotation.y=ry; p.receiveShadow=true; scene.add(p); return p;}
wall(6,2.7,3,1.35,-6,0); wall(6,2.7,0,1.35,-3,Math.PI/2,wallG); wall(6,2.7,6,1.35,-3,-Math.PI/2,wallG); wall(6,2.7,3,1.35,0,Math.PI);
const ceil=wall(6,6,3,2.7,-3,0,new THREE.MeshStandardMaterial({color:0xfff6ea})); ceil.rotation.set(Math.PI/2,0,0);
// back-wall tile splash
const splash=canvasTex(256,64,(c)=>{ for(let i=0;i<16;i++) for(let j=0;j<4;j++){ c.fillStyle=(i+j)%2?'#7fd3e8':'#ffffff'; c.fillRect(i*16,j*16,16,16);} },[3,1]);
const sp=new THREE.Mesh(new THREE.PlaneGeometry(4.2,0.55),new THREE.MeshStandardMaterial({map:splash})); sp.position.set(2.6,1.2,-5.98); scene.add(sp);
// windows with snowy day
const snowy=canvasTex(256,256,(c)=>{ const g=c.createLinearGradient(0,0,0,256); g.addColorStop(0,'#7cc6ff'); g.addColorStop(1,'#dff2ff'); c.fillStyle=g; c.fillRect(0,0,256,256);
  c.fillStyle='#ffffff'; c.beginPath(); c.moveTo(0,210); c.quadraticCurveTo(90,170,160,205); c.quadraticCurveTo(210,190,256,200); c.lineTo(256,256); c.lineTo(0,256); c.fill();
  c.fillStyle='#2f7d5b'; for(const [x,s] of [[40,1],[200,0.8]]){ c.beginPath(); c.moveTo(x,200-80*s); c.lineTo(x+28*s,205); c.lineTo(x-28*s,205); c.fill(); }
  c.fillStyle='#fff'; for(let i=0;i<60;i++){ c.beginPath(); c.arc((i*73)%256,(i*41)%180,2+(i%3),0,7); c.fill(); } });
for(const wx of [2.3]){ const p=new THREE.Mesh(new THREE.PlaneGeometry(1.3,0.95),new THREE.MeshBasicMaterial({map:snowy})); p.position.set(wx,1.95,-5.99); scene.add(p);
  for(const [w,h,x,y] of [[1.42,0.07,wx,2.45],[1.42,0.07,wx,1.46],[0.07,1.05,wx-0.67,1.95],[0.07,1.05,wx+0.67,1.95],[0.04,0.95,wx,1.95]]){ const b=obox(w,h,0.05,toon(0xffffff),0.008); b.position.set(x,y,-5.97); scene.add(b);} }
// back counter run
const cab=await QM('Kitchen_Cabinet1',1.0,-5.7,0,0.92); const sink=await QM('Kitchen_Sink',2.3,-5.7,0,0.92); const oven=await QM('Kitchen_Oven',3.5,-5.7,0,0.92);
const cab2=await QM('Kitchen_2Drawers',4.45,-5.7,0,0.92); const fridge=await QM('Kitchen_Fridge',5.4,-5.6,0,1.85);
await QM('Shelf_Small1',3.9,-5.88,0,null,0.9,1.65); await QM('Houseplant_4',0.5,-0.6,0,0.9); await QM('Light_Ceiling2',3.0,-3.3,0,0.35,null,2.35);
const stool1=await QM('Stool',2.05,-3.95,0,0.62); const door=await QM('Door_1',5.97,-1.6,-Math.PI/2,2.05);
// Christmas tree (front-left corner, back) + presents
const TREE=[0.8,-4.6]; const tree=new THREE.Group(); tree.position.set(TREE[0],0,TREE[1]); scene.add(tree);
const BCOL=[0xff3040,0x2fe060,0xffd230,0x3a8bff,0xff5fd0,0xff9a2a];
const glowTex=(()=>{const cv=document.createElement('canvas'); cv.width=cv.height=64; const c=cv.getContext('2d'); const g=c.createRadialGradient(32,32,0,32,32,32); g.addColorStop(0,'rgba(255,255,255,1)'); g.addColorStop(0.35,'rgba(255,255,255,0.45)'); g.addColorStop(1,'rgba(255,255,255,0)'); c.fillStyle=g; c.fillRect(0,0,64,64); return new THREE.CanvasTexture(cv);})();
{ const pot=new THREE.Mesh(new THREE.CylinderGeometry(0.22,0.17,0.28,20),toon(0xd83a3a)); pot.position.y=0.14; tree.add(pot);
  for(const [r,h,y] of [[0.7,0.8,0.62],[0.56,0.7,1.05],[0.42,0.6,1.43],[0.26,0.5,1.78]]){
    const cn=new THREE.Mesh(new THREE.ConeGeometry(r,h,9),toon(0x2e9a4c)); cn.position.y=y; cn.castShadow=true; tree.add(cn);
    const co=new THREE.Mesh(new THREE.ConeGeometry(r+0.02,h+0.03,9),INKM); co.position.y=y; tree.add(co); }
  for(let i=0;i<26;i++){ const y=0.35+i*0.056, r=0.72-0.5*(y-0.3)/1.7, a=i*2.4; const col=BCOL[i%6];
    const b=new THREE.Mesh(new THREE.SphereGeometry(0.035,10,8),new THREE.MeshBasicMaterial({color:col})); b.position.set(Math.sin(a)*r*0.92,y,Math.cos(a)*r*0.92); tree.add(b);
    const g=new THREE.Sprite(new THREE.SpriteMaterial({map:glowTex,color:col,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false})); g.scale.setScalar(0.16); g.position.copy(b.position); tree.add(g); }
  const sh=new THREE.Shape(); for(let i=0;i<10;i++){ const r=i%2?0.05:0.12,a=i*Math.PI/5+Math.PI/2; i?sh.lineTo(r*Math.cos(a),r*Math.sin(a)):sh.moveTo(r*Math.cos(a),r*Math.sin(a)); }
  const st=new THREE.Mesh(new THREE.ExtrudeGeometry(sh,{depth:0.03,bevelEnabled:false}),new THREE.MeshBasicMaterial({color:0xffd21a})); st.position.y=2.1; tree.add(st); }
for(const [x,z,w,h,col,rib] of [[1.35,-4.25,0.34,0.28,0xe23b4a,0xffd23a],[0.75,-3.95,0.28,0.36,0x3a7be2,0xffffff],[1.3,-4.85,0.3,0.22,0xffc531,0xd83a3a]]){
  const g=new THREE.Group(); const b=obox(w,h,w,toon(col),0.01); b.position.y=h/2; g.add(b);
  for(const r of [0,1]){ const s=new THREE.Mesh(new THREE.BoxGeometry(r?0.05:w+0.004,h+0.004,r?w+0.004:0.05),toon(rib)); s.position.y=h/2; g.add(s);} g.position.set(x,0,z); g.rotation.y=x*3; scene.add(g); }
// string lights along the top of the back wall + garland
const LBULB=[]; for(let i=0;i<34;i++){ const x=0.2+i*0.17, y=2.48-0.08*Math.abs(Math.sin(i*Math.PI/4)); const col=BCOL[i%6];
  const b=new THREE.Mesh(new THREE.SphereGeometry(0.025,8,6),new THREE.MeshBasicMaterial({color:col})); b.position.set(x,y,-5.95); scene.add(b);
  const g=new THREE.Sprite(new THREE.SpriteMaterial({map:glowTex,color:col,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false})); g.scale.setScalar(0.14); g.position.copy(b.position); scene.add(g); LBULB.push(g); }
// wreath on the door
const wr=new THREE.Mesh(new THREE.TorusGeometry(0.17,0.06,10,24),toon(0x2f8d4b)); wr.position.set(5.9,1.55,-1.6); wr.rotation.y=-Math.PI/2; scene.add(wr);
// ---------- kitchen island ----------
const ISL={x:3.0,z:-3.3,w:1.25,d:0.72,h:0.92};
{ const body=obox(ISL.w-0.06,ISL.h-0.05,ISL.d-0.06,toon(0x2f9d7a),0.012); body.position.set(ISL.x,(ISL.h-0.05)/2,ISL.z); scene.add(body);
  const top=obox(ISL.w,0.05,ISL.d,toon(0xf4efe6),0.012); top.position.set(ISL.x,ISL.h-0.025,ISL.z); scene.add(top);
  for(let i=0;i<3;i++){ const d=obox(0.34,0.5,0.01,toon(0x37b08a),0.006); d.position.set(ISL.x-0.4+i*0.4,0.45,ISL.z+ISL.d/2-0.025); scene.add(d);
    const kn=new THREE.Mesh(new THREE.SphereGeometry(0.018,8,6),toon(0xf2c636)); kn.position.set(ISL.x-0.4+i*0.4,0.62,ISL.z+ISL.d/2-0.01); scene.add(kn); } }
const TOP=ISL.h;
// ---------- the GINGERBREAD HOUSE ----------
const GB=toon(0xb8662e), ICE=toon(0xffffff);
const HX=3.0, HZ=-3.32; const house=new THREE.Group(); house.position.set(HX,TOP,HZ); scene.add(house);
function oext(shape,depth,mat,th=0.006){ const g=new THREE.Group(); const geo=new THREE.ExtrudeGeometry(shape,{depth,bevelEnabled:false}); geo.translate(0,0,-depth/2);
  const m=new THREE.Mesh(geo,mat); m.castShadow=true; m.receiveShadow=true; g.add(m);
  geo.computeBoundingBox(); const bb=geo.boundingBox, cx=(bb.min.x+bb.max.x)/2, cy=(bb.min.y+bb.max.y)/2, sx=(bb.max.x-bb.min.x), sy=(bb.max.y-bb.min.y);
  const o=new THREE.Mesh(geo.clone(),INKM); o.geometry.translate(-cx,-cy,0); o.scale.set((sx+2*th)/sx,(sy+2*th)/sy,(depth+2*th)/depth); o.position.set(cx,cy,0); g.add(o); return g; }
const HW=0.36, HD=0.3, HWALL=0.19, HPEAK=0.33;
{ const base=obox(0.62,0.025,0.56,ICE,0.008); base.position.y=0.0125; house.add(base); }
function gable(bitten){ const s=new THREE.Shape(); const hw=HW/2; s.moveTo(-hw,0); s.lineTo(hw,0);
  if(!bitten){ s.lineTo(hw,HWALL); } else { s.lineTo(hw,0.085);
    const cx=hw, cy=0.245, r=0.16; for(let k=0;k<=24;k++){ const th=-Math.PI/2-k/24*(Math.PI*0.62); const rr=r+0.011*Math.abs(Math.sin(k*Math.PI/4)); s.lineTo(cx+rr*Math.cos(th),cy+rr*Math.sin(th)); }
    const p=[cx+(r)*Math.cos(-Math.PI/2-Math.PI*0.62), cy+r*Math.sin(-Math.PI/2-Math.PI*0.62)]; const yr=HPEAK-(HPEAK-HWALL)*(Math.max(0,p[0])/hw); s.lineTo(Math.max(0.005,p[0]),Math.max(p[1],yr-0.002)); }
  s.lineTo(0,HPEAK); s.lineTo(-hw,HWALL); s.lineTo(-hw,0); return s; }
const front=oext(gable(false),0.022,GB); front.position.set(0,0.025,HD/2); house.add(front);
const backOK=oext(gable(false),0.022,GB); backOK.position.set(0,0.025,-HD/2); house.add(backOK);
const backBit=oext(gable(true),0.022,GB); backBit.position.set(0,0.025,-HD/2); house.add(backBit);
for(const s of [-1,1]){ const w=obox(0.022,HWALL,HD-0.022,GB,0.006); w.position.set(s*(HW/2-0.011),0.025+HWALL/2,0); house.add(w); }
// door + windows + icing on the front
{ const d=obox(0.075,0.11,0.008,toon(0x7a3e18),0.004); d.position.set(0,0.025+0.055,HD/2+0.014); house.add(d);
  const kn=new THREE.Mesh(new THREE.SphereGeometry(0.007,8,6),toon(0xffd23a)); kn.position.set(0.022,0.08,HD/2+0.02); house.add(kn);
  for(const s of [-1,1]){ const wn=obox(0.06,0.055,0.006,new THREE.MeshBasicMaterial({color:0xffd76a}),0.006); wn.position.set(s*0.11,0.135,HD/2+0.013); house.add(wn);
    for(const [w,h,dx,dy] of [[0.004,0.055,0,0],[0.06,0.004,0,0]]){ const b=new THREE.Mesh(new THREE.BoxGeometry(w,h,0.004),ICE); b.position.set(s*0.11+dx,0.135+dy,HD/2+0.018); house.add(b);} }
  const rw=new THREE.Mesh(new THREE.TorusGeometry(0.022,0.007,6,14),toon(0x2f8d4b)); rw.position.set(0,0.24,HD/2+0.016); house.add(rw); }
// icing along the eaves (front) and wall corners
for(const z of [HD/2+0.012,-HD/2-0.012]){ for(const s of [-1,1]){ const a=Math.atan2(HPEAK-HWALL,HW/2), len=Math.hypot(HW/2,HPEAK-HWALL);
  const ic=new THREE.Mesh(new THREE.CylinderGeometry(0.008,0.008,len,6),ICE); ic.position.set(s*HW/4,0.025+(HWALL+HPEAK)/2,z); ic.rotation.z=s*(Math.PI/2-a)*-1+0; ic.rotation.z=-s*(Math.PI/2-a); if(z<0&&s>0) ic.visible=false; house.add(ic); if(z<0&&s>0) house.userData.backIce=ic; } }
// gumdrops on the base
const GD=[0xff3040,0x2fe060,0xffd230,0x3a8bff,0xff5fd0];
for(let i=0;i<10;i++){ const a=i/10*Math.PI*2; const x=Math.cos(a)*0.27, z=Math.sin(a)*0.25; if(Math.abs(z)<0.1&&x<0) continue;
  const g=new THREE.Mesh(new THREE.SphereGeometry(0.018,10,8,0,Math.PI*2,0,Math.PI/2),toon(GD[i%5])); g.position.set(x,0.025,z); house.add(g); }
// tiny open-plan interior: mini tree, rug, table
{ const rg=new THREE.Mesh(new THREE.CylinderGeometry(0.08,0.08,0.004,16),toon(0xd83a3a)); rg.position.set(-0.05,0.028,0.02); house.add(rg);
  const mt=new THREE.Mesh(new THREE.ConeGeometry(0.035,0.09,8),toon(0x2e9a4c)); mt.position.set(-0.11,0.07,-0.07); house.add(mt);
  const tb=obox(0.05,0.03,0.04,toon(0x7a3e18),0.004); tb.position.set(0.0,0.045,0.03); house.add(tb);
  const sofa=obox(0.08,0.035,0.03,toon(0x3a7be2),0.004); sofa.position.set(0.02,0.045,-0.08); house.add(sofa); }
// roof: right panel stays (with a bitten chimney), left panel = the slab
const RA=Math.atan2(HPEAK-HWALL,HW/2), RL=Math.hypot(HW/2,HPEAK-HWALL)+0.05, RD=HD+0.09;
function roofTex(){ return canvasTex(128,128,(c)=>{ c.fillStyle='#b8662e'; c.fillRect(0,0,128,128); c.strokeStyle='#ffffff'; c.lineWidth=5; for(let i=0;i<4;i++){ c.beginPath(); for(let x=0;x<=128;x+=8) c.lineTo(x,14+i*32+6*Math.sin(x/8*Math.PI)); c.stroke(); } c.fillStyle='#fff'; c.fillRect(0,0,128,6); c.fillRect(0,122,128,6); }); }
const RT=roofTex(); const roofM=new THREE.MeshToonMaterial({map:RT});
const roofR=new THREE.Group(); { const p=obox(RL,0.018,RD,roofM,0.006); p.position.set(RL/2,0,0); roofR.add(p);
  const ch=obox(0.055,0.05,0.055,toon(0xa8552a),0.006); ch.position.set(RL*0.55,0.035,-0.05); roofR.add(ch);
  const sn=new THREE.Mesh(new THREE.BoxGeometry(0.06,0.012,0.06),ICE); sn.position.set(RL*0.55,0.065,-0.05); roofR.add(sn); roofR.userData.chim=ch; roofR.userData.snow=sn; }
roofR.position.set(0,0.025+HPEAK+0.004,0); roofR.rotation.z=-RA; house.add(roofR);
const roofLonHouse=new THREE.Group(); { const p=obox(RL,0.018,RD,roofM,0.006); p.position.set(-RL/2,0,0); roofLonHouse.add(p); }
roofLonHouse.position.set(0,0.025+HPEAK+0.004,0); roofLonHouse.rotation.z=RA; house.add(roofLonHouse);
// the eaten slab (bite notch) for the villain's hand
const slab=new THREE.Group(); { const s=new THREE.Shape(); const w=RL, d=RD; s.moveTo(-w/2,-d/2); s.lineTo(w/2,-d/2); s.lineTo(w/2,d/2-0.13);
  for(let k=0;k<=20;k++){ const th=-Math.PI/2-k/20*Math.PI/2; const rr=0.12+0.01*Math.abs(Math.sin(k*Math.PI/3.5)); s.lineTo(w/2+rr*Math.cos(th),d/2+rr*Math.sin(th)); }
  s.lineTo(-w/2,d/2); s.lineTo(-w/2,-d/2); const g=oext(s,0.018,roofM); slab.add(g);
  const geo=g.children[0].geometry; const pos=geo.attributes.position, uv=geo.attributes.uv; for(let i=0;i<uv.count;i++){ uv.setXY(i,(pos.getX(i)+w/2)/w,(pos.getY(i)+d/2)/d); } }
scene.add(slab);
// ---------- gingerbread man witness (one leg bitten off) ----------
const GM=new THREE.Group(); GM.position.set(2.62,TOP,-3.05); scene.add(GM);
const gmBody=new THREE.Group(); GM.add(gmBody);
function disc(r,d){ const g=new THREE.Group(); const m=new THREE.Mesh(new THREE.CylinderGeometry(r,r,d,20),GB); m.rotation.x=Math.PI/2; g.add(m); const o=new THREE.Mesh(new THREE.CylinderGeometry(r+0.005,r+0.005,d+0.008,20),INKM); o.rotation.x=Math.PI/2; g.add(o); return g; }
{ const hd=disc(0.035,0.016); hd.position.y=0.15; gmBody.add(hd);
  const tr=obox(0.06,0.07,0.016,GB,0.005); tr.position.y=0.09; gmBody.add(tr);
  const lg=obox(0.025,0.055,0.016,GB,0.005); lg.position.set(0.017,0.03,0); lg.rotation.z=-0.15; gmBody.add(lg);
  const stub=obox(0.025,0.018,0.016,GB,0.005); stub.position.set(-0.017,0.05,0); gmBody.add(stub);
  for(const [x,y,r,c] of [[-0.012,0.158,0.005,0xffffff],[0.012,0.158,0.005,0xffffff],[0,0.1,0.006,0xff3040],[0,0.078,0.006,0x2fe060]]){ const b=new THREE.Mesh(new THREE.SphereGeometry(r,8,6),new THREE.MeshBasicMaterial({color:c})); b.position.set(x,y,0.011); gmBody.add(b); }
  const mo=new THREE.Mesh(new THREE.TorusGeometry(0.01,0.0025,4,10,Math.PI),ICE); mo.position.set(0,0.143,0.01); mo.rotation.z=Math.PI; gmBody.add(mo); }
const gmArmR=new THREE.Group(), gmArmL=new THREE.Group(); gmArmR.position.set(0.03,0.115,0); gmArmL.position.set(-0.03,0.115,0); gmBody.add(gmArmR,gmArmL);
for(const [A,s] of [[gmArmR,1],[gmArmL,-1]]){ const a=obox(0.045,0.02,0.016,GB,0.005); a.position.set(s*0.02,0,0); A.add(a); A.rotation.z=-s*0.6; }
// crumbs (scattered on the island around the slab drop)
const crumbs=[]; for(let i=0;i<14;i++){ const c=new THREE.Mesh(new THREE.DodecahedronGeometry(0.008+0.006*(i%3)),GB); c.position.set(3.25+0.25*Math.sin(i*2.7),TOP+0.006,-3.0-0.12*Math.cos(i*1.9)); scene.add(c); crumbs.push(c); }
// ---------- lights: bright day ----------
scene.add(new THREE.HemisphereLight(0xfff4e6,0x8a6a50,1.35));
const sun=new THREE.DirectionalLight(0xfff0d8,1.9); sun.position.set(4.5,6,1.5); sun.target.position.set(3,0,-3.2); sun.castShadow=true;
sun.shadow.mapSize.set(1024,1024); Object.assign(sun.shadow.camera,{left:-5,right:5,top:5,bottom:-5,near:0.5,far:20}); sun.shadow.bias=-0.0005; scene.add(sun,sun.target);
const win=new THREE.PointLight(0xcfe8ff,1.2,6,1.2); win.position.set(2.3,1.9,-5.2); scene.add(win);
const warm=new THREE.PointLight(0xffc070,0.9,4,1.5); warm.position.set(3.0,1.9,-2.6); scene.add(warm);
// ---------- cast ----------
const V=makeChar('vil'), C=makeChar('cop'); scene.add(V.root,C.root);
