// node render.cjs episode.cjs out.mp4|sheet.png [width=1080] [frames list for sheet]
const {createCanvas,stage}=require('./ink.cjs'),fs=require('fs'),path=require('path'),{spawn,spawnSync}=require('child_process'),{once}=require('events')
async function main(){
 let [ep,out,width='1080',list]=process.argv.slice(2),E=require(path.resolve(ep)),w=+width,h=w*16/9
 let c=createCanvas(w,h),S=stage(c),L=await E.buildLayers(stage)
 const frame=f=>{S.g.save();S.g.scale(w/720,w/720);S.g.fillStyle='#fff';S.g.fillRect(0,0,720,1280);E.draw(S,f,L);S.g.restore()}
 if(list){let fs_=list.split(',').map(Number),n=Math.min(5,fs_.length),G=createCanvas(n*w,Math.ceil(fs_.length/n)*h),gx=G.getContext('2d')
  fs_.forEach((f,i)=>{frame(f);gx.drawImage(c,i%n*w,Math.floor(i/n)*h)});fs.writeFileSync(out,G.toBuffer('image/jpeg'));return}
 fs.writeFileSync(out+'.cues.json',JSON.stringify({frames:E.frames,cues:E.cues}))
 let r=spawnSync('python3',[path.join(__dirname,'mix.py'),out+'.cues.json',out+'.wav'],{stdio:'inherit'});if(r.status)throw Error('mix')
 let enc=spawn('ffmpeg',['-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgba','-s',w+'x'+h,'-r','30','-i','pipe:0','-i',out+'.wav','-c:v','libx264','-crf','17','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],{stdio:['pipe','inherit','inherit']})
 let done=once(enc,'close')
 for(let i=0;i<E.frames;i++){frame(i);if(!enc.stdin.write(Buffer.from(c.data())))await once(enc.stdin,'drain')}
 enc.stdin.end();if((await done)[0])throw Error('ffmpeg')
}
main().catch(e=>{console.error(e);process.exitCode=1})
