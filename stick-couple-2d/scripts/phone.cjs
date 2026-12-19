const {stage,createCanvas,ink,white,clamp,mix,ease}=require('./stage.cjs')
const {sin,cos,PI,abs}=Math
// Extruded rounded rectangle. Positive Z away. Same 3D anchors drive fingers and UI.
function projection(S,{x,y,z=0,scale=1,yaw=0,pitch=0,roll=0,caller=3,name='MAYA',awake=true,answer=0,time=0}){
 let {camera}=S
 let lens=camera(x,y,1400)
 function p(X,Y,Z=-14){
  let v=Y*cos(pitch)-Z*sin(pitch),w=Y*sin(pitch)+Z*cos(pitch)
  let u=X*cos(yaw)+w*sin(yaw),d=w*cos(yaw)-X*sin(yaw)
  return lens([scale*(u*cos(roll)-v*sin(roll)),scale*(u*sin(roll)+v*cos(roll)),z+scale*d])
 }
 return p
}
function slab(S,pose){
 let {g,group,box,path,line,shape,oval,text,head,grad,glow}=S
 let {x,y,z=0,scale=1,yaw=0,pitch=0,roll=0,caller=3,name='MAYA',awake=true,answer=0,time=0}=pose
 let p=projection(S,pose)
 function ring(w,h,r,Z){
  let out=[]
  for(let j=0;j<4;j++)for(let i=0;i<=8;i++){
   let a=(j+i/8)*PI/2
   out.push(p((j==0||j==3?1:-1)*(w-r)+r*cos(a),(j<2?1:-1)*(h-r)+r*sin(a),Z))
  }return out
 }
 function poly(a,col,b=0,stroke=ink){path('M'+a.map(t=>t.slice(0,2).join(' ')).join(' L')+'Z',col,b,stroke)}
 let front=cos(yaw)*cos(pitch)>0,side=front?-1:1
 for(let i=-14;i<=14;i+=2)poly(ring(167,331,36,side*i),i==14?'#15182c':i>6?'#586284':'#a3bad1',i==-14?9:2,i==-14?ink:'#666e8b')
 if(!front){
  poly(ring(159,322,30,14),'#435373',3,'#828cb5')
  for(let [u,v,r] of [[-93,-246,39],[-93,-161,39],[-11,-245,19],[0,0,33]]){
   let [a,b,q]=p(u,-v,15);oval(a,b,q*r*scale,q*r*scale,r==39?ink:'#8eaaca',2)
   if(r==39)oval(a+3,b-3,q*scale*16,q*scale*16,'#5980b6')
  }
 }else{
  poly(ring(152,315,26,-15),grad(x,y-300*scale,x,y+300*scale,'#234568','#15203c','#443151'))
  if(!awake){poly(ring(152,315,27,-15),'#222744');return p}
  // Tangent frames for the individual controls and portrait on the projected glass.
  function ui(u,v,draw){
   let a=p(u,v),b=p(u+1,v),d=p(u,v+1)
   g.save();g.transform(b[0]-a[0],b[1]-a[1],d[0]-a[0],d[1]-a[1],a[0],a[1]);draw();g.restore()
  }
  ui(0,-290,()=>{box(-38,-8,76,15,8,ink);box(88,-4,25,10,3,null,2,white);box(91,-1,18,4,2,white);[0,1,2,3].forEach(i=>box(-115+i*6,4-i*3,4,5+i*3,1,white))})
  ui(0,-208,()=>text(answer>.2?'CONNECTED':'INCOMING CALL',0,0,18,'#a6e7ee'))
  ui(0,-151,()=>text(name,0,0,Math.min(44,335/name.length)))
  ui(0,-17,()=>{
   let r=94+12*(.5+.5*sin(time*10))
   oval(0,0,r,r,null,2,'#83f4e252');oval(0,0,91,91,'#ffbf71',5,white)
   group(caller==4?-9:0,2,.65,0,()=>head(caller,{gx:-.28,gy:0,lid:.38}))
  })
  if(answer>.3)ui(0,118,()=>{for(let i=-8;i<=8;i++){let h=6+14*abs(sin(time*14+i*.64));box(i*10,-h,5,h*2,3,'#8dfbdb')}})
  else ui(0,126,()=>text('Audio call',0,0,23,'#dfedff'))
  for(let s of [-1,1]){
   if(s==1&&answer>.5)continue
   ui(-s*78*(1-answer),218,()=>{
    let green=s>0
    if(green)oval(0,0,49,49,null,3,'#7dffd877')
    oval(0,0,42,42,green?'#1ebf80':'#ef4857',2,white)
    group(0,0,1,green?0:2.36,()=>path('M-19 -19 Q-14 -25 -11 -19 L-6 -10 Q-5 -6 -11 -4 Q-6 7 4 10 L10 5 L21 10 Q25 15 17 21 C7 30 -30 -7 -19 -19Z',white))
   })
  }
  ui(0,292,()=>box(-52,-2,104,5,3,white))
 }
 return p
}
function insert(S,t,{name='MAYA',caller=3,press=.83}={}){
 let {g,glow,oval,line,box,grad,group,path}=S
 box(-50,-50,820,1380,0,grad(0,0,0,1280,'#152642','#49577c','#ad635a','#ffbf7d'))
 for(let [x,y,r] of [[80,123,120],[645,373,180],[86,896,139],[739,1111,190]])glow(x,y,r,'#ffd89199')
 let touch=ease(press-.32,press,t),release=ease(press+.025,press+.18,t)
 let pose={x:352+8*sin(t*5),y:591+9*cos(t*6)+11*(touch-release),scale:1.15+.08*t,yaw:.42-.64*ease(0,1,t),pitch:.16-.1*t,roll:-.22+.19*t,answer:ease(press+.025,press+.13,t),name,caller,time:t*2.4}
 // Compute anchors before drawing the phone so the palm wraps behind the case.
 let {x,y}=pose
 line('M126 1370 Q100 1083 200 781',41)
 oval(197,773,116,155,ink)
 let p=slab(S,pose),[a,b]=p(-157,104),[u,v]=p(-78,218)


 let r=touch-release*.89, X=mix(a+20,u,r),Y=mix(b-15,v,r)
 line(`M128 845 Q${a-35} ${b+42} ${X} ${Y}`,65)
 oval(X,Y,34,35,ink)
 if(t>=press&&t<press+.1)oval(u,v,32+(t-press)*470,32+(t-press)*470,null,4,'#bdfff9')
}
// One continuous pickup. Sample the grip before the prop to preserve occlusion.
function pickup(S,t,{x=568,y=935,targetX=578,targetY=600,scale=.381,...options}={}){
 const pose={x:mix(x,targetX,t),y:mix(y,targetY,t),z:-110*t,scale:scale+.014*t,yaw:-.25*t,pitch:-1.29-1.65*t,roll:.12+.12*t,...options}
 const p=projection(S,pose),grip=p(159,-124,0)
 function draw(held=true){
  slab(S,pose)
  if(held)for(let i=-1;i<=1;i++){
   let [u,v,q]=p(147,-124+i*40,14)
   S.group(u,v,q,pose.roll,()=>S.oval(-5,0,21,8,ink))
  }
 }
 return {pose,p,grip,draw}
}
module.exports={slab,insert,projection,pickup}
