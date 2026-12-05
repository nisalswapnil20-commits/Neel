// Renders the typewriter overlay as transparent PNG frames + dumps keystroke times.
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{
 const out=process.argv[2]||'ov', only=process.argv[3]?process.argv[3].split(',').map(Number):null;
 const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
 await p.goto('file://'+__dirname+'/typer.html');await p.evaluate(()=>window.ready);
 fs.mkdirSync(out,{recursive:true});
 fs.writeFileSync(out+'/keys.json',JSON.stringify(await p.evaluate(()=>({chars:window.charTimes,lines:window.lineTimes}))));
 const times=only||[...Array(610).keys()].map(i=>i/30);
 for(let i=0;i<times.length;i++){
  const d=await p.evaluate(t=>{render(t);return document.getElementById('c').toDataURL('image/png')},times[i]);
  fs.writeFileSync(`${out}/${String(i).padStart(4,'0')}.png`,Buffer.from(d.split(',')[1],'base64'));
 }
 await b.close();
})();
