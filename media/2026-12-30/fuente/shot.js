// node shot.js times... -> shots/t_*.jpg ; node shot.js R worker n -> frames/
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1080,height:1920}});
p.on('pageerror',e=>console.log('ERR',e.message));
if(fs.existsSync('clip'))await p.addInitScript(`window.NCLIP=${fs.readdirSync('clip').length}`);
await p.goto('file://'+__dirname+'/video.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(800);
const I=await p.evaluate(()=>info());fs.writeFileSync('info.json',JSON.stringify(I));const a=process.argv.slice(2);
if(a[0]=='R'){const N=Math.round(I.END*30);fs.mkdirSync('frames',{recursive:true});for(let f=+a[1];f<N;f+=+a[2]){await p.evaluate(t=>seek(t),f/30);await p.screenshot({path:`frames/${String(f).padStart(5,'0')}.jpg`,type:'jpeg',quality:93})}console.log('done',N)}
else{console.log(I.END);for(const t of a){await p.evaluate(t=>seek(t),+t);await p.screenshot({path:`shots/t_${t}.jpg`,type:'jpeg',quality:80})}}
await b.close()})()
