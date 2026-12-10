// ================= EPISODE: Christmas Lights (ElevenLabs, ~38 s) =================
const T=TL.T, E=T.e; const Lt={}; TL.lines.forEach(l=>Lt[l.id]=l.t);
const sm=x=>{x=Math.max(0,Math.min(1,x)); return x*x*(3-2*x);};
function keys(K,t){ if(t<=K[0][0]) return K[0][1]; for(let i=1;i<K.length;i++){ if(t<K[i][0]){ const [t0,v0]=K[i-1],[t1,v1]=K[i]; return v0+(v1-v0)*sm((t-t0)/(t1-t0)); } } return K[K.length-1][1]; }
function spring(t,t0,a,b,w=26,z=0.32){ if(t<t0) return a; const k=t-t0; return b+(a-b)*Math.exp(-z*w*k)*Math.cos(w*Math.sqrt(1-z*z)*k); }
function springs(K,t,w=26,z=0.32){ let v=K[0][1]; for(let i=1;i<K.length;i++) if(t>=K[i][0]) v=spring(t,K[i][0],K[i-1][1],K[i][1],w,z); return v; }
const pulse=(t,t0,amp,f=38,d=11)=>{const k=t-t0; return k<0?0:amp*Math.exp(-k*d)*Math.cos(k*f);};
const arc=(t,t0,dur,h)=>{const k=(t-t0)/dur; return (k<0||k>1)?0:h*Math.sin(k*Math.PI);};
function ampOf(who,t){ return TL.amp[who][Math.round(t*TL.fps)]||0; }
const V0=[2.75,-3.45], COP=[4.82,-3.12], DOOR=[5.75,-1.6];
const hV=0.3, hC=Math.atan2(V0[0]-COP[0],V0[1]-COP[1])+0.55;
const ang=(a)=>((a+Math.PI)%(2*Math.PI)+2*Math.PI)%(2*Math.PI)-Math.PI;
const LOOKCOP=ang(Math.atan2(COP[0]-V0[0],COP[1]-V0[1])-hV);
const WRAP0=T.yank+0.12, WRAP1=T.yank+0.62, FB=T.FB, AGH=T.AGH, FREEZE=T.FREEZE;
const inFB=t=>t>=FB&&t<AGH;
// ---------- light strings ----------
const BCOL=[0xff3040,0x2fe060,0xffd230,0x3a8bff,0xff5fd0,0xff9a2a];
const glowTex=(()=>{const cv=document.createElement('canvas'); cv.width=cv.height=64; const c=cv.getContext('2d'); const g=c.createRadialGradient(32,32,0,32,32,32); g.addColorStop(0,'rgba(255,255,255,1)'); g.addColorStop(0.35,'rgba(255,255,255,0.45)'); g.addColorStop(1,'rgba(255,255,255,0)'); c.fillStyle=g; c.fillRect(0,0,64,64); return new THREE.CanvasTexture(cv);})();
const wireM=new THREE.MeshToonMaterial({color:0x1d5a2a});
function makeString(pts,parent,closed=false,spacing=0.085,tension=0.5){
  const curve=new THREE.CatmullRomCurve3(pts.map(p=>new THREE.Vector3(...p)),closed,'catmullrom',tension);
  const len=curve.getLength(), segs=Math.max(20,Math.floor(len*60));
  const tube=new THREE.Mesh(new THREE.TubeGeometry(curve,segs,0.009,5,closed),wireM); parent.add(tube);
  const bulbs=[]; const n=Math.floor(len/spacing);
  for(let i=0;i<n;i++){ const u=(i+0.5)/n, p=curve.getPointAt(u);
    const m=new THREE.Mesh(new THREE.SphereGeometry(0.019,8,6).scale(1,1.45,1),new THREE.MeshBasicMaterial({color:BCOL[i%6]}));
    const tg=curve.getTangentAt(u); m.position.copy(p); m.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),new THREE.Vector3(tg.z,0.6,-tg.x).normalize());
    const g=new THREE.Sprite(new THREE.SpriteMaterial({map:glowTex,color:BCOL[i%6],transparent:true,blending:THREE.AdditiveBlending,depthWrite:false}));
    g.position.copy(p); g.scale.setScalar(0.11); g.visible=false; parent.add(m,g); bulbs.push({m,g,u,i,base:new THREE.Color(BCOL[i%6])}); }
  return {tube,bulbs,curve,segs,parent};
}
function setString(S,vis,frac,mode,t){ // mode: 0 off, 1 on (own colours), 2 rgb cycle, 3 flicker
  S.tube.visible=vis; const ic=S.tube.geometry.index.count; S.tube.geometry.setDrawRange(0,Math.floor(ic*Math.min(1,frac)/6)*6);
  const col=new THREE.Color();
  for(const b of S.bulbs){ const v=vis&&b.u<=frac; b.m.visible=v; let on=mode>0;
    if(mode===3) on=((Math.floor(t*24)*7+b.i*13)%5)>1;
    if(mode===2) col.setHSL((b.i*0.09+t*0.9)%1,1,0.55); else col.copy(b.base);
    if(on){ b.m.material.color.copy(col).multiplyScalar(1.4); b.g.material.color.copy(col); } else b.m.material.color.copy(b.base).multiplyScalar(0.45);
    b.g.visible=v&&on; }
}
// body wrap (on V.tilt: feet at y 0)
const wrapPts=[]; { const turns=8.5, N=170; for(let i=0;i<=N;i++){ const k=i/N, y=0.07+k*0.95, a=k*turns*2*Math.PI;
  const rx= y<0.4?0.19: y<0.95?0.29:0.24, rz= y<0.4?0.16: y<0.95?0.235:0.2; const w=0.012*Math.sin(i*1.7);
  wrapPts.push([rx*Math.sin(a)+w,y+0.03*Math.sin(a*0.5),rz*Math.cos(a)+w]); }
  wrapPts.push([0.2,1.0,0.16],[0.4,0.9,0.12],[0.44,0.72,0.1],[0.38,0.62,0.16],[0.27,0.7,0.2]); }
const WRAP=makeString(wrapPts,V.tilt,false,0.075);
// head strand (on V.head, origin at monitor base; monitor y 0.015..0.465, x +-0.33)
const HEADS=makeString([[-0.2,-0.05,0.12],[-0.36,0.12,0.09],[-0.37,0.35,0.07],[-0.26,0.5,0.03],[-0.02,0.53,-0.06],[0.24,0.5,-0.12],[0.37,0.33,-0.04],[0.4,0.15,0.04],[0.46,0.0,0.07],[0.43,-0.14,0.06]],V.head,false,0.08);
// tangled ball (held, later stuffed in the box in the flashback)
const ballG=new THREE.Group(); scene.add(ballG);
const ballPts=[]; { let s=7; const r=()=>((s=(s*16807)%2147483647)/2147483647); for(let i=0;i<46;i++){ const th=r()*Math.PI*2, ph=Math.acos(2*r()-1), rr=0.13+0.06*r(); ballPts.push([rr*Math.sin(ph)*Math.cos(th),rr*Math.cos(ph),rr*Math.sin(ph)*Math.sin(th)]); } }
const BALL=makeString(ballPts,ballG,true,0.07,0.3);
// floor cord (rebuilt every frame)
let cord=null; const cordM=wireM;
function setCord(pts){ if(cord){ scene.remove(cord); cord.geometry.dispose(); } if(!pts){cord=null; return;} const cv=new THREE.CatmullRomCurve3(pts.map(p=>new THREE.Vector3(...p))); cord=new THREE.Mesh(new THREE.TubeGeometry(cv,60,0.009,5,false),cordM); scene.add(cord); }
// RGB spill lights on the villain
const rgbA=new THREE.PointLight(0xff00ff,0,3.2,1.4), rgbB=new THREE.PointLight(0x00ffff,0,3.2,1.4); V.tilt.add(rgbA,rgbB); rgbA.position.set(0.45,0.8,0.45); rgbB.position.set(-0.45,0.6,0.35);
// star (pops on his head: "I'm the TREE this year")
const star=new THREE.Group(); { const sh=new THREE.Shape(); for(let i=0;i<10;i++){ const r=i%2?0.05:0.12,a=i*Math.PI/5+Math.PI/2; i?sh.lineTo(r*Math.cos(a),r*Math.sin(a)):sh.moveTo(r*Math.cos(a),r*Math.sin(a)); }
  const g=new THREE.ExtrudeGeometry(sh,{depth:0.035,bevelEnabled:false}); g.translate(0,0,-0.0175); const m=new THREE.Mesh(g,new THREE.MeshBasicMaterial({color:0xffd21a})); star.add(m);
  const o=new THREE.Mesh(g.clone().scale(1.18,1.18,1.6),INKM); star.add(o); const sg=new THREE.Sprite(new THREE.SpriteMaterial({map:glowTex,color:0xffd84a,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false})); sg.scale.setScalar(0.5); star.add(sg); }
V.head.add(star); star.position.set(0,0.6,0); star.visible=false;
// sparks for the short circuit
const sparks=[]; for(let i=0;i<14;i++){ const s=new THREE.Sprite(new THREE.SpriteMaterial({map:glowTex,color:0xfff0a0,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false})); s.visible=false; scene.add(s); sparks.push(s); }
function doSparks(t,t0,center,dur=0.6){ sparks.forEach((s,i)=>{ const k=t-t0-(i%5)*0.07; s.visible=k>0&&k<0.35&&t-t0<dur; if(!s.visible) return; const a=i*2.4, v=1.6+0.5*(i%3);
  s.position.set(center[0]+Math.cos(a)*v*k, center[1]+v*k*0.8-4*k*k, center[2]+Math.sin(a)*v*k); s.scale.setScalar(0.09*(1-k/0.35)+0.02); }); }
// ---------- screen gags (face coords x -148..148, y -100..90) ----------
function neon(c,col,blur=14){ c.shadowColor=col; c.shadowBlur=blur; c.strokeStyle=col; c.fillStyle=col; }
function gagUntangle(c,t){ const k=t-(T.yank+0.6); neon(c,'#ff2a2a'); c.textAlign='center'; c.font='bold 25px Poppins'; c.fillText('UNTANGLE.EXE',0,-52);
  c.lineWidth=4; c.strokeRect(-110,-24,220,32); c.fillRect(-106,-20,4,24); c.font='bold 40px Poppins'; c.fillText('1%',0,52);
  c.font='bold 17px Poppins'; if(Math.floor(k*6)%2===0) c.fillText('time left: 2 HOURS',0,82); c.shadowBlur=0; }
function gagRGB(c,t){ const k=t-T.zap; c.textAlign='center';
  for(let i=0;i<7;i++){ c.fillStyle=`hsl(${(i*50+t*400)%360},100%,55%)`; c.fillRect(-148+i*42.3,-100,43,190); }
  c.fillStyle='rgba(0,0,0,0.55)'; c.fillRect(-148,-40,296,80); c.fillStyle='#fff'; c.font='bold 40px Poppins'; const s=1+0.25*Math.exp(-k*10); c.save(); c.scale(s,s); c.fillText('RGB: MAX',0,14); c.restore(); }
function gagDots(c,t){ const k=t-T.dots; neon(c,'#ff2a2a'); for(let i=0;i<Math.min(3,Math.floor(k/0.13)+1);i++){ c.beginPath(); c.arc(-50+i*50,0,12,0,7); c.fill(); } c.shadowBlur=0; }
function gagError(c,t){ const k=t-AGH; c.fillStyle='#1a46c8'; c.fillRect(-148,-100,296,190); c.fillStyle='#fff'; c.textAlign='left'; c.font='bold 40px Poppins'; c.fillText(':(',-120,-40);
  c.font='bold 17px Poppins'; c.fillText('YOUR PC ran into a problem:',-120,2); c.font='bold 21px Poppins'; c.fillStyle='#ffd21a'; c.fillText('TANGLE_OVERFLOW',-120,34); c.fillStyle='#fff'; c.font='bold 15px Poppins'; c.fillText(Math.min(100,Math.floor(k*120))+'% complete',-120,64); }
// ---------- villain ----------
function V_state(t){
  const st={x:V0[0],z:V0[1],moving:false,gait:'walk',phase:0,heading:hV,m:ampOf('vil',t),fan:1,fx:{},blink:(Math.floor(t*30)%95)<3,ex:'smug'};
  const wrapped=t>=WRAP0;
  const EX=[[0,'smug'],[T.yank,'shock'],[T.B,'panic'],[Lt.v2+0.2,'sus'],[T.C+0.3,'shock'],[Lt.v3,'smug'],[Lt.c2,'sus'],[Lt.c2+0.9,'shock'],[Lt.v4,'panic'],[T.zap,'glitch'],[T.zap+0.95,'shock'],
    [Lt.v5+0.9,'love'],[Lt.v6,'smug'],[T.star,'love'],[Lt.c3,'smug'],[T.tree,'shock'],[Lt.v7,'panic'],[Lt.v8,'angry'],[T.sip,'sus'],[Lt.v9,'shock'],[AGH,'glitch']];
  for(const [a,e] of EX) if(t>=a) st.ex=e;
  // A: holding the tangled ball, confident; yank -> spins into the wrap
  if(t<T.yank){ st.arms={R:[-1.05,0.25,-0.9],L:[-1.05,0.25,-0.9]}; st.headRoll=0.06*Math.sin(t*2); st.headYaw=0.15*Math.sin(t*1.3);
    if(t>Lt.v1+2.6) { st.hop=arc(t,Lt.v1+2.6,0.25,0.06); } }
  else if(t<T.card){ const k=t-T.yank; st.heading=hV+keys([[0,0],[0.55,4*Math.PI]],k); st.hop=arc(t,T.yank,0.6,0.12); st.fan=10;
    st.arms= k<0.15?{R:[-2.4,0.6,-0.2],L:[-1.0,0.3,-0.9]}:{R:[0,0.05,0],L:[0,0.05,0]}; st.squash=1+pulse(t,T.yank+0.6,0.15);
    if(t>=T.yank+0.6) st.screen=(c,tt)=>gagUntangle(c,tt); }
  if(wrapped&&t>=T.card){ st.arms={R:[0,0.03,0],L:[0,0.03,0]}; st.lean=0;
    // little burrito hops (bigger when panicking)
    const hopAmp = (t>=Lt.v4&&t<T.zap)?0.09:(t>=Lt.v8&&t<E.v8)?0.1:(t>=Lt.v5&&t<E.v6)?0.07:(t>=T.B&&t<Lt.v2+0.4)?0.05:0;
    const hp=(t*3.2)%1; st.hop=hopAmp*Math.sin(hp*Math.PI); st.squash=1+(hopAmp?0.1*Math.max(0,Math.cos(hp*Math.PI*2))*(hp<0.15||hp>0.85?1:0):0);
    if(t>=T.zap&&t<T.zap+0.95){ st.hop=0.05*Math.abs(Math.sin(t*45)); st.headRoll=0.1*Math.sin(t*50); st.fan=20; st.fx.smoke=[T.zap+0.1,T.zap+1.4]; st.eyePop=0; }
    if(t>=T.zap+0.35&&t<Lt.v5+0.9) st.screen=(c,tt)=>gagRGB(c,tt);
    if(t>=Lt.v4&&t<T.zap){ st.fx.sweat=[Lt.v4,T.zap]; st.fan=12; st.headRoll=0.08*Math.sin(t*25); }
    if(t>=Lt.v3&&t<Lt.c2){ st.headRoll=0.1; if(t>E.v3-0.6) st.hop=0.025*Math.abs(Math.sin(t*22)); }   // smug tilt + giggle shake
    if(t>=Lt.v5&&t<E.v6){ st.headYaw=0.15*Math.sin(t*3); st.fan=6; }
    if(t>=T.star&&t<E.v6) st.fx.hearts=[T.star+0.05,E.v6];
    // listening to the cop
    if((t>=Lt.c1&&t<Lt.v3)||(t>=Lt.c2&&t<Lt.v4)||(t>=Lt.c3&&t<T.tree)||(t>=Lt.c4&&t<Lt.v9)) st.headYaw=LOOKCOP*0.55;
    if(t>=T.C&&t<Lt.c1) st.headYaw=springs([[T.C+0.25,0],[T.C+0.3,LOOKCOP*0.7]],t,34,0.35);
    if(t>=T.C+0.3&&t<T.C+0.9){ st.eyePop=spring(t,T.C+0.3,0,0.8,34,0.3)*(t<T.C+0.8?1:0); st.excl=spring(t,T.C+0.32,0,1,30,0.35); }
    if(t>=T.dots&&t<Lt.v7) st.screen=(c,tt)=>gagDots(c,tt);
    if(t>=Lt.v7&&t<Lt.v8){ st.fx.sweat=[Lt.v7,E.v7]; st.headPitch=0.08; }
    if(t>=Lt.v8&&t<E.v8+0.2){ const k=sm((t-Lt.v8)/(E.v8-Lt.v8)); st.z=V0[1]+0.28*k; st.x=V0[0]+0.12*k; st.fx.smoke=[Lt.v8+0.1,E.v8]; st.fan=14; }
    if(t>=E.v8+0.2){ st.z=V0[1]+0.28; st.x=V0[0]+0.12; }
    if(t>=Lt.v9&&t<FB){ st.eyePop=spring(t,Lt.v9,0,1,34,0.28); st.neck=spring(t,Lt.v9,0,0.18,30,0.3); st.hop=arc(t,Lt.v9,0.25,0.12); st.excl=spring(t,Lt.v9+0.03,0,1,30,0.35); st.fx.sweat=[Lt.v9,FB]; }
    if(t>=AGH){ st.screen=(c,tt)=>gagError(c,tt); st.hop=0.04*Math.abs(Math.sin(t*40))*(t<AGH+0.6?1:0); st.fx.smoke=[AGH,AGH+3]; st.fan=25; st.headRoll=0.12*Math.sin(t*45)*(t<AGH+0.6?1:0); }
  }
  return st;
}
// ---------- cop ----------
function C_state(t,vs){
  const st={x:COP[0],z:COP[1],moving:false,gait:'walk',phase:0,heading:hC,m:ampOf('cop',t),fx:{},ex:'deadpan',blink:(Math.floor(t*30+40)%110)<3};
  if(t<T.C+1.05){ const k=Math.max(0,(t-T.C)/1.05); st.x=DOOR[0]+(COP[0]-DOOR[0])*k; st.z=DOOR[1]+(COP[1]-DOOR[1])*k; st.moving=k>0&&k<1; st.phase=k*Math.hypot(COP[0]-DOOR[0],COP[1]-DOOR[1])/GAITS.walk.stride*Math.PI;
    st.heading=Math.atan2(COP[0]-DOOR[0],COP[1]-DOOR[1]); st.arms={L:[-0.55,0.05,-1.9]}; }
  else st.heading=springs([[T.C+1.05,Math.atan2(COP[0]-DOOR[0],COP[1]-DOOR[1])],[T.C+1.08,hC]],t,22,0.5);
  const a=ang(Math.atan2(vs.x-st.x,vs.z-st.z)-st.heading); st.headYaw=t<T.C+0.9?0:0.6*Math.max(-1.1,Math.min(1.1,a));
  if((t>=Lt.c1-0.1&&t<E.c1+0.3)||(t>=Lt.c2-0.1&&t<E.c2)) st.ex='raise';
  if(t>=T.zap&&t<T.zap+1.1){ st.ex='shock'; } if(t>=Lt.c5) st.ex='smug';
  // L hand: mug. R hand: plug (lifted on c2, plugged in at zap)
  let Lm=[-0.55,0.05,-1.9]; if(t>=T.sip&&t<T.sip+0.75) Lm=[springs([[T.sip,-0.55],[T.sip+0.03,-1.15],[T.sip+0.55,-0.55]],t,26),0.05,springs([[T.sip,-1.9],[T.sip+0.03,-2.35],[T.sip+0.55,-1.9]],t,26)];
  let Rm=[0.02,0.1,-0.3];
  const up=Lt.c2+0.5; if(t>=up&&t<T.zap+0.35) Rm=[springs([[up,0.02],[up+0.03,-1.1]],t,26),0.35,springs([[up,-0.3],[up+0.03,-0.6]],t,26)];
  if(t>=T.zap-0.12&&t<T.zap+0.35) Rm=[-0.75,0.85,-0.35];
  st.arms={L:t<T.C+1.05?[-0.55,0.05,-1.9]:Lm,R:Rm};
  if(t>=T.sip&&t<T.sip+0.6) st.headPitch=-0.12;
  // flashback: cop at the box, stuffing the ball in
  if(inFB(t)){ const k=t-FB; st.x=BOX[0]-0.08; st.z=BOX[1]-0.5; st.heading=0.35; st.headYaw=0; st.headPitch=0.2; st.ex='smug'; st.m=ampOf('cop',t); st.moving=false;
    const push=keys([[0,0],[0.5,1],[T.slam-FB-0.05,1]],k); st.arms={L:[-1.0-0.4*push,0.2,-0.6+0.3*push],R:[-1.0-0.4*push,0.2,-0.6+0.3*push]}; st.lean=0.2+0.25*push; }
  return st;
}
// ---------- cameras ----------
const lerp3=(a,b,k)=>a.map((v,i)=>v+(b[i]-v)*k);
const hh=(t,a)=>[a*(Math.sin(t*1.9)+0.5*Math.sin(t*4.3+1)), a*(Math.sin(t*2.3+2)+0.5*Math.sin(t*5.1)), a*Math.sin(t*1.6+4)];
const WHIPS=[T.tree,FB];
const VF=[Math.sin(hV),Math.cos(hV)];
function vFront(vs,d,y,side=0){ return [vs.x+VF[0]*d+VF[1]*side, y, vs.z+VF[1]*d-VF[0]*side]; }
const CA=-1.35; function copCam(d,y,off=0){ return [COP[0]+Math.sin(CA+off)*d, y, COP[1]+Math.cos(CA+off)*d]; }
function camAt(t,vs,cs){
  let pos,tg,fov=52,roll=0,hand=0.005; const vy=1.22+(vs.hop||0);
  if(t<T.yank){ const k=sm(t/T.yank); pos=lerp3(vFront(vs,2.3,1.05,-0.55),vFront(vs,1.55,1.1,-0.3),k); tg=[vs.x,1.0,vs.z]; roll=-0.05; }
  else if(t<T.card){ const q=Math.min(1,spring(t,T.yank,0,1,30,0.45)); pos=vFront(vs,1.6,1.15,-0.25); tg=[vs.x,0.9+0.3*q,vs.z]; fov=52-12*q; hand=0.012; }
  else if(t<T.C){ const k=sm((t-T.B)/(T.C-T.B)); pos=lerp3(vFront(vs,2.6,1.25,0.4),vFront(vs,1.7,1.25,0.25),k); tg=[vs.x,0.95,vs.z]; roll=0.04; }
  else if(t<Lt.c1){ const k=sm((t-T.C)/(Lt.c1-T.C)); pos=lerp3([3.0,1.45,-0.5],[3.1,1.4,-0.7],k); tg=[cs.x-0.4,1.05,cs.z]; fov=58; }
  else if(t<Lt.v3){ const k=sm((t-Lt.c1)/(Lt.v3-Lt.c1)); pos=lerp3(copCam(1.6,1.28),copCam(1.35,1.28),k); tg=[COP[0],1.3,COP[1]]; fov=50; }
  else if(t<Lt.c2){ const k=sm((t-Lt.v3)/(Lt.c2-Lt.v3)); pos=lerp3(vFront(vs,1.9,1.3,-0.2),vFront(vs,1.55,1.28,-0.15),k); tg=[vs.x,vy+0.02,vs.z]; fov=50; roll=-0.06;
    const dz=Lt.v3+(E.v3-Lt.v3)*0.55; if(t>=dz) fov=50-9*Math.min(1,spring(t,dz,0,1,30,0.4)); }
  else if(t<Lt.v4){ const k=sm((t-Lt.c2)/(Lt.v4-Lt.c2)); pos=lerp3(copCam(1.7,0.72,0.25),copCam(1.45,0.74,0.25),k); tg=[COP[0]+0.05,1.12,COP[1]-0.1]; fov=58; }
  else if(t<T.zap){ const k=sm((t-Lt.v4)/(T.zap-Lt.v4)), d=1.5-0.4*k; pos=vFront(vs,d,1.3,0.05); tg=[vs.x,vy,vs.z]; fov=52; roll=0.16+0.03*Math.sin(t*9); hand=0.012; }
  else if(t<Lt.v5){ pos=[0.35,1.25,-0.3]; tg=[3.27,1.0,-2.98]; fov=62; hand=0.004; }
  else if(t<Lt.v6){ const k=(t-Lt.v5)/(Lt.v6-Lt.v5), a=-0.5+0.7*k; pos=[vs.x+Math.sin(hV+a)*1.6,0.55,vs.z+Math.cos(hV+a)*1.6]; tg=[vs.x,1.05,vs.z]; fov=58; roll=0.08; }
  else if(t<Lt.c3){ const k=sm((t-Lt.v6)/(Lt.c3-Lt.v6)); pos=lerp3(vFront(vs,1.9,1.35,0.15),vFront(vs,1.6,1.35,0.1),k); tg=[vs.x,1.25,vs.z]; fov=54;
    if(t>=T.star) { const q=Math.min(1,spring(t,T.star,0,1,30,0.4)); fov=54-8*q; tg=[vs.x,1.25+0.2*q,vs.z]; } }
  else if(t<T.tree){ const k=sm((t-Lt.c3)/(T.tree-Lt.c3)); pos=lerp3(copCam(1.55,1.3),copCam(1.35,1.3),k); tg=[COP[0],1.3,COP[1]]; fov=50; }
  else if(t<T.dots){ const k=sm((t-T.tree)/(T.dots-T.tree)); pos=lerp3([2.3,1.35,-2.8],[2.15,1.3,-3.05],k); tg=[TREE[0]+0.1,1.05,TREE[1]]; fov=56; hand=0.003; }
  else if(t<Lt.v7){ pos=vFront(vs,1.35,1.3,0.05); tg=[vs.x,vy,vs.z]; fov=50; hand=0.0015; }
  else if(t<Lt.v8){ const k=sm((t-Lt.v7)/(Lt.v8-Lt.v7)); pos=vFront(vs,1.4-0.25*k,1.3,-0.12); tg=[vs.x,vy,vs.z]; fov=50; }
  else if(t<T.sip){ const k=sm((t-Lt.v8)/(T.sip-Lt.v8)); pos=lerp3([V0[0]+0.9,0.55,V0[1]+2.3],[V0[0]+0.75,0.6,V0[1]+1.9],k); tg=[vs.x,1.15,vs.z]; fov=58; roll=-0.08; hand=0.01; }
  else if(t<Lt.v9){ const k=sm((t-T.sip)/(Lt.v9-T.sip)); pos=lerp3(copCam(1.45,1.12,-0.1),copCam(1.25,1.12,-0.1),k); tg=[COP[0],1.32,COP[1]]; fov=50; }
  else if(t<FB){ const q=Math.min(1,spring(t,Lt.v9,0,1,32,0.4)); pos=vFront(vs,1.6,1.35,0.0); tg=[vs.x,vy+0.12,vs.z]; fov=56-16*q; hand=0.01; }
  else if(t<AGH){ const k=sm((t-FB)/(AGH-FB)); pos=lerp3([BOX[0]+0.75,1.35,BOX[1]+2.1],[BOX[0]+0.65,1.3,BOX[1]+1.85],k); tg=[BOX[0],0.75,BOX[1]-0.3]; fov=58; }
  else { const k=sm((t-AGH)/0.8); pos=lerp3([0.35,1.3,-0.3],[0.75,1.28,-0.7],k); tg=[3.3,1.0,-3.0]; fov=62; }
  const n=hh(t,hand); pos=[pos[0]+n[0],pos[1]+n[1],pos[2]+n[2]];
  for(const [t0,a] of [[T.yank,0.03],[T.zap,0.06],[T.slam,0.04],[AGH,0.05]]){ const k=t-t0; if(k>0&&k<0.45){ const s=a*(1-k/0.45); pos=[pos[0]+s*Math.sin(t*90),pos[1]+s*Math.cos(t*77),pos[2]]; } }
  let yaw=0; for(const tc of WHIPS){ if(t>=tc-0.1&&t<tc) yaw=0.9*((t-(tc-0.1))/0.1)**2; if(t>=tc&&t<tc+0.1) yaw=-0.9*(1-(t-tc)/0.1)**2; }
  if(yaw){ const dx=tg[0]-pos[0],dz=tg[2]-pos[2]; tg=[pos[0]+dx*Math.cos(yaw)+dz*Math.sin(yaw),tg[1],pos[2]-dx*Math.sin(yaw)+dz*Math.cos(yaw)]; }
  return {pos,tg,fov,roll};
}
// ---------- frame ----------
const PLUG_REST=[5.3,0.6,-3.32], SOCKET=[STRIP[0],STRIP[1]+0.07,STRIP[2]];
window.frame=(t)=>{
  const tt=Math.min(t,FREEZE);
  const vs=V_state(tt), cs=C_state(tt,vs);
  pose(V,vs,tt); pose(C,cs,tt);
  const fb=inFB(tt);
  V.root.visible=!fb; C.root.visible=tt>=T.C||fb; mug.visible=!fb;
  // mug lives in the cop's LEFT hand
  if(mug.parent!==C.propL){ C.propL.add(mug); }
  scene.updateMatrixWorld(true);
  // light modes
  let mode=0; if(tt>=T.zap&&tt<T.zap+0.12) mode=1; else if(tt>=T.zap+0.12&&tt<T.zap+0.35) mode=3; else if(tt>=T.zap+0.35&&tt<AGH) mode=2; else if(tt>=AGH&&tt<AGH+0.6) mode=3; else if(tt>=AGH+0.6) mode=0;
  const wrapF= tt<WRAP0?0: tt<WRAP1? sm((tt-WRAP0)/(WRAP1-WRAP0)) : 1;
  setString(WRAP,!fb&&wrapF>0,wrapF,mode,tt); setString(HEADS,!fb&&tt>=T.card,1,mode,tt);
  rgbA.intensity=rgbB.intensity=(mode===2?2.2:mode===1?3.5:mode===3?1.2*((Math.floor(tt*24))%2):0)*(fb?0:1);
  if(mode===2){ rgbA.color.setHSL((tt*0.9)%1,1,0.5); rgbB.color.setHSL((tt*0.9+0.5)%1,1,0.5); } else { rgbA.color.set(0xffe0a0); rgbB.color.set(0xffe0a0); }
  // ball: held (A), shrinking into the wrap (yank), in the flashback stuffed into the box
  const ballVis = tt<WRAP1 || fb; ballG.visible=ballVis;
  if(fb){ const k=tt-FB, push=keys([[0,0],[0.5,1],[T.slam-FB-0.05,1.6]],k); ballG.position.set(BOX[0],0.78-0.55*Math.min(1,push),BOX[1]); ballG.scale.setScalar(1.3-0.45*Math.min(1,push)); ballG.visible=tt<T.slam+0.04; ballG.rotation.set(tt*3,tt*2,0); setString(BALL,true,1,0,tt); }
  else if(ballVis){ const hl=V.arms[0].hand.getWorldPosition(new THREE.Vector3()), hr=V.arms[1].hand.getWorldPosition(new THREE.Vector3());
    const mid=hl.add(hr).multiplyScalar(0.5); ballG.position.copy(mid).add(new THREE.Vector3(VF[0]*0.08,0.05,VF[1]*0.08));
    const sh=tt<WRAP0?1:1-sm((tt-WRAP0)/(WRAP1-WRAP0)); ballG.scale.setScalar(Math.max(0.01,sh)*1.25); ballG.rotation.set(tt*0.3+(tt>T.yank?(tt-T.yank)*25:0),tt*0.5,0); setString(BALL,true,1,0,tt); }
  // flaps: open until the flashback slam
  const fl = !fb? 1.9 : (tt<T.slam? 1.9 : spring(tt,T.slam,1.9,0,30,0.35));
  flapF.rotation.x=fl; flapB.rotation.x=-fl;
  // plug + floor cord
  let pp=PLUG_REST.slice(); const up=Lt.c2+0.5;
  if(tt>=up-0.1 && tt<T.zap){ const h=C.arms[1].hand.getWorldPosition(new THREE.Vector3()); const q=Math.min(1,sm((tt-up+0.1)/0.15)); pp=lerp3(PLUG_REST,[h.x,h.y-0.02,h.z],q); }
  if(tt>=T.zap) pp=SOCKET.slice();
  if(tt>=T.zap-0.12&&tt<T.zap){ const h=C.arms[1].hand.getWorldPosition(new THREE.Vector3()); pp=lerp3([h.x,h.y,h.z],SOCKET,sm((tt-T.zap+0.12)/0.12)); }
  plug.position.set(...pp); plug.rotation.set(0,0,0); plug.visible=!fb&&tt>=T.card;
  if(!fb&&tt>=T.card){ const base=V.tilt.localToWorld(new THREE.Vector3(0.38,0.62,0.16)); const fl0=[vs.x+0.45,0.012,vs.z+0.35];
    setCord([[base.x,base.y,base.z],[base.x+0.06,0.25,base.z+0.12],[fl0[0],0.012,fl0[2]],[3.9,0.012,-2.75],[4.75,0.012,-3.0],[5.05,0.012,-3.45],[pp[0]-0.02,Math.max(0.02,pp[1]-0.25),pp[2]+0.02],[pp[0],pp[1]-0.035,pp[2]]]); }
  else setCord(null);
  // star pops at "TREE"
  star.visible=!fb&&tt>=T.star; if(star.visible){ const s=spring(tt,T.star,0,1,30,0.32); star.scale.setScalar(Math.max(0.01,s)); star.rotation.y=Math.sin(tt*3)*0.3; }
  // sad bauble falls during the crickets
  const bf=T.crick+0.2; if(tt<bf) bauble.position.set(BAUB[0],BAUB[1]+0.01*Math.sin(tt*2),BAUB[2]); else { const k=tt-bf; const y=Math.max(0.055,BAUB[1]-4.9*k*k); bauble.position.set(BAUB[0]+0.1*Math.min(k,0.3),y+ (y<=0.056?Math.abs(0.06*Math.sin((k-0.42)*14)*Math.exp(-(k-0.42)*5)):0),BAUB[2]+0.15*Math.min(k,0.3)); }
  // sparks
  sparks.forEach(s=>s.visible=false); if(!fb){ if(tt>=T.zap&&tt<T.zap+0.7) doSparks(tt,T.zap,SOCKET); if(tt>=AGH&&tt<AGH+0.7){ const p=V.tilt.localToWorld(new THREE.Vector3(0,0.9,0.25)); doSparks(tt,AGH,[p.x,p.y,p.z]); } }
  const c=camAt(tt,vs,cs); cam.fov=c.fov; cam.position.set(...c.pos); cam.up.set(0,1,0); cam.lookAt(...c.tg); cam.rotateZ(c.roll); cam.updateProjectionMatrix();
  R.render(scene,cam); return R.domElement.toDataURL('image/png');
};
window.READY=true;
</script></body></html>
