const {chromium}=require('playwright');const fs=require('fs');
(async()=>{
 const dir=process.argv[2];const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
 p.on('console',m=>console.log('PAGE',m.text()));p.on('pageerror',e=>console.log('ERR',e.message));
 await p.goto('file://'+dir+'/tw.html');await p.evaluate(()=>window.ready);
 fs.writeFileSync(dir+'/keys.json',JSON.stringify(await p.evaluate(()=>window.KEYS)));
 const times=process.argv[3]==='all'?[...Array(1638).keys()].map(i=>i/30):process.argv[3].split(',').map(Number);
 const out=process.argv[4];fs.mkdirSync(out,{recursive:true});
 for(let i=0;i<times.length;i++){
  await p.evaluate(t=>render(t),times[i]);
  await p.screenshot({path:`${out}/${String(i).padStart(4,'0')}.jpg`,type:'jpeg',quality:95,clip:{x:0,y:0,width:1080,height:1920}});
 }
 await b.close();
})();
