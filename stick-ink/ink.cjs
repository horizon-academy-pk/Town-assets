// ink2d engine: flat cartoon stick figures (ibumbatoons-like clarity) on layered 2.5D sets.
// Canvas 720x1280 logical. World units = px at depth z=1000 (character plane).
const {createCanvas,Path2D,loadImage}=require('@napi-rs/canvas')
const {sin,cos,PI,abs,sqrt,min,max,atan2,hypot}=Math
const INK='#141018', WHITE='#ffffff'
const clamp=(x,a=0,b=1)=>max(a,min(b,x)), mix=(a,b,t)=>a+(b-a)*t
const ease=(a,b,t)=>{let u=clamp((t-a)/(b-a));return u*u*(3-2*u)}
const out=(a,b,t)=>{let u=clamp((t-a)/(b-a));return 1-(1-u)*(1-u)}
const back=(a,b,t)=>{let u=clamp((t-a)/(b-a)),s=1.9;return 1+(s+1)*(u-1)**3+s*(u-1)**2}   // overshoot pop
let seed=7;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647
// one cast for every video: skin, shirt, extra
const CAST={
 zaid:{skin:'#d4561a',shirt:'#7d2fc4',pants:null},          // orange ball head, purple tee (hero)
 bilal:{skin:'#b86a35',shirt:'#14a99c',beard:true},
 ali:{skin:'#c97a45',shirt:'#e23b2e',glasses:true},
 sana:{skin:'#d08a55',shirt:'#ffc21a',hair:'pony'},
 hina:{skin:'#a8642f',shirt:'#2f7fe0',hair:'bob'},
}
function stage(c){
 const g=c.getContext('2d');g.lineCap=g.lineJoin='round'
 const P=d=>new Path2D(d)
 function fillStroke(p,fill,w=0,col=INK){if(fill){g.fillStyle=fill;g.fill(p)}if(w){g.lineWidth=w;g.strokeStyle=col;g.stroke(p)}}
 const path=(d,...a)=>fillStroke(P(d),...a)
 const line=(d,w=5,col=INK)=>fillStroke(P(d),null,w,col)
 function oval(x,y,rx,ry,fill,w=0,col=INK,rot=0){let p=new Path2D();p.ellipse(x,y,rx,ry,rot,0,2*PI);fillStroke(p,fill,w,col);return p}
 function rect(x,y,w,h,fill,lw=0,r=0){let p=new Path2D();p.roundRect(x,y,w,h,r);fillStroke(p,fill,lw);return p}
 function group(x,y,k,a,fn,ky=k){g.save();g.translate(x,y);g.rotate(a);g.scale(k,ky);fn();g.restore()}
 function poly(pts,fill,w=0){let p=new Path2D();pts.forEach(([x,y],i)=>i?p.lineTo(x,y):p.moveTo(x,y));p.closePath();fillStroke(p,fill,w)}
 // ---------------------------------------------------------------- camera (2.5D)
 // cam: {x,y,z,f}. A layer/card at depth z draws with scale f/(z-cam.z) about screen centre.
 let cam={x:0,y:0,z:0,f:1000}
 function setCam(c){cam={f:1000,...c}}
 function look(x,y,z,zoom){ // camera that centres world point (x,y) on plane z with that plane scaled by zoom
  let cz=z-z/zoom;return {x:x*z/1000,y:y*z/1000,z:cz}}
 function at(z,fn,{x=0,y=0,blur=0}={}){ // draw fn in world coords on plane z
  // designer coords: what a card looks like at default cam. Dolly scales near cards more; pan shifts near cards more (parallax)
  if(z-cam.z<60)return
  let k=z/(z-cam.z),p=1000/z;g.save();if(blur)g.filter=`blur(${blur}px)`;g.translate(360+k*(x-cam.x*p),640+k*(y-cam.y*p));g.scale(k,k);fn(k);g.restore()
 }
 function shake(amp,f,f0){if(f<f0||f>f0+18)return [0,0];let d=Math.exp(-(f-f0)*.25)*amp;return [d*sin(f*2.7),d*cos(f*3.3)]}
 // ---------------------------------------------------------------- character
 // origin = between feet on ground. Height ~ 300. face: {turn -1..1 (1=looking screen right), gx,gy pupils, lid 0..1,
 // blink, brow -1 (angry) .. 1 (surprised), mouth smile|smirk|flat|frown|o|gasp|grin|teeth, vein, eyes size mult, pupil size}
 // pose: {lean, bob, hl:[x,y], hr:[x,y] hand targets (local), fl:[x,y,lift], fr, headTilt, squash, cover:'paint'}
 function char(who,pose={},face={}){
  const C=typeof who=='string'?CAST[who]:who
  let {lean=0,bob=0,headTilt=0,squash=1,hl,hr,fl,fr,flipBody=1,headDy=0,props={}}=pose
  let sq=squash,hipY=-108*sq+bob,shY=-178*sq+bob,headY=-246*sq+bob+headDy
  let lx=sin(lean)*100
  const T=face.turn||0
  // legs
  let L=fl||[-16,0,0],R=fr||[16,0,0]
  for(let [f,s] of [[L,-1],[R,1]]){
   let hx=s*13+lx*.2,hy=hipY,fx=f[0],fy=f[1]-(f[2]||0)
   let kx=(hx+fx)/2+s*4+T*10*(f[2]||0)*3,ky=(hy+fy)/2-8*(f[2]||0)
   line(`M${hx} ${hy} Q${kx} ${ky} ${fx} ${fy-6}`,5.5)
   // shoe points to facing direction
   let dir=abs(T)>.3?Math.sign(T):s*.35
   group(fx+dir*6,fy-5,1,(f[2]||0)*-.35*dir,()=>oval(0,0,abs(T)>.3?17:13,7.5,INK))
  }
  // arms behind body if hand target is behind (z) -> keep simple: arms drawn after shirt
  // shirt (flat, slight A-shape, sleeves)
  group(lx,0,1,lean*.6,()=>{
   let w=36,b=hipY,t=shY
   path(`M${-w+2} ${t+6} Q${-w-6} ${(t+b)/2} ${-w-4} ${b} Q0 ${b+10} ${w+4} ${b} Q${w+6} ${(t+b)/2} ${w-2} ${t+6} Q0 ${t-8} ${-w+2} ${t+6}Z`,C.shirt,4.5)
   if(props.paintShirt)for(let i=0;i<props.paintShirt.length;i++){let [x,y,r]=props.paintShirt[i];oval(x,t+y,r,r*1.6,WHITE,3)}
  })
  // arms: shoulder -> hand, soft bend, round skin fist
  for(let [h,s] of [[hl||[-44,-112],-1],[hr||[44,-112],1]]){
   let sx=s*31+lx*.9,sy=shY+12
   let mx=(sx+h[0])/2+s*16,my=(sy+h[1])/2+10
   line(`M${sx} ${sy} Q${mx} ${my} ${h[0]} ${h[1]}`,5.5)
   oval(h[0],h[1],10.5,10.5,C.skin,4.5)
  }
  // head
  group(lx*1.3,headY,1,headTilt,()=>head(C,face))
 }
 function head(C,f){
  let {turn=0,gx=0,gy=0,lid=0,blink=0,brow=0,mouth='flat',vein=0,eye=1,pupil=1,cover=0,sweat=0,away=0}=f
  const R=66
  if(C.hair=='pony')oval(-turn*30+ (turn>0?-58:58)*(abs(turn)>.2?1:0),-30,18,30,'#2a1712',4.5)
  oval(0,0,R,R,C.skin,5.5)
  if(away){ // back of head: no face
   return
  }
  let fx=turn*34, fy=0
  if(C.hair=='bob')path(`M-68 8 Q-72 -70 0 -70 Q72 -70 68 8 Q40 -40 ${fx} -44 Q-40 -40 -68 8Z`,'#2a1712',4.5)
  if(C.hair=='pony')path(`M-64 -12 Q-58 -68 0 -68 Q58 -68 64 -12 Q30 -50 ${fx} -50 Q-30 -50 -64 -12Z`,'#2a1712',4.5)
  // eyes: big round whites touching, tiny dot pupils
  let er=27*eye,ec=[[-24+fx*.9,-8+fy],[24+fx*1.1,-10+fy]]
  if(abs(turn)>.55){let s=Math.sign(turn);ec=[[s*10+fx*.9,-8],[s*52+fx*.4,-10]]}
  ec.forEach(([x,y],i)=>{
   let r=er*(abs(turn)>.55&&i==(turn>0?1:0)?.78:1),ry=r*(1-blink*.96)
   if(blink>.92){line(`M${x-r} ${y} Q${x} ${y+7} ${x+r} ${y}`,4.5);return}
   let p=oval(x,y,r,ry,WHITE)
   g.save();g.clip(p)
   oval(x+gx*r*.55,y+gy*r*.55,3.6*pupil,3.6*pupil,INK)
   if(lid>0){let ly=y-ry+2*ry*lid;rect(x-r-3,y-ry-6,2*r+6,ly-(y-ry-6),C.skin);line(`M${x-r} ${ly} L${x+r} ${ly}`,4.5)}
   g.restore();oval(x,y,r,ry,null,4.5)
   // brows: lines; angry slant inward-down, surprised raised
   let s=i==0?-1:1,by=y-ry-12-max(brow,0)*14
   if(abs(brow)>.05||f.showBrow){let k=brow<0?-brow*15:0;line(`M${x+s*22} ${by-k*.2} Q${x} ${by+(brow>0?-6:0)} ${x-s*20} ${by+k}`,5)}
  })
  if(vein)group(36+fx*.4,-50,vein,0,()=>line('M-8 -8 Q0 4 -2 8 M8 -10 Q-2 -2 4 8 M-12 2 Q0 -6 12 -2',3.5))
  if(sweat)path(`M${60} ${-20+sweat*30} q8 12 0 18 q-8 -6 0 -18Z`,'#7fd3ff',3)
  // mouth
  let mx=fx*1.05,my=34
  const M={smile:`M${mx-20} ${my-4} Q${mx} ${my+12} ${mx+20} ${my-4}`,smirk:`M${mx-16} ${my+2} Q${mx+4} ${my+8} ${mx+20} ${my-6}`,
   flat:`M${mx-12} ${my+2} L${mx+12} ${my+2}`,frown:`M${mx-24} ${my+12} Q${mx} ${my-10} ${mx+24} ${my+12}`}
  if(M[mouth])line(M[mouth],4.5)
  else if(mouth=='o')oval(mx,my+4,7,9,INK)
  else if(mouth=='gasp'){oval(mx,my+6,14,17,INK);oval(mx,my+15,8,5,'#e0575a')}
  else if(mouth=='grin'){path(`M${mx-24} ${my-4} Q${mx} ${my+30} ${mx+24} ${my-4}Z`,WHITE,4.5)}
  else if(mouth=='teeth'){path(`M${mx-24} ${my} Q${mx} ${my-10} ${mx+24} ${my} Q${mx} ${my+18} ${mx-24} ${my}Z`,WHITE,4.5);line(`M${mx-22} ${my+2} L${mx+22} ${my+2}`,3)}
  if(C.beard)path(`M${mx-12} ${my+22} L${mx+12} ${my+22} L${mx} ${my+34}Z`,INK,3)
  if(C.glasses)ec.forEach(([x,y])=>oval(x,y,er+5,er+5,null,4))
 }
 return {g,P,path,line,oval,rect,group,poly,fillStroke,char,head,setCam,look,at,shake,get cam(){return cam}}
}
module.exports={createCanvas,loadImage,stage,clamp,mix,ease,out,back,rnd,INK,WHITE,CAST,sin,cos,PI,abs,min,max}
// ChatGPT / Gemini image as a layer card: world rect (ox,oy,w,h) in designer coords of its depth plane. Returns {c,ox,oy,w,h}
async function imageLayer(file,ox,oy,w,h,blurPx=0){
 const im=await loadImage(file),c=createCanvas(im.width,im.height),g=c.getContext('2d');if(blurPx)g.filter=`blur(${blurPx}px)`;g.drawImage(im,0,0);return {c,ox,oy,w,h}
}
module.exports.imageLayer=imageLayer
