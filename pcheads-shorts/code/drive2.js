const p=require('puppeteer-core'),fs=require('fs');
(async()=>{const cams=JSON.parse(fs.readFileSync(process.argv[2])); const out=process.argv[3]; fs.mkdirSync(out,{recursive:true});
const b=await p.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--window-size=720,1280']});
const pg=await b.newPage(); await pg.setViewport({width:720,height:1280}); pg.on('pageerror',e=>console.log('E:',e.message));
await pg.goto('http://localhost:8765/'+(process.argv[4]||'scene.html')); await pg.waitForFunction('window.READY',{timeout:120000});
for(let i=0;i<cams.length;i++){ const f=`${out}/${String(i).padStart(4,'0')}`; if(fs.existsSync(f+'_fg.png')) continue;
 const r=await pg.evaluate(c=>window.renderShot(c),cams[i]);
 fs.writeFileSync(f+'_bg.png',Buffer.from(r.bg.split(',')[1],'base64')); fs.writeFileSync(f+'_fg.png',Buffer.from(r.fg.split(',')[1],'base64'));
 if(i%50==0) console.log('frame',i);}
await b.close()})();
