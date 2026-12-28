// uso: node render.js inicio fin salida  (cuadros a 30 fps)
const {chromium}=require('playwright');const {spawn}=require('child_process');
(async()=>{const[a,b]=[+process.argv[2],+process.argv[3]],out=process.argv[4];const br=await chromium.launch({args:['--allow-file-access-from-files','--no-sandbox']});const p=await br.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log(e.message));
await p.goto('file://'+process.cwd()+'/video.html');await p.evaluate(()=>document.fonts.ready);await p.evaluate(n=>setup(...n),(process.env.NV||'145,121').split(',').map(Number));
const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv',out],{stdio:['pipe','inherit','inherit']});
for(let i=a;i<b;i++){await p.evaluate(t=>frame(t),i/30);const s=await p.screenshot({type:'jpeg',quality:93});if(!ff.stdin.write(s))await new Promise(r=>ff.stdin.once('drain',r));if((i-a)%50==0)console.log(i)}
ff.stdin.end();await new Promise(r=>ff.on('close',r));await br.close();console.log('FIN')})()
