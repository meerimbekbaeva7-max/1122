// usage: node shot.js "<times comma>" <w> <h> <ao> -> sip3d/s_<t>.jpg
const {chromium}=require("playwright");const O="/home/user/1122/reel_sip_glass/sip3d/";
(async()=>{const [ts,w,h,ao]=[process.argv[2].split(',').map(Number),process.argv[3]||540,process.argv[4]||960,process.argv[5]||'1'];
const b=await chromium.launch({args:["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--allow-file-access-from-files"]});
const p=await b.newPage({viewport:{width:+w,height:+h}});p.setDefaultTimeout(600000);p.on("pageerror",e=>console.log("ERR",e.message));p.on("console",m=>{if(m.type()==='error')console.log('CON',m.text())});
await p.goto(`file://${O}build.html?w=${w}&h=${h}&ao=${ao}`);await p.waitForFunction(()=>window.ready,{timeout:600000});
for(const t of ts){const t0=Date.now();await p.evaluate(t=>renderAt(t),t);await p.screenshot({path:O+"s_"+t+".jpg",type:"jpeg",quality:90});console.log('t',t,(Date.now()-t0)+'ms')}
await b.close()})();
