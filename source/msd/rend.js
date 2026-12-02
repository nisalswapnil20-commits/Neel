const {chromium}=require('playwright');const fs=require('fs');const {spawn}=require('child_process');
(async()=>{
 const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1080,height:1920}});
 p.on('console',m=>console.log('PAGE',m.text()));p.on('pageerror',e=>console.log('ERR',e.message));
 await p.goto('file://'+__dirname+'/typo.html');await p.evaluate(()=>window.ready);
 const mode=process.argv[2];
 if(mode==='stills'){const ts=process.argv[3].split(',').map(Number);
   for(const t of ts){const d=await p.evaluate(t=>{render(t);return document.getElementById('c').toDataURL('image/jpeg',.9)},t);
     fs.writeFileSync(`still_${t}.jpg`,Buffer.from(d.split(',')[1],'base64'));}
 } else {
   fs.writeFileSync('keys.json',JSON.stringify(await p.evaluate(()=>({keys:KEYS,cuts:CUTS}))));
   const N=Math.round(37.3*30);
   const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-crf','15','-preset','medium','-pix_fmt','yuv420p','video.mp4'],{stdio:['pipe','inherit','inherit']});
   for(let i=0;i<N;i++){const d=await p.evaluate(t=>{render(t);return document.getElementById('c').toDataURL('image/jpeg',.96)},i/30);
     if(!ff.stdin.write(Buffer.from(d.split(',')[1],'base64')))await new Promise(r=>ff.stdin.once('drain',r));
     if(i%150==0)console.log('frame',i);}
   ff.stdin.end();await new Promise(r=>ff.on('close',r));
 }
 await b.close();
})();
