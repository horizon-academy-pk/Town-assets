const puppeteer=require('puppeteer-core'),fs=require('fs'),cp=require('child_process'),{once}=require('events');
(async()=>{
 let browser,pg;
 try{
 const common=['--no-sandbox','--disable-dev-shm-usage','--window-size=1080,1920','--enable-webgl','--ignore-gpu-blocklist'];
 const opts=process.env.TOWN_GPU==='CPU'?[['--use-angle=swiftshader','--enable-unsafe-swiftshader']]:[['--use-gl=angle','--use-angle=vulkan','--enable-features=Vulkan'],['--use-angle=swiftshader','--enable-unsafe-swiftshader']];
 for(const flags of opts){try{browser=await puppeteer.launch({executablePath:'/usr/bin/chromium',args:[...common,...flags],headless:true});pg=await browser.newPage();await pg.setViewport({width:1080,height:1920});pg.on('pageerror',e=>console.error(e.message));await pg.goto('http://127.0.0.1:8770/scene.html');await pg.waitForFunction('window.READY===true',{timeout:60000});break}catch(e){console.error('WebGL attempt:',e.message);if(browser)await browser.close();browser=null}}
 if(!browser)throw Error('No working WebGL browser');
 const start=+process.argv[2],end=+process.argv[3],output=process.argv[4];
 const frame=async t=>Buffer.from((await pg.evaluate(t=>window.frame(t),t)).split(',')[1],'base64');
 if(start===end){fs.writeFileSync(output,await frame(start/30));return}
 const ff=cp.spawn('ffmpeg',['-hide_banner','-loglevel','error','-y','-f','image2pipe','-framerate','30','-vcodec','mjpeg','-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-threads','4',output],{stdio:['pipe','inherit','inherit']});
 const finished=once(ff,'exit');ff.stdin.on('error',e=>console.error(e.message));
 for(let i=start;i<end;i++){if(!ff.stdin.write(await frame(i/30)))await once(ff.stdin,'drain');if(i%120===0)console.log('Frame',i)}
 ff.stdin.end();const [code]=await finished;if(code!==0)throw Error('ffmpeg failed '+code);
 }finally{if(browser)await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
