const {chromium}=require('playwright');const fs=require('fs');
(async()=>{
 const [,, a, b, dir]=process.argv; const fps=30;
 const br=await chromium.launch({args:['--allow-file-access-from-files']});const p=await br.newPage({viewport:{width:1080,height:1920}});
 await p.goto('file://'+__dirname+'/ov.html');await p.evaluate(()=>window.ready);
 if(dir==='meta'){fs.writeFileSync('meta.json',JSON.stringify(await p.evaluate(()=>({c:CLICKS,sc:SC,l:LINES}))));await br.close();return}
 fs.mkdirSync(dir,{recursive:true});
 for(let i=+a;i<+b;i++){
  const d=await p.evaluate(t=>{render(t);return document.getElementById('c').toDataURL('image/png')},i/fps);
  fs.writeFileSync(`${dir}/${String(i).padStart(5,'0')}.png`,Buffer.from(d.split(',')[1],'base64'));
 }
 await br.close();
})();
