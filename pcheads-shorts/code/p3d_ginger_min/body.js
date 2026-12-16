// ================= EPISODE: Gingerbread House (ElevenLabs, ~36 s) =================
const T=TL.T, E=T.e; const Lt={}; TL.lines.forEach(l=>Lt[l.id]=l.t);
const sm=x=>{x=Math.max(0,Math.min(1,x)); return x*x*(3-2*x);};
function keys(K,t){ if(t<=K[0][0]) return K[0][1]; for(let i=1;i<K.length;i++){ if(t<K[i][0]){ const [t0,v0]=K[i-1],[t1,v1]=K[i]; return v0+(v1-v0)*sm((t-t0)/(t1-t0)); } } return K[K.length-1][1]; }
function spring(t,t0,a,b,w=26,z=0.32){ if(t<t0) return a; const k=t-t0; return b+(a-b)*Math.exp(-z*w*k)*Math.cos(w*Math.sqrt(1-z*z)*k); }
function springs(K,t,w=26,z=0.32){ let v=K[0][1]; for(let i=1;i<K.length;i++) if(t>=K[i][0]) v=spring(t,K[i][0],K[i-1][1],K[i][1],w,z); return v; }
const pulse=(t,t0,amp,f=38,d=11)=>{const k=t-t0; return k<0?0:amp*Math.exp(-k*d)*Math.cos(k*f);};
const arc=(t,t0,dur,h)=>{const k=(t-t0)/dur; return (k<0||k>1)?0:h*Math.sin(k*Math.PI);};
function ampOf(who,t){ return TL.amp[who][Math.round(t*TL.fps)]||0; }
const ang=(a)=>((a+Math.PI)%(2*Math.PI)+2*Math.PI)%(2*Math.PI)-Math.PI;
const V0=[3.55,-2.55], hV=-0.45, C0=[2.42,-2.4], hC=1.0;
const LOOKCOP=ang(Math.atan2(C0[0]-V0[0],C0[1]-V0[1])-hV);
const LOOKHOUSE=ang(Math.atan2(HX-V0[0],HZ-V0[1])-hV);
const LOOKMAN=ang(Math.atan2(2.62-V0[0],-3.05-V0[1])-hV);
const FB=T.FB, AGH=T.AGH, FREEZE=T.FREEZE, FBEND=Lt.c6-0.1;
const inFB=t=>t>=FB&&t<FBEND;
// ---------- screens (face coords x -148..148, y -100..90) ----------
function icing(c,t){ c.save(); c.shadowBlur=0; c.fillStyle='#ffffff';
  c.beginPath(); c.moveTo(-148,-100); c.lineTo(-30,-100); c.quadraticCurveTo(-34,-84,-48,-82);
  for(const [x,l] of [[-60,22],[-82,34],[-104,16],[-126,28]]){ c.lineTo(x+6,-80); c.lineTo(x+6,-80+l); c.arc(x,-80+l,6,0,Math.PI); c.lineTo(x-6,-80); }
  c.lineTo(-148,-78); c.closePath(); c.fill();
  c.fillStyle='rgba(255,255,255,0.9)'; c.beginPath(); c.ellipse(112,62,22,12,-0.4,0,7); c.fill();
  // gumdrop stuck on the cheek
  c.fillStyle='#2fe060'; c.beginPath(); c.arc(118,36,15,Math.PI,0); c.lineTo(133,46); c.lineTo(103,46); c.closePath(); c.fill(); c.strokeStyle='#0d0d10'; c.lineWidth=3; c.stroke();
  c.fillStyle='rgba(255,255,255,0.85)'; for(const [x,y] of [[112,32],[122,28],[118,40],[127,38]]){ c.fillRect(x,y,2.5,2.5); }
  c.restore(); }
function vFace(st){ return (c,t)=>{ drawFace(c,'vil',st.ex,st.m,t,st.blink,(st.eyePop||0)>0.04,st.crumbs); icing(c,t); }; }
function neon(c,col,blur=14){ c.shadowColor=col; c.shadowBlur=blur; c.strokeStyle=col; c.fillStyle=col; }
function gagReno(c,t){ const k=t-T.gig; c.fillStyle='#1d4fa8'; c.fillRect(-148,-100,296,190);
  c.strokeStyle='rgba(255,255,255,0.18)'; c.lineWidth=1; for(let x=-148;x<148;x+=18){ c.beginPath(); c.moveTo(x,-100); c.lineTo(x,90); c.stroke(); } for(let y=-100;y<90;y+=18){ c.beginPath(); c.moveTo(-148,y); c.lineTo(148,y); c.stroke(); }
  c.strokeStyle='#fff'; c.lineWidth=4; c.lineJoin='round'; c.beginPath(); c.moveTo(-110,10); c.lineTo(-110,-30); c.lineTo(-72,-62); c.moveTo(-40,-38); c.lineTo(-34,-30); c.lineTo(-34,10); c.closePath(); c.stroke();
  c.setLineDash([6,6]); c.beginPath(); c.moveTo(-72,-62); c.lineTo(-40,-38); c.stroke(); c.setLineDash([]);
  c.fillStyle='#fff'; c.textAlign='center'; c.font='bold 24px Poppins'; c.fillText('OPEN-PLAN',58,-48); c.font='bold 18px Poppins'; c.fillText('RENOVATION',58,-20);
  const p=Math.min(1,k/0.35); c.strokeRect(10,-6,96,20); c.fillStyle='#5fe07a'; c.fillRect(13,-3,90*p,14);
  c.fillStyle='#ffd21a'; c.font='bold 30px Poppins'; const s=1+0.3*Math.exp(-Math.max(0,k-0.35)*10); c.save(); c.translate(58,52); c.scale(s,s); c.fillText(p<1?Math.floor(p*100)+'%':'100%',0,0); c.restore();
  if(k>0.35){ c.strokeStyle='#5fe07a'; c.lineWidth=7; c.lineCap='round'; c.beginPath(); c.moveTo(-104,52); c.lineTo(-88,68); c.lineTo(-56,32); c.stroke(); } }
function gagWinter(c,t,st){ const k=t-T.snow; c.fillStyle='#163a63'; c.fillRect(-148,-100,296,190);
  drawFace(c,'vil',st.ex,st.m,t,st.blink,false,false); icing(c,t);
  c.fillStyle='#fff'; for(let i=0;i<34;i++){ const x=-148+((i*67)%296), y=-100+(((i*41)+k*(60+i%4*25))%190); c.beginPath(); c.arc(x,y,2+(i%3),0,7); c.fill(); }
  const a=Math.min(1,k/0.12); c.fillStyle=`rgba(255,255,255,${0.92*a})`; c.fillRect(-148,62,296,28); c.fillStyle='#163a63'; c.textAlign='center'; c.font='bold 17px Poppins'; c.fillText('WINTER THEME INSTALLED',0,82); }
function gagScan(c,t){ const k=t-T.inside; c.fillStyle='#202024'; c.fillRect(-148,-100,296,190);
  const s=Math.max(0.05,spring(t,T.inside,0.2,1,30,0.4)); c.save(); c.scale(s,s);
  c.fillStyle='#f2f2f2'; c.fillRect(-134,-84,268,160); c.fillStyle='#d83a3a'; c.fillRect(-134,-84,268,30);
  c.fillStyle='#fff'; c.textAlign='left'; c.font='bold 17px Poppins'; c.fillText('VIRUS SCAN',-122,-63); c.fillText('X',112,-63);
  c.fillStyle='#222'; c.font='bold 19px Poppins'; c.fillText('Viruses found: 0',-120,-24);
  if(k>0.35){ c.fillStyle='#c97a2a'; c.font='bold 19px Poppins'; c.fillText('Gingerbread found: 1',-120,6); }
  if(k>0.7){ c.fillStyle='#d83a3a'; c.font='bold 21px Poppins'; c.fillText('LOCATION: STOMACH',-120,40); }
  c.restore(); }
function gagGlitch(c,t){ drawFace(c,'vil','glitch',0,t,false,false,false); const k=t-AGH;
  if(Math.floor(t*14)%2===0){ c.fillStyle='rgba(255,40,40,0.9)'; c.fillRect(-148,-22,296,44); c.fillStyle='#fff'; c.textAlign='center'; c.font='bold 22px Poppins'; c.fillText('ALIBI.EXE CRASHED',0,8); } }
// ---------- villain ----------
function V_state(t){
  const st={x:V0[0],z:V0[1],moving:false,gait:'walk',phase:0,heading:hV,m:ampOf('vil',t),fan:1,fx:{},blink:(Math.floor(t*30)%95)<3,ex:'smug'};
  const EX=[[0,'chew'],[T.freeze1,'shock'],[Lt.v1,'panic'],[Lt.c2,'sus'],[Lt.v2,'smug'],[Lt.c3,'sus'],[Lt.v3,'sus'],[T.sky,'panic'],[Lt.c4,'sus'],[Lt.v4,'smug'],
    [Lt.v5,'panic'],[Lt.c5,'chew'],[Lt.v6,'chew'],[T.man,'sus'],[T.man+0.85,'shock'],[AGH,'glitch'],[Lt.v8,'shock'],[FBEND,'shock']];
  for(const [a,e] of EX) if(t>=a) st.ex=e;
  st.crumbs=(t<T.freeze1)||(t>=Lt.c5&&t<T.man);
  // listening to the cop
  if((t>=Lt.c2&&t<Lt.v2)||(t>=Lt.c3&&t<Lt.v3)||(t>=Lt.c4&&t<Lt.v4)||(t>=Lt.c5&&t<Lt.v6)) st.headYaw=LOOKCOP*0.5;
  // A: hook - chewing the roof slab, freezes at DROP
  if(t<T.drop){ st.arms={R:[-1.75,0.32,-1.55],L:[-0.2,0.15,-0.4]}; st.headPitch=-0.05;
    if(t<T.freeze1) st.headPitch=0.05*Math.sin(t*22);
    else { st.eyePop=spring(t,T.freeze1,0,0.9,34,0.3)*(t<T.freeze1+0.7?1:0); st.excl=spring(t,T.freeze1+0.03,0,1,30,0.35); st.hop=arc(t,T.freeze1,0.25,0.08); st.squash=1+pulse(t,T.freeze1+0.25,0.12); st.fan=8; st.fx.sweat=[T.freeze1+0.3,T.drop+1]; } }
  else if(t<Lt.v1){ st.arms={R:[springs([[T.drop,-1.75],[T.drop+0.02,-0.25]],t,24),0.3,-0.4]}; st.fx.sweat=[T.drop,Lt.v1+2]; st.fan=8; }
  if(t>=Lt.v1&&t<Lt.c2){ st.armStyle='panic'; st.fx.sweat=[Lt.v1,Lt.c2]; st.fan=14; st.hop=0.02*Math.abs(Math.sin(t*26)); st.headRoll=0.08*Math.sin(t*20); }
  if(t>=Lt.v2&&t<T.open){ st.headYaw=t<T.reno?0.1*Math.sin(t*2):LOOKHOUSE*0.22; if(t>=T.reno){ const q=Math.min(1,spring(t,T.reno,0,1,24,0.4)); st.arms={L:[-0.5*q,1.25*q+0.1,-0.25],R:[-0.5*q,1.25*q+0.1,-0.25]}; st.lean=-0.05; } st.headRoll=0.08; }
  if(t>=T.gig&&t<Lt.c3){ st.screen=(c,tt)=>gagReno(c,tt); st.hop=0.025*Math.abs(Math.sin(t*22)); st.headRoll=0.1; st.arms={L:[-0.4,1.1,-0.3],R:[-0.4,1.1,-0.3]}; }
  if(t>=Lt.v3&&t<T.sky){ st.lean=0.18; st.arms={L:[-1.9,0.55,-1.7],R:[-0.1,0.1,-0.3]}; st.headYaw=-0.12; st.headRoll=-0.1; }
  if(t>=T.sky&&t<Lt.c4){ st.armStyle='panic'; st.hop=arc(t,T.sky,0.35,0.16); st.headScale=spring(t,T.sky,1.35,1,22,0.25); st.squash=1+pulse(t,T.sky+0.35,0.15); st.fan=22; st.fx.smoke=[T.sky,Lt.c4]; st.headRoll=0.1*Math.sin(t*35); }
  if(t>=Lt.v4&&t<Lt.v5){ st.armStyle='cross'; st.headRoll=0.12; st.headYaw=0.15*Math.sin(t*1.5); if(t>=T.snow) st.screen=(c,tt)=>gagWinter(c,tt,st); }
  if(t>=Lt.v5&&t<Lt.c5){ st.armStyle='panic'; st.fx.sweat=[Lt.v5,Lt.c5]; st.fan=16; st.hop=0.03*Math.abs(Math.sin(t*20)); st.heading=hV+0.15*Math.sin(t*9); }
  if(t>=T.inside&&t<Lt.c5+0.5) st.screen=(c,tt)=>gagScan(c,tt);
  if(t>=Lt.v6&&t<T.man){ st.fx.sweat=[Lt.v6,T.man]; st.headPitch=0.06; st.headRoll=0.05*Math.sin(t*9); st.fan=6; }
  if(t>=T.man&&t<AGH){ st.headYaw=springs([[T.man+0.3,0],[T.man+0.35,LOOKMAN*0.6]],t,30,0.35); if(t>=T.man+0.85){ st.eyePop=spring(t,T.man+0.85,0,0.8,34,0.3); st.neck=spring(t,T.man+0.85,0,0.12,30,0.3); st.fx.sweat=[T.man+0.85,AGH]; } }
  if(t>=AGH&&t<Lt.v8){ st.screen=(c,tt)=>gagGlitch(c,tt); st.hop=0.05*Math.abs(Math.sin(t*40)); st.fx.smoke=[AGH,AGH+1.8]; st.fan=25; st.headRoll=0.14*Math.sin(t*45); }
  if(t>=Lt.v8&&t<FB){ st.heading=springs([[Lt.v8,hV],[Lt.v8+0.15,ang(Math.atan2(HX-V0[0],HZ-V0[1]))]],t,20,0.45); st.lean=keys([[Lt.v8,0],[Lt.v8+0.5,0.32]],t); st.headPitch=0.25;
    st.z=V0[1]-0.05; st.x=V0[0]-0.08;
    if(t>=T.back){ st.eyePop=spring(t,T.back,0,1,34,0.28); st.neck=spring(t,T.back,0,0.14,30,0.3); st.excl=spring(t,T.back+0.03,0,1,30,0.35); st.arms={R:[-1.3,0.1,-0.05]}; } st.fx.sweat=[Lt.v8,FB]; }
  if(t>=FBEND){ st.headYaw=LOOKCOP*0.6; st.eyePop=0.55+0.05*Math.sin(t*20); st.fx.sweat=[FBEND,99]; st.fan=10; st.armStyle='panic'; }
  if(!st.screen) st.screen=vFace(st);
  return st;
}
// ---------- cop ----------
function C_state(t,vs){
  const st={x:C0[0],z:C0[1],moving:false,gait:'walk',phase:0,heading:hC,m:ampOf('cop',t),fx:{},ex:'deadpan',blink:(Math.floor(t*30+40)%110)<3};
  const a=ang(Math.atan2(vs.x-st.x,vs.z-st.z)-st.heading); st.headYaw=0.6*Math.max(-1.1,Math.min(1.1,a));
  if(t<Lt.v1){ st.ex='angry'; st.arms={R:[-1.45,0.15,-0.08]}; st.lean=0.1; st.hop=arc(t,Lt.c1,0.2,0.05); st.fx.smoke=[0.4,1.6]; }
  if(t>=Lt.c2&&t<Lt.c3){ st.armStyle='cross'; }
  if(t>=Lt.c3&&t<Lt.v3+0.6){ st.ex='raise'; st.arms={R:[-1.25,0.0,-0.1]}; }
  if(t>=Lt.c4&&t<Lt.v4+0.3){ st.ex='raise'; st.armStyle='cross'; }
  if(t>=Lt.c5&&t<Lt.v6){ st.headPitch=keys([[Lt.c5,0],[Lt.c5+0.3,-0.15],[Lt.c5+0.8,0.05]],t); st.armStyle='cross'; }
  if(t>=T.man&&t<AGH){ const m=ang(Math.atan2(2.62-C0[0],-3.05-C0[1])-hC); st.headYaw=springs([[T.man+0.3,st.headYaw],[T.man+0.4,m*0.7]],t,30,0.4); st.headPitch=0.25; }
  if(inFB(t)){ const k=t-FB; st.x=HX+0.02; st.z=-3.9; st.heading=0; st.ex='sus'; st.m=0;
    st.headYaw=k<0.75?0.55*Math.sin(k*9):0; st.headPitch=0.1;
    const b=T.bite2-FB; st.lean=keys([[0,0.05],[b-0.12,0.05],[b,0.3],[b+0.25,0.3],[b+0.45,0.05]],k); st.headPitch=0.1+keys([[0,0],[b-0.12,0],[b,0.4],[b+0.25,0.4],[b+0.45,0]],k);
    st.arms={L:[-0.6,0.5,-1.2],R:[-0.6,0.5,-1.2]};
    if(k>b+0.05){ st.ex='chew'; st.crumbs=true; st.headYaw=k>b+0.5?0.5*Math.sin((k-b)*8):0; } }
  if(t>=FBEND){ st.ex='chew'; st.crumbs=true; st.armStyle='cross'; st.headYaw=0.15; }
  return st;
}
// ---------- cameras ----------
const lerp3=(a,b,k)=>a.map((v,i)=>v+(b[i]-v)*k);
const hh=(t,a)=>[a*(Math.sin(t*1.9)+0.5*Math.sin(t*4.3+1)), a*(Math.sin(t*2.3+2)+0.5*Math.sin(t*5.1)), a*Math.sin(t*1.6+4)];
const around=(p,a,d,y)=>[p[0]+Math.sin(a)*d,y,p[1]+Math.cos(a)*d];
const WHIPS=[T.open,T.man];
function camAt(t,vs,cs){
  let pos,tg,fov=50,roll=0,hand=0.005; const vh=[vs.x,1.27+(vs.hop||0),vs.z], ch=[C0[0],1.28,C0[1]];
  const seg=(a,b)=>sm((t-a)/(b-a));
  if(t<T.drop-0.45){ const k=seg(0,T.drop-0.45); pos=around(V0,hV+0.3,1.55-0.15*k,1.33); tg=[vh[0]-0.05,vh[1]-0.04,vh[2]]; fov=50-11*Math.min(1,spring(t,T.freeze1,0,1,32,0.4)); hand=0.008; }
  else if(t<Lt.v1){ const k=seg(T.drop-0.45,Lt.v1); pos=lerp3([3.0,1.55,-0.12],[2.98,1.5,-0.35],k); tg=[2.98,1.02,-2.75]; fov=60; }
  else if(t<Lt.c2){ pos=around(V0,hV+0.15,1.35,1.75); tg=vh; roll=0.12; hand=0.012; fov=52; }
  else if(t<Lt.v2){ const k=seg(Lt.c2,Lt.v2); pos=around(C0,hC-0.4,1.45-0.15*k,1.32); tg=ch; }
  else if(t<T.open){ const k=seg(Lt.v2,T.open); pos=around(V0,hV+0.5,1.85-0.3*k,1.4); tg=[3.42,1.12,-2.92]; fov=54; }
  else if(t<T.gig){ const k=seg(T.open,T.gig); pos=lerp3([HX-0.42,TOP+0.95,HZ+0.62],[HX-0.36,TOP+0.82,HZ+0.52],k); tg=[HX,TOP+0.1,HZ-0.02]; fov=50; hand=0.003; }
  else if(t<Lt.c3){ pos=around(V0,hV+0.2,1.1,1.3); tg=vh; fov=48; }
  else if(t<Lt.v3){ const k=seg(Lt.c3,Lt.v3); pos=lerp3([HX+0.08,TOP+0.66,HZ+0.85],[HX+0.06,TOP+0.58,HZ+0.7],k); tg=[HX+0.1,TOP+0.28,HZ-0.04]; fov=46; hand=0.003; }
  else if(t<T.sky){ const k=seg(Lt.v3,T.sky); pos=around(V0,hV+0.1,1.25-0.15*k,1.28); tg=vh; fov=46; hand=0.002; }
  else if(t<Lt.c4){ pos=around(V0,hV+0.3,1.35,0.55); tg=[V0[0],1.32,V0[1]]; fov=64; roll=-0.15; hand=0.01; }
  else if(t<Lt.v4){ const k=seg(Lt.c4,Lt.v4); pos=around(C0,hC-0.3,1.4-0.1*k,1.2); tg=ch; }
  else if(t<Lt.v5){ const k=seg(Lt.v4,Lt.v5); pos=around(V0,hV+0.38-0.3*k,1.15,1.3); tg=vh; fov=48; }
  else if(t<Lt.c5){ pos=around(V0,hV+0.3,1.5,1.85); tg=vh; roll=0.15; hand=0.012; fov=52; }
  else if(t<Lt.v6){ const k=seg(Lt.c5,Lt.v6); pos=around(C0,hC-0.5,1.45-0.12*k,1.3); tg=ch; }
  else if(t<T.man){ const k=seg(Lt.v6,T.man); pos=around(V0,hV+0.15,1.3-0.15*k,1.27); tg=vh; fov=48; hand=0.002; }
  else if(t<T.man+0.75){ pos=[2.74,TOP+0.13,-2.68]; tg=[2.62,TOP+0.1,-3.05]; fov=48; hand=0.002; }
  else if(t<AGH){ const k=seg(T.man+0.75,AGH); pos=lerp3([2.18,TOP+0.16,-3.42],[2.24,TOP+0.17,-3.38],k); tg=[3.2,1.12,-2.72]; fov=50-8*Math.min(1,spring(t,T.man+0.85,0,1,30,0.4)); hand=0.002; }
  else if(t<Lt.v8){ pos=[4.35,1.45,-1.35]; tg=[3.5,1.08,-2.6]; fov=54; }
  else if(t<FB){ const k=seg(Lt.v8,T.back); pos=lerp3([HX+0.3,TOP+0.6,HZ-1.3],[HX+0.12,TOP+0.38,HZ-0.8],k); tg=[HX+0.06,TOP+0.22,HZ]; fov=54-16*Math.min(1,spring(t,T.back,0,1,30,0.4)); }
  else if(t<FBEND){ const k=seg(FB,FBEND); pos=lerp3([HX+0.45,TOP+0.75,HZ+1.45],[HX+0.4,TOP+0.7,HZ+1.3],k); tg=[HX,1.12,-3.7]; fov=55; hand=0.003; }
  else { const k=seg(FBEND,FREEZE); pos=lerp3([2.75,1.45,-0.25],[2.78,1.42,-0.55],k); tg=[2.95,1.08,-2.6]; fov=58; }
  const n=hh(t,hand); pos=[pos[0]+n[0],pos[1]+n[1],pos[2]+n[2]];
  for(const [t0,a] of [[Lt.c1+0.3,0.03],[T.drop,0.02],[T.sky,0.05],[AGH,0.05],[T.bite2,0.03]]){ const k=t-t0; if(k>0&&k<0.45){ const s=a*(1-k/0.45); pos=[pos[0]+s*Math.sin(t*90),pos[1]+s*Math.cos(t*77),pos[2]]; } }
  let yaw=0; for(const tc of WHIPS){ if(t>=tc-0.1&&t<tc) yaw=0.9*((t-(tc-0.1))/0.1)**2; if(t>=tc&&t<tc+0.1) yaw=-0.9*(1-(t-tc)/0.1)**2; }
  if(yaw){ const dx=tg[0]-pos[0],dz=tg[2]-pos[2]; tg=[pos[0]+dx*Math.cos(yaw)+dz*Math.sin(yaw),tg[1],pos[2]-dx*Math.sin(yaw)+dz*Math.cos(yaw)]; }
  return {pos,tg,fov,roll};
}
// ===== PC-Heads FRAMING GUARD v2 (Dec 16 2026) — call on EVERY camera: c=frameGuard(camAt(...),[headV,headC,...]) =====
// 1) single shots: whole monitor head + cap + chest in frame (head ~50% of frame width), head centre at ~42% from top
//    (under the top captions, above the Shorts UI); 2) wide/two-shots: nobody half-cut at the frame edge; 3) max dutch 0.06.
const FRAME={minVis:1.8, headUp:0.08, maxRoll:0.06, edge:0.62, room:[0.35,5.65,-5.65,-0.25], aspect:720/1280};
function frameGuard(c,heads){
  const d3=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2]), nrm=v=>{const l=Math.hypot(...v); return v.map(x=>x/l);};
  const clampRoom=p=>{const [x0,x1,z0,z1]=FRAME.room; return [Math.max(x0,Math.min(x1,p[0])),p[1],Math.max(z0,Math.min(z1,p[2]))];};
  c.roll=Math.max(-FRAME.maxRoll,Math.min(FRAME.maxRoll,c.roll||0));
  let h=null,best=0.35; for(const p of heads){ const d=d3(c.tg,p); if(d<best){best=d;h=p;} }
  if(h){ const dir=nrm(c.pos.map((v,i)=>v-h[i])); const need=FRAME.minVis/(2*Math.tan(c.fov*Math.PI/360)); let d=d3(c.pos,h);
    if(d<need){ const p=clampRoom(h.map((v,i)=>v+dir[i]*need)); d=d3(p,h); c.pos=p;
      const vis=2*d*Math.tan(c.fov*Math.PI/360); if(vis<FRAME.minVis) c.fov=Math.min(72,2*Math.atan(FRAME.minVis/(2*d))*180/Math.PI); }
    const vis=2*d*Math.tan(c.fov*Math.PI/360); c.tg=[h[0],h[1]-FRAME.headUp*vis,h[2]]; }
  // edge check for everyone in shot: pull back along the view line until no head is half outside the frame
  for(let it=0;it<20;it++){ const f=nrm(c.tg.map((v,i)=>v-c.pos[i])), r=nrm([-f[2],0,f[0]]), tan=Math.tan(c.fov*Math.PI/360);
    let bad=false; for(const p of heads){ const v=p.map((x,i)=>x-c.pos[i]); const z=v[0]*f[0]+v[1]*f[1]+v[2]*f[2]; if(z<0.2) continue;
      const x=Math.abs((v[0]*r[0]+v[2]*r[2])/(z*tan*FRAME.aspect)); if(x>FRAME.edge&&x<1.5) bad=true; }
    if(!bad) break;
    if(it===6){ const vis=heads.filter(p=>{const v=p.map((x,i)=>x-c.pos[i]); return v[0]*f[0]+v[1]*f[1]+v[2]*f[2]>0.2;});   // re-centre the group
      if(vis.length>1){ const m=[0,1,2].map(i=>vis.reduce((s,p)=>s+p[i],0)/vis.length); c.tg=[m[0],c.tg[1],m[2]]; continue; } }
    const u=c.pos.map((v,i)=>v-f[i]*0.08), q=clampRoom(u);
    if(Math.abs(q[0]-u[0])+Math.abs(q[2]-u[2])>1e-6) c.fov=Math.min(76,c.fov+2); else c.pos=q; }   // wall behind the camera -> widen instead
  return c;
}
// ---------- frame ----------
const SLAB_LAND=[3.38,TOP+0.012,-3.0];
let relPos=null;
window.frame=(t)=>{
  const tt=Math.min(t,FREEZE);
  const vs=V_state(tt), cs=C_state(tt,vs);
  pose(V,vs,tt); pose(C,cs,tt);
  const fb=inFB(tt);
  V.root.visible=!fb;
  scene.updateMatrixWorld(true);
  // house state: FB = before the bites
  backOK.visible=fb&&tt<T.bite2; backBit.visible=!backOK.visible; if(house.userData.backIce) house.userData.backIce.visible=backOK.visible;
  roofLonHouse.visible=fb; roofR.userData.chim.scale.y=fb?1.8:1; roofR.userData.chim.position.y=fb?0.055:0.035; roofR.userData.snow.position.y=fb?0.11:0.065;
  crumbs.forEach(c=>c.visible=!fb);
  // the slab: in the villain's right hand, then dropped onto the island
  slab.visible=!fb;
  if(tt<T.drop){ const h=V.arms[1].hand.getWorldPosition(new THREE.Vector3()); slab.position.copy(h).add(new THREE.Vector3(-0.02,0.12,0.07)); slab.rotation.set(0.15,hV-0.4,0.25); relPos=slab.position.clone(); }
  else { const k=tt-T.drop; const p0=relPos||new THREE.Vector3(3.6,1.25,-2.6); const q=Math.min(1,k/0.32);
    const y=Math.max(SLAB_LAND[1], p0.y-4.9*k*k*1.4); slab.position.set(p0.x+(SLAB_LAND[0]-p0.x)*q, y + (y<=SLAB_LAND[1]+0.001?Math.abs(0.03*Math.sin((k-0.32)*16)*Math.exp(-(k-0.32)*6)):0), p0.z+(SLAB_LAND[2]-p0.z)*q);
    slab.rotation.set(0.15+(-Math.PI/2-0.15)*q,hV-0.4+0.6*q,0.25*(1-q)); }
  // gingerbread man: turns + points at the villain
  if(tt>=T.man&&tt<AGH+0.6){ const k=tt-T.man; gmBody.rotation.y=keys([[0,0],[0.3,0],[0.75,-0.37]],k); gmArmR.rotation.z=springs([[0,-0.6],[0.8,0.15]],k,24,0.35); GM.position.y=TOP+arc(tt,T.man+0.8,0.18,0.02); }
  else if(tt>=AGH+0.6){ gmBody.rotation.y=-0.37; gmArmR.rotation.z=0.15; GM.position.y=TOP; }
  else { gmBody.rotation.y=0; gmArmR.rotation.z=-0.6; GM.position.y=TOP; }
  // twinkle string lights
  LBULB.forEach((g,i)=>g.material.opacity=0.6+0.4*Math.sin(tt*3+i));
  const c=frameGuard(camAt(tt,vs,cs),[[vs.x,1.27+(vs.hop||0),vs.z],[cs.x,1.28,cs.z]]); cam.fov=c.fov; cam.position.set(...c.pos); cam.up.set(0,1,0); cam.lookAt(...c.tg); cam.rotateZ(c.roll); cam.updateProjectionMatrix();
  R.render(scene,cam); return R.domElement.toDataURL('image/png');
};
window.READY=true;
</script></body></html>
