// Fresh Paint - ink2d sample. Layered 2.5D yard, flat ink cast.
const {createCanvas,clamp,mix,ease,out,back,INK,WHITE,sin,cos,PI,abs,min,max}=require('./ink.cjs')
const FR=450
const GROUND=330
// ---------------------------------------------------------------- static layers (cached)
function cache(w,h,ox,oy,k,fn,stageFn){ // world rect [ox,oy,w,h] drawn at k px/unit
 const c=createCanvas(Math.ceil(w*k),Math.ceil(h*k)),S=stageFn(c);S.g.scale(k,k);S.g.translate(-ox,-oy);fn(S);return {c,ox,oy,w,h,k}
}
function blurred(L,px){const c=createCanvas(L.c.width,L.c.height),g=c.getContext('2d');g.filter=`blur(${px}px)`;g.drawImage(L.c,0,0);return {...L,c}}
function hatch(S,x,y,w,h,n,col='#00000022',len=14){for(let i=0;i<n;i++){let a=x+((i*97)%w),b=y+((i*61)%h);S.line(`M${a} ${b} l${len} ${-len*.35}`,2,col)}}
function cloud(S,x,y,k){S.group(x,y,k,0,()=>S.path('M-60 10 Q-70 -16 -40 -18 Q-34 -44 -4 -36 Q14 -58 38 -36 Q66 -38 62 -10 Q80 4 60 14 Z','#ffffff',4))}
function tree(S,x,y,k,c1='#58b947',c2='#3f9a38'){S.group(x,y,k,0,()=>{
 S.path('M-14 0 Q-10 -80 -18 -150 L18 -150 Q10 -80 16 0Z','#8a5a34',4.5)
 S.path('M-100 -150 Q-120 -220 -60 -250 Q-50 -320 20 -310 Q90 -330 100 -260 Q150 -230 120 -170 Q100 -120 30 -140 Q-20 -110 -60 -130 Q-110 -120 -100 -150Z',c1,4.5)
 for(let i=0;i<9;i++)S.line(`M${-70+i*20} ${-180-(i*37)%90} q8 -8 16 0`,3,c2)
})}
function buildLayers(stageFn){
 const L={}
 L.sky=cache(3000,1400,-1500,-1100,1,S=>{
  S.rect(-1500,-1100,3000,1400,S.g.createLinearGradient?(()=>{let gr=S.g.createLinearGradient(0,-1100,0,300);gr.addColorStop(0,'#3aa6f0');gr.addColorStop(1,'#a8e0ff');return gr})():'#6cc4ff')
  cloud(S,-500,-700,1.6);cloud(S,200,-820,1.2);cloud(S,700,-600,1.8);cloud(S,-150,-520,.9);cloud(S,-900,-560,1.3)
 },stageFn)
 L.hills=cache(2400,700,-1200,-300,1.4,S=>{
  S.path('M-1200 400 L-1200 120 Q-900 -60 -600 60 Q-300 -120 0 40 Q300 -90 600 50 Q900 -40 1200 80 L1200 400Z','#bfcf78',5)
  S.path('M-1200 400 L-1200 220 Q-800 120 -400 200 Q0 110 400 190 Q800 130 1200 210 L1200 400Z','#9cbf5c',5)
  for(let i=0;i<9;i++)tree(S,-1000+i*250,200-(i%3)*20,.45+(i%2)*.15,'#6fc257','#4f9e43')
  hatch(S,-1200,150,2400,220,60,'#5a7a3355')
 },stageFn)
 L.houses=cache(2000,600,-1000,-300,1.6,S=>{
  // neighbour house left, shed right
  S.path('M-760 260 L-760 20 L-560 -110 L-360 20 L-360 260Z','#f3d27a',5)
  S.path('M-800 30 L-560 -140 L-320 30 L-350 40 L-560 -100 L-770 40Z','#d9483b',5)
  S.rect(-700,80,90,90,'#8fd3ff',5,4);S.line('M-655 80 V170 M-700 125 H-610',4)
  S.rect(-520,110,80,150,'#3f8f5b',5,4);S.oval(-455,190,6,6,'#ffd23f',3)
  hatch(S,-760,30,400,220,30,'#b0903b55')
  S.path('M420 260 L420 40 L600 -40 L780 40 L780 260Z','#c79bd6',5)
  S.path('M400 50 L600 -60 L800 50Z','#5b5f9e',5)
  S.rect(540,120,110,140,'#7a4b33',5,3)
  tree(S,180,260,1.1)
 },stageFn)
 L.wall=cache(1700,370,-850,-30,2,S=>{ // garden wall at z=1100, top y=-10
  S.rect(-850,-10,1700,340,'#e8a067',5)
  for(let r=0;r<12;r++)for(let i=-30;i<30;i++){let x=i*60+(r%2)*30,y=2+r*30;S.rect(x,y,52,22,'#df9058',2.5,3)}
  S.rect(-860,-24,1720,22,'#c9764a',5,4)
 },stageFn)
 L.groundBack=cache(2400,200,-1200,300,1.5,S=>{S.rect(-1200,300,2400,200,'#8fc35a')},stageFn)
 L.ground=cache(2600,900,-1300,300,1.5,S=>{
  S.rect(-1300,310,2600,900,'#9fd062')
  S.path('M-1300 360 Q-600 330 0 345 Q600 360 1300 340 L1300 1200 L-1300 1200Z','#a9d86a')
  for(let i=0;i<60;i++){let x=-1250+(i*173)%2500,y=380+(i*97)%700;S.line(`M${x} ${y} l6 -14 M${x+8} ${y} l2 -16 M${x+14} ${y} l-4 -12`,2.5,'#5b8f36')}
  S.path('M-300 1200 Q-120 700 -60 420 L60 420 Q140 700 300 1200Z','#d9c48a',4) // dirt path
  hatch(S,-280,450,560,700,30,'#9b874a66')
 },stageFn)
 L.front=cache(700,700,-350,-350,2,S=>{ // foreground flower bush (z=700)
  S.path('M-300 350 Q-320 160 -180 120 Q-140 20 -40 60 Q40 -20 120 60 Q240 40 260 170 Q330 230 300 350Z','#3f9a45',5.5)
  for(let i=0;i<10;i++){let x=-220+i*50,y=120+(i*53)%140;S.oval(x,y,15,15,['#ff5d8f','#ffd23f','#ffffff'][i%3],4);S.oval(x,y,5,5,'#f28a1c')}
  for(let i=0;i<7;i++)S.line(`M${-200+i*60} ${250-(i*29)%60} q10 -12 20 0`,3,'#2c7a34')
 },stageFn)
 for(const k of Object.keys(L))L[k+'B']=blurred(L[k],k=='front'?14:9)
 return L
}
function drawLayer(S,l,z,dx=0,dy=0){
 S.at(z,()=>S.g.drawImage(l.c,l.ox+dx,l.oy+dy,l.w,l.h))
}
// ---------------------------------------------------------------- props
const FENCE_Z=985, RAIL=238
function fence(S,f,st){
 // low picket fence across x -340..340 in front of Zaid. boards painted left of st.edge (wet edge animates)
 S.rect(-360,RAIL+40,720,16,'#ffffff',4.5,3) // lower rail (white)
 for(let i=0;i<17;i++){
  let x=-336+i*42,w=34,painted=x+w<st.edge?1:x>st.edge?0:(st.edge-x)/w
  let col=painted>=1?'#ffffff':'#b77a45'
  S.path(`M${x} ${GROUND+8} L${x} ${RAIL-2} L${x+w/2} ${RAIL-24} L${x+w} ${RAIL-2} L${x+w} ${GROUND+8}Z`,col,4.5)
  if(painted>0&&painted<1){S.g.save();S.g.clip(S.P(`M${x} ${GROUND+8} L${x} ${RAIL-2} L${x+w/2} ${RAIL-24} L${x+w} ${RAIL-2} L${x+w} ${GROUND+8}Z`));S.rect(x,RAIL-30,w*painted,200,'#ffffff');S.g.restore()
   S.path(`M${x} ${GROUND+8} L${x} ${RAIL-2} L${x+w/2} ${RAIL-24} L${x+w} ${RAIL-2} L${x+w} ${GROUND+8}Z`,null,4.5)}
  if(painted<1)S.line(`M${x+9} ${RAIL+30} l0 30 M${x+23} ${RAIL+50} l0 22`,2,'#8a5430')
 }
 S.rect(-360,RAIL,720,18,'#ffffff',4.5,3) // top rail (painted white, the cat walks here)
 for(const [px,py] of st.prints)paw(S,px,RAIL+4+py,.9,'#6d6f7c')
}
function paw(S,x,y,k=1,col='#6d6f7c'){S.group(x,y,k,0,()=>{S.oval(0,3,5,4,col);for(let i=-1;i<=1;i++)S.oval(i*5,-3-abs(i)*-1,2.2,2.2,col)})}
function roller(S,hx,hy,a=0,wet=1){ // held at hand (hx,hy); roller head offset along angle a
 S.group(hx,hy,1,a,()=>{S.line('M0 0 L0 -34 L22 -40 L22 -54',4.5);S.rect(-6,-72,56,20,wet?'#ffffff':'#ddd',4.5,9);S.rect(-4,-4,8,24,'#e23b2e',4,3)})
}
function bucket(S,x,y,a=0,full=1){S.group(x,y,1,a,()=>{S.path('M-30 -46 L30 -46 L24 0 L-24 0Z','#d8dde6',4.5);if(full)S.oval(0,-46,30,8,'#ffffff',4.5);else S.oval(0,-46,30,8,'#8d93a0',4.5);S.line('M-30 -44 Q0 -84 30 -44',3.5);S.rect(-24,-30,48,12,'#2f7fe0',0)})}
// cat: origin at feet, faces left when dir=-1
function cat(S,{x,y,dir=-1,walk=0,sit=0,lid=.5,gx=0,lick=0,tail=0,paint=1,jump=0,blink=0,smile=1}){
 S.group(x,y,1,0,()=>S.group(0,0,-dir,0,()=>{ // drawn facing right (+x), mirrored for left
  const grey='#8f95a3',belly='#c9ccd6',pawc=paint?'#ffffff':grey
  // tail
  S.line(`M-34 ${-26+sit*8} Q-70 ${-50-sit*10} ${-58+12*sin(tail)} ${-92+6*cos(tail)}`,12,INK);S.line(`M-34 ${-26+sit*8} Q-70 ${-50-sit*10} ${-58+12*sin(tail)} ${-92+6*cos(tail)}`,6,grey)
  if(!sit){
   for(const [lx,ph] of [[-22,0],[-12,PI],[14,PI],[24,0]]){let s=sin(walk+ph),lift=max(0,s)*6;S.line(`M${lx} -18 L${lx+s*6} ${-2-lift}`,6);S.oval(lx+s*6+2,-2-lift,5.5,4,pawc,3)}
   S.oval(0,-30,40,20,grey,4.5);S.path('M-20 -22 Q0 -12 22 -22 Q0 -18 -20 -22Z',belly)
  }else{
   S.path('M-26 0 Q-34 -40 -6 -62 Q20 -72 26 -40 Q30 -10 24 0Z',grey,4.5);S.path('M-6 -8 Q0 -40 12 -44 Q20 -24 16 -8Z',belly)
   S.oval(-12,-2,8,5,pawc,3.5)
   if(!lick)S.oval(14,-2,8,5,pawc,3.5)
  }
  // head
  let hx=sit?8:36,hy=sit?-78:-50
  if(lick){let a=sin(lick*PI*4)*.15;S.line(`M14 -30 Q30 -46 ${hx+6} ${hy+22}`,7);S.oval(hx+6,hy+22+sin(lick*PI*6)*2,7,5.5,pawc,3.5)}
  S.group(hx,hy,1,0,()=>{
   S.path('M-22 -10 L-18 -36 L-4 -22Z',grey,4);S.path('M8 -22 L20 -36 L24 -8Z',grey,4)
   S.oval(0,0,26,22,grey,4.5)
   for(const ex of [-8,10]){let r=8.5,p=S.oval(ex,-4,r,r*(1-blink*.95),'#fffbe0');S.g.save();S.g.clip(p);S.oval(ex+2+gx*3,-4,2.6,4.2,INK);if(lid>0)S.rect(ex-10,-14,20,10*lid*1.6,grey);S.g.restore();S.oval(ex,-4,r,r*(1-blink*.95),null,3.5);if(lid>0&&blink<.9)S.line(`M${ex-8} ${-12.5+lid*8} L${ex+8} ${-12.5+lid*8}`,3.5)}
   S.path('M1 7 L6 7 L3.5 10Z','#ff8fa6',2)
   if(smile)S.line('M-4 13 Q0 17 3.5 12 Q7 17 11 13',2.6);else S.line('M-2 14 L9 14',2.6)
   S.line('M18 8 l14 -3 M18 12 l14 3 M-14 8 l-12 -3 M-14 12 l-12 3',1.8)
  })
 },1))
}
// ---------------------------------------------------------------- episode
const ZX=-60, ZZ=1030          // Zaid behind the fence
const prints=[];for(let i=0;i<12;i++)prints.push([270-i*26,i%2?-1:2])
function catState(f){
 if(f<96)return null
 if(f<112){let u=ease(96,112,f);return {x:mix(330,285,u),y:mix(-10,RAIL,u)-60*sin(PI*u),z:mix(1100,FENCE_Z,u),dir:-1,walk:0,lid:.4,jump:1}}
 if(f<168){let u=(f-112)/56;return {x:mix(285,-104,u),y:RAIL,z:FENCE_Z,dir:-1,walk:u*20,lid:.45,gx:-1,tail:f*.15}}
 if(f<305)return {x:-104,y:RAIL,z:FENCE_Z,dir:1,sit:1,lid:.5,gx:.5,tail:f*.08,lick:f>=205&&f<250?(f-205)/45:0,blink:max(0,1-abs(f-236)/3)}
 if(f<330){ // hop: fence -> Zaid's head -> wall top
  let u=(f-305)/25
  if(u<.5){let v=u/.5;return {x:mix(-104,ZX-6,v),y:mix(RAIL,GROUND-300,v)-70*sin(PI*v),z:mix(FENCE_Z,ZZ,v),dir:1,walk:0,lid:0,jump:1}}
  let v=(u-.5)/.5;return {x:mix(ZX-6,ZX+40,v),y:mix(GROUND-300,-10,v)-90*sin(PI*v),z:mix(ZZ,1100,v),dir:1,walk:0,lid:0,jump:1}
 }
 if(f<430)return {x:ZX+40,y:60,z:1100,dir:-1,sit:1,lid:.55,gx:-1,tail:f*.12+(f>350&&f<366?(f-350)*.5:0),smile:1}
 let u=ease(430,450,f);return {x:mix(ZX+40,ZX+300,u),y:60,z:1100,dir:1,walk:(f-430)*.9,lid:.5}
}
const G={}
function draw(S,f,L){G.roll=null
 // ---------------- camera per shot
 let C,blur=null,bf=null
 const lk=S.look
 if(f<170){let u=ease(0,170,f);C=lk(mix(-20,0,u),mix(150,140,u),1000,mix(1.3,1.45,u))}
 else if(f<205){let u=ease(170,205,f);C=lk(ZX+40,mix(150,140,u),1030,mix(1.85,1.95,u))}
 else if(f<250){let u=ease(205,250,f);C=lk(-96,RAIL-70,985,mix(3.6,3.85,u));blur='B'}
 else if(f<300){let u=ease(250,300,f);C=lk(ZX+22,mix(96,90,u),1030,mix(3.1,3.4,u));blur='B'}
 else if(f<395){let u=ease(300,395,f);C=lk(ZX+30,mix(70,60,u),1030,mix(1.45,1.55,u))}
 else {let u=ease(395,450,f);C=lk(ZX+10,mix(70,80,u),1030,mix(1.9,2.4,u))}
 let [sx,sy]=S.shake(18,f,318),[sx2,sy2]=S.shake(22,f,372);C.x+=sx+sx2;C.y+=sy+sy2;C.z=C.z||0
 C.x+=3*sin(f*.03);C.y+=2*sin(f*.023)   // breathing handheld drift
 S.setCam(C)
 const B=blur?'B':''
 drawLayer(S,L['sky'+B],9000);drawLayer(S,L['hills'+B],4500,0,-120);drawLayer(S,L['houses'+B],2600,0,-150)
 drawLayer(S,L['groundBack'+B],1105);drawLayer(S,L['wall'+B],1100)
 // bucket on wall (z 1100) until it falls
 let bk={x:ZX+6,y:-10,a:0,z:1100,on:0}
 if(f>=360){let u=clamp((f-360)/12);bk={x:mix(ZX+6,ZX,u),y:mix(-10,GROUND-290,u)+(-40*sin(PI*u)),a:mix(0,PI,ease(360,372,f)),z:mix(1100,ZZ-2,u),on:f>=372}}
 const cs=catState(f)
 const catBehind=cs&&cs.z>=1040
 if(!bk.on)S.at(bk.z,()=>bucket(S,bk.x,bk.y,bk.a,f<372?1:0))
 if(catBehind)S.at(cs.z,()=>cat(S,cs))
 drawLayer(S,L['ground'+B],1000)
 // -------- Zaid
 S.at(ZZ,()=>S.group(ZX,GROUND,1,0,()=>{
  let paint=f<170||(f>=420), bend=f<170?1-ease(165,182,f):0
  bend=f<170?1:max(0,1-ease(170,184,f))
  let stroke=sin(f*.32), hy=mix(-112,-30,bend)+stroke*30*bend
  let face={lid:.85*bend,mouth:'smile',gy:.6*bend,gx:.2}
  let pose={headDy:62*bend,lean:.05*bend,hr:[30,hy],hl:[-40,-100+10*bend],headTilt:.06*sin(f*.08)*bend}
  if(f>=170&&f<250){let s=ease(180,186,f);face={lid:mix(.6,0,s),gx:mix(.2,-.9,ease(186,192,f)),gy:.5-ease(186,196,f)*.6,brow:s*.9,mouth:f>193?'gasp':'o',eye:1+.18*ease(192,198,f),pupil:1-.35*ease(192,198,f)}
   pose.hr=[40,-90];pose.squash=1+.04*back(192,200,f)-.04*ease(192,200,f)}
  if(f>=250&&f<305){let v=back(258,270,f);face={brow:-1,vein:v,mouth:f<262?'frown':'teeth',gy:.35,gx:-.6,eye:1.12,pupil:.8};pose.hr=[54,mix(-110,-210,ease(275,290,f))];pose.hl=[-50,-120]}
  if(f>=305&&f<372){ // swings roller, cat lands on head, flinch
   let sw=ease(300,312,f);pose.hr=[mix(54,-10,sw),mix(-210,-150,sw)];face={brow:-1,mouth:'teeth',gx:mix(-.6,-.9,sw),gy:-.2,eye:1.1}
   if(f>=316){face={brow:.6,mouth:'gasp',blink:f<322?1:0,gy:-1,eye:1.15};pose.squash=1-.12*(1-ease(316,326,f));pose.hr=[60,-120];pose.hl=[-60,-120]}
   if(f>=332){face={brow:-.6,mouth:'frown',gy:-1,gx:.6,eye:1.05,lid:.25}}
  }
  if(f>=372){ // bucket on head
   face={brow:-.9,mouth:'frown',gx:.5,gy:-.3,lid:.35,vein:f>425?1:0}
   pose.squash=1-.15*(1-ease(372,384,f));pose.hr=[50,-100];pose.hl=[-50,-100]
   if(f>=405){let r=ease(405,422,f);pose.hl=[-36,mix(-100,-236,r)]}
  }
  const C0={skin:'#d4561a',shirt:'#7d2fc4'}
  S.char(C0,{...pose,props:{paintShirt:f>=374?[[-14,20+min(40,(f-374)*1.4),7],[16,14+min(60,(f-374)*1.8),6],[-2,8+min(20,(f-374)*.8),9]]:null}},face)
  // paw prints on his head after the cat hop
  let headY=-246*(pose.squash||1)+(pose.headDy||0)
  if(f>=318&&f<372)for(const [px,py] of [[-30,-40],[-8,-58],[18,-52],[40,-30]])paw(S,px,headY+py,1.4,'#ffffff')
  if(f<170)G.roll=[ZX+pose.hr[0],GROUND+pose.hr[1]];else if(f<300)roller(S,pose.hr[0],pose.hr[1],f>=250?.35:0,1)
  else if(f<316)roller(S,pose.hr[0],pose.hr[1],mix(.35,-1.3,ease(300,312,f)),1)
  if(bk.on){ // paint coat on head + drips, bucket over the eyes; lifts to reveal one glaring eye
   let d=f-372,lift=f>=405?ease(405,424,f)*64:0
   S.g.save();S.g.clip(S.oval(0,headY,64,64))
   let dr=(x,l)=>`L${x-8} ${headY+l} Q${x} ${headY+l+14} ${x+8} ${headY+l}`
   S.path(`M-70 ${headY-75} L-70 ${headY-34} ${dr(-44,-34+min(18,d*1.6))} ${dr(-12,-38+min(8,d))} ${dr(18,-36+min(22,d*1.8))} ${dr(46,-34+min(12,d*1.2))} L70 ${headY-36} L70 ${headY-75}Z`,'#ffffff',4.5)
   S.g.restore();S.oval(0,headY,66,66,null,5.5)
   S.group(0,headY-34-lift,1.55,PI+(f>=405?.1*ease(405,424,f):0),()=>bucket(S,0,0,0,0))
  }
 }))
 // -------- fence + cat on it
 S.at(FENCE_Z,()=>{
  let edge=f<170?mix(-110,-12,clamp(f/165)):-12
  fence(S,f,{edge,prints:prints.filter(([px])=>cs&&f>=112&&px>(f<168?cs.x+6:-1e9))})
  if(G.roll){S.line(`M${G.roll[0]} ${G.roll[1]+30} L${G.roll[0]} ${G.roll[1]-4}`,5.5);roller(S,G.roll[0],G.roll[1]+20,0,1)}
  // paint tray on ground in front
  S.path(`M${ZX-120} ${GROUND+50} L${ZX-40} ${GROUND+50} L${ZX-48} ${GROUND+66} L${ZX-112} ${GROUND+66}Z`,'#9aa3b5',4.5);S.oval(ZX-80,GROUND+52,36,5,'#ffffff',3)
 })
 if(cs&&!catBehind)S.at(cs.z,()=>cat(S,cs))
 drawLayer(S,L['front'+B],700,-430,690)
 if(f>=200&&f<250&&false){}
}
// cues: [frame, file, gain, start, dur, pan]
const cues=[
 [0,'birds_forest_1',.35,0,15,0,'loop'],[0,'mus_fun_1',.22,0,15,0,'loop'],
 ...Array.from({length:9},(_,i)=>[6+i*10.3|0,'paper_drop_g1',.33,1.0+(i%3)*.7,.3,-.1]),
 [100,'whoosh_4',.25,0,.5],[111,'pop_g1',.35],
 [196,'punch_g1',.6],[210,'pencil_scratch_1',.18,0,1.2],[262,'pop_g1',.5],[275,'gorilla_roar_g2',.18,0,1.0],
 [303,'whoosh_1',.55],[316,'boing_g1',.6],[326,'boing_g2',.35],
 [360,'whistle_fall_g2',.4,.45,.6],[372,'clang_wobble_g1',.7],[372,'water_splash_3',.5,0,1.4],
 [408,'tap_water_1',.25,0,.8],[432,'kid_laugh_2',.0]
]
module.exports={draw,buildLayers,frames:FR,cues}
// pacing: first 95 scene-frames play 1.9x faster (cat arrives ~1.6 s in)
const T=f=>f<50?f*1.9:f+45, Tinv=t=>t<95?t/1.9:t-45
const _draw=module.exports.draw
module.exports={...module.exports,frames:FR-45,draw:(S,f,L)=>_draw(S,T(f),L),cues:cues.map(c=>[c[0]===0?0:Math.round(Tinv(c[0])),...c.slice(1)].map((v,i)=>i==4&&c[6]&&c[0]===0?(FR-45)/30:v))}
