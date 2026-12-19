const {createCanvas,Path2D}=require('@napi-rs/canvas')
const {sin,cos,PI,abs,sqrt,min,max}=Math, ink='#110f18', white='#fffdf7'
const clamp=x=>max(0,min(x,1)), mix=(a,b,t)=>a+(b-a)*t
function ease(a,b,t){let u=clamp((t-a)/(b-a));return u*u*(3-2*u)}
function stage(c){
 const g=c.getContext('2d')
 g.lineCap=g.lineJoin='round'
 function group(x,y,k,a,draw,ky=k){g.save();g.translate(x,y);g.rotate(a);g.scale(k,ky);draw();g.restore()}
 function shape(p,color,w=0,line=ink){if(color){g.fillStyle=color;g.fill(p)}if(w){g.lineWidth=w;g.strokeStyle=line;g.stroke(p)}}
 function path(d,...args){shape(new Path2D(d),...args)}
 function line(d,w=4,color=ink){path(d,null,w,color)}
 function oval(x,y,w,h,...args){let p=new Path2D();p.ellipse(x,y,w,h,0,0,2*PI);shape(p,...args)}
 function box(x,y,w,h,r,...args){let p=new Path2D();p.roundRect(x,y,w,h,r);shape(p,...args)}
 function grad(x,y,X,Y,...colors){let l=g.createLinearGradient(x,y,X,Y);colors.forEach((v,i)=>l.addColorStop(i/(colors.length-1),v));return l}
 function glow(x,y,r,col){let l=g.createRadialGradient(x,y,0,x,y,r);l.addColorStop(0,col);l.addColorStop(1,col.slice(0,7)+'00');oval(x,y,r,r,l)}
 function text(s,x,y,size,col=white,font='DejaVu Sans'){g.fillStyle=col;g.font='bold '+size+'px "'+font+'"';g.textAlign='center';g.fillText(s,x,y)}
 const cast=[['#c78042','#1bc4c5'],['#e1a269','#c7653d'],['#bb753d','#838b31'],['#d99454','#3286ce'],['#dc995b','#ffca0c']]
 // Center origin at head. Gaze and eyelids are independent from pose.
 function head(id,{gx=0,gy=0,lid=.52,blink=0,brow=0,mouth='smirk',tilt=0,turn=0}={}){
  const [skin]=cast[id],hair='#30201e',female=id>=3
  group(0,0,1,tilt,()=>{
   if(id==4){
    path('M82 -17 C136 -61 179 -20 153 24 Q142 54 160 63 Q122 70 123 25 Q125 -1 96 1Z',hair,5)
    oval(102,-15,10,17,'#d88336',4)
   }
   if(id==3)path('M-90 38 Q-148 -69 -52 -102 Q34 -161 76 -80 Q140 -73 110 30 L-29 105 Q-88 95 -91 66 L-85 101 Q-126 77 -113 -10Z',hair,5)
   for(let s of [-1,1])oval(98*s,20,21,24,skin,5)
   oval(0,0,99,106,grad(-32,-106,40,106,skin,skin,skin,'#ac5b30'),6)
   if(id==0){path('M-22 100 Q-20 92 -1 92 Q20 92 21 102 Q6 111 -20 105Z',ink);path('M-7 68 L11 68 Q10 90 1 88 Q-8 88 -7 68',ink);line('M-17 -102 l-3 6 M-10 -104 l-3 5 M-6 -105 l4 6 M4 -104 l7 6 M11 -104 l9 7',1.7)}
   if(id==2)for(let i=0;i<=18;i++){let a=PI+i*PI/18;oval(cos(a)*91,sin(a)*95-13,12,12,ink)}
   if(id==3){
    path('M-126 23 Q-129 -30 -80 -74 L-110 -59 Q-49 -148 42 -123 Q75 -113 82 -82 Q133 -74 107 18 Q88 -87 48 -84 Q11 -82 -30 -29 L-21 -61 Q-83 -14 -75 52 Q-72 85 -48 104 Q-91 92 -99 51 L-101 76 Q-115 58 -107 -12Z',hair,5)
    line('M-90 -74 Q-24 -129 46 -113',5,'#553636')
   }
   if(id==4){path('M-99 8 Q-108 -86 -27 -103 Q66 -126 96 -44 L99 -5 Q82 -43 44 -84 Q-85 -50 -99 8Z',hair,5);line('M-75 -63 Q-45 -97 6 -97',4,'#563936')}
   if(female)for(let s of [-1,1])oval(s*101,55,8,id==3?8:15,id==3?white:null,id==3?4:8,ink)
   if(id==4)for(let s of [-1,1])oval(s*101,55,8,15,null,3,'#ffda38')
   group(turn*13,female?9:0,1,0,()=>{
    for(let s of [-1,1]){
     group(40*s,0,1,(female?-.15:.015)*s,()=>{
      let r=female?34:36, h=r*(1-.95*blink), top=(-1+1.8*lid)*h
      if(blink>.91)line('M-34 1 Q0 14 34 1',5)
      else {
       oval(0,0,r,h,white)
       let p=new Path2D();p.ellipse(0,0,r,h,0,0,2*PI)
       g.save();g.clip(p)
       oval(gx*19-s*3,gy*16+3+lid*6,8,9,ink);oval(gx*19-s*3-2,gy*16-1+lid*6,2,2,white)
       path('M-40 '+top+' Q0 '+(top-4)+' 40 '+top+' V-43 H-40Z',skin,4)
       g.restore()
       shape(p,null,id==1?5:3.6)
       if(female)group(0,top,s,0,()=>path('M10 -1 Q36 -3 42 -15 L37 -4 L47 -10 L36 3 L7 2Z',ink),1)
      }
      let by=-46-brow*17-(s==1?6:0)
      group(0,by,s,(s==1?-.12:.13)+s*brow*.25,()=>line(id==2?'M-23 1 Q8 -1 23 -6':s==1?'M-22 -2 Q3 -24 22 -3':'M-23 -8 Q-6 -2 24 -7',id==0||id==2?8:4),1)
     })
    }
    if(id==1)line('M-100 -3 H100',5)
    line('M-7 37 Q0 43 8 37',3.4)
    if(mouth==='smirk')line('M-21 55 Q0 61 27 48 M25 46 l6 5',4)
    else if(mouth==='o')oval(0,57,8,6,ink)
    else if(mouth==='grin'){path('M-25 49 Q0 57 26 46 Q5 83 -25 49Z',white,4)}
    else if(mouth==='gasp'){oval(0,57,13,15,ink);oval(0,64,9,5,'#e46b68')}
    else line(mouth==='flat'?'M-10 55 h20':'M-14 59 Q0 49 14 59',4)
   })
  })
 }
 function shirt(id){
  let [skin,col]=cast[id]
  let outline=id<3?'M-40 126 Q-56 127 -75 189 L-47 203 L-38 163 L-51 322 Q0 339 51 322 L38 163 L47 203 L75 189 Q55 124 37 126 Q0 121 -40 126Z':'M-34 130 Q-46 131 -65 183 L-44 196 L-34 166 C-66 211 -18 202 -28 249 L-52 317 Q4 337 52 317 L28 249 C18 202 66 211 34 166 L44 196 L65 183 Q47 131 34 130Z'
  path(outline,grad(-54,170,155,380,col,col,col,'#574765'),5)
  path('M-13 105 V127 Q0 144 13 127 V105Z',skin,4)
  if(id>=3)line('M-26 206 q9 5 24 0',2.5)
 }
 function limb([x,y],[a,b],[u,v],width=8){line(`M${x} ${y} Q${2*a-(x+u)/2} ${2*b-(y+v)/2} ${u} ${v}`,width)}
 function hand(x,y,a=0,k=1){group(x,y,k,a,()=>oval(0,0,14,22,ink))}
 function shoe(x,y,s=1,k=1,a=0){group(x,y,k*s,a,()=>path('M-15 -4 Q-14 -20 8 -16 C49 -13 66 15 24 14 Q-21 17 -15 -4Z',ink),k)}
 // Pinhole projection, camera y down, positive z away from lens.
 function camera(cx,cy,f=1150){return ([x,y,z])=>{let q=f/(f+z);return [cx+x*q,cy+y*q,q]}}
 function walk(id,u,{cx=360,cy=626,x=0,z0=620,z1=0,steps=4,face={}}={}){
  let project=camera(cx,cy), t=clamp(u)*steps, z=mix(z0,z1,u), phase=PI*t
  let root=project([x,-248-11*sin(phase)**2,z]),q=root[2],legs=[],arms=[]
  for(let s of [-1,1]){
   let n=s==1?0:1, j=2*Math.floor((t-n)/2)+n, v=ease(j+1,j+2,t)
   let plant=m=>clamp(m<=0?0:m>=steps-1?1:(m+.5)/steps),foot=mix(plant(j),plant(j+2),v)
   let lift=sin(PI*v),fz=mix(z0,z1,foot)
   let hip=[x+s*27,65,z], toe=[x+41*s,379-55*lift,fz], knee=[x+s*36,218-37*lift,(z+fz)/2-16-73*lift]
   legs.push({s,hip:project(hip),toe:project(toe),knee:project(knee),lift,depth:fz})
   let swing=s*sin(phase)*sin(PI*clamp(u))**.4
   arms.push({s,a:project([x+s*57,-68,z]),b:project([x+s*82,27,z+swing*55]),h:project([x+s*89,117-32*abs(swing),z+swing*115])})
  }
  for(let {toe:[a,b,k]} of legs)oval(a,b+11*k,48*k,9*k,'#34142f44')
  for(let {s,hip,toe,knee,lift} of legs.sort((a,b)=>b.depth-a.depth)){limb(hip,knee,toe,8*q);shoe(toe[0],toe[1],s,toe[2],-.19*s*lift)}
  for(let {s,a,b,h} of arms){limb(a,b,h,8*h[2]);hand(h[0],h[1],s*.08,h[2])}
  group(root[0],root[1],q,.018*sin(phase),()=>{shirt(id);head(id,face)})
 }
 return {g,group,shape,path,line,oval,box,grad,glow,text,head,shirt,hand,limb,shoe,walk,cast,camera}
}
module.exports={createCanvas,stage,ease,clamp,mix,ink,white,Path2D}
