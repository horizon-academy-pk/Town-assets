const {chromium}=require('playwright-core'),fs=require('fs');
(async()=>{let b=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader','--allow-file-access-from-files']});try{
let page=await b.newPage();page.on('pageerror',console.log);page.on("console",m=>console.log(m.text().slice(0,300)));await page.goto('file://'+process.cwd()+'/index.html');await page.waitForFunction(()=>window.draw!=null,null,{timeout:35000});
for(let i of (process.argv.length>2?process.argv.slice(2).map(Number):Array.from({length:480},(_,i)=>i))){let p='fr/'+String(i).padStart(4,'0')+'.jpg';let a=await page.evaluate(i=>draw(i/12),i);fs.writeFileSync(p,Buffer.from(a.split(',')[1],'base64'));if(i%24===0)console.log(i,Date.now())}
}finally{await b.close()}})()
