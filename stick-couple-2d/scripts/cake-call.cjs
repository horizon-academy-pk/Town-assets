const {clamp,ease,mix,ink,white}=require('./stage.cjs')
const {room,counter,cake,cherry}=require('./kitchen.cjs')
const {slab,insert,pickup}=require('./phone.cjs')
const {sin,cos,PI,abs}=Math
const beats=[0,61,171,243,300,390]
const cues=[[0,'night',.16],[1,'pluck',.14,1],[14,'step',.28],[29,'step',.33,.89],[44,'step',.36,1.05],[58,'step',.39,.89],[29,'pluck',.15,1.25],[51,'pluck',.16,1.5],[67,'spoon_bowl_1',.31,1.2,.43],[85,'pluck',.19,2],[98,'pluck',.25,2.5],[107,'buzz',.5],[126,'buzz',.47],[144,'snap',.23],[164,'buzz',.44],[183,'buzz',.45],[222,'buzz',.41,1,.38],[235,'pop',.54],[275,'cartoon_gulp_1',.41,1.15,.32],[289,'swish',.32],[300,'splat',.83],[300,'water_splash_2',.53,1.45,.38],[303,'spring',.41],[352,'drop',.43],[370,'pluck',.15,.75]]
function draw(S,f,{hero=0,caller=4,name='MAYA',flavor='berry',day=false}={}){
 let {group,box,oval,walk,limb,hand,line,path,shirt,head,glow}=S
 let t=f/30,blink=at=>1-ease(0,3,abs(at-f))
 if(f<61){
  let u=clamp(f/60),q=1+.047*u
  group(360,640,q,0,()=>{
   group(-360,-640,1,0,()=>{
    room(S,t,day)
    oval(360,620+390*1150/(1150+565*(1-u)),128+u*56,21,'#281a3044')
    walk(hero,u,{cy:620,z0:565,z1:0,face:{gx:-.57,gy:.78,lid:.42,blink:blink(33),mouth:f<38?'smirk':'grin'}})
    group(61,423,.83,0,()=>{
     counter(S)
     oval(154,959,139,36,white,6);oval(154,957,102,22,'#b7dceb',3)
     cake(S,154,914,1,0,flavor)
     slab(S,{x:575,y:951,scale:.38,pitch:-1.29,roll:.12,caller,name,awake:false})
    })
   })
  })
  return
 }
 if(f>=171&&f<243){insert(S,(f-171)/72,{caller,name,press:64/72});return}
 let reach=ease(64,76,f),take=ease(76,100,f),surprise=ease(105,110,f),bend=ease(117,132,f)-ease(144,165,f)
 let lift=ease(140,165,f),rush=ease(284,301,f),after=ease(301,319,f),shock=ease(297,302,f)
 let shake=f<300?0:Math.exp(-(f-300)*.21)*sin((f-299)*2.2)
 let zoom=f>=300?1.095+.055*ease(300,389,f):f>=243?1+.04*ease(243,299,f):1+.045*ease(61,171,f)
 group(360+shake*20,640+shake*14,zoom,.021*shake,()=>group(-360,-640,1,0,()=>{
  group(-110,-83,1.29,0,()=>room(S,t,day))
  let bx=360+25*bend+18*shock,by=441+6*sin(t*4)+30*bend-12*surprise+15*after,k=1.76
  let look=ease(107,113,f),up=ease(272,276,f),realize=ease(316,321,f)
  let face={gx:-.68+1.38*look-.48*up-1.06*realize,gy:.87-.25*lift-.88*up+.86*realize,
   lid:.4-.39*surprise+.49*ease(116,130,f)-.49*shock+.48*ease(357,366,f),
   blink:Math.max(blink(89),blink(153),blink(274),blink(343),ease(296,300,f)-ease(307,312,f)),
   brow:surprise-.93*ease(115,131,f)+.8*shock-.77*ease(351,360,f),
   tilt:-.09+.22*look-.09*up+.16*shock-.11*after,turn:-.43+.94*look-.59*up,
   mouth:f<85?'smirk':f<107?'grin':f<127?'o':f<300?'flat':f<315?'gasp':f<354?'o':'sad'}
  group(bx,by,k,0,()=>{shirt(hero);head(hero,face)})
  counter(S)
  oval(152,954,149,43,'#63354277');oval(152,944,143,38,'#cae3eb',5);oval(152,936,142,34,white,4);oval(152,936,103,22,'#b2dfed',3)
  for(let i=1;i<9;i++)oval(47+i*19,929+i*13%18,4,3,'#bc6847')
  let vibration=f<235&&[107,126,164].some(n=>f>=n&&f<n+9)?sin(f*2)*6:0
  let px=568+vibration+10*lift-41*after,py=935-335*lift+89*shock+10*sin(t*4)*lift
  let cx=151+10*take+43*rush-65*after,cy=879-221*take-168*rush+8*sin(t*4)*take+259*after
  let angle=-.14*take+1.63*rush-1.35*after
  // Far arm and palm, then prop, then wrapping fingers.
  let lx=mix(203,cx-19,reach),ly=mix(855,cy+55,reach)
  if(rush>0){lx-=46*rush*(1-after);ly-=56*rush*(1-after)}
  limb([bx-58*k,by+182*k],[178-82*take+16*rush,812+50*reach-79*take-135*rush+154*after],[lx,ly],14)
  hand(lx,ly,1.33,1.6)
  if(f<301)cake(S,cx,cy,1.03,angle,flavor)
  else{
   group(cx,cy,1,angle,()=>{path('M-44 -12 Q-16 3 7 -21 L34 -3 L69 -17 V30 L-45 43Z','#ffaf61',5);line('M-42 13 L66 0',9,'#bf4c49')})
   // Cream sticks to the cheek. Cherry falls onto the plate.
   group(bx,by,1,.12,()=>{
    path('M-188 -76 Q-147 -87 -134 -44 Q-129 10 -98 44 Q-66 66 -87 92 Q-68 117 -99 121 Q-121 121 -119 156 Q-141 192 -151 130 Q-180 139 -184 95 Q-217 104 -205 57 Q-237 30 -206 10 Q-225 -32 -188 -31Z','#fff7df',5)
    for(let i=0;i<13;i++){
     let r=ease(300,321+i%4,f),a=-1.6-i*.28
     if(r<1)oval(-169+cos(a)*r*267,20+sin(a)*r*345+95*r*r,13*(1-r),20*(1-r),i%3?white:'#ffaf53',2)
    }
   })
   let drop=clamp((f-333)/19), hop=f>=352?abs(sin((f-352)*.3))*expDecay(f-352)*38:0
   cherry(S,bx-156-66*drop,by-45+(931-by+45)*drop*drop-hop,1,-.58+drop*2.1)
  }
  hand(lx+10,ly-6,1.35,1.14)
  let grab=ease(119,139,f)
  let mobile=pickup(S,lift,{x:px,y:py,targetX:px,targetY:py,caller,name,awake:f>=107})
  let rx=mix(514,mobile.grip[0],grab),ry=mix(853,mobile.grip[1],grab)
  limb([bx+55*k,by+177*k],[529+56*grab,818+23*grab-55*lift+23*after],[rx,ry],14)
  hand(rx,ry,.72,1.5)
  oval(574,945,107-36*lift,33-19*lift,'#63354255')
  if(vibration)glow(px,py,165,'#7deaff99')
  mobile.draw(grab>.86)

  if(f>106&&f<140)for(let s of [-1,1])group(568+s*94,919,s,.06,()=>line('M0 -24 Q20 0 0 24 M17 -35 Q48 0 17 35',6,'#fff6ae'),1)
  if(f>=301&&f<308)for(let j=0;j<6;j++)group(208,466,1,2+j*.53,()=>path('M123 0 L210 -14 L176 2 L205 4 L124 10Z',white))
 }))
}
function expDecay(t){return Math.exp(-t*.18)}
module.exports={draw,cues,beats,frames:390}
