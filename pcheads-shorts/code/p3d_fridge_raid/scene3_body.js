// ================= EPISODE: Midnight Fridge Raid (ElevenLabs, ~37 s) =================
const T=TL.T, E=T.e; const Lt={}; TL.lines.forEach(l=>Lt[l.id]=l.t);
const FR=[FX0+FW/2,-4.32], COP=[FX0-0.38,-4.98];
const FR2=[FR[0]+0.25,FR[1]+0.32];
const UL=Math.hypot(FR2[0]-COP[0],FR2[1]-COP[1]), U=[(FR2[0]-COP[0])/UL,(FR2[1]-COP[1])/UL], PERP=[-U[1],U[0]];
const STOP=[COP[0]+U[0]*0.4,COP[1]+U[1]*0.4];
const DIR=[0.661,-0.751], hA=Math.atan2(DIR[0],DIR[1]), hCop=Math.atan2(-U[0],-U[1])+2*Math.PI, hC=Math.atan2(U[0],U[1]);
let LOOKCOP=Math.atan2(-U[0],-U[1])-Math.PI; LOOKCOP=((LOOKCOP+Math.PI)%(2*Math.PI)+2*Math.PI)%(2*Math.PI)-Math.PI;
const FREEZE=T.FREEZE, LOOKFWD=E.v2+0.05;
const P0=[1.3,-0.55], P1=[P0[0]+DIR[0]*0.5*T.creak,P0[1]+DIR[1]*0.5*T.creak];
const PRE=[FR[0]-0.3,FR[1]+0.34];
const VS=[
  {t0:0,t1:T.creak-0.02,a:P0,b:P1,gait:'tiptoe'},
  {t0:T.B,t1:T.C,a:[PRE[0]-1.7,PRE[1]+2.03],b:PRE,gait:'sneak'},
  {t0:T.C,t1:T.C+0.27,a:PRE,b:FR,gait:'sneak'},
  {t0:T.D+0.27,t1:T.D+0.43,a:FR,b:FR2,gait:'sneak'},
  {t0:T.G+0.05,t1:T.bonk,a:FR2,b:STOP,gait:'zombie'},
];
const VH=[[0,hA],[T.C+0.2,hA],[T.C+0.33,Math.PI],[T.F-0.03,Math.PI],[T.F,2*Math.PI],[T.G-0.02,2*Math.PI],[T.G+0.06,hCop]];
const R_HOLD=[-0.9,0.25,-1.3], R_HIDE=[0.75,0.25,-0.5];
// ---------- screen gags (face coords: x -148..148, y -100..90) ----------
function neon(c,col,blur=14){ c.shadowColor=col; c.shadowBlur=blur; c.strokeStyle=col; c.fillStyle=col; }
function gagTarget(c,t){ const k=t-T.P; neon(c,'#ff2a2a'); c.lineWidth=5;
  const r=58+30*Math.exp(-k*8); c.beginPath(); c.arc(0,-2,r,0,7); c.stroke();
  for(let i=0;i<4;i++){ const a=i*Math.PI/2+k*3; c.beginPath(); c.moveTo(Math.cos(a)*(r-14),-2+Math.sin(a)*(r-14)); c.lineTo(Math.cos(a)*(r+14),-2+Math.sin(a)*(r+14)); c.stroke(); }
  c.beginPath(); c.moveTo(-22,14); c.lineTo(22,14); c.lineTo(0,-24); c.closePath(); c.fillStyle='#ff8fb0'; c.shadowColor='#ff8fb0'; c.fill();
  neon(c,'#ff2a2a'); c.font='bold 24px Poppins'; c.textAlign='center'; if(k>0.25) c.fillText('TARGET: CAKE',0,-74); if(k>0.5&&Math.floor(k*8)%2) c.fillText('LOCKED',0,84); c.shadowBlur=0; }
function gagDots(c,t){ const k=t-T.R; neon(c,'#ff2a2a'); for(let i=0;i<Math.min(3,Math.floor(k/0.13)+1);i++){ c.beginPath(); c.arc(-50+i*50,0,12,0,7); c.fill(); } c.shadowBlur=0; }
function gagDownload(c,t){ const k=Math.min(1,(t-(Lt.v9+1.35))/(E.v9-Lt.v9-1.2)); neon(c,'#ff2a2a'); c.font='bold 26px Poppins'; c.textAlign='center';
  c.fillText('DOWNLOADING...',0,-60); c.font='bold 22px Poppins'; c.fillText('DESSERT.zip',0,-28);
  c.lineWidth=4; c.strokeRect(-110,-6,220,32); c.fillRect(-106,-2,212*Math.min(0.99,k),24); c.font='bold 22px Poppins'; c.fillText(Math.floor(99*Math.min(1,k))+'%',0,62); c.shadowBlur=0; }
function gagFailed(c,t){ const k=t-T.X; neon(c,'#ff2a2a'); c.lineWidth=12; const s=1+0.3*Math.exp(-k*12);
  c.save(); c.scale(s,s); c.beginPath(); c.moveTo(-40,-60); c.lineTo(40,20); c.moveTo(40,-60); c.lineTo(-40,20); c.stroke(); c.restore();
  c.font='bold 23px Poppins'; c.textAlign='center'; if(Math.floor(k*6)%2===0||k>0.5) c.fillText('DOWNLOAD FAILED',0,66); c.shadowBlur=0; }

function V_state(t){
  const p=path(VS,t); const st={...p, heading:keys(VH,t), m:ampOf('vil',t), fan:1, fx:{}};
  const EX=[[0,'sus'],[T.creak,'shock'],[T.creak+0.2,'sus'],[LOOKFWD,'smug'],[T.C+0.45,'love'],[T.D+0.6,'smug'],[E.v5+0.05,'love'],[T.E1+0.05,'shock'],
    [T.F,'panic'],[Lt.v7+1.7,'smug'],[T.E2,'panic'],[T.F2,'panic'],[E.v8,'sleep'],[T.bonk,'glitch'],[T.bonk+0.17,'dizzy'],[T.J,'angry']];
  for(const [a,e] of EX) if(t>=a) st.ex=e;
  st.blink=(Math.floor(t*30)%95)<3;
  // A: tiptoe, head scanning; creak -> startled hop, eyes pop, snap look back over the shoulder ("nobody heard that"), snap forward
  st.headYaw = t<T.creak ? 0.45*Math.sin(t*4.4) : springs([[T.creak,0],[T.creak+0.05,-2.0],[LOOKFWD,0]],t,32,0.33);
  st.twist = springs([[T.creak,0],[T.creak+0.05,-0.5],[LOOKFWD,0]],t,30,0.4);
  if(t>=T.creak&&t<T.B){ st.armStyle='sneak'; st.lean=0.04; st.hop=arc(t,T.creak,0.2,0.11); st.squash=1+pulse(t,T.creak+0.2,0.14);
    st.eyePop=Math.max(0,Math.sin(Math.min(1,(t-T.creak-0.01)/0.24)*Math.PI))*0.75; st.fx.sweat=[T.creak+0.2,E.v2]; }
  if(t>=E.v3-0.6&&t<T.C) st.hop=0.03*Math.abs(Math.sin((t-E.v3)*22));   // giggle shake
  // fridge: turn, open, target lock, heart eyes, lean in
  if(t>=T.C+0.27&&t<T.E1){ st.armStyle='idle'; st.headYaw=0; st.twist=0;
    st.lean = t<T.P?0.05: t<T.D? 0.3+0.03*Math.sin(t*6) : 0.08;
    if(t>=T.C+0.45) st.fx.hearts=[T.C+0.45,T.D+0.3];
    if(t>=T.P&&t<T.P+0.8) { st.screen=(c,tt)=>gagTarget(c,tt); st.fx.hearts=null; }
    st.arms = t<T.C+0.45 ? {R:[springs([[T.C+0.27,0],[T.C+0.3,-1.4]],t,30),-0.15,-0.3]} : {R:[-1.25,-0.35,-1.85],L:[-1.25,-0.35,-1.85]};
    st.headScale = 1+0.04*Math.sin(t*14)*(t>T.C+0.5&&t<T.D?1:0);
    if(t>=T.D){ st.arms={R:t<T.D+0.2?[springs([[T.D,-1.25],[T.D+0.02,-1.5]],t,30),0.15,-0.1]:R_HOLD, L:[springs([[T.D,-0.2],[T.D+0.25,-1.3],[T.D+0.4,-0.2]],t,34),-0.05,-0.25]};
      st.headYaw=springs([[T.D+0.55,0],[T.D+0.58,LOOKCOP],[E.v5+0.05,0]],t,34,0.4); }
  }
  // DOUBLE TAKE
  if(t>=T.E1&&t<T.F){ st.headYaw=springs([[T.E1,0],[T.E1+0.05,LOOKCOP]],t,40,0.3); st.armStyle='idle';
    st.eyePop = t<T.E1+0.6 ? spring(t,T.E1+0.05,0,1.0,34,0.28) : 0; st.neck=spring(t,T.E1+0.05,0,0.2,30,0.3); st.excl=spring(t,T.E1+0.07,0,1,30,0.35);
    st.hop=arc(t,T.E1+0.05,0.22,0.13); st.squash=1+pulse(t,T.E1+0.27,0.16); st.fan=9; st.fx.smoke=[T.E1+0.15,T.F+3]; st.fx.sweat=[T.E1+0.15,T.F+3];
    st.arms={R:R_HOLD,L:[springs([[T.E1,-0.2],[T.E1+0.07,-2.7]],t,30),0.5,-0.5]}; }
  // EXCUSE 1 (front close-up, cake hidden behind his back, thumb at the fridge)
  if(t>=T.F&&t<T.F2){ st.fan=7; st.fx.sweat=[T.F,T.E2]; st.fx.smoke=[T.R,T.F2];
    st.hop = t<Lt.v7+1.0 ? 0.015*Math.abs(Math.sin(t*24)) : 0;   // nervous laugh shake
    const pt=Lt.v7+1.6; st.arms={R:R_HIDE, L: t<pt?[-0.3,0.3,-0.6]:[springs([[pt,-0.3],[pt+0.02,-1.25]],t,28),1.1,springs([[pt,-0.6],[pt+0.02,-0.15]],t,28)]};
    st.headRoll = t>=pt&&t<T.E2? 0.12 : 0;
    if(t>=T.R) { st.screen=(c,tt)=>gagDots(c,tt); st.arms={R:R_HIDE,L:[-0.2,0.2,-0.4]}; }
  }
  // PANIC -> "sleepwalking" (eyes shut, arms up)
  if(t>=T.F2&&t<T.G+0.05){ st.fan=12; st.fx.smoke=[T.F2,E.v8]; st.fx.sweat=[T.F2,E.v8]; st.headRoll=0.08*Math.sin(t*22)*(t<E.v8?1:0);
    st.hop=0.02*Math.abs(Math.sin(t*20))*(t<E.v8?1:0);
    st.arms = t<E.v8 ? {R:R_HOLD,L:[-2.6+0.35*Math.sin(t*30),0.45,-0.5]} : {R:[springs([[E.v8,-0.9],[E.v8+0.05,-1.45]],t,22),0.75,springs([[E.v8,-1.3],[E.v8+0.05,-0.1]],t,22)],L:[springs([[E.v8,-2.6],[E.v8+0.04,-1.45]],t,22),0.8,-0.1]};
    if(t>=E.v8){ st.fx.zzz=[E.v8+0.05,T.bonk]; st.headRoll=0.1*Math.sin(t*5); st.lean=0.08; } }
  // ZOMBIE WALK into the cop
  if(t>=T.G+0.05&&t<T.bonk){ st.fx.zzz=[E.v8+0.05,T.bonk]; st.headRoll=0.14*Math.sin(t*5); st.lean=keys([[T.bonk-0.55,0.12],[T.bonk-0.05,0.4]],t); st.arms={R:[-1.45,0.75,-0.1],L:[-1.45,0.8,-0.1]}; }
  // BONK -> fall backwards, legs kicking
  if(t>=T.bonk){ const k=t-T.bonk; st.moving=false;
    st.x=STOP[0]+U[0]*0.12*sm(k/0.08); st.z=STOP[1]+U[1]*0.12*sm(k/0.08);
    st.fall = -1.52*sm((k-0.04)/0.22) + (k>0.26? 0.09*Math.exp(-(k-0.26)*10)*Math.sin((k-0.26)*42):0);
    st.headScale = 1+0.16*Math.exp(-k*9)*Math.sin(k*48); st.lean=0;
    st.arms={R:[keys([[T.bonk,-1.45],[T.bonk+0.25,-2.9]],t),0.6,-0.3],L:[keys([[T.bonk,-1.45],[T.bonk+0.25,-2.7]],t),0.6,-0.2]}; st.legsUp=true;
    if(t>=Lt.v9+1.35&&t<T.H) st.screen=(c,tt)=>gagDownload(c,tt);
    if(t>=T.X&&t<T.J) st.screen=(c,tt)=>gagFailed(c,tt);
    if(t>=T.J){ st.headPitch=spring(t,T.J,0,0.55,24,0.4); st.arms={R:[-2.9,0.6,-0.3],L:[springs([[T.J,-2.7],[Lt.v10+0.5,-3.6]],t,26),0.2,-0.1]}; st.fx.sweat=[T.J,E.v10]; }
  }
  return st;
}
function C_state(t,vs){
  const st={x:COP[0],z:COP[1],moving:false,gait:'walk',phase:0,heading:hC,m:ampOf('cop',t),fx:{}};
  st.ex='deadpan'; st.blink=(Math.floor(t*30+40)%110)<3;
  if((t>=Lt.c1-0.1&&t<E.c1+0.4)||(t>=Lt.c2-0.1&&t<E.c2+0.3)||(t>=Lt.c3-0.1&&t<T.bite)) st.ex='raise';
  if(t>=T.bite+0.12){ st.ex='chew'; st.crumbs=true; }
  const a=Math.atan2(vs.x-st.x,vs.z-st.z)-st.heading; const aa=((a+Math.PI)%(2*Math.PI)+2*Math.PI)%(2*Math.PI)-Math.PI;
  st.headYaw=Math.max(-1.1,Math.min(1.1,aa));
  st.headPitch = t>=T.bonk+0.1 ? (t<T.bite-0.05? keys([[T.bonk+0.1,0],[T.bonk+0.3,0.38],[T.H,0.22]],t) : keys([[T.bite-0.05,0.22],[T.bite+0.05,0.0],[T.K,0.0],[T.K+0.4,0.3]],t)) : 0;
  if((t>=Lt.c1&&t<E.c1+0.3)||(t>=Lt.c3&&t<T.bite)) st.headRoll=0.07;
  // R: mug (lifted on "Twice."). L: folded -> hand out (catch without looking) -> bite
  const tw=Lt.c2+1.96; let R=[-0.55,0.05,-1.9]; if(t>=tw&&t<tw+0.7) R=[springs([[tw,-0.55],[tw+0.02,-1.0],[tw+0.5,-0.55]],t,28),0.05,springs([[tw,-1.9],[tw+0.02,-2.2],[tw+0.5,-1.9]],t,28)];
  let L=[-0.5,0.15,-2.1];
  if(t>=T.bonk+0.15) L=[springs([[T.bonk+0.15,-0.5],[T.bonk+0.17,-0.85]],t,28),0.1,springs([[T.bonk+0.15,-2.1],[T.bonk+0.17,-0.95]],t,28)];
  if(t>=T.bonk+0.5) L=[L[0]+pulse(t,T.bonk+0.5,0.12,30,9),0.1,-0.95];
  if(t>=T.bite) L=[springs([[T.bite,-0.85],[T.bite+0.02,-2.0],[T.bite+0.22,-0.85]],t,30),springs([[T.bite,0.1],[T.bite+0.02,-0.45],[T.bite+0.22,0.1]],t,30),springs([[T.bite,-0.95],[T.bite+0.02,-1.45],[T.bite+0.22,-0.95]],t,30)];
  st.arms={R,L};
  return st;
}
// ---------- cameras ----------
const fwdOf=h=>[Math.sin(h),Math.cos(h)];
const lerp3=(a,b,k)=>a.map((v,i)=>v+(b[i]-v)*k);
const hh=(t,a)=>[a*(Math.sin(t*1.9)+0.5*Math.sin(t*4.3+1)), a*(Math.sin(t*2.3+2)+0.5*Math.sin(t*5.1)), a*Math.sin(t*1.6+4)];
const WHIPS=[T.B,T.F2,T.H];
function camAt(t,vs,vh){
  let pos,tg,fov=56,roll=0,hand=0.006;
  if(t<T.B){ // A: follow from behind, crash zoom on the look-back
    const h=hA,f=fwdOf(h),r=[-Math.cos(h),Math.sin(h)], vp=path(VS,Math.min(t,T.creak));
    pos=[vp.x-f[0]*2.3+r[0]*0.45, 1.78+0.025*Math.abs(Math.sin(vp.phase))*(t<T.creak?1:0), vp.z-f[1]*2.3+r[1]*0.45]; tg=[vp.x+f[0]*1.2,1.0,vp.z+f[1]*1.2];
    if(t>=T.creak+0.03){ const q=Math.min(1,spring(t,T.creak+0.03,0,1,30,0.45))*(1-sm((t-LOOKFWD)/0.25)); fov=56-16*q; tg=lerp3(tg,[vp.x,1.3,vp.z],q); }
  } else if(t<T.C){ // B: low front tracking + dutch
    const f=fwdOf(vs.heading), k=(t-T.B)/(T.C-T.B); pos=[vs.x+f[0]*2.1+0.35-0.5*k, 0.82, vs.z+f[1]*2.1]; tg=[vs.x,1.02,vs.z]; roll=-0.07; hand=0.008;
  } else if(t<T.P){ // C: over the right shoulder, push in as the door opens
    const k=sm((t-T.C)/0.75); pos=lerp3([FR[0]+0.85,1.72,FR[1]+1.75],[FR[0]+0.6,1.6,FR[1]+1.3],k); tg=[FR[0]-0.1,0.95,-5.5];
  } else if(t<T.D){ // fridge POV
    const k=sm((t-T.P)/(T.D-T.P)); pos=lerp3([FR[0]+0.04,1.27,-5.86],[FR[0]+0.03,1.29,-5.74],k); tg=[FR[0],1.3,-4.3]; fov=64-6*k; roll=0.05*Math.sin(t*1.5); hand=0.004;
    if(t<T.P+0.8){ const q=Math.min(1,spring(t,T.P,0,1,30,0.45)); fov=64-10*q; }
  } else if(t<T.E1){ // D: wide from the right; slam -> crash zoom on the cop
    const k=sm((t-T.D)/(T.E1-T.D)); pos=lerp3([5.45,1.72,-2.05],[5.4,1.68,-2.2],k); tg=[FX0+0.2,0.92,-5.0]; fov=60;
    if(t>=T.D+0.44){ const q=spring(t,T.D+0.44,0,1,32,0.4); fov=60-24*q; tg=lerp3(tg,[COP[0],1.28,COP[1]],Math.min(1,q)); }
  } else if(t<T.E){ // E1: double take
    const k=sm((t-T.E1)/(T.E-T.E1)), th=0.85, f=[-U[0],-U[1]], d=[f[0]*Math.cos(th)+f[1]*Math.sin(th), -f[0]*Math.sin(th)+f[1]*Math.cos(th)], dist=1.8-0.15*k;
    pos=[FR2[0]+d[0]*dist,1.48,FR2[1]+d[1]*dist]; tg=[FR2[0],1.42+(vs.neck||0)*0.6,FR2[1]]; fov=54-8*Math.min(1,spring(t,T.E1+0.05,0,1,34,0.4)); hand=0.004;
  } else if(t<T.F){ // E: cop close-up, low, eyebrow up
    const k=sm((t-T.E)/(T.F-T.E)); pos=lerp3([COP[0]+0.32,1.02,COP[1]+1.75],[COP[0]+0.3,1.06,COP[1]+1.45],k); tg=[COP[0],1.33,COP[1]]; fov=50;
  } else if(t<T.E2){ // F: excuse close-up, slow push, slight dutch
    const k=sm((t-T.F)/(T.E2-T.F)), d=1.75-0.35*k; pos=[vs.x+0.1,1.32,vs.z+d]; tg=[vs.x,1.18,vs.z]; fov=54; roll=0.06;
  } else if(t<T.R){ // E2: cop from the other side, snap zoom on "Twice."
    const k=sm((t-T.E2)/(T.R-T.E2)); pos=lerp3([COP[0]+0.62,1.36,COP[1]+1.25],[COP[0]+0.52,1.34,COP[1]+1.05],k); tg=[COP[0],1.28,COP[1]]; fov=50;
    const tw=Lt.c2+1.96; if(t>=tw) fov=50-9*Math.min(1,spring(t,tw,0,1,30,0.4));
  } else if(t<T.F2){ // R: silent reaction, camera nearly still
    pos=[vs.x+0.06,1.34,vs.z+1.25]; tg=[vs.x,1.27,vs.z]; fov=50; hand=0.0015;
  } else if(t<T.G){ // F2: panic close-up, dutch, fast push
    const k=sm((t-T.F2)/0.9), d=1.65-0.45*k; pos=[vs.x+0.08,1.34,vs.z+d]; tg=[vs.x,1.24,vs.z]; fov=52;
    roll = t<E.v8 ? 0.16+0.03*Math.sin(t*9) : 0.16*(1-sm((t-E.v8)/0.3)); hand=0.01;
  } else if(t<T.I1){ // G: angled side, sleepwalk -> bonk -> fall -> catch
    const mid=[(COP[0]+FR2[0])/2,(COP[1]+FR2[1])/2], k=sm((t-T.G)/1.0);
    pos=lerp3([mid[0]-U[1]*2.2-U[0]*1.0,1.42,mid[1]+U[0]*2.2-U[1]*1.0],[mid[0]-U[1]*1.95-U[0]*0.75,1.38,mid[1]+U[0]*1.95-U[1]*0.75],k); tg=[mid[0]-U[0]*0.05,0.85,mid[1]-U[1]*0.05];
    if(t>T.bonk){ const q=sm((t-T.bonk)/0.4); tg=lerp3(tg,[STOP[0]+U[0]*0.5,0.55,STOP[1]+U[1]*0.5],q); pos=lerp3(pos,[pos[0]+U[0]*0.4,pos[1]+0.25,pos[2]+U[1]*0.4],q); } fov=60;
  } else if(t<T.H){ // I1: top-down on the villain's face (screen up = his head direction)
    const k=sm((t-T.I1)/(T.H-T.I1)); const up=1.25-0.25*k; pos=[vh.x-U[0]*0.42,vh.y+up,vh.z-U[1]*0.42]; tg=[vh.x,vh.y,vh.z]; fov=56; hand=0.004;
  } else if(t<T.X){ // H: cop "Download failed." + bite (snap zoom)
    const k=sm((t-T.H)/(T.X-T.H)); pos=lerp3([COP[0]+0.32,1.3,COP[1]+1.35],[COP[0]+0.28,1.3,COP[1]+1.15],k); tg=[COP[0],1.22,COP[1]]; fov=50;
    if(t>=T.bite+0.05) fov=50-8*Math.min(1,spring(t,T.bite+0.05,0,1,30,0.4));
  } else if(t<T.J){ // X: insert on the villain's screen
    pos=[vh.x-U[0]*0.36,vh.y+0.98,vh.z-U[1]*0.36]; tg=[vh.x,vh.y,vh.z]; fov=56-5*Math.min(1,spring(t,T.X,0,1,30,0.4)); hand=0.003;
  } else if(t<T.K){ // J: top-down wider, villain lifts his head
    const k=sm((t-T.J)/(T.K-T.J)); pos=lerp3([vh.x-U[0]*0.9,vh.y+1.45,vh.z-U[1]*0.9],[vh.x-U[0]*0.8,vh.y+1.3,vh.z-U[1]*0.8],k); tg=[vh.x-U[0]*0.35,vh.y-0.05,vh.z-U[1]*0.35]; fov=60;
  } else { // K: worm's-eye on the cop chewing
    const k=sm((t-T.K)/0.8); pos=lerp3([COP[0]+U[0]*1.35+PERP[0]*0.6,0.5,COP[1]+U[1]*1.35+PERP[1]*0.6],[COP[0]+U[0]*1.2+PERP[0]*0.55,0.52,COP[1]+U[1]*1.2+PERP[1]*0.55],k); tg=[COP[0]+U[0]*0.1,1.15,COP[1]+U[1]*0.1]; fov=66;
  }
  const n=hh(t,hand); pos=[pos[0]+n[0],pos[1]+n[1],pos[2]+n[2]];
  for(const [t0,a] of [[T.D+0.44,0.025],[T.E1+0.05,0.03],[T.bonk,0.07],[T.bonk+0.27,0.035],[T.X,0.02]]){ const k=t-t0; if(k>0&&k<0.4){ const s=a*(1-k/0.4); pos=[pos[0]+s*Math.sin(t*90),pos[1]+s*Math.cos(t*77),pos[2]]; } }
  let yaw=0; for(const tc of WHIPS){ if(t>=tc-0.1&&t<tc) yaw=0.9*((t-(tc-0.1))/0.1)**2; if(t>=tc&&t<tc+0.1) yaw=-0.9*(1-(t-tc)/0.1)**2; }
  if(yaw){ const dx=tg[0]-pos[0],dz=tg[2]-pos[2]; tg=[pos[0]+dx*Math.cos(yaw)+dz*Math.sin(yaw),tg[1],pos[2]-dx*Math.sin(yaw)+dz*Math.cos(yaw)]; }
  return {pos,tg,fov,roll};
}
// ---------- frame ----------
const tmp=new THREE.Vector3();
window.frame=(t)=>{
  const tt=Math.min(t,FREEZE);
  const vs=V_state(tt), cs=C_state(tt,vs);
  pose(V,vs,tt); pose(C,cs,tt);
  if(vs.legsUp){ V.legs.forEach((Lg,i)=>{Lg.thigh.rotation.x=-0.9-0.3*i+0.15*Math.sin(tt*20)*Math.exp(-(tt-T.bonk-0.25)*4); Lg.knee.rotation.x=0.4;}); }
  C.root.visible = tt>=T.D;
  const open = tt<T.C+0.3?0 : tt<T.D+0.28? spring(tt,T.C+0.3,0,-1.8,22,0.35) : -1.8*Math.exp(-(tt-T.D-0.28)*9)*Math.abs(Math.cos((tt-T.D-0.28)*14));
  hinge.rotation.y=open; const lit=Math.min(1,Math.max(0,-open)/1.0); fridgeLight.intensity=7*lit; fridgeSpot.intensity=14*lit; fIn.emissiveIntensity=0.5*lit;
  scene.updateMatrixWorld(true);
  const GRAB=T.D+0.2;
  cake.visible = tt<GRAB; cakeHand.visible = tt>=GRAB; cakeHand.scale.setScalar(tt>=T.bite+0.12?0.5:0.8); cakeHand.rotation.set(0,0,0);
  if(tt>=GRAB){
    const vhd=V.arms[1].hand.getWorldPosition(new THREE.Vector3()), ch=C.arms[0].hand.getWorldPosition(new THREE.Vector3()).add(new THREE.Vector3(0,0.06,0));
    const v0=new THREE.Vector3(STOP[0]-U[0]*0.35,1.05,STOP[1]-U[1]*0.35), t0=T.bonk+0.03, t1=T.bonk+0.5;
    if(tt<t0) cakeHand.position.copy(vhd).add(new THREE.Vector3(0,0.02,0));
    else if(tt<t1){ const k=(tt-t0)/(t1-t0); cakeHand.position.lerpVectors(v0,ch,k); cakeHand.position.y+=0.75*4*k*(1-k); cakeHand.rotation.set(k*9,k*5,0); }
    else { cakeHand.position.copy(ch);
      if(tt>=T.bite&&tt<T.bite+0.25){ const s=Math.sin(Math.PI*(tt-T.bite)/0.25); const sc=C.head.localToWorld(new THREE.Vector3(0,0.2,0.16)); cakeHand.position.lerp(sc,s); } }
  }
  const showS=tt>T.bonk+0.15 && !((tt>=Lt.v9+1.35&&tt<T.H)||(tt>=T.X&&tt<T.J)); V.head.getWorldPosition(tmp);
  stars.forEach((s,i)=>{ s.visible=showS; const a=tt*6+i*Math.PI/2; s.position.set(tmp.x+0.3*Math.cos(a), tmp.y+0.25+0.05*Math.sin(a*2), tmp.z+0.3*Math.sin(a)); });
  const vh=V.head.localToWorld(new THREE.Vector3(0,0.24,0));
  const c=camAt(tt,vs,vh); cam.fov=c.fov; cam.position.set(...c.pos); cam.up.set(0,1,0); cam.lookAt(...c.tg); cam.rotateZ(c.roll); cam.updateProjectionMatrix();
  R.render(scene,cam); return R.domElement.toDataURL('image/png');
};
window.READY=true;
</script></body></html>
