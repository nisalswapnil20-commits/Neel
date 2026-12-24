const {chromium}=require('playwright');const fs=require('fs');
(async()=>{
 const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
 await p.goto('file://'+__dirname+'/typo.html');await p.evaluate(()=>window.ready);
 const mode=process.argv[2];
 if(mode==='sched'){fs.writeFileSync('sched.json',JSON.stringify(await p.evaluate(()=>schedule())));await b.close();return}
 const times=mode==='test'?process.argv[3].split(',').map(Number):[...Array(Math.round(137.8*30)).keys()].map(i=>i/30);
 const lo=+(process.argv[3]||0),hi=+(process.argv[4]||times.length);
 const dir=mode==='test'?'test':'ov';fs.mkdirSync(dir,{recursive:true});
 for(let i=(mode==='test'?0:lo);i<(mode==='test'?times.length:hi);i++){
  const d=await p.evaluate(t=>{render(t);return document.getElementById('c').toDataURL('image/png')},times[i]);
  fs.writeFileSync(`${dir}/${String(i).padStart(4,'0')}.png`,Buffer.from(d.split(',')[1],'base64'));
 }
 await b.close();
})();
