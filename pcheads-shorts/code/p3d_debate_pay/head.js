<!doctype html><html><body style="margin:0;background:#000">
<script type="importmap">{"imports":{"three":"/node_modules/three/build/three.module.js","three/addons/":"/node_modules/three/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {makeChar, pose, obox, toon, GAITS} from '/cast3d.js';
const W=720,H=1280;
const R=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
R.setSize(W,H); R.setPixelRatio(1); R.shadowMap.enabled=true; R.shadowMap.type=THREE.PCFSoftShadowMap;
R.outputColorSpace=THREE.SRGBColorSpace; R.toneMapping=THREE.ACESFilmicToneMapping; R.toneMappingExposure=1.12;
document.body.appendChild(R.domElement);
const scene=new THREE.Scene(); scene.background=new THREE.Color(0x2a2140);
const cam=new THREE.PerspectiveCamera(50,W/H,0.03,60);
const TL=await (await fetch('/timeline.json')).json();
const L=new GLTFLoader(); const cache={};
const INKM=new THREE.MeshBasicMaterial({color:0x0d0d10,side:THREE.BackSide});
async function QM(n,x,z,ry=0,Hh=null,Wd=null,y=0,parent=scene){ if(!cache[n]) cache[n]=(await L.loadAsync('/qm/house_interior_pack/'+n+'.glb')).scene; const o=cache[n].clone(true);
 o.traverse(m=>{if(m.isMesh){m.castShadow=m.receiveShadow=true;}});
 const s=new THREE.Box3().setFromObject(o).getSize(new THREE.Vector3()); o.scale.multiplyScalar(Hh?Hh/s.y:(Wd?Wd/Math.max(s.x,s.z):1));
 const g=new THREE.Group(); g.add(o); const b=new THREE.Box3().setFromObject(o), c=b.getCenter(new THREE.Vector3());
 o.position.set(-c.x,-b.min.y,-c.z); g.position.set(x,y,z); g.rotation.y=ry; parent.add(g); return g;}
function tint(g,col){ g.traverse(m=>{if(m.isMesh){m.material=m.material.clone(); m.material.color=new THREE.Color(col);}}); }
function canvasTex(w,h,draw,rep=null){ const cv=document.createElement('canvas'); cv.width=w; cv.height=h; draw(cv.getContext('2d'),w,h); const t=new THREE.CanvasTexture(cv); t.colorSpace=THREE.SRGBColorSpace; if(rep){t.wrapS=t.wrapT=THREE.RepeatWrapping; t.repeat.set(...rep);} t.userData.cv=cv; return t; }
const glowTex=canvasTex(64,64,(c)=>{const g=c.createRadialGradient(32,32,0,32,32,32); g.addColorStop(0,'rgba(255,255,255,1)'); g.addColorStop(0.35,'rgba(255,255,255,0.45)'); g.addColorStop(1,'rgba(255,255,255,0)'); c.fillStyle=g; c.fillRect(0,0,64,64);});
// ================= PODCAST STUDIO (bright, colourful) x 0..6, z 0..-6 =================
const wood=canvasTex(512,512,(c)=>{ for(let i=0;i<8;i++){ c.fillStyle=['#c98a55','#bf7f4b','#d29560','#c4844f'][i%4]; c.fillRect(0,i*64,512,64); c.fillStyle='rgba(60,30,10,0.35)'; c.fillRect(0,i*64,512,3); c.fillRect((i*197)%512,i*64,3,64);} },[3,3]);
const floor=new THREE.Mesh(new THREE.PlaneGeometry(6,6),new THREE.MeshStandardMaterial({map:wood,roughness:0.7}));
floor.rotation.x=-Math.PI/2; floor.position.set(3,0,-3); floor.receiveShadow=true; scene.add(floor);
const wallM=new THREE.MeshStandardMaterial({color:0x8a6fe0,roughness:0.9}), wallS=new THREE.MeshStandardMaterial({color:0x4fc7c0,roughness:0.9});
function wall(w,h,x,y,z,ry,m=wallM){const p=new THREE.Mesh(new THREE.PlaneGeometry(w,h),m); p.position.set(x,y,z); p.rotation.y=ry; p.receiveShadow=true; scene.add(p); return p;}
wall(6,2.8,3,1.4,-6,0); wall(6,2.8,0,1.4,-3,Math.PI/2,wallS); wall(6,2.8,6,1.4,-3,-Math.PI/2,new THREE.MeshStandardMaterial({color:0xff8a5c,roughness:0.9})); wall(6,2.8,3,1.4,0,Math.PI);
const ceil=wall(6,6,3,2.8,-3,0,new THREE.MeshStandardMaterial({color:0x3a3150})); ceil.rotation.set(Math.PI/2,0,0);
// acoustic foam panels (team colours: orange left, teal right)
for(let i=0;i<4;i++) for(let j=0;j<2;j++){ const left=i<2; const p=obox(0.5,0.5,0.06,toon(left?0xff8c1f:0x2ec4b6),0.008); p.position.set(0.7+i*0.55+(left?0:3.0),1.15+j*0.55,-5.95); scene.add(p);
  for(let k=0;k<3;k++){ const r=new THREE.Mesh(new THREE.BoxGeometry(0.46,0.04,0.03),toon(left?0xe07010:0x22a396)); r.position.set(p.position.x,p.position.y-0.15+k*0.15,-5.9); scene.add(r);} }
// big wall screen: topic icon (male vs female symbols + broken heart), no words
const iconTex=canvasTex(640,360,(c,w,h)=>{ const g=c.createLinearGradient(0,0,w,h); g.addColorStop(0,'#1b1030'); g.addColorStop(1,'#10203a'); c.fillStyle=g; c.fillRect(0,0,w,h);
  c.shadowBlur=24; c.fillStyle=c.shadowColor='#ff8c1f'; c.save(); c.translate(130,185); c.beginPath(); for(let k=0;k<=40;k++){ const a=k/40*2*Math.PI; c.lineTo(58*Math.sin(a)**3,-58*(13*Math.cos(a)-5*Math.cos(2*a)-2*Math.cos(3*a)-Math.cos(4*a))/16);} c.fill(); c.restore();
  c.fillStyle=c.shadowColor='#2ee6d0'; c.beginPath(); c.arc(510,180,58,0,7); c.fill(); c.shadowBlur=0; c.strokeStyle='#10203a'; c.lineWidth=10; c.beginPath(); c.arc(510,180,40,0,7); c.stroke();
  c.shadowBlur=20; c.shadowColor='#ffffff'; for(const [dx,rot] of [[-22,-0.12],[22,0.12]]){ c.save(); c.translate(320+dx,185); c.rotate(rot); c.fillStyle='#f4f1e6'; c.beginPath(); c.moveTo(-50*(dx<0?1:0),-110);
    const x0=dx<0?-50:0, x1=dx<0?0:50; c.moveTo(x0,-110); c.lineTo(x1,-110); for(let y=-110;y<=110;y+=20) c.lineTo(x1+(dx<0?((y/20)%2?6:-6):0),y); c.lineTo(x0,110); for(let y=110;y>=-110;y-=20) c.lineTo(x0+(dx>0?((y/20)%2?6:-6):0),y); c.fill();
    c.shadowBlur=0; c.fillStyle='#9a9384'; for(let y=-80;y<=70;y+=26) c.fillRect(x0+8,y,42,8); c.restore(); }
  c.shadowBlur=0; });
{ const fr=obox(1.7,1.0,0.06,toon(0x111114),0.01); fr.position.set(3.0,1.62,-5.94); scene.add(fr); const sc=new THREE.Mesh(new THREE.PlaneGeometry(1.6,0.9),new THREE.MeshBasicMaterial({map:iconTex})); sc.position.set(3.0,1.62,-5.9); scene.add(sc); }
// ON AIR neon
const onair=canvasTex(256,96,(c)=>{ c.fillStyle='#2a0a10'; c.fillRect(0,0,256,96); c.font='bold 58px Poppins'; c.textAlign='center'; c.shadowColor='#ff2a4a'; c.shadowBlur=18; c.fillStyle='#ff4a64'; c.fillText('ON AIR',128,68); });
{ const p=new THREE.Mesh(new THREE.PlaneGeometry(0.62,0.23),new THREE.MeshBasicMaterial({map:onair})); p.position.set(3.0,2.38,-5.9); scene.add(p); const f=obox(0.66,0.27,0.04,toon(0x18181b),0.008); f.position.set(3.0,2.38,-5.93); scene.add(f); }
// LED strips (pink + teal) along the back wall
for(const [y,col] of [[0.08,0xff3fb4],[2.7,0x2ee6d0]]){ const s=new THREE.Mesh(new THREE.BoxGeometry(6,0.035,0.03),new THREE.MeshBasicMaterial({color:col})); s.position.set(3,y,-5.95); scene.add(s); }
for(const z of [-1,-3,-5]){ const s=new THREE.Mesh(new THREE.BoxGeometry(0.03,0.035,1.6),new THREE.MeshBasicMaterial({color:0xff3fb4})); s.position.set(0.03,2.7,z); scene.add(s); }
// furniture
const rug=await QM('Carpet_Round',3.0,-3.4,0,null,3.0); tint(rug,0x3a2a6a); rug.position.y=0.002;
await QM('Bookshelf',0.25,-4.6,Math.PI/2,1.9); await QM('Light_Floor1',5.5,-5.4,0,1.7); await QM('Houseplant_3',0.55,-5.45,0,1.1); await QM('Houseplant_5',5.45,-4.3,0,0.9);
await QM('Houseplant_1',0.5,-2.2,0,0.8); await QM('Shelf_Small1',5.9,-2.6,-Math.PI/2,null,0.8,1.3);
// side counter with the coffee machine (back-left)
{ const ct=obox(0.9,0.9,0.45,toon(0xf2f2f4),0.01); ct.position.set(1.05,0.45,-5.6); scene.add(ct); const top=obox(0.94,0.04,0.48,toon(0x2a2a30),0.008); top.position.set(1.05,0.92,-5.6); scene.add(top);
  const cm=obox(0.26,0.34,0.24,toon(0x222226),0.01); cm.position.set(0.9,1.11,-5.62); scene.add(cm); const cl=new THREE.Mesh(new THREE.SphereGeometry(0.015,8,6),new THREE.MeshBasicMaterial({color:0x3aff6a})); cl.position.set(0.98,1.2,-5.49); scene.add(cl);
  for(const [x,col] of [[1.25,0xff8c1f],[1.38,0x2ec4b6]]){ const m=new THREE.Mesh(new THREE.CylinderGeometry(0.035,0.03,0.09,14),toon(col)); m.position.set(x,0.985,-5.55); scene.add(m);} }
// ---------- table (between the hosts) ----------
const TBL=[3.0,-3.22];
const table=await QM('Table_RoundSmall',TBL[0],TBL[1],0,0.47,null); tint(table,0xffffff);
const TOP=0.47;
// ---------- chairs (code-built rolling podcast chairs, team colours) ----------
function makeChair(col){ const g=new THREE.Group(); const C=toon(col), D=toon(0x1d1d22);
  const seat=obox(0.5,0.1,0.46,C,0.01); seat.position.set(0,0.34,0); g.add(seat);
  const back=obox(0.5,0.62,0.09,C,0.01); back.position.set(0,0.68,-0.24); back.rotation.x=-0.12; g.add(back);
  for(const s of [-1,1]){ const a=obox(0.06,0.06,0.36,D,0.008); a.position.set(0.27*s,0.55,-0.02); g.add(a); const p=obox(0.035,0.18,0.035,D,0.006); p.position.set(0.27*s,0.45,0.08); g.add(p); }
  const post=obox(0.05,0.24,0.05,D,0.006); post.position.set(0,0.17,0); g.add(post);
  for(let i=0;i<5;i++){ const a=i*2*Math.PI/5; const leg=obox(0.04,0.035,0.3,D,0.005); leg.position.set(Math.sin(a)*0.15,0.05,Math.cos(a)*0.15); leg.rotation.y=a; g.add(leg);
    const w=new THREE.Mesh(new THREE.SphereGeometry(0.03,8,6),D); w.position.set(Math.sin(a)*0.29,0.03,Math.cos(a)*0.29); g.add(w); }
  g.traverse(m=>{if(m.isMesh)m.castShadow=true;}); scene.add(g); return g; }
const chairB=makeChair(0xff8c1f), chairX=makeChair(0x2ec4b6);
// ---------- cast ----------
const B=makeChar('gta'), X=makeChar('rbx'); scene.add(B.root,X.root);
// ---------- mic stands (floor boom, mic just below the monitor) ----------
function makeMic(){ const g=new THREE.Group(); const D=toon(0x1d1d22);
  const base=new THREE.Mesh(new THREE.CylinderGeometry(0.12,0.13,0.03,18),D); base.position.y=0.015; g.add(base);
  const pole=obox(0.025,0.82,0.025,D,0.006); pole.position.y=0.42; g.add(pole);
  const arm=new THREE.Group(); arm.position.y=0.83; g.add(arm); const ab=obox(0.022,0.022,0.36,D,0.006); ab.position.z=0.18; arm.add(ab);
  const cap=new THREE.Group(); cap.position.set(0,0.0,0.36); arm.add(cap);
  const body=obox(0.06,0.15,0.06,toon(0x2a2a30),0.008); body.position.y=0.06; cap.add(body);
  const grill=new THREE.Mesh(new THREE.SphereGeometry(0.042,14,10),toon(0x8a8a92)); grill.position.y=0.15; cap.add(grill);
  const gO=new THREE.Mesh(new THREE.SphereGeometry(0.05,14,10),INKM); gO.position.y=0.15; cap.add(gO);
  g.traverse(m=>{if(m.isMesh)m.castShadow=true;}); scene.add(g); return {g,arm,cap}; }
const micB=makeMic(), micX=makeMic();
// ---------- mugs + coffee pot ----------
const coffeeM=new THREE.MeshToonMaterial({color:0x5a3214});
function makeMug(col,label){ const g=new THREE.Group(); const m=new THREE.Mesh(new THREE.CylinderGeometry(0.042,0.038,0.1,16,1,true),toon(col)); m.material.side=THREE.DoubleSide; g.add(m);
  const mo=new THREE.Mesh(new THREE.CylinderGeometry(0.049,0.045,0.11,16),INKM); g.add(mo);
  const bot=new THREE.Mesh(new THREE.CircleGeometry(0.038,16),toon(col)); bot.rotation.x=-Math.PI/2; bot.position.y=-0.049; g.add(bot);
  const liq=new THREE.Mesh(new THREE.CircleGeometry(0.04,16),coffeeM); liq.rotation.x=-Math.PI/2; liq.position.y=0.02; g.add(liq);
  const hd=new THREE.Mesh(new THREE.TorusGeometry(0.026,0.008,6,12),toon(col)); hd.position.set(0.05,0,0); hd.rotation.y=Math.PI/2; g.add(hd);
  g.userData.liq=liq; return g; }
const mugB=makeMug(0xff8c1f), mugX=makeMug(0x2ec4b6);
const pot=new THREE.Group(); { const gl=new THREE.Mesh(new THREE.CylinderGeometry(0.05,0.065,0.14,16),new THREE.MeshToonMaterial({color:0x9fd8ff,transparent:true,opacity:0.55})); pot.add(gl);
  const lq=new THREE.Mesh(new THREE.CylinderGeometry(0.06,0.064,0.07,16),coffeeM); lq.position.y=-0.03; pot.add(lq);
  const lid=obox(0.1,0.03,0.1,toon(0x1d1d22),0.006); lid.position.y=0.085; pot.add(lid); const hdl=obox(0.02,0.1,0.03,toon(0x1d1d22),0.005); hdl.position.set(0.075,0.01,0); pot.add(hdl);
  const sp=obox(0.04,0.02,0.03,toon(0x1d1d22),0.004); sp.position.set(-0.07,0.06,0); pot.add(sp); }
const spout=new THREE.Object3D(); spout.position.set(-0.09,0.065,0); pot.add(spout);
scene.add(mugB,mugX,pot);
// liquid stream (rebuilt per frame) + puddle
let stream=null; function setStream(pts,r=0.008){ if(stream){ scene.remove(stream); stream.geometry.dispose(); } if(!pts){stream=null;return;} const cv=new THREE.CatmullRomCurve3(pts.map(p=>new THREE.Vector3(...p))); stream=new THREE.Mesh(new THREE.TubeGeometry(cv,24,r,6,false),coffeeM); scene.add(stream); }
let stream2=null; function setStream2(pts){ if(stream2){ scene.remove(stream2); stream2.geometry.dispose(); } if(!pts){stream2=null;return;} const cv=new THREE.CatmullRomCurve3(pts.map(p=>new THREE.Vector3(...p))); stream2=new THREE.Mesh(new THREE.TubeGeometry(cv,24,0.007,6,false),coffeeM); scene.add(stream2); }
const puddle=new THREE.Mesh(new THREE.CircleGeometry(1,28),new THREE.MeshToonMaterial({color:0x4a2810})); puddle.rotation.x=-Math.PI/2; scene.add(puddle); puddle.visible=false;
// ---------- phones ----------
function makePhone(){ const g=new THREE.Group(); const b=obox(0.075,0.012,0.15,toon(0x111114),0.005); g.add(b);
  const tx=canvasTex(150,300,(c)=>{c.fillStyle='#000';c.fillRect(0,0,150,300);}); const sc=new THREE.Mesh(new THREE.PlaneGeometry(0.068,0.14),new THREE.MeshBasicMaterial({map:tx})); sc.rotation.x=-Math.PI/2; sc.position.y=0.0065; g.add(sc);
  scene.add(g); return {g,tx}; }
function phoneScreen(P,on,who){ const c=P.tx.userData.cv.getContext('2d'); c.fillStyle=on?'#1b2340':'#050507'; c.fillRect(0,0,150,300);
  if(on){ c.fillStyle='#fff'; c.font='bold 34px Poppins'; c.textAlign='center'; c.fillText('3:07',75,60); c.fillStyle='#f2f2f6'; c.beginPath(); c.roundRect(8,110,134,70,12); c.fill();
    c.fillStyle='#2ecc71'; c.beginPath(); c.arc(31,135,13,0,7); c.fill(); c.fillStyle='#111'; c.font='bold 15px Poppins'; c.textAlign='left'; c.fillText(who==='gta'?'Jess':'Pay',52,140); c.font='14px Poppins'; c.fillText(who==='gta'?'still waiting':'Request sent',18,166); }
  P.tx.needsUpdate=true; }
const phB=makePhone(), phX=makePhone(); phoneScreen(phB,false); phoneScreen(phX,false);
// ---------- printer = LIE DETECTOR ----------
const PR=[3.0,TOP,-3.42];
const printer=new THREE.Group(); printer.position.set(PR[0],PR[1],PR[2]); scene.add(printer);
const prFace=canvasTex(128,64,()=>{});
{ const b=obox(0.26,0.12,0.18,toon(0xe8e9ea),0.009); b.position.y=0.06; printer.add(b); const tr=obox(0.2,0.02,0.1,toon(0xf6f6f6),0.006); tr.position.set(0,0.13,-0.03); printer.add(tr);
  const fp=new THREE.Mesh(new THREE.PlaneGeometry(0.12,0.06),new THREE.MeshBasicMaterial({map:prFace})); fp.position.set(-0.04,0.065,0.0905); printer.add(fp); }
function drawPrFace(mode,t){ const c=prFace.userData.cv.getContext('2d'); c.fillStyle='#16201b'; c.fillRect(0,0,128,64); const col=mode==='lie'?'#ff2a2a':'#4dff73';
  c.strokeStyle=col; c.shadowColor=col; c.shadowBlur=8; c.lineWidth=6; c.lineCap='round';
  if(mode==='lie'){ c.beginPath(); c.moveTo(30,14); c.lineTo(50,30); c.moveTo(98,14); c.lineTo(78,30); c.stroke(); c.beginPath(); c.arc(64,52,12,Math.PI,0); c.stroke(); }
  else { c.beginPath(); c.moveTo(34,24); c.lineTo(46,24); c.moveTo(82,24); c.lineTo(94,24); c.moveTo(44,44); c.lineTo(84,44); c.stroke(); }
  c.shadowBlur=0; prFace.needsUpdate=true; }
const siren=new THREE.Group(); siren.position.set(0.08,0.14,0.02); printer.add(siren);
const sirenM=new THREE.MeshBasicMaterial({color:0x661111}); { const d=new THREE.Mesh(new THREE.SphereGeometry(0.035,14,8,0,Math.PI*2,0,Math.PI/2),sirenM); siren.add(d); const dO=new THREE.Mesh(new THREE.SphereGeometry(0.041,14,8,0,Math.PI*2,0,Math.PI/2),INKM); siren.add(dO); }
const sirenL=new THREE.SpotLight(0xff2020,0,6,0.7,0.4,1); siren.add(sirenL); const sirT=new THREE.Object3D(); siren.add(sirT); sirenL.target=sirT;
const sirenG=new THREE.Sprite(new THREE.SpriteMaterial({map:glowTex,color:0xff3030,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false})); sirenG.scale.setScalar(0.3); sirenG.position.y=0.03; siren.add(sirenG);
const paperTex=canvasTex(256,360,(c)=>{ c.fillStyle='#fbfbf6'; c.fillRect(0,0,256,360); c.fillStyle='#333'; c.font='bold 22px monospace'; c.textAlign='center';
  c.fillText('LIE DETECTOR',128,40); c.font='16px monospace'; c.fillText('SUBJECT: BLAZE',128,70); c.fillText('PAID WITH: CHARM',128,96); c.fillText('BALANCE: $0.00',128,118);
  c.save(); c.translate(128,230); c.rotate(-0.18); c.strokeStyle='#e01b1b'; c.lineWidth=10; c.strokeRect(-100,-60,200,110); c.fillStyle='#e01b1b'; c.font='bold 96px Poppins'; c.fillText('LIE',0,32); c.restore(); });
const paper=new THREE.Mesh(new THREE.PlaneGeometry(0.16,0.225),new THREE.MeshToonMaterial({map:paperTex,side:THREE.DoubleSide})); scene.add(paper); paper.visible=false;
// ---------- soundboard ----------
const SB=[3.0,TOP,-3.0];
const sboard=new THREE.Group(); sboard.position.set(SB[0],SB[1],SB[2]); scene.add(sboard);
const sbBtn=[]; { const b=obox(0.24,0.035,0.1,toon(0x26262c),0.006); b.position.y=0.0175; sboard.add(b);
  for(const [i,col] of [[0,0xff2a2a],[1,0xffd21a],[2,0x2a8bff]].map((v,k)=>v)){ const bt=new THREE.Mesh(new THREE.CylinderGeometry(0.028,0.03,0.025,16),toon(col)); bt.position.set(-0.075+i*0.075,0.045,0); sboard.add(bt); sbBtn.push(bt); } }
// ---------- spit spray particles ----------
const spitP=[]; for(let i=0;i<40;i++){ const s=new THREE.Sprite(new THREE.SpriteMaterial({map:glowTex,color:0xb0702c,transparent:true,depthWrite:false})); s.visible=false; scene.add(s); spitP.push(s); }
// ---------- lights: bright, warm key + pink/teal rims ----------
scene.add(new THREE.HemisphereLight(0xfff2ea,0x6a5070,1.25));
const key=new THREE.DirectionalLight(0xfff0dc,1.7); key.position.set(3.6,5,1.5); key.target.position.set(3,0,-3.4); key.castShadow=true;
key.shadow.mapSize.set(1024,1024); Object.assign(key.shadow.camera,{left:-4,right:4,top:4,bottom:-4,near:0.5,far:15}); key.shadow.bias=-0.0005; scene.add(key,key.target);
const rimP=new THREE.PointLight(0xff4fc0,1.6,5,1.3); rimP.position.set(1.2,2.0,-4.6); scene.add(rimP);
const rimT=new THREE.PointLight(0x2ee6d0,1.6,5,1.3); rimT.position.set(4.8,2.0,-4.6); scene.add(rimT);
const fill=new THREE.PointLight(0xffe0c0,0.9,6,1.2); fill.position.set(3,1.8,-1.2); scene.add(fill);
