// node render.js peek t1 t2 ...   |  node render.js all OUTDIR
const p=require('puppeteer-core'),fs=require('fs');
(async()=>{const mode=process.argv[2];
const b=await p.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--window-size=720,1280']});
const pg=await b.newPage(); await pg.setViewport({width:720,height:1280}); pg.on('pageerror',e=>console.log('E:',e.message)); pg.on('console',m=>{if(m.type()==='error')console.log('C:',m.text())});
await pg.goto('http://localhost:8770/'+(process.env.SCENE||'scene.html')); await pg.waitForFunction('window.READY',{timeout:180000});
const save=(f,d)=>fs.writeFileSync(f,Buffer.from(d.split(',')[1],'base64'));
if(mode==='peek'){ fs.mkdirSync('peek',{recursive:true}); for(const t of process.argv.slice(3)) save(`peek/p_${t}.png`, await pg.evaluate(t=>window.frame(t),+t)); }
else { const out=process.argv[3]; fs.mkdirSync(out,{recursive:true}); const tl=JSON.parse(fs.readFileSync(process.env.TLF||'timeline.json')); const N=Math.round(tl.total*tl.fps);
  const s=+(process.argv[4]||0), e=+(process.argv[5]||N);
  for(let i=s;i<e;i++){ const f=`${out}/${String(i).padStart(4,'0')}.png`; if(fs.existsSync(f)) continue; save(f, await pg.evaluate(t=>window.frame(t), i/tl.fps)); if(i%60==0) console.log('frame',i); } }
await b.close()})();
