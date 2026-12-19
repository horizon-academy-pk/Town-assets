const {stage,createCanvas}=require('./stage.cjs'),fs=require('fs'),path=require('path'),{spawn}=require('child_process'),{once}=require('events')
async function main(){
 let [episode,out='short.mp4',json='{}',width='1080',samples]=process.argv.slice(2)
 let E=require(path.resolve(episode)),opt=JSON.parse(json),w=+width,h=w*16/9
 if(!Number.isInteger(h)||w%2||h%2)throw Error('Use 360, 540, 720 or 1080')
 let c=createCanvas(w,h),S=stage(c),g=S.g
 function frame(f){g.save();g.scale(w/720,w/720);S.box(0,0,720,1280,0,'#ffffff');E.draw(S,f,opt);g.restore()}
 if(samples){
  let list=samples.split(',').map(Number),n=Math.min(5,list.length),grid=createCanvas(n*w,Math.ceil(list.length/n)*h),ctx=grid.getContext('2d')
  list.forEach((f,i)=>{frame(f);ctx.drawImage(c,i%n*w,Math.floor(i/n)*h)})
  fs.writeFileSync(out,grid.toBuffer('image/png'));return
 }
 let audio=require('./sound.cjs').mix(E.frames,E.cues,opt)
 let a=out+'.pcm';fs.writeFileSync(a,audio)
 try{
  let enc=spawn('ffmpeg',['-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgba','-s',w+'x'+h,'-r','30','-i','pipe:0','-f','f32le','-ar','48000','-ac','2','-i',a,'-c:v','libx264','-threads','5','-crf','16','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart','-c:a','aac','-b:a','192k',out],{stdio:['pipe','inherit','inherit']})
  let done=once(enc,'close')
  for(let i=0;i<E.frames;i++){frame(i);if(!enc.stdin.write(Buffer.from(c.data())))await once(enc.stdin,'drain')}
  enc.stdin.end();if((await done)[0])throw Error('ffmpeg failed')
 }finally{fs.unlinkSync(a)}
}
main().catch(e=>{console.error(e);process.exitCode=1})
