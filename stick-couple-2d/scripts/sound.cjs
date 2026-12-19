const {spawnSync}=require('child_process'),path=require('path'),fs=require('fs')
const sr=48000,{sin,cos,PI,exp,abs,max,min,pow}=Math
const TAU=2*PI
function mix(frames,cues,options={}){
 let bus=new Float32Array(frames*1600*2),seed=139
 function noise(){seed=(1664525*seed+1013904223)>>>0;return seed/2147483648-1}
 function add(start,dur,gain,pan,fn){
  let l=gain*Math.sqrt(1-pan),r=gain*Math.sqrt(1+pan)
  for(let i=0;i<sr*dur;i++){
   let j=2*(Math.round(start*sr)+i);if(j>=bus.length)break
   let t=i/sr,y=fn(t,i)*min(1,t*1100,max(0,dur-t)*130)
   bus[j]+=l*y;bus[j+1]+=r*y
  }
 }
 for(let [frame,id,vol=1,rate=1,len,pan=0] of cues){
  let a=frame/30,b=0,c=0
  function play(duration,fn,p=pan){add(a,len||duration,vol,p,t=>fn(t*rate))}
  function filt(k){b+=k*(noise()-b);return b}
  switch(id){
   case 'night':
    add(a,len||3.54,vol,pan,t=>(.12*sin(TAU*81*t)+.24*filt(.01)+.12*sin(TAU*3340*t)*pow(max(0,sin(TAU*15*t)),2)*pow(max(0,sin(TAU*1.8*t)),2))*min(1,(3.54-t)*3));break
   case 'pluck':
    play(.82,t=>(sin(TAU*330*t)+.4*sin(TAU*663*t)*exp(-12*t)+.14*sin(TAU*985*t))*exp(-7*t));break
   case 'step':
    play(.24,t=>.62*sin(TAU*(118*t-170*t*t))*exp(-28*t)+filt(.089)*exp(-21*t)+.091*noise()*exp(-50*abs(t-.048)),frame%2?.18:-.18);break
   case 'buzz':
    play(.33,t=>{let ph=TAU*(131*t-.64*sin(t*27));return (.48*sin(ph)+.19*sin(2*ph)+.14*sin(3*ph)+.23*filt(.26))*(.83+.17*cos(119*t))*min(1,t*22,max(0,(.32-t)*17))},.18);break
   case 'snap':play(.15,t=>(noise()*.78+.4*sin(TAU*920*t))*exp(-47*t));break
   case 'pop':case 'drop':
    play(.26,t=>sin(TAU*((id==='pop'?300:510)*t+22*(1-exp(-32*t))))*exp(-19*t),-.21);break
   case 'swish':play(.37,t=>filt(.04+.21*t)*sin(PI*t/.37)**2);break
   case 'splat':
    play(.57,t=>.63*sin(TAU*(62*t+4*(1-exp(-35*t))))*exp(-14*t)+.94*filt(.54)*exp(-18*t)+.33*noise()*exp(-7*t)*pow(sin(99*t+8*sin(31*t)),12),-.21);break
   case 'spring':
    play(1.6,t=>{let q=TAU*(165*t+3.5*sin(46*t)*exp(-3*t)+12*(1-exp(-4*t)));return (.75*sin(q)+.23*sin(2*q))*exp(-3.6*t)});break
   default:{
    let file=path.join(__dirname,'../assets/foley',id+'.mp3')
    if(!fs.existsSync(file))throw Error('Missing cue '+id)
    let raw=spawnSync('ffmpeg',['-loglevel','error','-i',file,'-ac','1','-ar','48000','-f','f32le','-'],{maxBuffer:48000000})
    if(raw.status)throw Error(String(raw.stderr))
    let v=new Float32Array(raw.stdout.buffer,raw.stdout.byteOffset,raw.stdout.length/4),peak=.001
    for(let x of v)peak=max(peak,abs(x))
    let s=max(0,v.findIndex(x=>abs(x)>.095*peak)-200)
    add(a,min(len||10,(v.length-s-2)/sr/rate),vol/peak,pan,(t,i)=>v[s+Math.floor(i*rate)])
   }
  }
 }
 for(let i=0;i<bus.length;i++)bus[i]=.86*Math.tanh(bus[i]*1.55)
 return Buffer.from(bus.buffer)
}
module.exports={mix}
