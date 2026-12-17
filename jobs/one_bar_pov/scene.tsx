import * as T from 'three'
import {BallGuy,handOf} from './src/pov/BallGuy'
import {boxG,cylG,sphG,mat} from './src/inkbeat/core/kit'
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js'
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'
import SONG from './song.json'
const W=innerWidth,H=innerHeight,S=W/1080, pi=Math.PI,{sin,cos,max,min,pow}=Math, v=(...a)=>new T.Vector3(...a),mix=(a,b,t)=>a+(b-a)*t,cl=x=>max(0,min(1,x)),ease=x=>cl(x)**2*(3-2*cl(x)),smooth=(a,b,x)=>ease((x-a)/(b-a)),vec=(a,b,t)=>a.map((x,i)=>mix(x,b[i],t))
const can=(w,h)=>{const a=document.createElement('canvas');a.width=w;a.height=h;return a}
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});renderer.setSize(W,H)
const comp=can(W,H),ctx=comp.getContext('2d');ctx.scale(S,S)
const scene=new T.Scene(),cam=new T.PerspectiveCamera(42,9/16,.026,100)
scene.fog=new T.FogExp2('#ffb2b1',.050)
const key=new T.DirectionalLight('#fff0cd',2.04);key.position.set(4,7,4);scene.add(key,new T.HemisphereLight('#fff9ff','#dbb8ff',1.83))
const rim=new T.DirectionalLight('#ffae65',2.1);rim.position.set(-3,2,-6);scene.add(rim)
function group(parent,x=0,y=0,z=0){let obj=new T.Group();parent.add(obj);obj.position.set(x,y,z);return obj}
function mesh(parent,geo,m,x=0,y=0,z=0){const obj=new T.Mesh(geo,m);parent.add(obj);obj.position.set(x,y,z);return obj}
const ink=new T.MeshBasicMaterial({color:'#1a132c',side:T.BackSide})
function attach(el,parent){
 if(!el)return
 if(Array.isArray(el)){el.forEach(ch=>attach(ch,parent));return}
 const {type,props:p}=el
 if(typeof type=='function')return attach(type(p),parent)
 if(typeof type!=='string')return attach(p.children,parent)
 const obj=type=='mesh'?mesh(parent,p.geometry,p.material):group(parent)
 for(let k of ['position','rotation','quaternion','scale'])if(p[k]!==undefined){let a=p[k]; if(Array.isArray(a))obj[k].set(...a);else if(typeof a=='number')obj[k].setScalar(a);else obj[k].copy(a)}
 if(p.renderOrder)obj.renderOrder=p.renderOrder
 if(p.geometry?.type=='SphereGeometry'&&p.geometry.parameters.radius>=.049&&!p.material.transparent){
   const edge=mesh(obj,p.geometry,ink);edge.scale.setScalar(1+.003/p.geometry.parameters.radius)
 }
 attach(p.children,obj)
}
const basicCache=new Map()
function plain(color){if(!basicCache.has(color))basicCache.set(color,new T.MeshBasicMaterial({color}));return basicCache.get(color)}
const env=group(scene)
function box(x,y,z,w,h,d,c,glow=false,parent=env){return mesh(parent,boxG(w,h,d),glow?plain(c):mat({c}),x,y,z)}
function ball(x,y,z,r,c,parent=env){return mesh(parent,sphG(r,12),plain(c),x,y,z)}
const sky=mesh(scene,new T.SphereGeometry(68,48,32),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,vertexShader:'varying vec3 pos;void main(){pos=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`varying vec3 pos;void main(){vec3 dir=normalize(pos);float y=dir.y;
vec3 c=mix(vec3(1.,.76,.5),vec3(1.,.43,.49),smoothstep(-.08,.16,y));
c=mix(c,vec3(.49,.32,.8),smoothstep(.08,.42,y));c=mix(c,vec3(.11,.08,.31),smoothstep(.32,.8,y));
float d=distance(dir,normalize(vec3(-.21,.122,-1.)));
c+=vec3(.18,.24,.06)*exp(-7.*d);c=mix(c,vec3(1.,.97,.72),1.-smoothstep(.064,.066,d));gl_FragColor=vec4(c,1.);}`}))
let seed=58;const rand=()=>((seed=seed*16807%2147483647)/2147483647)
for(let i=0;i<67;i++){
 const a=i*2.4,r=12+rand()*13,x=r*sin(a),z=r*cos(a),w=1.3+rand()*2.2,h=rand()*5+1.4
 const q=group(env,x,0,z);q.rotation.y=a+pi
 box(0,h-6,0,w,12,2,['#383068','#423765','#274373','#6c447e','#78517e'][i%5],false,q)
 box(0,h+.28,0,w*.6,.55,1.45,'#3c355f',false,q)
 if(i%3==0){box(0,h+1,0,.053,1.5,.05,'#38285e',false,q);ball(0,h+1.76,0,.075,'#ff4772',q)}
 for(let j=0;j<6;j++)for(let k=0;k<4;k++)if(rand()>.34)box((k-1.5)*w*.23,h-.5-j*.69,1.013,w*.15,.27,.018,rand()>.5?'#ffcf87':'#ff9782',true,q)
}
box(0,-.17,-1,15,.34,12,'#298c9a')
for(let x of [-5,5])box(x,.003,-1,.055,.005,11,'#ffe9bd')
for(let z of [-4.9,2.5])box(0,.003,z,10,.005,.06,'#ffe9bd')
for(let r of [1.89,2.01])mesh(env,new T.RingGeometry(r,r+.033,96),plain('#ffe8ad'),0,.005,-.85).rotation.x=-pi/2
for(let a=0;a<4;a++){
 const q=group(env,0,0,-1);q.rotation.y=a*pi/2;let z=a%2?-7.4:-6,w=a%2?12:15
 box(0,.28,z,w,.56,.22,'#373569',false,q);box(0,.57,z,w,.055,.29,'#ee907f',false,q)
 for(let y of [.64,1.06])box(0,y,z,w,.04,.04,'#373050',false,q)
 for(let x=-w/2+.42;x<=w/2;x+=1.5)box(x,.82,z,.045,.52,.045,'#373050',false,q)
}
for(let z of [-4.7,-5.8]){
 for(let x of [-5.4,5.4])box(x,1.65,z,.065,3.3,.065,'#322852')
 for(let k=-24;k<24;k++){
 const x=k*.225,y=3.23-.76*Math.abs(sin(x*pi/5.4)),y2=3.23-.76*Math.abs(sin((x+.225)*pi/5.4))
 box(x+.1125,(y+y2)/2,z,Math.hypot(.225,y2-y),.016,.016,'#292347').rotation.z=Math.atan2(y2-y,.225)
 if(k%2){box(x,y-.05,z,.026,.105,.026,'#292347');ball(x,y-.12,z,.056,k%4==1?'#ff9583':'#fff3aa')}
 }}
for(let side of [-1,1]){
 let x=side*3.3
 for(let k=0;k<2;k++){
 box(x,.54+1.08*k,-3.8,.88,1.06,.67,'#222140')
 for(let r of [.37,.31,.17,.09])mesh(env,cylG(r,r,.063,36),r==.31||r==.09?plain(side>0?'#ff5169':'#64ffec'):mat({c:'#171830'}),x,.52+1.08*k,-3.47+(.38-r)*.45).rotation.x=pi/2
 }}
// Batch the static set by material.
env.updateMatrixWorld(true)
const batches=new Map()
env.traverse(o=>{if(o.isMesh){let g=o.geometry.clone().applyMatrix4(o.matrixWorld);if(!batches.has(o.material))batches.set(o.material,[]);batches.get(o.material).push(g)}})
scene.remove(env)
for(let [m,gs] of batches)mesh(scene,mergeGeometries(gs),m)
let shadow=can(128,128),sh=shadow.getContext('2d'),grad=sh.createRadialGradient(64,64,1,64,64,64);grad.addColorStop(0,'rgba(14,6,45,.70)');grad.addColorStop(.57,'rgba(20,7,46,.40)');grad.addColorStop(1,'rgba(18,10,36,0)');sh.fillStyle=grad;sh.fillRect(0,0,128,128)
const shade=new T.MeshBasicMaterial({map:new T.CanvasTexture(shadow),transparent:true,depthWrite:false}),plane=new T.PlaneGeometry(1,1)
function ground(obj,x,z,w,d){let s=mesh(obj,plane,shade,x,.009,z);s.rotation.x=-pi/2;s.scale.set(w,d,1)}
const display=can(540,1030),g=display.getContext('2d'),tex=new T.CanvasTexture(display);tex.colorSpace=T.SRGBColorSpace;tex.anisotropy=4
const screenMat=new T.MeshBasicMaterial({map:tex}),phoneBox=new RoundedBoxGeometry(.223,.421,.032,4,.015),phoneScreen=new T.PlaneGeometry(.202,.394)
function rect(g,x,y,w,h,r,c){g.fillStyle=c;g.beginPath();g.roundRect(x,y,w,h,r);g.fill()}
function text(g,s,x,y,size,c='#fff',limit=510){g.fillStyle=c;g.font=size+'px Poppins';g.textAlign='center';g.fillText(s,x,y,limit)}
function signal(g,x,y,r,c){
 g.strokeStyle=c;g.lineCap='round';g.lineWidth=r*.125
 for(let k of [.42,.69,.96]){g.beginPath();g.arc(x,y,r*k,-pi*.75,-pi*.25);g.stroke()}
 g.fillStyle=c;g.beginPath();g.arc(x,y,r*.122,0,pi*2);g.fill()
}
function screen(b){
 const bg=g.createLinearGradient(0,0,0,1030);bg.addColorStop(0,'#312453');bg.addColorStop(1,'#13122d');g.fillStyle=bg;g.fillRect(0,0,540,1030)
 text(g,'6:42',76,54,30);rect(g,209,17,122,35,18,'#080a19');rect(g,440,31,61,24,7,'#fff');rect(g,445,36,48,14,4,'#32c99a')
 const on=b>=8.55&&b<28.65, n=b<12?1:Math.round(1+46*smooth(12.05,13.62,b)), warn=n>2
 let c=!on?'#9d97bb':warn?'#ff5163':'#54f9b7'
 text(g,'My Hotspot',270,164,61)
 if(b<8.55){
 rect(g,28,235,484,341,48,'#fcf6ff')
 text(g,'BRO',270,315,39,'#8053de')
 text(g,'Share your',270,406,58,'#191731');text(g,'hotspot?',270,478,58,'#191731')
 text(g,'Just me. Promise.',270,544,38,'#675b84')
 }else{
 signal(g,270,366,134,c)
 text(g,on?String(n):'OFF',270,606,on?202:128,c)
 text(g,on?(n==1?'device':'devices'):'Disconnected',270,690,56)
 if(on)text(g,'connected',270,751,50)
 }
 const action=on?'Turn off':b<8.55?'Turn on':'Off'
 rect(g,54,803,432,128,63,on?'#fd4562':b<8.55?'#13dea8':'#524f71')
 text(g,action,270,885,55,!on&&b<8.55?'#102c39':'#fff');rect(g,184,991,172,11,6,'#fff');tex.needsUpdate=true
}
function phone(parent,p,rot,main=false,idx=0){
 let q=group(parent,...p);q.rotation.set(...rot)
 if(!main)q.scale.setScalar(.77)
 mesh(q,phoneBox,mat({c:main?'#16162e':['#4832c5','#03a5b8','#ff3659','#fc981c'][idx%4]}))
 mesh(q,phoneScreen,main?screenMat:plain('#91ffef'),0,0,.0162)
 box(.057,.139,-.016,.078,.108,.015,'#26253a',false,q)
 for(let j=0;j<2;j++)mesh(q,cylG(.018,.018,.014,16),plain('#080a20'),.057,.113+.049*j,-.026).rotation.x=pi/2
 return q
}
let live=group(scene)
const locations=[[0,0],[-1.13,-.32],[1.15,-.40],[-.54,-1.45],[.58,-1.55],[-1.74,-1.74],[1.8,-1.64],[.01,-2.68],[-1.14,-2.78],[1.17,-2.81],[-2.38,-2.87],[2.32,-2.94]]
const colors=['#fb9417','#6d36fb','#ee3a5a','#ffb223','#19c79b','#258df0','#fd566a','#7b3ff3','#03c399','#ff7b17','#0087c1','#dd2862']
function person(i,b,f){
 const [x,z]=locations[i],hero=i==0,bro=i==1,guest=i>1
 const phase=(b-i*.047)*pi,sw=sin(phase),lift=sin(phase-pi*.18)**2,kick=pow(max(0,cos(phase*2)),4)
 const start=hero?8.65:bro?8.58:16
 let dance=smooth(start,start+.55,b)*(1-smooth(hero?11.62:28.74,hero?12.1:29.14,b))
 const stun=smooth(15.98,16.2,b)*(1-smooth(17.18,18,b)),sulk=smooth(28.9,29.4,b),panic=hero?stun:smooth(28.95,29.17,b)*(1-smooth(30.24,31,b))
 const shock=hero?max(stun,smooth(17.25,18.25,b)*(1-smooth(20,21,b))):panic
 const read=hero?max(smooth(3.2,4,b)*(1-smooth(8.99,9.29,b)),smooth(11.36,12,b)*(1-smooth(15.99,16.02,b)),smooth(25.35,26,b)*(1-smooth(29.99,30.01,b))):0
 const still=hero?(1-smooth(2.6,3.5,b)):0, pout=hero?smooth(20,21,b)*(1-smooth(28.8,29.1,b)):0
 const nod=sin(b*2*pi),armwave=cos(phase),sway=sw*(.024+.128*dance)*(1-read)
 const squat=dance*(.19*(1-lift)+.19*(1-smooth(.3,1.1,Math.abs(b-23.96)))),jump=dance*.115*pow(lift,3)
 const rise=.798-squat+jump+.018*nod*(1-read)-.18*sulk*(hero?0:1)+.04*panic
 const hip=[sway*.70,rise,0],neck=[sway*1.18,rise+.398-.05*dance*(1-lift),.025+.066*dance*(1-lift)+.052*read-.065*shock]
 const lean=hero?-.14*still:bro?.21*(1-dance):.12*cos(i)
 const obj=group(live,x,0,z);obj.rotation.y=lean
 let viewHero=hero?smooth(17.8,18.7,b)*(1-smooth(20.38,21.1,b)):0
 let R=[neck[0]+.34,neck[1]-.24,.26],L=[neck[0]-.24,neck[1]-.46,.02]
 if(hero){
 R=vec(R,[.26,1.11,.44],read)
 L=vec(L,[-.132,.936,.28],read)
 let tap=max(1-smooth(0,.42,Math.abs(b-8.55)),1-smooth(0,.42,Math.abs(b-28.65)))
 L=vec(L,[.118,1.118,.342],tap)
 L=vec(L,[-.39,1.38,.27],shock)
 L=vec(L,[-.126,.828,.04],pout*(1-read))
 if(b>=30)L=vec(L,[-.39,1.31,.29],smooth(30,30.85,b))
 }else{
 R=[.29,neck[1]-.11,.32];L=vec([-.34,neck[1]+.08*nod,.32],[-.32,.47,.11],sulk)
 if(bro&&b<8.5)L=vec(L,[.13,neck[1]-.085,.37],.5+.46*cos(b*2*pi))
 }
 const disco=smooth(21.75,22.1,b)*(1-smooth(25.25,26,b))
 R=vec(R,[neck[0]+.405+.124*sw,neck[1]+.15+.29*armwave,.15+.1*sw],dance)
 L=vec(L,[neck[0]-.405+.104*sw,neck[1]+.13-.32*armwave,.19+.13*sw],dance)
 L=vec(L,[neck[0]-.27+.16*sw,neck[1]+.37+.094*nod,.17],disco*dance)
 R=vec(R,[neck[0]+.27+.16*sw,neck[1]+.31+.094*nod,.17],disco*dance)
 const popped=max(0,sin(pi*cl((b-(hero?16:29))/.93)))
 let eyes=hero?still>.25?'open':read>.1?(b<12?'happy':b<13.6?'open':b<16?'wide':'angry'):pout>.4?'angry':b>=29?'happy':'open':'sad'
 let mouth=hero?b<3?'sing':b<12?'smile':b<16?'o':b<29?'sing':'grin':'sing'
 if(dance>.1){eyes=cos(phase*1.1)>.36?'laugh':cos(phase*.55)<-.4?'happy':'hype';mouth=sin(phase*.67)>.3?'laugh':'grin'}
 if(shock>.1){eyes='scream';mouth='scream'}
 if(hero&&b>30){mouth="laugh";eyes="laugh"}
 if(!hero&&sulk>.4&&panic<.6){eyes='cry';mouth='wail'}
 const o=SONG.mouth[f+146]||0
 const props={hip,neck,handL:L,handR:R,poleL:[-1,dance*1.46-.7,-.6],poleR:[1,dance*1.46-.7,-.6],look:i<2?'gloves':'outfit',shirt:colors[(i+3)%12],shoe:hero?'#fa2833':colors[i],hat:hero||i%4==0?'hard':i%3==0?'none':'cap',hatColor:colors[i],glasses:i==3||i==9,hair:i%3==0&&!hero?'spike':undefined,ears:i==5||i==9,mustache:i==6||i==8,
 feet:[-1,1].map(k=>[k*(.178+.055*dance),.027+jump+.128*dance*max(0,-k*sw)**2,.142*dance*max(0,-k*sw)**2]),
 eyes,mouth,open:max(.03+o*1.45,shock*.95,!hero?sulk*.85:0),blush:dance>.28||sulk>.45&&!hero,headRot:[.04+.058*nod+.18*read-.24*panic+.21*dance*cos(2*phase)+(!hero?.26*sulk:0),hero?-.39*still+.39*read+.25*shock-.56*viewHero+.22*pout:bro?.42*(1-dance):-.12*x,-sway*1.3-.13*still+.13*panic+.08*armwave],hatOff:[.027*popped,.236*popped+.04*dance*lift,0],hatTilt:.47*popped+.1*dance*sw,squash:.054*dance*cos(phase*2)-.13*panic}
 attach(BallGuy(props),obj)
 let held=handOf(props,'R').hand
 phone(obj,[held.x+.039-.139*read,held.y+(hero?.127:.086),held.z+.053-.073*read],[.09+.21*read,pi-.32*read+(hero?.0:.41)*sw,.12*sw*(1-read)-.25*dance*armwave],hero,i)
 ground(obj,0,.045,1.2,.61)
 props.feet.forEach(a=>ground(obj,a[0],a[2]+.085,.33,.48))
 return {neck,held}
}
function shot(b,neck,held){
 let pos,at,roll=0,fov=42
 const q=(a,d)=>smooth(a,d,b),beat=max(0,cos(2*pi*b))**5
 if(b<2.5){pos=[-.81+.45*q(0,2.5),1.46,4.95-.38*q(0,2.5)];at=[-.54,1.11,-.1]}
 else if(b<4){pos=[-.64,1.52,1.68-.27*q(2.5,4)];at=[-.02,1.36,.08]}
 else if(b<9||b>=12&&b<16||b>=26&&b<30){
 const a=b<9?4:b<16?12:26,u=q(a,a+3)
 pos=[.733-.074*u,1.53,-.607+.15*u];at=[.15,1.302,.44];fov=43
 }else if(b<12){pos=[.54-1.56*q(9,12),1.07,4.63-.255*q(9,12)];at=[-.54,1.05,-.1];fov=46.5;roll=.033*sin(pi*b)}
 else if(b<18){pos=[.24-.3*q(16,18),1.41,1.98-.64*q(16,17.9)];at=[0,1.422,.04];roll=.045*sin(b*17)*(1-q(16,16.9))}
 else if(b<22){let u=1-(1-cl((b-18)/4))**3;pos=[1.55*u,1.62+2.11*u,3.12+5.06*u];at=[0,1.05,-.78*u];fov=51}
 else if(b<26){let u=q(22,26);pos=[-2.15+3.03*u,.51+.56*u,4.8];at=[-.39+.58*u,1.04,-.36];fov=51;roll=.049*sin(pi*b)}
 else if(b<32){let u=q(30,32);pos=[-1.18+1.33*u,2.23,6.95-1.55*u];at=[0,.98,-.9];fov=51;roll=.032*(1-u)*sin(18*b)}
 else {pos=[-.51+.3*q(32,34),1.45,4.23-.69*q(32,34)];at=[-.51,1.18,-.1];fov=48}
 cam.position.set(...pos);cam.position.y+=.013*sin(b*3);cam.lookAt(...at);cam.rotateZ(roll+.004*sin(2*b));cam.fov=fov-((b>=9&&b<12||b>=16&&b<26||b>=29)?1.75:.3)*beat;cam.updateProjectionMatrix();sky.position.copy(cam.position)
}
function caption(b){
 const m=ctx
 m.save();m.translate(540,210);let k=1+.043*Math.sin(cl(b/.61)*pi);m.scale(k,k)
 m.shadowBlur=16*S;m.shadowOffsetY=9*S;m.shadowColor='#170c3852';rect(m,-457,-108,914,216,37,'#fff');m.shadowColor='transparent'
 text(m,'POV: You share your',0,-18,72,'#141326',847)
 text(m,'hotspot with ONE friend',0,63,67,'#141326',847)
 m.restore()
 if(b>=16&&b<17.64){
 let t=(b-16)/1.64
 for(let j=0;j<19;j++){
 m.save();m.translate(540,988);m.rotate(j*2*pi/19+.015*sin(47*b));m.fillStyle='rgba(255,255,255,'+(.76*(1-t))+')';let a=440+230*(j%3)+130*t;m.beginPath();m.moveTo(a,0);m.lineTo(1290,-24);m.lineTo(1290,24);m.fill();m.restore()
 }}
 if(b>=18&&b<26){
 for(let j=0;j<58;j++){
 let x=(j*931.11+64*sin(b+j))%1130,y=((j*227.3+(b-18)*(190+j%5*27))%2310)-200
 m.save();m.translate(x,y);m.rotate(j+b*2.3);m.fillStyle=['#ffe74e','#f0578c','#59fffc','#fff8de'][j%4];m.fillRect(-6,-11,12*cos(b*4+j),22);m.restore()
 }}
}
window.frame=f=>{
 const b=f/(30*.5803);scene.remove(live);live=group(scene)
 screen(b)
 const hero=person(0,b,f)
 if(b<4||b>=9&&b<12||b>=18&&b<26||b>=30)person(1,b,f)
 if(b>=18&&b<26||b>=30)for(let i=2;i<locations.length;i++)person(i,b,f)
 shot(b,hero.neck,hero.held);renderer.render(scene,cam);ctx.drawImage(renderer.domElement,0,0,1080,1920);caption(b)
 return comp.toDataURL('image/jpeg',.97).split(',')[1]
}
