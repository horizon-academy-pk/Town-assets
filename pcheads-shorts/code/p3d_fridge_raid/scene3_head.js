<!doctype html><html><body style="margin:0;background:#000">
<script type="importmap">{"imports":{"three":"/node_modules/three/build/three.module.js","three/addons/":"/node_modules/three/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {makeChar, pose, obox, toon, GAITS} from '/cast3d.js';
const W=720,H=1280;
const R=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
R.setSize(W,H); R.setPixelRatio(1); R.shadowMap.enabled=true; R.shadowMap.type=THREE.PCFSoftShadowMap;
R.outputColorSpace=THREE.SRGBColorSpace; R.toneMapping=THREE.ACESFilmicToneMapping; R.toneMappingExposure=1.25;
document.body.appendChild(R.domElement);
const scene=new THREE.Scene(); scene.background=new THREE.Color(0x0b0d16);
const cam=new THREE.PerspectiveCamera(50,W/H,0.03,60);
const TL=await (await fetch('/timeline3.json')).json();
const L=new GLTFLoader(); const cache={};
async function QM(n,x,z,ry=0,Hh=null,Wd=null,y=0){ if(!cache[n]) cache[n]=(await L.loadAsync('/qm/house_interior_pack/'+n+'.glb')).scene; const o=cache[n].clone(true);
 o.traverse(m=>{if(m.isMesh){m.castShadow=m.receiveShadow=true;}});
 const s=new THREE.Box3().setFromObject(o).getSize(new THREE.Vector3()); o.scale.multiplyScalar(Hh?Hh/s.y:(Wd?Wd/Math.max(s.x,s.z):1));
 const g=new THREE.Group(); g.add(o); const b=new THREE.Box3().setFromObject(o), c=b.getCenter(new THREE.Vector3());
 o.position.set(-c.x,-b.min.y,-c.z); g.position.set(x,y,z); g.rotation.y=ry; scene.add(g);
 const sz=new THREE.Box3().setFromObject(g).getSize(new THREE.Vector3()); g.userData.size=sz; return g;}
// ---------- room (6 x 6, x 0..6, z 0..-6) ----------
const fc=document.createElement('canvas'); fc.width=fc.height=512; const fx=fc.getContext('2d');
for(let i=0;i<8;i++)for(let j=0;j<8;j++){fx.fillStyle=(i+j)%2?'#c9c3b4':'#8f8a7e'; fx.fillRect(i*64,j*64,64,64);}
const ftex=new THREE.CanvasTexture(fc); ftex.colorSpace=THREE.SRGBColorSpace; ftex.wrapS=ftex.wrapT=THREE.RepeatWrapping; ftex.repeat.set(3,3);
const floor=new THREE.Mesh(new THREE.PlaneGeometry(6,6),new THREE.MeshStandardMaterial({map:ftex,roughness:0.6}));
floor.rotation.x=-Math.PI/2; floor.position.set(3,0,-3); floor.receiveShadow=true; scene.add(floor);
const wallM=new THREE.MeshStandardMaterial({color:0x6c8fa6,roughness:0.9});
function wall(w,h,x,y,z,ry,m=wallM){const p=new THREE.Mesh(new THREE.PlaneGeometry(w,h),m); p.position.set(x,y,z); p.rotation.y=ry; p.receiveShadow=true; scene.add(p); return p;}
wall(6,2.6,3,1.3,-6,0); wall(6,2.6,0,1.3,-3,Math.PI/2); wall(6,2.6,6,1.3,-3,-Math.PI/2); wall(6,2.6,3,1.3,0,Math.PI);
const ceil=wall(6,6,3,2.6,-3,0,new THREE.MeshStandardMaterial({color:0x2b3040})); ceil.rotation.set(Math.PI/2,0,0);
// wainscot stripe
const strip=new THREE.Mesh(new THREE.BoxGeometry(0.02,0.08,6),new THREE.MeshStandardMaterial({color:0xe9e2cf})); strip.position.set(0.01,0.9,-3); scene.add(strip);
const strip2=strip.clone(); strip2.position.x=5.99; scene.add(strip2);
// counters along the back wall
let cx=0.2; const row=['Kitchen_3Drawers','Kitchen_Sink','Kitchen_2Drawers','Kitchen_Oven','Kitchen_1Drawers'];
const placed={};
for(const n of row){ const g=await QM(n,0,-5.7,0,0.92); const w=g.userData.size.x; g.position.x=cx+w/2; g.position.z=-6+g.userData.size.z/2+0.01; placed[n]=g; cx+=w; }
let ux=0.2; for(const n of ['Kitchen_Cabinet1','Kitchen_Cabinet2','Kitchen_Cabinet1']){ const g=await QM(n,0,-5.8,0,0.7,null,1.55); const w=g.userData.size.x; g.position.x=ux+w/2; g.position.z=-6+g.userData.size.z/2+0.01; ux+=w+(n==='Kitchen_Cabinet2'?1.0:0);}
window.COUNTER_END=cx;
// window with moon glow above the sink
const sk=placed['Kitchen_Sink']; const wx=sk.position.x;
const moonPlane=new THREE.Mesh(new THREE.PlaneGeometry(0.95,0.75),new THREE.MeshBasicMaterial({color:0x9ec3ff})); moonPlane.position.set(wx,1.75,-5.995); scene.add(moonPlane);
for(const [w,h,x,y] of [[1.05,0.06,wx,2.13],[1.05,0.06,wx,1.37],[0.06,0.8,wx-0.5,1.75],[0.06,0.8,wx+0.5,1.75],[0.04,0.76,wx,1.75],[1.0,0.04,wx,1.75]]){
  const b=obox(w,h,0.05,toon(0xe8e4da),0.008); b.position.set(x,y,-5.97); scene.add(b);}
// oven clock 3:00
const oc=document.createElement('canvas'); oc.width=128; oc.height=48; const ox=oc.getContext('2d');
ox.fillStyle='#050805'; ox.fillRect(0,0,128,48); ox.fillStyle='#46ff6a'; ox.font='bold 38px monospace'; ox.textAlign='center'; ox.fillText('3:00',64,38);
const ot=new THREE.CanvasTexture(oc); const ov=placed['Kitchen_Oven'];
const clock=new THREE.Mesh(new THREE.PlaneGeometry(0.16,0.06),new THREE.MeshBasicMaterial({map:ot})); clock.position.set(ov.position.x,0.84,-6+ov.userData.size.z+0.012); scene.add(clock);
// table + chairs, plant, door, rug, trash
await QM('Table_RoundSmall',1.7,-3.3,0,0.74); await QM('Chair_1',1.15,-3.3,Math.PI/2,0.9); await QM('Chair_1',2.25,-3.3,-Math.PI/2,0.9);
await QM('Houseplant_3',5.6,-0.6,0,0.9); await QM('Door_1',0.03,-1.2,Math.PI/2,2.0); await QM('Trashcan_Green',0.35,-4.9,0,0.45);
await QM('Shelf_Small1',5.97,-2.6,-Math.PI/2,null,0.7,1.5);
// ---------- fridge (code-built so the door opens) x 4.2..5.0, z -6..-5.3 ----------
const FX0=Math.max(4.2,cx+0.03), FW=0.8, FD=0.68, FH=1.85, FZ=-6+FD; window.FX0=FX0;
const fr=new THREE.Group(); scene.add(fr);
const fW=toon(0xe9edf2), fIn=new THREE.MeshStandardMaterial({color:0xf4f7ff,emissive:0xbfd4ff,emissiveIntensity:0.0});
for(const [w,h,d,x,y,z] of [[0.04,FH,FD,FX0+0.02,FH/2,-6+FD/2],[0.04,FH,FD,FX0+FW-0.02,FH/2,-6+FD/2],[FW,0.04,FD,FX0+FW/2,FH-0.02,-6+FD/2],[FW,0.08,FD,FX0+FW/2,0.04,-6+FD/2]]){
  const b=obox(w,h,d,fW,0.012); b.position.set(x,y,z); fr.add(b);}
const backP=new THREE.Mesh(new THREE.BoxGeometry(FW,FH,0.02),fIn); backP.position.set(FX0+FW/2,FH/2,-5.99); fr.add(backP);
for(const y of [0.55,1.0,1.42]){ const s=new THREE.Mesh(new THREE.BoxGeometry(FW-0.08,0.015,FD-0.06),new THREE.MeshStandardMaterial({color:0xddeeff,transparent:true,opacity:0.7})); s.position.set(FX0+FW/2,y,-6+FD/2); fr.add(s);}
// fridge contents
const milk=obox(0.1,0.22,0.1,toon(0xf5f5f5),0.008); milk.position.set(FX0+0.18,1.12,-5.6); fr.add(milk);
const mlab=obox(0.102,0.07,0.102,toon(0x3d7be0),0.004); mlab.position.set(FX0+0.18,1.1,-5.6); fr.add(mlab);
const jar=new THREE.Mesh(new THREE.CylinderGeometry(0.06,0.06,0.13,16),toon(0xd8452e)); jar.position.set(FX0+0.62,1.08,-5.7); fr.add(jar);
const melon=new THREE.Mesh(new THREE.SphereGeometry(0.12,16,12),toon(0x3d9a3a)); melon.position.set(FX0+0.55,0.68,-5.7); fr.add(melon);
function cakeSlice(){ const g=new THREE.Group();
  const s=new THREE.Mesh(new THREE.CylinderGeometry(0.13,0.13,0.09,16,1,false,-0.5,1.0),toon(0xf3c9d6)); g.add(s);
  const top=new THREE.Mesh(new THREE.CylinderGeometry(0.132,0.132,0.02,16,1,false,-0.5,1.0),toon(0xffffff)); top.position.y=0.05; g.add(top);
  const ch=new THREE.Mesh(new THREE.SphereGeometry(0.02,10,8),toon(0xd11a2a)); ch.position.set(0,0.075,0.09); g.add(ch);
  const plate=new THREE.Mesh(new THREE.CylinderGeometry(0.15,0.15,0.012,20),toon(0xeeeeee)); plate.position.y=-0.05; g.add(plate);
  return g;}
const cake=cakeSlice(); cake.position.set(FX0+0.4,1.07,-5.45); cake.rotation.y=-Math.PI/2+Math.PI; fr.add(cake);
const cakeHand=cakeSlice(); cakeHand.scale.setScalar(0.8); cakeHand.visible=false;
// door
const hinge=new THREE.Group(); hinge.position.set(FX0,0,FZ); scene.add(hinge);
const door=obox(FW,FH,0.07,fW,0.014); door.position.set(FW/2,FH/2,0.035); hinge.add(door);
const handle=obox(0.035,0.5,0.04,toon(0x9aa3ad),0.008); handle.position.set(FW-0.08,1.15,0.1); hinge.add(handle);
for(const y of [0.5,0.95,1.35]){ const sh=obox(FW-0.12,0.08,0.09,toon(0xdfe9f5),0.006); sh.position.set(FW/2,y,-0.05); hinge.add(sh);}
const fridgeLight=new THREE.PointLight(0xfff1d0,0,4.5,1.6); fridgeLight.position.set(FX0+FW/2,1.2,-5.0); scene.add(fridgeLight);
const fridgeSpot=new THREE.SpotLight(0xfff1d0,0,6,0.7,0.6,1.2); fridgeSpot.position.set(FX0+FW/2,1.25,-5.55); fridgeSpot.target.position.set(FX0+FW/2,0.9,-3.5); fridgeSpot.castShadow=true; scene.add(fridgeSpot,fridgeSpot.target);
// ---------- lights: 3 AM ----------
scene.add(new THREE.HemisphereLight(0x6a7cac,0x24222c,1.05));
const moon=new THREE.DirectionalLight(0xa9c6ff,1.3); moon.position.set(wx,3.2,-9); moon.target.position.set(3,0,-2); moon.castShadow=true;
moon.shadow.mapSize.set(1024,1024); Object.assign(moon.shadow.camera,{left:-5,right:5,top:5,bottom:-5,near:0.5,far:20}); scene.add(moon,moon.target);
const night=new THREE.PointLight(0xffb070,0.9,3.5,1.5); night.position.set(1.0,1.35,-5.5); scene.add(night);
const fill=new THREE.PointLight(0x8fa5e0,1.3,8,1.1); fill.position.set(3,2.4,-1.5); scene.add(fill);
// ---------- cast ----------
const V=makeChar('vil'), C=makeChar('cop'); scene.add(V.root,C.root); scene.add(cakeHand);
const mug=new THREE.Group(); { const m=obox(0.07,0.09,0.07,toon(0xf4f4f4),0.008); mug.add(m); const hd=new THREE.Mesh(new THREE.TorusGeometry(0.025,0.007,6,12),toon(0xf4f4f4)); hd.position.set(0.045,0,0); hd.rotation.y=Math.PI/2; mug.add(hd);} C.prop.add(mug); mug.position.set(0,0.03,0.05);
// dizzy stars
const stars=[]; { const sc=document.createElement('canvas'); sc.width=sc.height=64; const s=sc.getContext('2d'); s.translate(32,32); s.beginPath();
 for(let i=0;i<10;i++){const r=i%2?11:28,a=i*Math.PI/5-Math.PI/2; s.lineTo(r*Math.cos(a),r*Math.sin(a));} s.closePath(); s.fillStyle='#ffd21a'; s.fill(); s.lineWidth=4; s.strokeStyle='#111'; s.stroke();
 const st=new THREE.CanvasTexture(sc); for(let i=0;i<4;i++){const sp=new THREE.Sprite(new THREE.SpriteMaterial({map:st,depthTest:false})); sp.scale.setScalar(0.13); sp.visible=false; scene.add(sp); stars.push(sp);} }

// ---------- choreography helpers ----------
const sm=x=>{x=Math.max(0,Math.min(1,x)); return x*x*(3-2*x);};
function keys(K,t){ if(t<=K[0][0]) return K[0][1]; for(let i=1;i<K.length;i++){ if(t<K[i][0]){ const [t0,v0]=K[i-1],[t1,v1]=K[i]; return v0+(v1-v0)*sm((t-t0)/(t1-t0)); } } return K[K.length-1][1]; }
function spring(t,t0,a,b,w=26,z=0.32){ if(t<t0) return a; const k=t-t0; return b+(a-b)*Math.exp(-z*w*k)*Math.cos(w*Math.sqrt(1-z*z)*k); }
function springs(K,t,w=26,z=0.32){ let v=K[0][1]; for(let i=1;i<K.length;i++) if(t>=K[i][0]) v=spring(t,K[i][0],K[i-1][1],K[i][1],w,z); return v; }
const pulse=(t,t0,amp,f=38,d=11)=>{const k=t-t0; return k<0?0:amp*Math.exp(-k*d)*Math.cos(k*f);};
const arc=(t,t0,dur,h)=>{const k=(t-t0)/dur; return (k<0||k>1)?0:h*Math.sin(k*Math.PI);};
function ampOf(who,t){ return TL.amp[who][Math.round(t*TL.fps)]||0; }
function path(S,t){
  let dist=0, last=S[0];
  for(const s of S){ const len=Math.hypot(s.b[0]-s.a[0],s.b[1]-s.a[1]);
    if(t<s.t0) return {x:last===s?s.a[0]:last.b[0], z:last===s?s.a[1]:last.b[1], moving:false, gait:last.gait, phase:dist/GAITS[last.gait].stride*Math.PI};
    if(t<s.t1){ const k=(t-s.t0)/(s.t1-s.t0);
      return {x:s.a[0]+(s.b[0]-s.a[0])*k, z:s.a[1]+(s.b[1]-s.a[1])*k, moving:true, gait:s.gait, phase:(dist+len*k)/GAITS[s.gait].stride*Math.PI}; }
    dist+=len; last=s; }
  return {x:last.b[0], z:last.b[1], moving:false, gait:last.gait, phase:dist/GAITS[last.gait].stride*Math.PI};
}
