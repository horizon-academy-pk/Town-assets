// ================= EPISODE: Who Pays on a First Date? (podcast v2, full 3D) =================
const T=TL.T, E=T.e; const Lt={}; TL.lines.forEach(l=>Lt[l.id]=l.t);
const sm=x=>{x=Math.max(0,Math.min(1,x)); return x*x*(3-2*x);};
function keys(K,t){ if(t<=K[0][0]) return K[0][1]; for(let i=1;i<K.length;i++){ if(t<K[i][0]){ const [t0,v0]=K[i-1],[t1,v1]=K[i]; return v0+(v1-v0)*sm((t-t0)/(t1-t0)); } } return K[K.length-1][1]; }
function spring(t,t0,a,b,w=26,z=0.32){ if(t<t0) return a; const k=t-t0; return b+(a-b)*Math.exp(-z*w*k)*Math.cos(w*Math.sqrt(1-z*z)*k); }
function springs(K,t,w=26,z=0.32){ let v=K[0][1]; for(let i=1;i<K.length;i++) if(t>=K[i][0]) v=spring(t,K[i][0],K[i-1][1],K[i][1],w,z); return v; }
const pulse=(t,t0,amp,f=38,d=11)=>{const k=t-t0; return k<0?0:amp*Math.exp(-k*d)*Math.cos(k*f);};
const arc=(t,t0,dur,h)=>{const k=(t-t0)/dur; return (k<0||k>1)?0:h*Math.sin(k*Math.PI);};
const inn=(t,a,b)=>t>=a&&t<b;
function ampOf(who,t){ return TL.amp[who][Math.round(t*TL.fps)]||0; }
const V3=(x,y,z)=>new THREE.Vector3(x,y,z);
const B0=[2.34,-3.42], X0=[3.66,-3.42], hB=1.0, hX=-1.0;
const fwd=h=>[Math.sin(h),Math.cos(h)];
const LOOKB=0.55, LOOKX=-0.55;            // head yaw toward the other host
const SIT_FWD=0.0, STAND_FWD=0.14;
// ---------- screen gags ----------
function gagDog(c,t){ const k=t-T.dog; c.fillStyle='#08130d'; c.fillRect(-148,-100,296,190);
  c.strokeStyle='rgba(60,255,120,0.18)'; c.lineWidth=2; for(let x=-140;x<150;x+=28){c.beginPath();c.moveTo(x,-100);c.lineTo(x,90);c.stroke();}
  const flat=k>0.55; c.strokeStyle='#3dff7a'; c.shadowColor='#3dff7a'; c.shadowBlur=12; c.lineWidth=7; c.lineJoin='round'; c.beginPath();
  for(let x=-140;x<=140;x+=4){ const ph=((x+140)/280)*3+ (flat?0:k*2.5); const beat=(ph%1); let y=40;
    if(!flat&&beat>0.42&&beat<0.58){ const q=(beat-0.42)/0.16; y=40-Math.sin(q*Math.PI)*110*(q<0.5?1:-0.5); }
    if(x>-140+280*Math.min(1,k/0.5)) break; x==-140?c.moveTo(x,y):c.lineTo(x,y); } c.stroke();
  // little broken heart top-left
  c.save(); c.translate(-105,-62); c.scale(0.55,0.55); c.fillStyle=flat?'#ff3d6e':'#ff6b8a'; c.beginPath(); for(let q=0;q<=40;q++){const a=q/40*2*Math.PI; c.lineTo(40*Math.sin(a)**3,-40*(13*Math.cos(a)-5*Math.cos(2*a)-2*Math.cos(3*a)-Math.cos(4*a))/16);} c.fill();
  if(flat){ c.shadowBlur=0; c.strokeStyle='#08130d'; c.lineWidth=8; c.beginPath(); c.moveTo(-2,-30); c.lineTo(10,-6); c.lineTo(-8,10); c.lineTo(4,36); c.stroke(); } c.restore(); c.shadowBlur=0; }
function gagTap(c,t){ const k=t-T.cl; c.fillStyle='#1a0f05'; c.fillRect(-148,-100,296,190); c.strokeStyle='#ff9a2a'; c.shadowColor='#ff9a2a'; c.shadowBlur=16; c.lineCap='round';
  for(let i=0;i<4;i++){ const p=(k*2.2+i*0.25)%1; c.lineWidth=12; c.globalAlpha=1-p*0.6; c.beginPath(); c.arc(-60,0,30+i*32,-0.75,0.75); c.stroke(); } c.globalAlpha=1;
  c.fillStyle='#ffd27a'; c.beginPath(); c.arc(-70,0,16,0,7); c.fill(); c.shadowBlur=0; }
function sweatFlood(c,t){ const k=t-T.scream; if(k<0) return; c.fillStyle='rgba(120,200,255,0.9)';
  for(let i=0;i<18;i++){ const x=-140+((i*61)%280), y0=-95+((i*37)%60), y=y0+Math.min(170,k*(60+(i%5)*30)), r=6+(i%4)*3; c.beginPath(); c.ellipse(x,y,r*0.8,r,0,0,7); c.fill(); c.fillRect(x-r*0.3,y0,r*0.6,y-y0); } }
function gagDots(c,t,t0,col){ c.fillStyle=col; c.shadowColor=col; c.shadowBlur=14; for(let i=0;i<Math.min(3,Math.floor((t-t0)/0.15)+1);i++){ c.beginPath(); c.arc(-50+i*50,0,13,0,7); c.fill(); } c.shadowBlur=0; }
function wetDrops(c,t){ const k=t-T.spit-0.25; if(k<0) return; c.fillStyle='rgba(110,60,20,0.85)';
  for(let i=0;i<16;i++){ const x=-140+((i*67)%280), y0=-95+((i*41)%120), sp=18+(i%5)*9, y=y0+Math.min(120,k*sp), r=5+(i%4)*3;
    c.beginPath(); c.ellipse(x,y,r*0.8,r,0,0,7); c.fill(); c.fillRect(x-r*0.3,y0,r*0.6,y-y0); } }
// ---------- props positions ----------
const MUGB_REST=[2.78,TOP+0.05,-3.18], MUGX_REST=[3.24,TOP+0.05,-3.14], POT_REST=[3.17,TOP+0.07,-3.36];
const PHB=[2.8,TOP+0.007,-3.0], PHX=[3.22,TOP+0.007,-2.98];
const holdsPot=t=>inn(t,T.pour0-0.15,T.pour1+0.15)||inn(t,T.over0-0.15,T.crick1+0.1);
const holdsMugX=t=>inn(t,T.pour0-0.15,T.horn-0.15)||inn(t,T.over0-0.15,T.crick1+0.1);
const holdsMugB=t=>inn(t,T.sipB-0.1,T.spit1);
const POURING=t=>inn(t,T.pour0+0.15,T.pour1-0.05)||inn(t,T.over0+0.15,T.crick1-0.1);
// ---------- Blaze ----------
function B_state(t){
  const st={x:B0[0],z:B0[1],heading:hB,sit:1,m:ampOf('gta',t),fx:{},blink:(Math.floor(t*30)%95)<3,ex:'smug',headYaw:0.25,lean:0.05,arms:{L:[-0.55,0.25,-1.0],R:[-0.55,0.25,-1.0]}};
  const EX=[[0,'shout'],[Lt.x1,'smug'],[Lt.x1+0.8*(E.x1-Lt.x1),'shock'],[Lt.b2,'shout'],[Lt.x2,'angry'],[T.horn,'shock'],[Lt.b3,'smug'],[Lt.x3,'quiet'],[E.x3-0.3,'shock'],[Lt.b4,'quiet'],[T.scream,'panic'],
    [T.buzz,'shock'],[Lt.x4,'panic'],[Lt.x5,'quiet'],[Lt.b6,'cry'],[Lt.b7,'laugh'],[T.lie,'shock'],[T.lie1,'quiet'],[T.ph2e,'shock'],[Lt.b8,'shout'],[Lt.x6,'angry'],[Lt.x7,'shock'],[T.drop,'panic']];
  for(const [a,e] of EX) if(t>=a) st.ex=e;
  const m=st.m, g=Math.sin(t*7)*m;
  // listening -> look at Bloxy
  const talking=TL.lines.some(l=>l.who==='gta'&&inn(t,l.t,l.t+l.d+0.1));
  st.headYaw=talking?0.22+0.08*Math.sin(t*2):LOOKB; st.headRoll=0.04*Math.sin(t*1.7);
  st.arms.R=[-0.7-0.5*m+0.3*g,0.3+0.2*m,-1.0-0.3*g];
  // b1: leans in, points at Bloxy with the left hand
  if(t<E.b1+0.2){ st.lean=0.22+0.05*Math.sin(t*9); st.arms.L=[-1.5,0.55,-0.1]; st.headYaw=0.35; }
  // b2: stands up + slams the table, chair rolls away
  let sit=springs([[0,1],[T.stand,0],[T.sitB,1],[T.stand2,0]],t,22,0.45); st.sit=Math.max(0,Math.min(1.05,sit));
  if(inn(t,T.stand,T.sitB+0.3)){ const up=t<T.slam; const a=up?[-2.5,0.35,-0.3]:[-0.95,0.1,-0.15];
    const k=Math.min(1,spring(t,up?T.stand:T.slam,0,1,34,0.4)); st.arms={L:a.map((v,i)=>v),R:a.map(v=>v)}; st.lean=up?0.05:0.42; st.headYaw=LOOKB*0.8;
    if(t>=T.slam) { st.squash=1+pulse(t,T.slam,0.12); st.headPitch=0.1; } if(t>=T.horn){ st.arms={L:[-0.4,0.6,-0.4],R:[-0.4,0.6,-0.4]}; st.lean=-0.05; } }
  if(inn(t,T.sitB,T.sitB+0.4)) st.hop=pulse(t,T.sitB+0.12,0.05);
  // b3: proud chest, dog gag on the screen
  if(inn(t,Lt.b3,E.b3+0.1)){ st.arms.L=[-1.2,0.6,-0.9]; st.arms.R=[-1.2,0.6,-0.9]; st.lean=-0.04; if(t>=T.dog) st.screen=(c,tt)=>gagDog(c,tt); }
  if(inn(t,E.b3+0.1,Lt.b4)&&t<E.b3+0.5) st.screen=(c,tt)=>gagDog(c,tt);
  // b4: whisper into the mic, then SCREAM back
  if(inn(t,Lt.b4,T.buzz)){ if(t<T.scream){ st.lean=0.4; st.headYaw=0.05; st.headPitch=0.12; st.arms.L=[-1.0,0.2,-1.3]; st.arms.R=[-1.0,0.2,-1.3]; }
    else { st.lean=springs([[T.scream,0.4],[T.scream+0.02,-0.18]],t,30,0.4); st.headPitch=-0.1; st.armStyle='panic'; st.arms=null; st.headScale=1+pulse(t,T.scream,0.12); st.wet=(c,tt)=>sweatFlood(c,tt); st.fx.sweat=[T.scream,T.buzz]; } }
  // phone buzz -> flips it face down
  if(inn(t,T.buzz,Lt.x4)){ st.headYaw=0.1; st.headPitch=0.22; st.lean=0.25; st.fx.sweat=[T.buzz,Lt.x4+1]; }
  if(inn(t,T.flip-0.25,T.flip+0.45)){ st.lean=0.42; st.headPitch=0.2; st.headYaw=-0.05; st.arms.R=[-1.15,0.05,-0.25]; }
  if(inn(t,Lt.b5,E.b5+0.3)){ st.fx.sweat=[Lt.b5,E.b5+0.3]; st.arms={L:[-0.9,0.4,-1.9],R:[-0.9,0.4,-1.9]}; st.headRoll=0.06*Math.sin(t*25); }
  if(inn(t,Lt.x5,Lt.b6)){ st.fx.sweat=[Lt.x5,Lt.b6]; st.headYaw=LOOKB*0.7; }
  // b6: crying, head down
  if(inn(t,Lt.b6,Lt.b7)){ st.headPitch=0.18; st.lean=0.15; st.arms={L:[-1.2,0.05,-2.1],R:[-1.2,0.05,-2.1]}; st.headRoll=0.03*Math.sin(t*14); }
  // b7: maniacal laugh, leans back arms wide
  if(inn(t,Lt.b7,T.lie)){ st.lean=-0.2+0.05*Math.sin(t*16); st.arms={L:[-2.3,0.7,-0.5+0.2*Math.sin(t*18)],R:[-2.3,0.7,-0.5+0.2*Math.cos(t*18)]}; st.headPitch=-0.15; st.headRoll=0.08*Math.sin(t*12); st.hop=0.02*Math.abs(Math.sin(t*16)); }
  if(inn(t,T.cl,T.lie)) st.screen=(c,tt)=>gagTap(c,tt);
  if(inn(t,T.lie,T.lie1)){ st.fx.sweat=[T.lie,T.lie1]; st.headYaw=0.15; st.headPitch=0.15; st.arms={L:[-0.5,0.2,-0.6],R:[-0.5,0.2,-0.6]}; }
  // sips coffee nervously, then SPIT-TAKE
  if(holdsMugB(t)){ const sip=t>=T.sipB+0.2; st.arms.L=sip?[-1.05,0.45,-1.95]:[-0.9,0.3,-1.2]; if(sip&&t<T.spit) st.headPitch=-0.12; st.headYaw=t<T.buzz2?0.2:LOOKB; }
  if(inn(t,T.spit,T.spit+0.5)){ st.lean=springs([[T.spit,-0.1],[T.spit+0.03,0.35]],t,30,0.4); st.headPitch=0.1; st.headYaw=LOOKB*0.9; }
  // b8: stands again screaming, points
  if(t>=Lt.b8&&t<Lt.x6){ st.armStyle='panic'; st.arms=null; st.lean=0.1; st.headYaw=LOOKB*0.8; }
  if(t>=Lt.x6){ st.arms={L:[-1.4,0.5,-0.2],R:[-0.4,0.2,-0.4]}; st.headYaw=LOOKB; st.lean=0.05; if(t>=T.drop){ st.eyePop=spring(t,T.drop+0.1,0,0.7,34,0.3); st.excl=spring(t,T.drop+0.1,0,1,30,0.35); st.fx.sweat=[T.drop,99]; } }
  return st;
}
// ---------- Bloxy ----------
function X_state(t){
  const st={x:X0[0],z:X0[1],heading:hX,sit:1,m:ampOf('rbx',t),fx:{},blink:(Math.floor(t*30+40)%110)<3,ex:'deadpan',headYaw:-0.22,lean:0.0,arms:{L:[-0.55,0.25,-1.0],R:[-0.55,0.25,-1.0]}};
  const EX=[[0,'deadpan'],[Lt.x2,'smug'],[Lt.b3,'deadpan'],[Lt.x4,'raise'],[Lt.b5,'deadpan'],[Lt.x5,'raise'],[Lt.b6,'deadpan'],[T.lie,'smug'],[T.buzz2,'shock'],[T.spit,'deadpan'],[Lt.x7,'smug']];
  for(const [a,e] of EX) if(t>=a) st.ex=e;
  const talking=TL.lines.some(l=>l.who==='rbx'&&inn(t,l.t,l.t+l.d+0.1));
  st.headYaw=talking?-0.18:LOOKX; st.headRoll=0.03*Math.sin(t*1.3+1);
  const m=st.m; st.arms.L=[-0.6-0.3*m,0.25,-1.0-0.2*Math.sin(t*6)*m];
  if(holdsMugX(t)) st.arms.L=[-1.0,-0.12,-1.25];
  if(holdsPot(t)) st.arms.R=[-1.35,-0.12,-0.75];
  // sip
  if(inn(t,T.sipX,T.sipX+0.8)){ st.arms.L=[-1.1,0.5,-1.95]; st.headPitch=-0.1; }
  // overflow: keeps pouring, staring at Blaze
  if(inn(t,T.over0,T.crick1)){ st.headYaw=LOOKX; }
  // airhorn
  if(inn(t,T.horn-0.25,T.horn+0.35)){ const k=t<T.horn?sm((t-T.horn+0.25)/0.2):1; st.arms.R=[-0.55-0.45*k,0.0,-0.25]; st.lean=0.38*k; st.headYaw=-0.1; }
  if(inn(t,T.lie,T.lie1)){ st.headYaw=-0.05; st.headPitch=0.12; }
  if(inn(t,T.buzz2,T.ph2e)){ st.headYaw=-0.05; st.headPitch=0.22; st.lean=0.2; }
  if(t>=T.spit+0.25){ st.wet=(c,tt)=>wetDrops(c,tt); }
  if(inn(t,T.spit,T.spit+0.6)){ st.squash=1+pulse(t,T.spit+0.25,0.06); st.headYaw=LOOKX; }
  // grabs the mic, holds it out... drops it
  if(t>=T.grab&&t<T.drop) st.arms.L=[springs([[T.grab,-0.6],[T.grab+0.02,-2.0]],t,26,0.4),0.55,-0.7];
  if(t>=T.drop){ st.arms.L=[-1.9,0.75,-0.3]; st.headYaw=-0.1; }
  return st;
}
// ---------- helpers ----------
const lerp3=(a,b,k)=>a.map((v,i)=>v+(b[i]-v)*k);
const hh=(t,a)=>[a*(Math.sin(t*1.9)+0.5*Math.sin(t*4.3+1)), a*(Math.sin(t*2.3+2)+0.5*Math.sin(t*5.1)), a*Math.sin(t*1.6+4)];
const headW=ch=>{ const v=ch.head.localToWorld(V3(0,0.24,0)); return [v.x,v.y,v.z]; };
// 3/4 front camera on a host: ang offset toward the front (+z), dist, height offset
function cuB(d,dy=0,off=0){ const h=headW(B), a=hB-0.55+off; d*=1.38; return [h[0]+Math.sin(a)*d,h[1]+dy,h[2]+Math.cos(a)*d]; }
function cuX(d,dy=0,off=0){ const h=headW(X), a=hX+0.55+off; d*=1.38; return [h[0]+Math.sin(a)*d,h[1]+dy,h[2]+Math.cos(a)*d]; }
const WIDE=[3.0,1.35,-1.05], WIDE_T=[3.0,0.95,-3.35];
const WHIPS=[Lt.b8];
function camAt(t){
  let pos,tg,fov=50,roll=0,hand=0.005; const hb=headW(B), hx=headW(X);
  if(t<Lt.x1){ const q=Math.min(1.05,spring(t,0.12,0,1,24,0.5)); pos=lerp3(WIDE,cuB(1.05,-0.02),q); tg=lerp3(WIDE_T,[hb[0],hb[1]-0.05,hb[2]],Math.min(1,q)); fov=58-8*q; hand=0.008; }
  else if(t<Lt.b2){ const k=sm((t-Lt.x1)/(Lt.b2-Lt.x1)); pos=lerp3(cuX(1.55,-0.15,-0.05),cuX(1.3,-0.15,-0.05),k); tg=[hx[0],hx[1]-0.28,hx[2]]; fov=50; }
  else if(t<Lt.x2){ const k=sm((t-Lt.b2)/(Lt.x2-Lt.b2)); pos=lerp3(cuB(1.7,-0.75,0.1),cuB(1.5,-0.7,0.1),k); tg=[hb[0],hb[1]-0.15,hb[2]]; fov=56; roll=-0.06; }
  else if(t<T.horn){ const k=sm((t-Lt.x2)/(T.horn-Lt.x2)); pos=lerp3(cuX(1.2,-0.02),cuX(1.0,-0.02),k); tg=[hx[0],hx[1]-0.06,hx[2]]; fov=50; }
  else if(t<Lt.b3){ const k=sm((t-T.horn)/(Lt.b3-T.horn)); pos=lerp3([3.0,1.3,-1.3],[3.0,1.28,-1.45],k); tg=WIDE_T; fov=56; }
  else if(t<Lt.x3){ const k=sm((t-Lt.b3)/(Lt.x3-Lt.b3)); pos=lerp3(cuB(1.25,0.0),cuB(1.05,0.0),k); tg=[hb[0],hb[1]-0.06,hb[2]];
    if(t>=T.dog){ const q=Math.min(1,spring(t,T.dog,0,1,32,0.4)); pos=lerp3(pos,cuB(0.78,0.0),q); } fov=50; }
  else if(t<Lt.b4){ const k=sm((t-Lt.x3)/(Lt.b4-Lt.x3)); pos=lerp3([B0[0]-0.2,1.42,B0[1]+0.95],[B0[0]-0.12,1.4,B0[1]+0.85],k); tg=[hx[0],hx[1]-0.08,hx[2]]; fov=46; }
  else if(t<T.buzz){ const k=sm((t-Lt.b4)/(T.buzz-Lt.b4)); pos=lerp3(cuB(1.0,-0.28,-0.1),cuB(0.85,-0.28,-0.1),k); tg=[hb[0],hb[1]-0.02,hb[2]]; fov=52;
    if(t>=T.scream){ const q=Math.min(1,spring(t,T.scream,0,1,30,0.4)); fov=52+12*q; hand=0.012; } }
  else if(t<Lt.x4+0.55){ pos=[PHB[0]+0.05,TOP+0.55,PHB[2]+0.28]; tg=[PHB[0],TOP,PHB[2]]; fov=48; hand=0.003; }
  else if(t<Lt.b5){ const k=sm((t-Lt.x4-0.55)/(Lt.b5-Lt.x4-0.55)); pos=lerp3([3.0,1.32,-1.35],[3.0,1.3,-1.5],k); tg=[3.0,1.02,-3.35]; fov=56; }
  else if(t<Lt.x5){ const k=sm((t-Lt.b5)/(Lt.x5-Lt.b5)); pos=lerp3(cuB(1.0,0.18),cuB(0.9,0.16),k); tg=[hb[0],hb[1]-0.05,hb[2]]; fov=52; roll=0.07; hand=0.01; }
  else if(t<Lt.b6){ const k=sm((t-Lt.x5)/(Lt.b6-Lt.x5)); pos=lerp3(cuX(1.05,-0.02),cuX(0.85,-0.02),k); tg=[hx[0],hx[1]-0.05,hx[2]]; fov=50; }
  else if(t<T.crick){ const k=sm((t-Lt.b6)/(T.crick-Lt.b6)); pos=lerp3(cuB(1.05,0.05),cuB(0.9,0.05),k); tg=[hb[0],hb[1]-0.08,hb[2]]; fov=50; }
  else if(t<Lt.b7){ pos=[3.0,1.28,-1.2]; tg=[3.0,0.95,-3.35]; fov=60; hand=0.0015; }
  else if(t<T.lie){ const k=sm((t-Lt.b7)/(T.lie-Lt.b7)); pos=lerp3(cuB(1.3,-0.7,0.05),cuB(1.1,-0.65,0.05),k); tg=[hb[0],hb[1]-0.05,hb[2]]; fov=58; roll=0.14+0.03*Math.sin(t*8); hand=0.01; }
  else if(t<T.lie1){ const k=sm((t-T.lie)/(T.lie1-T.lie)); pos=lerp3([PR[0]+0.05,TOP+0.5,PR[2]+0.62],[PR[0]+0.03,TOP+0.42,PR[2]+0.5],k); tg=[PR[0],TOP+0.12,PR[2]+0.08]; fov=50; hand=0.006; }
  else if(t<T.buzz2){ pos=cuB(1.0,0.0); tg=[hb[0],hb[1]-0.12,hb[2]]; fov=50; }
  else if(t<T.spit){ pos=[PHX[0]-0.05,TOP+0.55,PHX[2]+0.28]; tg=[PHX[0],TOP,PHX[2]]; fov=48; hand=0.003; }
  else if(t<Lt.b8){ const k=sm((t-T.spit)/(Lt.b8-T.spit)); pos=lerp3([3.0,1.3,-1.45],[3.0,1.28,-1.6],k); tg=[3.0,1.0,-3.4]; fov=56; }
  else if(t<Lt.x6){ const k=sm((t-Lt.b8)/(Lt.x6-Lt.b8)); pos=lerp3(cuB(1.6,-0.7,0.1),cuB(1.4,-0.65,0.1),k); tg=[hb[0],hb[1]-0.1,hb[2]]; fov=58; roll=-0.1; hand=0.012; }
  else if(t<Lt.x7){ const k=sm((t-Lt.x6)/(Lt.x7-Lt.x6)); pos=lerp3(cuX(1.0,-0.02),cuX(0.82,-0.02),k); tg=[hx[0],hx[1]-0.04,hx[2]]; fov=50; hand=0.002; }
  else if(t<T.drop){ const k=sm((t-Lt.x7)/(T.drop-Lt.x7)); pos=lerp3(cuX(0.95,-0.05),cuX(0.8,-0.05),k); tg=[hx[0],hx[1]-0.08,hx[2]]; fov=52; }
  else if(t<T.drop+0.45){ pos=cuX(1.45,-0.35,0.3); tg=[hx[0]+0.1,0.8,hx[2]+0.25]; fov=64; roll=0.04; hand=0.002; }
  else { const k=sm((t-T.drop-0.45)/0.5); pos=lerp3([3.0,1.3,-1.25],[3.0,1.28,-1.4],k); tg=[3.0,1.0,-3.35]; fov=58; }
  const n=hh(t,hand); pos=[pos[0]+n[0],pos[1]+n[1],pos[2]+n[2]];
  for(const [t0,a] of [[0.12,0.02],[T.slam,0.05],[T.scream,0.03],[T.lie,0.03],[T.spit,0.03],[T.drop+0.38,0.03]]){ const k=t-t0; if(k>0&&k<0.45){ const s=a*(1-k/0.45); pos=[pos[0]+s*Math.sin(t*90),pos[1]+s*Math.cos(t*77),pos[2]]; } }
  let yaw=0; for(const tc of WHIPS){ if(t>=tc-0.1&&t<tc) yaw=-0.9*((t-(tc-0.1))/0.1)**2; if(t>=tc&&t<tc+0.1) yaw=0.9*(1-(t-tc)/0.1)**2; }
  if(yaw){ const dx=tg[0]-pos[0],dz=tg[2]-pos[2]; tg=[pos[0]+dx*Math.cos(yaw)+dz*Math.sin(yaw),tg[1],pos[2]-dx*Math.sin(yaw)+dz*Math.cos(yaw)]; }
  return {pos,tg,fov,roll};
}
// ---------- place a host + his chair + his mic ----------
function placeHost(ch,st,chair,mic,base,h,roll){
  const f=fwd(h); const sit=Math.max(0,Math.min(1,st.sit));
  const fw=SIT_FWD+(STAND_FWD)*(1-sit); st.x=base[0]+f[0]*fw; st.z=base[1]+f[1]*fw;
  chair.position.set(base[0]-f[0]*(0.06+roll),0,base[1]-f[1]*(0.06+roll)); chair.rotation.y=h+roll*1.2;
  // mic: grill 0.30 in front of the seated face, on the back-side of the host
  const side=[Math.cos(h),-Math.sin(h)]; const sd=side[1]<0?side:[-side[0],-side[1]];
  const M=[base[0]+f[0]*0.3+sd[0]*0.17, base[1]+f[1]*0.3+sd[1]*0.17];
  mic.g.position.set(M[0]+sd[0]*0.36,0,M[1]+sd[1]*0.36); mic.arm.rotation.y=Math.atan2(-sd[0],-sd[1]); mic.g.rotation.y=0;
}
const _v=new THREE.Vector3();
function handW(ch,i){ return ch.arms[i].hand.getWorldPosition(new THREE.Vector3()); }
// ---------- frame ----------
window.frame=(t)=>{
  const tt=Math.min(t,T.FREEZE);
  const bs=B_state(tt), xs=X_state(tt);
  const rollB=springs([[0,0],[T.stand,0.32],[T.sitB-0.1,0],[T.stand2,0.25]],tt,20,0.5);
  placeHost(B,bs,chairB,micB,B0,hB,Math.max(-0.05,rollB)); placeHost(X,xs,chairX,micX,X0,hX,0);
  pose(B,bs,tt); pose(X,xs,tt);
  scene.updateMatrixWorld(true);
  // ---- table jolt on the slam ----
  const jolt=Math.max(0,arc(tt,T.slam,0.22,0.035))+Math.max(0,arc(tt,T.drop+0.38,0.18,0.01));
  // ---- mugs / pot ----
  const mugOn=(mug,rest)=>{ mug.position.set(rest[0],rest[1]+jolt,rest[2]); mug.rotation.set(0,0.6,0); };
  if(holdsMugX(tt)){ const h=handW(X,0); mugX.position.set(h.x,h.y+0.035,h.z); mugX.rotation.set(0,hX,0); if(inn(tt,T.sipX,T.sipX+0.8)) mugX.rotation.set(-0.35,hX,0); } else mugOn(mugX,MUGX_REST);
  if(holdsMugB(tt)){ const h=handW(B,0); mugB.position.set(h.x,h.y+0.035,h.z); mugB.rotation.set(tt>=T.sipB+0.2&&tt<T.spit?0.45:0,hB,0); } else mugOn(mugB,MUGB_REST);
  let pouring=POURING(tt);
  if(holdsPot(tt)){ const h=handW(X,1); pot.position.set(h.x,h.y+0.03,h.z); const mp=mugX.position; const dx=mp.x-h.x, dz=mp.z-h.z; const yaw=Math.atan2(dz,-dx);
    const tilt=pouring?0.95:0.2; pot.rotation.set(0,0,0); pot.rotateY(yaw); pot.rotateZ(tilt); } else { pot.position.set(POT_REST[0],POT_REST[1]+jolt,POT_REST[2]); pot.rotation.set(0,0.3,0); }
  scene.updateMatrixWorld(true);
  if(pouring){ const s=spout.getWorldPosition(new THREE.Vector3()), mp=mugX.position; setStream([[s.x,s.y,s.z],[s.x+(mp.x-s.x)*0.5,s.y-0.03,s.z+(mp.z-s.z)*0.5],[mp.x,mp.y+0.05,mp.z]]); } else setStream(null);
  // liquid level + overflow
  const fill1=keys([[T.pour0,0.0],[T.pour1,0.9]],tt), over=inn(tt,T.over0+0.6,T.crick1+0.6);
  mugX.userData.liq.position.y=-0.045+0.09*Math.min(1,tt<T.over0?fill1:1);
  if(over&&tt<T.crick1){ const mp=mugX.position; setStream2([[mp.x-0.03,mp.y+0.05,mp.z+0.02],[mp.x-0.06,mp.y-0.05,mp.z+0.05],[mp.x-0.07,0.01,mp.z+0.08]]); } else setStream2(null);
  const pk=sm((tt-T.over0-0.7)/1.6); puddle.visible=tt>T.over0+0.7; if(puddle.visible){ const mp=mugX.position; puddle.scale.setScalar(0.04+0.2*pk); if(tt<T.crick1+0.1) puddle.position.set(mp.x-0.07,0.004,mp.z+0.08); }
  // ---- phones ----
  phB.g.position.set(...PHB); phB.g.rotation.set(0,0.5,0); phX.g.position.set(...PHX); phX.g.rotation.set(0,-0.4,0);
  if(inn(tt,T.buzz,T.flip)){ const j=0.004*Math.sin(tt*120); phB.g.position.x+=j; phB.g.rotation.y+=0.06*Math.sin(tt*90); phoneScreen(phB,true,'gta'); }
  else phoneScreen(phB,false);
  if(tt>=T.flip){ const k=sm((tt-T.flip)/0.3); phB.g.position.y+=arc(tt,T.flip,0.3,0.08); phB.g.rotateZ(Math.PI*k); }
  if(inn(tt,T.buzz2,T.spit+0.6)){ if(tt<T.spit){ phX.g.position.x+=0.004*Math.sin(tt*120); phX.g.rotation.y+=0.06*Math.sin(tt*90);} phoneScreen(phX,true,'rbx'); } else phoneScreen(phX,false);
  phB.g.position.y+=jolt; phX.g.position.y+=jolt;
  // ---- soundboard press ----
  sbBtn.forEach((b,i)=>{ b.position.y=0.045-(i===0&&inn(tt,T.horn,T.horn+0.25)?0.015:0); });
  sboard.position.y=SB[1]+jolt;
  // ---- printer lie detector ----
  const lie=inn(tt,T.lie,T.FREEZE+1)&&tt<T.lie1+0.6;
  drawPrFace(inn(tt,T.lie,T.lie1+0.6)?'lie':'ok',tt); printer.position.y=PR[1]+jolt+(inn(tt,T.lie,T.lie1)?0.006*Math.abs(Math.sin(tt*40)):0);
  const sOn=inn(tt,T.lie,T.lie1+0.4); sirenM.color.set(sOn&&(Math.floor(tt*8)%2===0)?0xff2020:0x661111); sirenL.intensity=sOn?14:0; sirenG.visible=sOn; siren.rotation.y=tt*14; sirT.position.set(1,0.2,0);
  paper.visible=tt>=T.lie+0.15; if(paper.visible){ const k=sm((tt-T.lie-0.15)/0.9); paper.position.set(PR[0],PR[1]+0.04+0.005,PR[2]+0.09+0.2*k); paper.rotation.set(-Math.PI/2+0.35*(1-k),0,0); }
  // ---- mic grab + mic drop (Bloxy) ----
  micX.cap.position.set(0,0,0.36); micX.cap.rotation.set(0,0,0); if(micX.cap.parent!==micX.arm){ micX.arm.add(micX.cap); }
  if(tt>=T.grab){ const h=handW(X,0); let p=[h.x,h.y-0.08,h.z];
    if(tt>=T.drop+0.15){ const k=tt-T.drop-0.15; const y=Math.max(0.03,h.y-0.08-4.9*k*k); p=[h.x+0.1*Math.min(k,0.3),y+(y<=0.031?Math.abs(0.05*Math.sin((k-0.25)*16)*Math.exp(-(k-0.25)*6)):0),h.z+0.08*Math.min(k,0.3)]; }
    scene.attach(micX.cap); micX.cap.position.set(...p); micX.cap.rotation.set(tt>=T.drop+0.15?Math.min(1.4,(tt-T.drop-0.15)*6):0,0,0); }
  // ---- spit spray ----
  spitP.forEach(s=>s.visible=false);
  if(inn(tt,T.spit,T.spit+0.7)){ const m=B.head.localToWorld(V3(0,0.17,0.08)); const tg=X.head.localToWorld(V3(0,0.24,0.06));
    spitP.forEach((s,i)=>{ const k=tt-T.spit-(i%6)*0.02; if(k<0||k>0.45) return; const sp=0.85+0.3*((i*37)%10)/10; const dir=[tg.x-m.x,tg.y-m.y,tg.z-m.z];
      const jx=(((i*53)%11)/11-0.5)*0.5, jy=(((i*29)%7)/7-0.5)*0.4; s.visible=true;
      s.position.set(m.x+dir[0]*k*2.2*sp+jx*k, m.y+dir[1]*k*2.2*sp+jy*k+0.6*k-2.0*k*k, m.z+dir[2]*k*2.2*sp+jx*k*0.5); s.scale.setScalar(0.07+0.05*((i%3)/2)); s.material.opacity=Math.min(1,1.4-k/0.45); }); }
  const c=camAt(tt); cam.fov=c.fov; cam.position.set(...c.pos); cam.up.set(0,1,0); cam.lookAt(...c.tg); cam.rotateZ(c.roll); cam.updateProjectionMatrix();
  R.render(scene,cam); return R.domElement.toDataURL('image/png');
};
window.READY=true;
</script></body></html>
