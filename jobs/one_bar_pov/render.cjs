const {chromium}=require('playwright'), fs=require('fs'),{spawn}=require('child_process');
(async()=>{
const [w,start,end,output]=process.argv.slice(2), W=+w, H=W*16/9;
require('esbuild').buildSync({entryPoints:['scene.tsx'],bundle:true,outfile:'bundle.js',minify:true,define:{'process.env.NODE_ENV':'"production"'}})
const browser=await chromium.launch({executablePath:process.env.CHROME||'/usr/bin/chromium',headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--allow-file-access-from-files']})
try{
const page=await browser.newPage({viewport:{width:W,height:H}});
page.on('console',m=>{if(m.type()=='error')console.error(m.text())});page.on('pageerror',console.error)
fs.writeFileSync('scene.html',"<style>@font-face {font-family:Poppins;src:url(font.ttf)}</style><body><script src='bundle.js'></script>")
await page.goto('file://'+process.cwd()+'/scene.html');await page.evaluate(async()=>await document.fonts.load("60px Poppins").then(()=>true))
let enc,done;if(output){
 enc=spawn('ffmpeg',['-loglevel','error','-y','-f','image2pipe','-vcodec','mjpeg','-framerate','30','-i','-','-an','-vcodec','libx264','-threads','3','-pix_fmt','yuv420p','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-crf','15','-preset','veryfast',output],{stdio:['pipe','inherit','inherit']})
 done=new Promise((res,rej)=>enc.on('exit',n=>n?rej(Error(n)):res()))
}
const frames=output?Array.from({length:end-start},(_,i)=>i+(+start)):start.split(',').map(Number)
let t=Date.now()
for(const f of frames){
 const data=Buffer.from(await page.evaluate(f=>window.frame(f),f),'base64')
 if(output){if(!enc.stdin.write(data))await new Promise(r=>enc.stdin.once('drain',r))}else fs.writeFileSync('f'+String(f).padStart(3,'0')+'.jpg',data)
 if(!output||f%20==0)console.log(f,(Date.now()-t)/1000)
}
if(output){enc.stdin.end();await done}
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)})
