const {chromium}=require('playwright');(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:5400,height:1920}});
await p.goto('file://'+__dirname+'/covers.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(600);
for(const [i,c] of [...'ABCDE'].entries())await p.screenshot({path:`covers/${c}.png`,clip:{x:i*1080,y:0,width:1080,height:1920}});
await b.close()})()
