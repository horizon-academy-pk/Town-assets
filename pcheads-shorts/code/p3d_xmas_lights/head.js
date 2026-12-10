<!doctype html><html><body style="margin:0;background:#000">
<script type="importmap">{"imports":{"three":"/node_modules/three/build/three.module.js","three/addons/":"/node_modules/three/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {makeChar, pose, obox, toon, GAITS} from '/cast3d.js';
const W=720,H=1280;
const R=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
R.setSize(W,H); R.setPixelRatio(1); R.shadowMap.enabled=true; R.shadowMap.type=THREE.PCFSoftShadowMap;
R.outputColorSpace=THREE.SRGBColorSpace; R.toneMapping=THREE.ACESFilmicToneMapping; R.toneMappingExposure=1.15;
document.body.appendChild(R.domElement);
const scene=new THREE.Scene(); scene.background=new THREE.Color(0xbfe3ff);
const cam=new THREE.PerspectiveCamera(50,W/H,0.03,60);
const TL=await (await fetch('/timeline.json')).json();
const L=new GLTFLoader(); const cache={};
const INKM=new THREE.MeshBasicMaterial({color:0x0d0d10,side:THREE.BackSide});
async function QM(n,x,z,ry=0,Hh=null,Wd=null,y=0){ if(!cache[n]) cache[n]=(await L.loadAsync('/qm/house_interior_pack/'+n+'.glb')).scene; const o=cache[n].clone(true);
 o.traverse(m=>{if(m.isMesh){m.castShadow=m.receiveShadow=true;}});
 const s=new THREE.Box3().setFromObject(o).getSize(new THREE.Vector3()); o.scale.multiplyScalar(Hh?Hh/s.y:(Wd?Wd/Math.max(s.x,s.z):1));
 const g=new THREE.Group(); g.add(o); const b=new THREE.Box3().setFromObject(o), c=b.getCenter(new THREE.Vector3());
 o.position.set(-c.x,-b.min.y,-c.z); g.position.set(x,y,z); g.rotation.y=ry; scene.add(g);
 const sz=new THREE.Box3().setFromObject(g).getSize(new THREE.Vector3()); g.userData.size=sz; return g;}
function canvasTex(w,h,draw,rep=null){ const cv=document.createElement('canvas'); cv.width=w; cv.height=h; draw(cv.getContext('2d'),w,h); const t=new THREE.CanvasTexture(cv); t.colorSpace=THREE.SRGBColorSpace; if(rep){t.wrapS=t.wrapT=THREE.RepeatWrapping; t.repeat.set(...rep);} return t; }
// ---------- room 6x6 (x 0..6, z 0..-6), bright daytime ----------
const wood=canvasTex(512,512,(c)=>{ for(let i=0;i<8;i++){ c.fillStyle=['#c98a55','#bf7f4b','#d29560','#c4844f'][i%4]; c.fillRect(0,i*64,512,64); c.fillStyle='rgba(60,30,10,0.35)'; c.fillRect(0,i*64,512,3); c.fillRect((i*197)%512,i*64,3,64);} },[3,3]);
const floor=new THREE.Mesh(new THREE.PlaneGeometry(6,6),new THREE.MeshStandardMaterial({map:wood,roughness:0.7}));
floor.rotation.x=-Math.PI/2; floor.position.set(3,0,-3); floor.receiveShadow=true; scene.add(floor);
const paper=canvasTex(256,256,(c)=>{ c.fillStyle='#f6d9b8'; c.fillRect(0,0,256,256); c.fillStyle='#f0c9a0'; for(let i=0;i<4;i++) c.fillRect(i*64,0,26,256); c.fillStyle='#e85a5a'; for(let i=0;i<4;i++) for(let j=0;j<4;j++){ c.beginPath(); c.arc(i*64+45,j*64+32,4,0,7); c.fill(); } },[6,3]);
const wallM=new THREE.MeshStandardMaterial({map:paper,roughness:0.9}), wallG=new THREE.MeshStandardMaterial({color:0x9fd8c6,roughness:0.9});
function wall(w,h,x,y,z,ry,m=wallM){const p=new THREE.Mesh(new THREE.PlaneGeometry(w,h),m); p.position.set(x,y,z); p.rotation.y=ry; p.receiveShadow=true; scene.add(p); return p;}
wall(6,2.7,3,1.35,-6,0); wall(6,2.7,0,1.35,-3,Math.PI/2,wallG); wall(6,2.7,6,1.35,-3,-Math.PI/2); wall(6,2.7,3,1.35,0,Math.PI);
const ceil=wall(6,6,3,2.7,-3,0,new THREE.MeshStandardMaterial({color:0xfff6ea})); ceil.rotation.set(Math.PI/2,0,0);
// skirting + dado rail (green)
for(const [x,z,ry,len] of [[3,-5.99,0,6],[0.01,-3,Math.PI/2,6],[5.99,-3,-Math.PI/2,6]]){ for(const [y,h,col] of [[0.06,0.12,0x2f7d5b],[0.95,0.05,0x2f7d5b]]){ const b=new THREE.Mesh(new THREE.BoxGeometry(len,h,0.02),toon(col)); b.position.set(x,y,z); b.rotation.y=ry; scene.add(b);} }
// windows with snowy day
const snowy=canvasTex(256,256,(c)=>{ const g=c.createLinearGradient(0,0,0,256); g.addColorStop(0,'#7cc6ff'); g.addColorStop(1,'#dff2ff'); c.fillStyle=g; c.fillRect(0,0,256,256);
  c.fillStyle='#ffffff'; c.beginPath(); c.moveTo(0,210); c.quadraticCurveTo(90,170,160,205); c.quadraticCurveTo(210,190,256,200); c.lineTo(256,256); c.lineTo(0,256); c.fill();
  c.fillStyle='#2f7d5b'; for(const [x,s] of [[40,1],[200,0.8]]){ c.beginPath(); c.moveTo(x,200-80*s); c.lineTo(x+28*s,205); c.lineTo(x-28*s,205); c.fill(); c.fillStyle='#fff'; c.beginPath(); c.moveTo(x,200-80*s); c.lineTo(x+10*s,200-50*s); c.lineTo(x-10*s,200-50*s); c.fill(); c.fillStyle='#2f7d5b'; }
  c.fillStyle='#fff'; for(let i=0;i<60;i++){ c.beginPath(); c.arc((i*73)%256,(i*41)%180,2+(i%3),0,7); c.fill(); } });
for(const wx of [2.6,4.6]){ const p=new THREE.Mesh(new THREE.PlaneGeometry(1.0,1.05),new THREE.MeshBasicMaterial({map:snowy})); p.position.set(wx,1.65,-5.99); scene.add(p);
  for(const [w,h,x,y] of [[1.12,0.07,wx,2.2],[1.12,0.07,wx,1.1],[0.07,1.15,wx-0.53,1.65],[0.07,1.15,wx+0.53,1.65],[0.04,1.05,wx,1.65],[1.05,0.04,wx,1.65]]){ const b=obox(w,h,0.05,toon(0xffffff),0.008); b.position.set(x,y,-5.97); scene.add(b);}
  for(const s of [-1,1]){ const cu=obox(0.22,1.35,0.04,toon(0xd83a3a),0.008); cu.position.set(wx+s*0.68,1.58,-5.93); scene.add(cu);} }
// furniture
const couch=await QM('Couch_Large1',3.6,-5.45,0,null,2.1); couch.traverse(m=>{if(m.isMesh){m.material=m.material.clone(); m.material.color=new THREE.Color(0x2bb3a3);}});
const rug=await QM('Carpet_Round',3.0,-3.2,0,null,2.7); rug.traverse(m=>{if(m.isMesh){m.material=m.material.clone(); m.material.color=new THREE.Color(0xd8383d);}}); rug.position.y=0.002;
const fp=await QM('Fireplace',0.25,-3.4,Math.PI/2,1.25);
await QM('Light_Floor1',5.55,-5.45,0,1.6); await QM('Houseplant_3',5.55,-0.6,0,1.0); await QM('Houseplant_1',0.45,-0.7,0,0.8);
await QM('Bookshelf',0.25,-1.7,Math.PI/2,1.8);
const door=await QM('Door_1',5.97,-1.55,-Math.PI/2,2.05);
const ns=await QM('NightStand_1',5.35,-3.75,-Math.PI/2,0.55);
// stockings on the fireplace
for(let i=0;i<3;i++){ const g=new THREE.Group(); const a=obox(0.06,0.22,0.12,toon([0xd83a3a,0x2f9d5b,0xd83a3a][i]),0.008); a.position.y=-0.11; g.add(a);
  const f=obox(0.06,0.07,0.2,toon([0xd83a3a,0x2f9d5b,0xd83a3a][i]),0.008); f.position.set(0,-0.2,0.05); g.add(f); const cf=obox(0.07,0.06,0.13,toon(0xffffff),0.008); g.add(cf);
  g.position.set(0.45,1.08,-3.4-0.3+i*0.3); g.rotation.y=Math.PI/2; scene.add(g); }
// garland + wreath on door
const wr=new THREE.Mesh(new THREE.TorusGeometry(0.17,0.06,10,24),toon(0x2f8d4b)); wr.position.set(5.9,1.55,-1.55); wr.rotation.y=-Math.PI/2; scene.add(wr);
const bow=obox(0.04,0.08,0.14,toon(0xd83a3a),0.006); bow.position.set(5.88,1.38,-1.55); scene.add(bow);
// presents
for(const [x,z,w,h,col,rib] of [[1.75,-5.3,0.36,0.3,0xe23b4a,0xffd23a],[2.1,-5.55,0.28,0.38,0x3a7be2,0xffffff],[1.6,-4.75,0.3,0.22,0xffc531,0xd83a3a],[2.15,-5.05,0.22,0.2,0x8f4ad8,0x5fd86a]]){
  const g=new THREE.Group(); const b=obox(w,h,w,toon(col),0.01); b.position.y=h/2; g.add(b);
  for(const r of [0,1]){ const s=new THREE.Mesh(new THREE.BoxGeometry(r?0.05:w+0.004,h+0.004,r?w+0.004:0.05),toon(rib)); s.position.y=h/2; g.add(s);} g.position.set(x,0,z); g.rotation.y=x*3; scene.add(g); }
// ---------- the BARE tree (back-left corner) ----------
const TREE=[1.2,-4.95]; const tree=new THREE.Group(); tree.position.set(TREE[0],0,TREE[1]); scene.add(tree);
{ const tr=obox(0.14,0.3,0.14,toon(0x7a4a2a),0.01); tr.position.y=0.15; tree.add(tr);
  const pot=new THREE.Mesh(new THREE.CylinderGeometry(0.22,0.17,0.28,20),toon(0xd83a3a)); pot.position.y=0.14; tree.add(pot);
  const potO=new THREE.Mesh(new THREE.CylinderGeometry(0.235,0.185,0.3,20),INKM); potO.position.y=0.14; tree.add(potO);
  for(const [r,h,y] of [[0.75,0.8,0.62],[0.6,0.7,1.05],[0.45,0.6,1.43],[0.28,0.5,1.78]]){
    const cn=new THREE.Mesh(new THREE.ConeGeometry(r,h,9),toon(0x2e9a4c)); cn.position.y=y; cn.castShadow=true; tree.add(cn);
    const co=new THREE.Mesh(new THREE.ConeGeometry(r+0.02,h+0.03,9),INKM); co.position.y=y; tree.add(co); } }
const bauble=new THREE.Group(); { const s=new THREE.Mesh(new THREE.SphereGeometry(0.055,16,12),toon(0xe23b4a)); bauble.add(s); const so=new THREE.Mesh(new THREE.SphereGeometry(0.065,16,12),INKM); bauble.add(so);
  const cp=obox(0.03,0.025,0.03,toon(0xffd23a),0.005); cp.position.y=0.06; bauble.add(cp); const thr=new THREE.Mesh(new THREE.CylinderGeometry(0.003,0.003,0.08,4),new THREE.MeshBasicMaterial({color:0x222222})); thr.position.y=0.11; bauble.add(thr); }
const BAUB=[TREE[0]+0.42,0.88,TREE[1]+0.3]; bauble.position.set(...BAUB); scene.add(bauble);
// ---------- cardboard box "XMAS LIGHTS" ----------
const BOX=[2.05,-2.85]; const box=new THREE.Group(); box.position.set(BOX[0],0,BOX[1]); box.rotation.y=0.35; scene.add(box);
const cardM=toon(0xc9955a);
const lbl=canvasTex(256,128,(c)=>{ c.fillStyle='#c9955a'; c.fillRect(0,0,256,128); c.fillStyle='#d83a3a'; c.font='bold 44px Poppins'; c.textAlign='center'; c.fillText('XMAS',128,56); c.fillStyle='#1d6b3f'; c.fillText('LIGHTS',128,104); });
{ for(const [w,h,d,x,y,z] of [[0.5,0.34,0.02,0,0.17,0.19],[0.5,0.34,0.02,0,0.17,-0.19],[0.02,0.34,0.38,0.24,0.17,0],[0.02,0.34,0.38,-0.24,0.17,0],[0.5,0.02,0.38,0,0.01,0]]){ const b=obox(w,h,d,cardM,0.008); b.position.set(x,y,z); box.add(b);}
  const lp=new THREE.Mesh(new THREE.PlaneGeometry(0.4,0.2),new THREE.MeshBasicMaterial({map:lbl})); lp.position.set(0,0.18,0.202); box.add(lp); }
const flapF=new THREE.Group(), flapB=new THREE.Group(); flapF.position.set(0,0.34,0.19); flapB.position.set(0,0.34,-0.19); box.add(flapF,flapB);
{ const a=obox(0.5,0.02,0.19,cardM,0.007); a.position.set(0,0,-0.095); flapF.add(a); const b=obox(0.5,0.02,0.19,cardM,0.007); b.position.set(0,0,0.095); flapB.add(b); }
// ---------- power strip on the nightstand ----------
const STRIP=[5.32,0.56,-3.6]; { const s=obox(0.08,0.04,0.3,toon(0xf2f2f2),0.006); s.position.set(...STRIP); scene.add(s);
  for(let i=0;i<3;i++){ const h=new THREE.Mesh(new THREE.BoxGeometry(0.04,0.006,0.05),new THREE.MeshBasicMaterial({color:0x222222})); h.position.set(STRIP[0],STRIP[1]+0.022,STRIP[2]-0.09+i*0.09); scene.add(h);}
  const led=new THREE.Mesh(new THREE.SphereGeometry(0.008,8,6),new THREE.MeshBasicMaterial({color:0xff3030})); led.position.set(STRIP[0],STRIP[1]+0.022,STRIP[2]+0.13); scene.add(led); }
// ---------- lights: bright day ----------
scene.add(new THREE.HemisphereLight(0xfff4e6,0x8a6a50,1.35));
const sun=new THREE.DirectionalLight(0xfff0d8,1.9); sun.position.set(4.5,6,1.5); sun.target.position.set(3,0,-3.2); sun.castShadow=true;
sun.shadow.mapSize.set(1024,1024); Object.assign(sun.shadow.camera,{left:-5,right:5,top:5,bottom:-5,near:0.5,far:20}); sun.shadow.bias=-0.0005; scene.add(sun,sun.target);
const win=new THREE.PointLight(0xcfe8ff,1.2,6,1.2); win.position.set(3.6,1.8,-5.2); scene.add(win);
const fire=new THREE.PointLight(0xff9a40,1.0,3,1.5); fire.position.set(0.7,0.4,-3.4); scene.add(fire);
// ---------- cast ----------
const V=makeChar('vil'), C=makeChar('cop'); scene.add(V.root,C.root);
const mug=new THREE.Group(); { const m=obox(0.07,0.09,0.07,toon(0xd83a3a),0.008); mug.add(m); const hd=new THREE.Mesh(new THREE.TorusGeometry(0.025,0.007,6,12),toon(0xd83a3a)); hd.position.set(0.045,0,0); hd.rotation.y=Math.PI/2; mug.add(hd);} C.prop.add(mug); mug.position.set(0,0.03,0.05);
const plug=new THREE.Group(); { const b=obox(0.05,0.07,0.035,toon(0xf2f2f2),0.006); plug.add(b); for(const s of [-1,1]){ const p=new THREE.Mesh(new THREE.BoxGeometry(0.008,0.035,0.004),toon(0xd8b23a)); p.position.set(s*0.012,-0.05,0); plug.add(p);} } scene.add(plug);
